"""Survey34 geometry/reference helpers.

Local metres: X east, Y north, origin 54.0493 N 37.1716 E
(see GeoSource/source/map_metadata_v2.json). Unreal renders the same
geometry as (100X, -100Y, 100Z) centimetres, Z relative to 173 m.

Nothing in this module talks to the network or to Unreal. It only reads
the survey sources that are already in the repository:

  GeoSource/source/nikolskoe.geojson      OSM vector layer (ODbL)
  GeoSource/source/ms_buildings.geojson   Microsoft ML building footprints (CDLA-P-2.0)
  GeoSource/source/heightmap_505.png      Copernicus GLO-30 relief
  GeoSource/<version>/*.mesh.json         generated geometry of a survey version
  GeoSource/<version>/house_index.json    panorama camera poses and links
"""
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'GeoSource/source'

LAT0, LON0 = 54.0493, 37.1716
PHI = math.radians(LAT0)
_A = 6378137.0
_E2 = 0.00669437999014
MLAT = math.pi / 180 * _A * (1 - _E2) / (1 - _E2 * math.sin(PHI) ** 2) ** 1.5
MLON = math.pi / 180 * _A * math.cos(PHI) / (1 - _E2 * math.sin(PHI) ** 2) ** 0.5

TILE = 1500.0  # half-size of the 3 x 3 km survey tile, metres


def xy(lonlat):
    """(lon, lat) -> local metres."""
    return ((lonlat[0] - LON0) * MLON, (lonlat[1] - LAT0) * MLAT)


def lonlat(x, y):
    """Local metres -> (lon, lat)."""
    return (LON0 + x / MLON, LAT0 + y / MLAT)


def ue(x, y, z):
    """Local metres -> Unreal centimetres."""
    return (x * 100.0, -y * 100.0, z * 100.0)


def pano_link(pano=None, lon=None, lat=None, heading=0.0, pitch=0.0, fov=90):
    """Google Street View deep link. Only a link: no imagery is stored here."""
    if pano:
        head = f'https://www.google.com/maps/@?api=1&map_action=pano&pano={pano}'
    else:
        head = f'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat:.7f},{lon:.7f}'
    return f'{head}&heading={heading % 360:.1f}&pitch={pitch:.1f}&fov={fov}'


def satellite_link(x, y, zoom=18):
    lon, lat = lonlat(x, y)
    return ('https://www.google.com/maps/@?api=1&map_action=map'
            f'&center={lat:.7f},{lon:.7f}&zoom={zoom}&basemap=satellite')


def esri_link(x, y, level=18):
    lon, lat = lonlat(x, y)
    return ('https://www.arcgis.com/home/webmap/viewer.html'
            f'?center={lon:.7f},{lat:.7f}&level={level}&basemap=satellite')


def bearing(a, b):
    """Compass bearing in degrees from local point a to b (clockwise from north)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    return math.degrees(math.atan2(dx, dy)) % 360


# --------------------------------------------------------------------------- #
# source layers
# --------------------------------------------------------------------------- #
def load_geojson(name):
    path = SOURCE / name
    return json.loads(path.read_text(encoding='utf-8-sig'))['features']


def load_osm():
    return load_geojson('nikolskoe.geojson')


def load_ms():
    return load_geojson('ms_buildings.geojson')


def osm_rings(prop_predicate):
    """Closed OSM polygons (outer rings) in local metres."""
    out = []
    for f in load_osm():
        g = f['geometry']
        if g['type'] != 'Polygon' or not prop_predicate(f['properties']):
            continue
        ring = [xy(p) for p in g['coordinates'][0]]
        out.append(dict(props=f['properties'], ring=ring))
    return out


def osm_lines(prop_predicate):
    out = []
    for f in load_osm():
        g = f['geometry']
        if g['type'] != 'LineString' or not prop_predicate(f['properties']):
            continue
        out.append(dict(props=f['properties'], line=[xy(p) for p in g['coordinates']]))
    return out


def ms_footprints():
    out = []
    for i, f in enumerate(load_ms()):
        g = f['geometry']
        if g['type'] != 'Polygon':
            continue
        out.append(dict(idx=i, props=f['properties'],
                        ring=[xy(p) for p in g['coordinates'][0]]))
    return out


def load_mesh(version, name):
    path = ROOT / 'GeoSource' / version / (name + '.mesh.json')
    return json.loads(path.read_text(encoding='utf-8'))


def load_house_index(version='Survey33'):
    path = ROOT / 'GeoSource' / version / 'house_index.json'
    return json.loads(path.read_text(encoding='utf-8-sig'))


# --------------------------------------------------------------------------- #
# rasterising mesh triangles for robust area / offset measurements
# --------------------------------------------------------------------------- #
class Grid:
    """Binary raster of local metres; row 0 is the northern edge.

    Rasterising every triangle of a mesh gives a robust footprint without
    needing a valid polygon union of 50k+ faces (the generated roofs and
    shells overlap and are often not simple polygons).
    """

    def __init__(self, res=0.5, half=TILE):
        self.res = res
        self.origin = -half
        self.n = int(round(2 * half / res))
        self.mask = np.zeros((self.n, self.n), dtype=bool)

    def _cols_rows(self, pts):
        cols = (np.asarray([p[0] for p in pts]) - self.origin) / self.res
        rows = (self.origin + self.n * self.res - np.asarray([p[1] for p in pts])) / self.res
        return cols, rows

    def fill_polygon(self, pts):
        """Even-odd scanline fill; robust for any triangle or ring, even self-touching."""
        cols, rows = self._cols_rows(pts)
        y0 = max(0, int(math.floor(rows.min())))
        y1 = min(self.n - 1, int(math.ceil(rows.max())))
        if y1 < y0:
            return
        x0 = max(0, int(math.floor(cols.min())))
        x1 = min(self.n - 1, int(math.ceil(cols.max())))
        if x1 < x0:
            return
        k = len(cols)
        for r in range(y0, y1 + 1):
            yc = r + 0.5
            xs = []
            for i in range(k):
                j = (i + 1) % k
                ya, yb = rows[i], rows[j]
                if (ya > yc) != (yb > yc):
                    xs.append(cols[i] + (yc - ya) * (cols[j] - cols[i]) / (yb - ya))
            if not xs:
                continue
            xs.sort()
            for a in range(0, len(xs) - 1, 2):
                lo = max(x0, int(math.ceil(xs[a] - 0.5)))
                hi = min(x1, int(math.floor(xs[a + 1] - 0.5)))
                if hi < lo:
                    continue
                self.mask[r, lo:hi + 1] = True

    def fill_mesh(self, mesh, materials=None):
        verts = mesh['v']
        for face, mat in zip(mesh['f'], mesh['m']):
            if materials is not None and mat not in materials:
                continue
            if len(face) < 3:
                continue
            self.fill_polygon([verts[i][:2] for i in face])
        return self

    def sample(self, lonlat_point):
        x, y = lonlat_point
        c = int((x - self.origin) / self.res)
        r = int((self.origin + self.n * self.res - y) / self.res)
        if 0 <= r < self.n and 0 <= c < self.n:
            return bool(self.mask[r, c])
        return False

    def render_png(self, path, rgb=(230, 230, 230), bg=(255, 255, 255), scale=4):
        """Small preview PNG (nearest-neighbour downscale) for quick inspection."""
        from PIL import Image
        img = np.zeros((self.n, self.n, 3), dtype=np.uint8)
        img[:, :] = bg
        img[self.mask] = rgb
        im = Image.fromarray(img).resize((self.n // scale, self.n // scale), Image.BILINEAR)
        im.save(path)
        return path


def polygon_mask(grid, ring):
    g = Grid(res=grid.res, half=-grid.origin)
    g.fill_polygon(ring)
    return g.mask


def iou(a, b):
    inter = np.count_nonzero(a & b)
    union = np.count_nonzero(a | b)
    return (inter / union) if union else 0.0


def mask_stats(mask):
    if not mask.any():
        return dict(px=0, area_m2=0.0, cx=None, cy=None)
    ys, xs = np.nonzero(mask)
    return dict(px=int(mask.sum()), area_m2=None, cx=float(xs.mean()), cy=float(ys.mean()))


def centroid_world(mask, grid):
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None
    x = grid.origin + (xs.mean() + 0.5) * grid.res
    y = grid.origin + grid.n * grid.res - (ys.mean() + 0.5) * grid.res
    return (float(x), float(y))


def polygon_centroid(ring):
    a = 0.0
    cx = 0.0
    cy = 0.0
    k = len(ring)
    for i in range(k):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % k]
        cross = x0 * y1 - x1 * y0
        a += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    if abs(a) < 1e-9:
        xs = [p[0] for p in ring]
        ys = [p[1] for p in ring]
        return (sum(xs) / len(xs), sum(ys) / len(ys))
    a *= 0.5
    return (cx / (6 * a), cy / (6 * a))


def polygon_area(ring):
    a = 0.0
    k = len(ring)
    for i in range(k):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % k]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5


def point_in_ring(pt, ring):
    x, y = pt
    inside = False
    k = len(ring)
    for i in range(k):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % k]
        if (y0 > y) != (y1 > y):
            if x < x0 + (x1 - x0) * (y - y0) / (y1 - y0):
                inside = not inside
    return inside


def ring_segments(ring):
    k = len(ring)
    for i in range(k):
        yield ring[i], ring[(i + 1) % k]


def seg_intersect(a, b, c, d):
    def orient(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    o1 = orient(a, b, c)
    o2 = orient(a, b, d)
    o3 = orient(c, d, a)
    o4 = orient(c, d, b)
    return (o1 > 0) != (o2 > 0) and (o3 > 0) != (o4 > 0)


def seg_point_distance(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    if L <= 1e-12:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def sample_polyline(line, step=2.0):
    out = []
    for a, b in zip(line, line[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(math.ceil(L / step)))
        for i in range(n):
            t = i / n
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    if line:
        out.append(tuple(line[-1]))
    return out


def polyline_length(line):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(line, line[1:]))
