"""Measured audit of a survey version against the vector sources in the repo.

What this can prove without Google panoramas:
  * where the modelled street surface exists and where an OSM street has none;
  * how far a modelled street axis is from the OSM centre line;
  * which mapped buildings are missing, which modelled buildings have no
    vector support at all (procedural) and how large the offset is;
  * fences that stand inside a house, inside open water or on a road axis.

What it cannot prove: facade appearance, fence style, tree species, or the
2013 street view. Those need the panorama comparison done by a human or an
agent with Google access; this tool only links to those panoramas.

Usage:  python3 Tools/Survey34/audit33.py [version]
Writes  ReviewSurvey34/audit/*.json and ReviewSurvey34/audit/plan*.png
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geomref as G

RES = 0.5
PAD = 8.0  # metres of slack when deciding that a street/parcel is modelled

DRIVABLE = {'Tarmac', 'OldPavement', 'MoloPavement13', 'Patch', 'MoloWearPatch13'}
UNSEALED = {'Dust', 'Mud', 'MoloWearDust13', 'MoloWearMud13', 'Chalk'}
SHOULDER = {'Bank'}
# The Survey33 map is built on Lvl_Nikolskoe_Survey31 and Tools/Survey33/install.py
# replaces only three components. VillageDirt11 (the tile-wide dirt track layer)
# therefore stays in the shipped map and belongs to the modelled road network.
SURFACE_SOURCES = [('Survey33', 'StreetSurface10')]
INHERITED_SURFACE_SOURCES = [('Survey31', 'VillageDirt11')]
DIRT = {'BaseDirt11', 'WheelTrack11'}
STREET_TYPES = ('residential', 'secondary', 'tertiary', 'unclassified', 'service')
TRACK_TYPES = ('track', 'path', 'steps')


def road_kind(props):
    hw = props.get('highway')
    if hw in STREET_TYPES:
        return 'street'
    if hw in TRACK_TYPES:
        return 'track'
    return None


def bbox_of(ring):
    xs = [p[0] for p in ring]
    ys = [p[1] for p in ring]
    return min(xs), min(ys), max(xs), max(ys)


def mask_pixels_to_world(grid, ys, xs):
    x = grid.origin + (xs + 0.5) * grid.res
    y = grid.origin + grid.n * grid.res - (ys + 0.5) * grid.res
    return x, y


def rasterize_ring(grid, ring):
    g = G.Grid(res=grid.res, half=-grid.origin)
    g.fill_polygon(ring)
    return g.mask


def audit_streets(grid_street, grid_soft):
    """Per OSM road way: how much of it the model actually paves."""
    d_sealed = ndimage.distance_transform_edt(~grid_street.mask) * RES
    d_any = ndimage.distance_transform_edt(~(grid_street.mask | grid_soft.mask)) * RES
    ways = []
    for kind in ('street', 'track'):
        for f in G.load_osm():
            g = f['geometry']
            if g['type'] != 'LineString' or road_kind(f['properties']) != kind:
                continue
            line = [G.xy(p) for p in g['coordinates']]
            pts = [p for p in G.sample_polyline(line, 2.0) if abs(p[0]) < 1500 and abs(p[1]) < 1500]
            if len(pts) < 2:
                continue
            cols = ((np.array([p[0] for p in pts]) - grid_street.origin) / RES).astype(int)
            rows = ((grid_street.origin + grid_street.n * RES
                     - np.array([p[1] for p in pts])) / RES).astype(int)
            ok = (rows >= 0) & (rows < grid_street.n) & (cols >= 0) & (cols < grid_street.n)
            if ok.sum() < 2:
                continue
            dist = d_sealed[rows[ok], cols[ok]]
            dist_any = d_any[rows[ok], cols[ok]]
            core = np.array([(-300 < pts[i][0] < 560) and (-320 < pts[i][1] < 470)
                             for i in np.nonzero(ok)[0]])
            n = len(dist)
            ways.append(dict(
                osm_id=f['properties'].get('osm_id'),
                highway=f['properties'].get('highway'),
                kind=kind,
                name=f['properties'].get('name'),
                length_m=round(G.polyline_length(line), 1),
                net_length_m=round(2.0 * n, 1),
                median_offset_m=round(float(np.median(dist)), 2),
                p90_offset_m=round(float(np.percentile(dist, 90)), 2),
                coverage_3m=round(float((dist <= 3).mean()), 3),
                coverage_8m=round(float((dist <= 8).mean()), 3),
                coverage_any_3m=round(float((dist_any <= 3).mean()), 3),
                median_offset_any_m=round(float(np.median(dist_any)), 2),
                net_length_core_m=round(2.0 * int(core.sum()), 1),
                start=[round(v, 2) for v in pts[0]],
                mid=[round(v, 2) for v in pts[len(pts) // 2]],
                start_link=G.satellite_link(*pts[0]),
                mid_link=G.satellite_link(*pts[len(pts) // 2]),
                link=G.satellite_link(*pts[len(pts) // 2]),
            ))
    # gap runs: consecutive samples with no sealed surface nearby, longer than 15 m
    gaps = []
    for f in G.load_osm():
        g = f['geometry']
        if g['type'] != 'LineString' or road_kind(f['properties']) != 'street':
            continue
        line = [G.xy(p) for p in g['coordinates']]
        pts = [p for p in G.sample_polyline(line, 2.0) if abs(p[0]) < 700 and abs(p[1]) < 700]
        if len(pts) < 5:
            continue
        cols = ((np.array([p[0] for p in pts]) - grid_street.origin) / RES).astype(int)
        rows = ((grid_street.origin + grid_street.n * RES
                 - np.array([p[1] for p in pts])) / RES).astype(int)
        inside = (rows >= 0) & (rows < grid_street.n) & (cols >= 0) & (cols < grid_street.n)
        dist = np.full(len(pts), 99.0)
        dist[inside] = d_sealed[rows[inside], cols[inside]]
        run = None
        for i, d in enumerate(dist):
            if d > PAD:
                if run is None:
                    run = [i, i]
                else:
                    run[1] = i
            elif run is not None:
                if (run[1] - run[0]) * 2.0 >= 15:
                    gaps.append(dict(osm_id=f['properties'].get('osm_id'),
                                     highway=f['properties'].get('highway'),
                                     length_m=round((run[1] - run[0]) * 2.0, 1),
                                     a=[round(v, 2) for v in pts[run[0]]],
                                     b=[round(v, 2) for v in pts[run[1]]],
                                     link=G.satellite_link(*pts[(run[0] + run[1]) // 2])))
                run = None
        if run is not None and (run[1] - run[0]) * 2.0 >= 15:
            gaps.append(dict(osm_id=f['properties'].get('osm_id'),
                             highway=f['properties'].get('highway'),
                             length_m=round((run[1] - run[0]) * 2.0, 1),
                             a=[round(v, 2) for v in pts[run[0]]],
                             b=[round(v, 2) for v in pts[run[1]]],
                             link=G.satellite_link(*pts[(run[0] + run[1]) // 2])))
    return ways, gaps


def label_buildings(grid):
    lab, n = ndimage.label(grid.mask, structure=np.ones((3, 3), dtype=int))
    objs = ndimage.find_objects(lab)
    px = ndimage.sum_labels(grid.mask, lab, index=np.arange(1, n + 1))
    clusters = []
    for i, sl in enumerate(objs, start=1):
        if sl is None or px[i - 1] < 8:  # < 2 m2: roof trim slivers
            continue
        sub = (lab[sl] == i)
        ys, xs = np.nonzero(sub)
        ys = ys + sl[0].start
        xs = xs + sl[1].start
        wx, wy = mask_pixels_to_world(grid, ys, xs)
        clusters.append(dict(
            id=int(i),
            area_m2=round(float(px[i - 1]) * RES * RES, 1),
            cx=round(float(wx.mean()), 2),
            cy=round(float(wy.mean()), 2),
            x0=round(float(wx.min()), 2), x1=round(float(wx.max()), 2),
            y0=round(float(wy.min()), 2), y1=round(float(wy.max()), 2),
            pixels=len(wx),
        ))
    return lab, clusters


def sample_mask_points(grid, ys, xs, step=4):
    return mask_pixels_to_world(grid, ys[::step], xs[::step])


def reference_audit(grid_build, clusters, house_index):
    """Compare each OSM/MS footprint with the modelled building mask."""
    lab, _ = ndimage.label(grid_build.mask, structure=np.ones((3, 3), dtype=int))
    refs = []
    sources = [('osm', r) for r in G.osm_rings(lambda p: bool(p.get('building')))]
    sources += [('ms', r) for r in G.ms_footprints()]
    # index clusters by bbox for nearest lookup
    for src, row in sources:
        ring = row['ring']
        x0, y0, x1, y1 = bbox_of(ring)
        area = G.polygon_area(ring)
        if area < 4:
            continue
        # lattice sample inside the footprint
        step = 1.0
        pts = []
        y = y0
        while y <= y1:
            x = x0
            while x <= x1:
                if G.point_in_ring((x, y), ring):
                    pts.append((x, y))
                x += step
            y += step
        if not pts:
            continue
        hit = sum(1 for p in pts if grid_build.sample(p))
        cover = hit / len(pts)
        cx, cy = G.polygon_centroid(ring)
        best = None
        for c in clusters:
            if not (c['x0'] - 1 <= cx <= c['x1'] + 1 or c['x0'] - 1 <= x1 <= c['x1'] + 1):
                pass
            d = math.hypot(c['cx'] - cx, c['cy'] - cy)
            if best is None or d < best[0]:
                best = (d, c)
        off = round(best[0], 2) if best else None
        near_house = None
        best_d = 1e9
        for h in house_index:
            hx, hy = h.get('x', h['camera'][0]), h.get('y', h['camera'][1])
            d = math.hypot(hx - cx, hy - cy)
            if d < best_d:
                best_d, near_house = d, h
        refs.append(dict(
            source=src,
            osm_id=row['props'].get('osm_id') if src == 'osm' else row.get('idx'),
            building_tag=row['props'].get('building') if src == 'osm' else 'ml-footprint',
            area_m2=round(area, 1),
            cx=round(cx, 2), cy=round(cy, 2),
            cover=round(cover, 3),
            nearest_v33_offset_m=off,
            nearest_v33_area_m2=best[1]['area_m2'] if best else None,
            nearest_pano_m=round(best_d, 1),
            pano_link=near_house['link'] if best_d < 30 else None,
            sat_link=G.satellite_link(cx, cy),
            status=('совпадает' if cover >= 0.6 else
                    'частично' if cover >= 0.25 else 'нет в v33'),
        ))
    return refs


def cluster_support(grid_build, clusters, refs):
    """How much of each modelled building has vector support."""
    osm_rings = [r['ring'] for r in G.osm_rings(lambda p: bool(p.get('building')))]
    ms_rings = [r['ring'] for r in G.ms_footprints()]
    boxes = []
    for ring in osm_rings:
        b = bbox_of(ring)
        boxes.append(('osm', b))
    for ring in ms_rings:
        b = bbox_of(ring)
        boxes.append(('ms', b))

    def supported(p, rings):
        for ring in rings:
            x0, y0, x1, y1 = bbox_of(ring)
            if x0 - 2 <= p[0] <= x1 + 2 and y0 - 2 <= p[1] <= y1 + 2 and G.point_in_ring(p, ring):
                return True
        return False

    lab, _ = ndimage.label(grid_build.mask, structure=np.ones((3, 3), dtype=int))
    out = []
    for c in clusters:
        ys, xs = np.nonzero(lab == c['id'])
        step = max(1, len(xs) // 400)
        pts = list(zip(*mask_pixels_to_world(grid_build, ys[::step], xs[::step])))
        so = sum(1 for p in pts if supported(p, osm_rings))
        sm = sum(1 for p in pts if supported(p, ms_rings))
        c = dict(c)
        c['support_osm'] = round(so / len(pts), 3) if pts else 0.0
        c['support_ms'] = round(sm / len(pts), 3) if pts else 0.0
        c['status'] = ('подтверждён OSM' if c['support_osm'] >= 0.5 else
                       'есть спутниковый контур' if c['support_ms'] >= 0.5 else
                       'нет векторного подтверждения')
        c['sat_link'] = G.satellite_link(c['cx'], c['cy'])
        out.append(c)
    return out


def audit_fences(grid_build, grid_street):
    mesh = G.load_mesh(VERSION, 'Fences10')
    fence = G.Grid(res=0.25).fill_mesh(mesh)
    area = float(fence.mask.sum()) * 0.25 * 0.25
    # typical fence height: median z extent of the vertical faces
    v = mesh['v']
    heights = []
    for face in mesh['f'][::37]:
        zs = [v[i][2] for i in face]
        heights.append(max(zs) - min(zs))
    heights = [h for h in heights if 0.2 < h < 6]
    med_h = float(np.median(heights)) if heights else 1.7
    # A fence is a thin line in plan: every 0.25 m raster pixel that the line
    # covers is about 0.25 m of fence length (a 1-pixel-wide stroke).
    length_est = float(fence.mask.sum()) * 0.25

    fine_build = G.Grid(res=0.25).fill_mesh(G.load_mesh(VERSION, 'Homes10'))
    ys, xs = np.nonzero(fence.mask)
    in_house = fine_build.mask[ys, xs]
    # water
    water = [r['ring'] for r in G.osm_rings(
        lambda p: p.get('natural') == 'water' or p.get('waterway') == 'river' or p.get('landuse') == 'reservoir')]
    pts = list(zip(*mask_pixels_to_world(fence, ys, xs)))
    in_water = [p for p in pts if any(G.point_in_ring(p, ring) for ring in water)]
    # road axis: fence pixel closer than 1.2 m to a street centre line
    street_lines = []
    for f in G.load_osm():
        g = f['geometry']
        if g['type'] == 'LineString' and road_kind(f['properties']) == 'street':
            street_lines.append([G.xy(p) for p in g['coordinates']])
    on_road = []
    for p in pts:
        for line in street_lines:
            hit = False
            for a, b in zip(line, line[1:]):
                if G.seg_point_distance(p, a, b) < 1.2:
                    hit = True
                    break
            if hit:
                on_road.append(p)
                break
    def cluster_pts(plist, radius=3.0):
        out = []
        for p in plist:
            for c in out:
                if math.hypot(c['x'] - p[0], c['y'] - p[1]) < radius:
                    c['n'] += 1
                    break
            else:
                out.append(dict(x=p[0], y=p[1], n=1))
        return [c for c in out if c['n'] >= 4]
    wire = dict(available=False)
    street10 = ROOT / 'GeoSource' / 'Survey31' / 'Street10.mesh.json'
    if street10.exists():
        s10 = G.load_mesh('Survey31', 'Street10')
        strand = [f for f, m in zip(s10['f'], s10['m']) if m == 'Wire']
        ext = []
        for face in strand:
            pts = [s10['v'][i] for i in face]
            dx = max(p[0] for p in pts) - min(p[0] for p in pts)
            dy = max(p[1] for p in pts) - min(p[1] for p in pts)
            ext.append(max(dx, dy))
        ext.sort()
        wire = dict(available=True, mesh='Survey31/Street10', material='Wire',
                    strands=len(strand),
                    median_strand_m=round(ext[len(ext) // 2], 2) if ext else None,
                    strand_length_total_m=round(sum(ext), 1),
                    note='горизонтальные нити сетчатых ограждений из унаследованного слоя; '
                         'на один забор приходится несколько нитей, поэтому сумма нитей '
                         'не равна длине ограждений')
    return dict(
        wire_fences_street10=wire,
        vertices=len(mesh['v']),
        faces=len(mesh['f']),
        materials=sorted(set(mesh['m'])),
        area_m2=round(area, 1),
        median_face_height_m=round(med_h, 2),
        length_estimate_m=round(length_est, 1),
        inside_building_px=int(in_house.sum()),
        inside_building_m2=round(float(in_house.sum()) * 0.0625, 1),
        inside_building_spots=[dict(x=round(c['x'], 1), y=round(c['y'], 1), n=c['n'],
                                    link=G.satellite_link(c['x'], c['y']))
                               for c in cluster_pts([p for p, flag in zip(pts, in_house) if flag])],
        inside_water_px=len(in_water),
        inside_water_m2=round(len(in_water) * 0.0625, 1),
        inside_water_spots=[dict(x=round(c['x'], 1), y=round(c['y'], 1), n=c['n'],
                                 link=G.satellite_link(c['x'], c['y']))
                            for c in cluster_pts(in_water)],
        on_road_axis_px=len(on_road),
        on_road_axis_spots=[dict(x=round(c['x'], 1), y=round(c['y'], 1), n=c['n'],
                                 link=G.satellite_link(c['x'], c['y']))
                            for c in cluster_pts(on_road)],
    )


def buildings_in_water(grid_build, clusters):
    water = [r['ring'] for r in G.osm_rings(
        lambda p: p.get('natural') == 'water' or p.get('waterway') == 'river')]
    out = []
    for c in clusters:
        if any(G.point_in_ring((c['cx'], c['cy']), ring) for ring in water):
            out.append(c)
    return out


def render_plan(grid_build, grid_street, path, half=560, res=1.0):
    """Comparison plan: OSM vector layer over the v33 raster masks."""
    from PIL import Image, ImageDraw
    n = int(2 * half / res)
    r0 = int(round((grid_build.origin + (half) - 0) / grid_build.res))  # not used directly
    # window of the raster that covers [-half, half] x [-half, half]
    c0 = int(round((-half - grid_build.origin) / grid_build.res))
    c1 = int(round((half - grid_build.origin) / grid_build.res))
    step = int(round(res / grid_build.res))
    sub_b = grid_build.mask[c0:c1:step, c0:c1:step]
    # rows grow towards the south (y decreases), so flip vertically to screen order
    sub_b = sub_b[::-1, :]
    sub_s = grid_street.mask[c0:c1:step, c0:c1:step][::-1, :]
    img = np.full((n, n, 3), 255, dtype=np.uint8)
    img[sub_s] = (205, 205, 205)
    img[sub_b] = (150, 40, 40)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)

    def world_to_px(x, y):
        return (int(round((x + half) / res)), int(round((half - y) / res)))

    for f in G.load_osm():
        g = f['geometry']
        if g['type'] == 'LineString' and road_kind(f['properties']) == 'street':
            d.line([world_to_px(*G.xy(p)) for p in g['coordinates']], fill=(30, 90, 200), width=1)
        elif g['type'] == 'Polygon' and f['properties'].get('building'):
            ring = [world_to_px(*G.xy(p)) for p in g['coordinates'][0]]
            d.line(ring + [ring[0]], fill=(20, 140, 60), width=1)
    for b in G.ms_footprints():
        ring = [world_to_px(*p) for p in b['ring']]
        d.line(ring + [ring[0]], fill=(120, 190, 120), width=1)
    for h in G.load_house_index(VERSION):
        x, y = h.get('x', h['camera'][0]), h.get('y', h['camera'][1])
        cx, cy = world_to_px(x, y)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], outline=(220, 120, 0), width=1)
    im.save(path)
    return path


VERSION = 'Survey33'
ROOT = Path(__file__).resolve().parents[2]


def main():
    global VERSION
    if len(sys.argv) > 1:
        VERSION = sys.argv[1]
    out = Path(__file__).resolve().parents[2] / 'ReviewSurvey34' / 'audit'
    out.mkdir(parents=True, exist_ok=True)
    print('rasters ...')
    homes = G.load_mesh(VERSION, 'Homes10')
    street = G.load_mesh(VERSION, 'StreetSurface10')
    grid_build = G.Grid(RES).fill_mesh(homes)
    grid_sealed = G.Grid(RES).fill_mesh(street, DRIVABLE)
    grid_soft = G.Grid(RES).fill_mesh(street, UNSEALED)
    grid_street_any = G.Grid(RES).fill_mesh(street, DRIVABLE | UNSEALED | SHOULDER)
    for ver, name in INHERITED_SURFACE_SOURCES:
        inherited = G.load_mesh(ver, name)
        grid_soft.fill_mesh(inherited, DIRT)
        grid_street_any.fill_mesh(inherited, DIRT)
        print('  inherited surface', ver, name, len(inherited['f']))

    house_index = G.load_house_index(VERSION)
    print('buildings ...')
    lab, clusters = label_buildings(grid_build)
    clusters = cluster_support(grid_build, clusters, None)
    print('  clusters', len(clusters), 'area', round(sum(c['area_m2'] for c in clusters), 1))

    print('references ...')
    refs = reference_audit(grid_build, clusters, house_index)

    print('streets ...')
    ways, gaps = audit_streets(grid_sealed, grid_soft)
    print('fences ...')
    fences = audit_fences(grid_build, grid_sealed)
    wet = buildings_in_water(grid_build, clusters)

    plan = render_plan(grid_build, grid_street_any, out / 'plan_core.png', half=420, res=0.5)
    plan_full = render_plan(grid_build, grid_street_any, out / 'plan_tile.png', half=1500, res=3.0)
    (out / 'plan_legend.json').write_text(json.dumps({
        'sealed': sorted(DRIVABLE), 'unsealed': sorted(UNSEALED), 'shoulder': sorted(SHOULDER),
        'plan': 'тёмно-красный: дома v33, серый: покрытие v33, синий: улицы OSM, '
                'зелёный: контуры OSM, светло-зелёный: контуры Microsoft, оранжевый: камеры панорам',
    }, ensure_ascii=False, indent=1), encoding='utf-8')

    streets = [w for w in ways if w['kind'] == 'street']
    tracks = [w for w in ways if w['kind'] == 'track']
    modelled = [w for w in streets if w['net_length_core_m'] >= 20]
    summary = dict(
        version=VERSION,
        resolution_m=RES,
        street_ways_total=len(streets),
        street_ways_in_core=len(modelled),
        street_median_offset_any_m=round(float(np.median([w['median_offset_any_m'] for w in modelled])), 2) if modelled else None,
        street_coverage_any=round(float(np.mean([w['coverage_any_3m'] for w in modelled])), 3) if modelled else None,
        street_worst=[dict(osm_id=w['osm_id'], highway=w['highway'],
                           offset_any_m=w['median_offset_any_m'],
                           coverage_any=w['coverage_any_3m'],
                           core_length_m=w['net_length_core_m'], link=w['link'])
                      for w in sorted(modelled, key=lambda w: -w['median_offset_any_m'])[:8]],
        street_gaps=len(gaps),
        street_gap_length_m=round(sum(g['length_m'] for g in gaps), 1),
        track_ways=len(tracks),
        track_coverage_median=round(float(np.median([w['coverage_3m'] for w in tracks])), 3) if tracks else None,
        buildings_modelled=len(clusters),
        buildings_area_m2=round(sum(c['area_m2'] for c in clusters), 1),
        buildings_confirmed_osm=sum(1 for c in clusters if c['status'] == 'подтверждён OSM'),
        buildings_ms_only=sum(1 for c in clusters if c['status'] == 'есть спутниковый контур'),
        buildings_unconfirmed=sum(1 for c in clusters if c['status'] == 'нет векторного подтверждения'),
        reference_osm=dict(total=sum(1 for r in refs if r['source'] == 'osm'),
                           matched=sum(1 for r in refs if r['source'] == 'osm' and r['cover'] >= 0.6),
                           missing=sum(1 for r in refs if r['source'] == 'osm' and r['cover'] < 0.25)),
        reference_ms=dict(total=sum(1 for r in refs if r['source'] == 'ms'),
                          matched=sum(1 for r in refs if r['source'] == 'ms' and r['cover'] >= 0.6),
                          missing=sum(1 for r in refs if r['source'] == 'ms' and r['cover'] < 0.25)),
        buildings_in_water=len(wet),
        fences=dict(length_estimate_m=fences['length_estimate_m'],
                    inside_building_m2=fences['inside_building_m2'],
                    inside_water_m2=fences['inside_water_m2'],
                    on_road_axis_px=fences['on_road_axis_px']),
        plan=str(plan.relative_to(Path(__file__).resolve().parents[2])),
        plan_tile=str(plan_full.relative_to(Path(__file__).resolve().parents[2])),
    )
    (out / 'streets.json').write_text(json.dumps(dict(ways=ways, gaps=gaps), ensure_ascii=False, indent=1), encoding='utf-8')
    (out / 'buildings.json').write_text(json.dumps(dict(clusters=clusters, references=refs, in_water=wet), ensure_ascii=False, indent=1), encoding='utf-8')
    (out / 'fences.json').write_text(json.dumps(fences, ensure_ascii=False, indent=1), encoding='utf-8')
    (out / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return summary


if __name__ == '__main__':
    main()
