"""Source-outline review of 30 selected village outskirts buildings. Not surveyed facades."""
import math
from shapely import constrained_delaunay_triangles
from shapely.geometry import box
ROOF={
  '334':None,'1525682344':None,'1525682342':None,
  '83':None,'1415972721':'Slate','1415972722':'Wine'
}
# Five source shapes are substantially nonrectangular; actual footprint rings replace
# bounding rectangles. Heights and unseen facades remain approximate.
STEPPED={'334','1525682344','1525682342','83','1415972721'}
WALL={'1415972721':'RedMasonry','1415972722':'Whitewash'}

def _footprint(g,h,wall,level,ridge,roofmat):
    polygon=h.local(h.s)
    if polygon.geom_type!='Polygon':raise ValueError(h.id)
    face,vertex,base=(g[x] for x in ('face','vertex','base'))
    base(h)
    ring=list(polygon.exterior.coords)[:-1]
    # Source outline wall segments, foundation band; reverse if clockwise.
    if not polygon.exterior.is_ccw:ring=ring[::-1]
    for i,a in enumerate(ring):
        b=ring[(i+1)%len(ring)]
        for z0,z1,mat in ((-2.0,.32,'Charcoal'),(.32,level,wall)):
            face([vertex(*a,z0),vertex(*b,z0),vertex(*b,z1),vertex(*a,z1)],mat)
    D=h.d/2
    def roofz(y):return level+ridge*max(0,1-abs(y)/D)
    # Triangle end segments or recesses follow the same approximate main ridge.
    for i,a in enumerate(ring):
        b=ring[(i+1)%len(ring)]
        if abs(a[1]-b[1])<1e-5 and abs(a[1])>=D-.05:continue
        points=[a,b]
        if a[1]*b[1]<0:
            t=-a[1]/(b[1]-a[1]);points=[a,(a[0]+t*(b[0]-a[0]),0),b]
        for c,d in zip(points,points[1:]):
            if max(roofz(c[1]),roofz(d[1]))-level>.01:
                inds=[vertex(*c,level),vertex(*d,level)]
                if roofz(d[1])-level>.01:inds.append(vertex(*d,roofz(d[1])))
                if roofz(c[1])-level>.01:inds.append(vertex(*c,roofz(c[1])))
                if len(inds)>=3:face(inds,wall)
    # Split across ridge before triangulating to avoid interpenetration.
    for region in (polygon.intersection(box(-1000,-1000,1000,0)),polygon.intersection(box(-1000,0,1000,1000))):
        for p in ([region] if region.geom_type=='Polygon' else getattr(region,'geoms',[])):
            if p.geom_type!='Polygon' or p.area<.0001:continue
            for tri in constrained_delaunay_triangles(p).geoms:
                if tri.area<1e-8:continue
                q=list(tri.exterior.coords)[:-1]
                if not tri.exterior.is_ccw:q=q[::-1]
                face([vertex(x,y,roofz(y)) for x,y in q],roofmat)
    # Unknown walls deliberately remain simple inferred placeholder, no
    # invented façade detail. A precise Google street image is unavailable.

def install(g):
    previous=g['house']
    def house(h):
        if h.id not in ROOF:return previous(h)
        # Original logic advances random sequence exactly. For rectangular
        # houses edit only roof faces in-place, preserving every other feature.
        f0=len(g['faces']);v0=len(g['vert'])
        previous(h)
        if h.id in STEPPED:
            oldv=g['vert'][v0:]
            wall=WALL.get(h.id,g['slots'][f0])
            mat=ROOF[h.id] or g['slots'][f0+10]
            levels=[v[2]-h.floor for v in oldv[:8]]
            level=max(levels)
            # Original main roof apex from first two slope faces.
            apex=max(g['vert'][i][2] for face in g['faces'][f0+10:f0+12] for i in face)-h.floor
            del g['vert'][v0:];del g['faces'][f0:];del g['slots'][f0:]
            _footprint(g,h,wall,level,max(.8,apex-level),mat)
            return
        # Original first two rectangular blocks produce ten faces. Main roof
        # slope quads are next; following triangle ends stay walls if not hip.
        oldmat=g['slots'][f0+10]
        oldwall=g['slots'][f0]
        if h.id in WALL:
            for i in range(f0,f0+5):g['slots'][i]=WALL[h.id]
            for i in (f0+12,f0+13):
                if len(g['faces'][i])==3 and g['slots'][i]==oldwall:g['slots'][i]=WALL[h.id]
        for i in (f0+10,f0+11):
            assert len(g['faces'][i])==4
            g['slots'][i]=ROOF[h.id]
        for i in (f0+12,f0+13):
            if len(g['faces'][i])==3 and g['slots'][i]==oldmat:
                g['slots'][i]=ROOF[h.id]
    g['house']=house
