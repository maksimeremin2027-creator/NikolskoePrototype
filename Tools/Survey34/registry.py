"""Build the Survey34 object register: one row per house, shed, fence run and tree.

The register is the shared table the handoff asks for (ID, coordinates, links,
shooting year, confidence, remaining mismatch). Houses and fences are measured
from the generated Survey33 geometry, so their coordinates are exact for the
model itself. Panoraama links come from GeoSource/Survey33/house_index.json,
which stores the 2013 Google camera poses that were used for the facades.

Trees, bushes and other engine instances live only inside the .umap, so the
register merges them from GeoSource/Survey34/instances33.json when that file
exists (produced on a machine with Unreal by Tools/Survey34/dump_instances.py).
Without it the tree rows are absent and the report says so - no invented stems.

Usage:  python3 Tools/Survey34/registry.py [version]
"""
import csv
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geomref as G

ROOT = Path(__file__).resolve().parents[2]
VERSION = 'Survey33'
OUT = ROOT / 'ReviewSurvey34' / 'registry'
RES = 0.5
YEAR = '2013-09'

DRIVABLE = {'Tarmac', 'OldPavement', 'MoloPavement13', 'Patch', 'MoloWearPatch13'}
UNSEALED = {'Dust', 'Mud', 'MoloWearDust13', 'MoloWearMud13', 'Chalk'}
DIRT = {'BaseDirt11', 'WheelTrack11'}
ROAD_SET = DRIVABLE | UNSEALED | DIRT

def fence_class(mat):
    m = mat.lower()
    if any(k in m for k in ('picket', 'pick', 'wood', 'board', 'timber', 'plank', 'log', 'larch', 'fir')):
        return 'дерево/штакетник'
    if any(k in m for k in ('wire', 'net', 'mesh', 'chain')):
        return 'сетка'
    if any(k in m for k in ('brick', 'stone', 'chalk', 'concrete', 'block')):
        return 'кирпич/камень'
    if any(k in m for k in ('aqua', 'blue', 'green', 'paint', 'colour', 'color',
                            'pale', 'bone', 'whitewash', 'wine', 'sage', 'cream')):
        return 'крашеная'
    if any(k in m for k in ('onyx', 'panel', 'pewter', 'rust', 'zinc', 'tin', 'slate', 'metal', 'prof')):
        return 'профлист/металл'
    return 'прочее'


def street_of(x, y):
    """Coarse street label used by the flight HUD, from the camera routes."""
    if y > 200 and -300 < x < 120:
        return 'Дружбы'
    if -260 < y < 200 and -60 < x < 300:
        return 'Молодёжная'
    if x > 60 and y < 200:
        return 'Центральная'
    if -700 < x < 700 and -420 < y < 520:
        return 'дворы'
    return 'за пределами ядра'


def rnd(v, n=1):
    return None if v is None else round(float(v), n)


def main():
    global VERSION
    if len(sys.argv) > 1:
        VERSION = sys.argv[1]
    OUT.mkdir(parents=True, exist_ok=True)
    print('loading geometry ...')
    homes = G.load_mesh(VERSION, 'Homes10')
    fences = G.load_mesh(VERSION, 'Fences10')
    street = G.load_mesh(VERSION, 'StreetSurface10')
    dirt = G.load_mesh('Survey31', 'VillageDirt11')

    gb = G.Grid(RES).fill_mesh(homes)
    gr = G.Grid(RES).fill_mesh(street, ROAD_SET)
    gr.fill_mesh(dirt, DIRT)
    d_road = ndimage.distance_transform_edt(~gr.mask) * RES

    house_index = G.load_house_index(VERSION)
    cam = []
    for h in house_index:
        x = h.get('x', h.get('camera', [None])[0])
        y = h.get('y', h.get('camera', [None, None])[1])
        if x is None or y is None:
            continue
        cam.append(dict(id=str(h.get('id')), street=h.get('street'), x=x, y=y,
                        pano=h.get('pano'), link=h.get('link'),
                        camera=h.get('camera')))

    def nearest_cam(x, y, limit=45.0):
        best = None
        for c in cam:
            d = math.hypot(c['x'] - x, c['y'] - y)
            if best is None or d < best[0]:
                best = (d, c)
        if best and best[0] <= limit:
            return best[0], best[1]
        return None, None

    def pano_for(x, y):
        d, c = nearest_cam(x, y)
        if c and c.get('pano'):
            head = G.bearing((c['x'], c['y']), (x, y))
            return d, c['id'], G.pano_link(c['pano'], heading=head, pitch=-2.0)
        lon, lat = G.lonlat(x, y)
        return d, None, G.pano_link(None, lon=lon, lat=lat, heading=0.0, pitch=-2.0)

    rows = []
    audit = ROOT / 'ReviewSurvey34' / 'audit'
    refs = []
    clusters_audit = {}
    if (audit / 'buildings.json').exists():
        a = json.loads((audit / 'buildings.json').read_text(encoding='utf-8'))
        refs = a['references']
        for c in a['clusters']:
            clusters_audit[(round(c['cx'], 1), round(c['cy'], 1))] = c

    print('houses ...')
    lab, n = ndimage.label(gb.mask, structure=np.ones((3, 3), dtype=int))
    objs = ndimage.find_objects(lab)
    px = ndimage.sum_labels(gb.mask, lab, index=np.arange(1, n + 1))
    hid = 0
    for i, sl in enumerate(objs, start=1):
        if sl is None or px[i - 1] < 8:
            continue
        sub = (lab[sl] == i)
        ys, xs = np.nonzero(sub)
        ys = ys + sl[0].start
        xs = xs + sl[1].start
        x = gb.origin + (xs + 0.5) * RES
        y = gb.origin + gb.n * RES - (ys + 0.5) * RES
        cx, cy = float(x.mean()), float(y.mean())
        area = float(px[i - 1]) * RES * RES
        d, pano_id, link = pano_for(cx, cy)
        a = clusters_audit.get((round(cx, 1), round(cy, 1)), {})
        status = a.get('status', 'не проверено')
        support = max(a.get('support_osm', 0.0), a.get('support_ms', 0.0))
        if area < 8:
            kind = 'пристройка'
        elif area < 40:
            kind = 'сарай'
        elif area < 150:
            kind = 'дом'
        else:
            kind = 'крупное здание'
        hid += 1
        confidence = ('высокая' if support >= 0.8 else
                      'средняя' if support >= 0.5 else
                      'низкая')
        rows.append(dict(
            type=kind,
            id=f'H{hid:03d}',
            subtype=status,
            x=rnd(cx), y=rnd(cy),
            lat=rnd(G.lonlat(cx, cy)[1], 6), lon=rnd(G.lonlat(cx, cy)[0], 6),
            size_m2=rnd(area),
            street=street_of(cx, cy),
            reference=('OSM' if a.get('support_osm', 0) >= 0.5 else
                       'Microsoft ML' if a.get('support_ms', 0) >= 0.5 else 'нет'),
            support=round(support, 2),
            road_distance_m=rnd(d_road[
                int((gb.origin + gb.n * RES - cy) / RES),
                int((cx - gb.origin) / RES)] if abs(cx) < 1500 and abs(cy) < 1500 else None),
            camera_id=pano_id,
            camera_distance_m=rnd(d),
            pano=link,
            sat=G.satellite_link(cx, cy),
            year=YEAR if pano_id else '',
            confidence=confidence,
            status='не проверено',
            note='',
        ))

    print('fences ...')
    # Fences10 holds the detailed frontage fences. The inherited Street10 mesh
    # also carries wire and painted fence panels that belong to the same
    # street picture, so they are registered as a second source.
    fence_sources = [(VERSION, 'Fences10', None)]
    street10 = ROOT / 'GeoSource' / 'Survey31' / 'Street10.mesh.json'
    if street10.exists():
        fence_sources.append(('Survey31', 'Street10', {'Wire', 'Onyx'}))
    cmap = {}
    for ver, name, only in fence_sources:
        mesh = G.load_mesh(ver, name)
        vv = mesh['v']
        for m in sorted(set(mesh['m'])):
            if only is not None and m not in only:
                continue
            g = G.Grid(0.25)
            g.fill_mesh(dict(v=vv, f=mesh['f'], m=mesh['m']), {m})
            if g.mask.any():
                cmap[(name, m)] = g
    fid = 0
    for (srcname, m), g in cmap.items():
        # thin planks and pickets leave 10-20 cm gaps between neighbours;
        # bridge them so that one fence run stays one run
        grown = ndimage.binary_dilation(g.mask, np.ones((3, 3), bool), iterations=2)
        lab, n = ndimage.label(grown, structure=np.ones((3, 3), dtype=int))
        px = ndimage.sum_labels(g.mask, lab, index=np.arange(1, n + 1))
        objs = ndimage.find_objects(lab)
        for i, sl in enumerate(objs, start=1):
            if sl is None or px[i - 1] < 40:  # < 10 m of fence
                continue
            ys, xs = np.nonzero((lab[sl] == i) & g.mask[sl])
            ys = ys + sl[0].start
            xs = xs + sl[1].start
            x = g.origin + (xs + 0.5) * 0.25
            y = g.origin + g.n * 0.25 - (ys + 0.5) * 0.25
            length = float(px[i - 1]) * 0.25
            # split long runs into checklist-sized pieces of about 20 m
            pieces = max(1, int(round(length / 20.0)))
            if pieces == 1:
                chunks = [(float(x.mean()), float(y.mean()))]
            else:
                cx, cy = x - x.mean(), y - y.mean()
                cov = np.cov(np.vstack([cx, cy]))
                evals, evecs = np.linalg.eigh(cov)
                axis = evecs[:, np.argmax(evals)]
                t = cx * axis[0] + cy * axis[1]
                order = np.argsort(t)
                chunks = []
                for k in range(pieces):
                    sel = order[k * len(t) // pieces:(k + 1) * len(t) // pieces]
                    if len(sel) == 0:
                        continue
                    chunks.append((float(x[sel].mean()), float(y[sel].mean())))
            for cxx, cyy in chunks:
                d, pano_id, link = pano_for(cxx, cyy)
                fid += 1
                rows.append(dict(
                    type='забор',
                    id=f'F{fid:03d}',
                    subtype=f'{fence_class(m)} ({m}, {srcname})',
                    x=rnd(cxx), y=rnd(cyy),
                    lat=rnd(G.lonlat(cxx, cyy)[1], 6), lon=rnd(G.lonlat(cxx, cyy)[0], 6),
                    size_m2=rnd(length / pieces),
                    street=street_of(cxx, cyy),
                    reference=f'геометрия v33 ({srcname})',
                    support='',
                    road_distance_m=None,
                    camera_id=pano_id,
                    camera_distance_m=rnd(d),
                    pano=link,
                    sat=G.satellite_link(cxx, cyy),
                    year=YEAR if pano_id else '',
                    confidence='средняя',
                    status='не проверено',
                    note=f'оценка длины участка ≈{length / pieces:.0f} м по растру 0.25 м',
                ))

    print('instances ...')
    inst_path = ROOT / 'GeoSource' / 'Survey34' / 'instances33.json'
    tree_rows = 0
    if inst_path.exists():
        data = json.loads(inst_path.read_text(encoding='utf-8'))
        for row in data.get('rows', []):
            x, y = row['x'], row['y']
            label = row.get('label', '')
            kind = ('дерево' if any(k in label for k in
                                    ('Tree', 'birch', 'apple', 'oak', 'hazel', 'Foliage', 'Tevy_silver', 'Spruce'))
                    else 'куст/трава' if any(k in label for k in ('Shrub', 'bush', 'grass', 'clump', 'patch', 'nettle'))
                    else 'растение')
            d, pano_id, link = pano_for(x, y, ) if False else (None, None, None)
            d, pano_id, link = pano_for(x, y)
            tree_rows += 1
            rows.append(dict(
                type=kind,
                id=row.get('id', f'T{tree_rows:05d}'),
                subtype=label,
                x=rnd(x), y=rnd(y),
                lat=rnd(G.lonlat(x, y)[1], 6), lon=rnd(G.lonlat(x, y)[0], 6),
                size_m2=rnd(row.get('width_m')),
                street=street_of(x, y),
                reference='инстанс в карте',
                support='',
                road_distance_m=None,
                camera_id=pano_id,
                camera_distance_m=rnd(d),
                pano=link,
                sat=G.satellite_link(x, y),
                year=YEAR if pano_id else '',
                confidence='низкая',
                status='не проверено',
                note=f"высота {row.get('height_m', '?')} м; порода и место не подтверждены",
            ))

    print('writing ...')
    rows.sort(key=lambda r: (r['type'].startswith('забор') * 2
                             + (0 if r['street'] != 'за пределами ядра' else 1),
                             math.hypot(r['x'], r['y']), r['id']))
    counters = Counter()
    for r in rows:
        prefix = 'F' if r['type'] == 'забор' else ('T' if r['type'] in ('дерево', 'куст/трава', 'растение') else 'H')
        counters[prefix] += 1
        r['id'] = f'{prefix}{counters[prefix]:03d}' if prefix != 'T' else f'T{counters[prefix]:05d}'
    fields = ['type', 'id', 'street', 'subtype', 'x', 'y', 'lat', 'lon', 'size_m2',
              'reference', 'confidence', 'camera_id', 'camera_distance_m', 'year',
              'pano', 'sat', 'status', 'note']
    with (OUT / 'objects.csv').open('w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in fields})
    # which registered objects stand within 40 m of each panorama camera
    cam_payload = []
    for c in cam:
        near = []
        for r in rows:
            d = math.hypot(r['x'] - c['x'], r['y'] - c['y'])
            if d <= 40:
                near.append((d, r['id'], r['type']))
        near.sort()
        cam_payload.append(dict(id=c['id'], street=c['street'], x=rnd(c['x']), y=rnd(c['y']),
                                pano=c.get('pano'), link=c.get('link'),
                                near=[dict(id=i, type=t, distance_m=round(d, 1))
                                      for d, i, t in near[:20]],
                                near_count=len(near)))
    payload = dict(
        version=VERSION,
        year=YEAR,
        generated_from=['GeoSource/%s/Homes10.mesh.json' % VERSION,
                        'GeoSource/%s/Fences10.mesh.json' % VERSION,
                        'GeoSource/%s/house_index.json' % VERSION,
                        'GeoSource/source/nikolskoe.geojson', 'GeoSource/source/ms_buildings.geojson']
                       + (['GeoSource/Survey34/instances33.json'] if tree_rows else []),
        cameras=cam_payload,
        counts=dict(total=len(rows), **Counter(r['type'] for r in rows)),
        rows=rows,
    )
    (OUT / 'objects.json').write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding='utf-8')
    summary = dict(
        version=VERSION,
        rows=len(rows),
        by_type=dict(Counter(r['type'] for r in rows)),
        by_status=dict(Counter(r['status'] for r in rows)),
        by_confidence=dict(Counter(r['confidence'] for r in rows)),
        by_reference=dict(Counter(r['reference'] for r in rows)),
        cameras=len(cam),
        trees_from_engine=tree_rows,
        tree_note=('деревья и кусты взяты из instances33.json' if tree_rows else
                   'instances33.json нет: деревья и кусты находятся только в .umap, '
                   'их надо выгрузить на ПК с Unreal через Tools/Survey34/dump_instances.py'),
    )
    (OUT / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return summary


if __name__ == '__main__':
    main()
