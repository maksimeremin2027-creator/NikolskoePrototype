"""September 2013, open lot at the west end of Druzhby.

MS footprint 304 gives position, orientation and width/depth. Heights, glazing,
porch depth and the hidden elevations are estimates from the supplied image.
Distances in metres east/north, matching the source scene axes.
"""
from math import hypot

CENTER = (-271.26775, 245.96770)
BASE = -6.435
HALF_WIDTH, HALF_DEPTH = 3.775, 5.343
# Generated lot is isolated in Flight27. Select it spatially so previous edits
# elsewhere can reorder indices. Do not compact v here, the caller does that.
_AREAS = {'Homes10': (-276., -265., 239., 253., 268),
          'Fences10': (-308., -262., 230., 261., 364)}


def apply(name, mesh):
    if name not in _AREAS:
        return
    xmin, xmax, ymin, ymax, expected = _AREAS[name]
    v, f, m = mesh['v'], mesh['f'], mesh['m']
    old_slots = set(m)
    selected = {i for i, (x, y, z) in enumerate(v)
                if xmin <= x <= xmax and ymin <= y <= ymax}
    keep = [i for i, face in enumerate(f) if not selected.issuperset(face)]
    removed = len(f) - len(keep)
    if removed != expected:
        raise ValueError(f'Unexpected MS304 {name} face count {removed}, expected {expected}')
    f[:] = [f[i] for i in keep]
    m[:] = [m[i] for i in keep]
    if name == 'Homes10':
        _build(v, f, m)
    assert set(m) <= old_slots
    return removed


def _build(v, f, m):
    # Local X goes right on the south gable, local Y follows the roof ridge.
    length = hypot(10.678, .391)
    c, s = 10.678 / length, .391 / length
    point_ids = {}
    def vert(x, y, z):
        p = (round(CENTER[0]+x*c-(y*.749+1.43)*s-.24, 4), round(CENTER[1]+x*s+(y*.749+1.43)*c, 4),
             round(BASE+z*.958, 4))
        if p not in point_ids:
            point_ids[p] = len(v)
            v.append(list(p))
        return point_ids[p]
    def face(material, *points):
        f.append([vert(*p) for p in points])
        m.append(material)
    def prism(x0, x1, y0, y1, low, high, material, end=None, top=None):
        # Both the upper and lower surfaces may follow a roof slope.
        lo = low if isinstance(low, tuple) else (low, low)
        hi = high if isinstance(high, tuple) else (high, high)
        a,b,d,e = (x0,y0,lo[0]),(x1,y0,lo[1]),(x1,y1,lo[1]),(x0,y1,lo[0])
        A,B,D,E = (x0,y0,hi[0]),(x1,y0,hi[1]),(x1,y1,hi[1]),(x0,y1,hi[0])
        face(material, a,e,d,b)
        face(end or material, a,b,B,A)
        # Only the outer edge needs a vertical face on a pitched slab.
        if hi[1] <= hi[0]:
            face(material, b,d,D,B)
        face(end or material, d,e,E,D)
        if hi[0] <= hi[1]:
            face(material, e,a,A,E)
        face(top or material, A,B,D,E)

    def structure(cx, w, front, rear, eave, peak, over, extended, porch=False):
        span = w + over
        rise = (peak - eave) / span
        roof_base = peak - .16
        side = roof_base - w * rise
        wall, gable = 'DR4BeigeBrick', 'DR5BrickChalk'
        # Low grey footing is carried down under the whole porch on the grade.
        prism(cx-w-.045, cx+w+.045, front-.045, rear+.045, -.85, .345, 'Stone')
        prism(cx-w,cx+w,front,rear,.31,side,wall,end=gable)
        face(gable,(cx-w,front,side),(cx+w,front,side),(cx,front,roof_base))
        face(gable,(cx+w,rear,side),(cx-w,rear,side),(cx,rear,roof_base))
        y0, y1 = front - extended, rear + (0. if porch else .57)
        for hand in (-1, 1):
            x0,x1 = sorted((cx, cx + hand*span))
            def profile(a,b,offset):
                return (peak - abs(a-cx)*rise + offset, peak - abs(b-cx)*rise + offset)
            prism(x0,x1,y0,y1,profile(x0,x1,-.16),profile(x0,x1,0),
                  'Wood',end='Bone',top='Slate')
            # Pale barge boards below the dark metal fold, including the porch.
            for p in (y0-.035, y1-.02):
                prism(x0,x1,p,p+.055,profile(x0,x1,-.23),profile(x0,x1,-.042),'Bone')
                prism(x0,x1,p-.014,p+.068,profile(x0,x1,-.046),profile(x0,x1,.012),'Onyx')
            edge = cx + hand*span
            prism(edge-.04,edge+.04,y0-.035,y1+.035,eave-.198,eave+.016,'Charcoal')
            # Short exposed rafter tails stop just inside the fascia.
            k0,k1 = sorted((cx+hand*(w-.035),edge-.09*hand))
            count = 4 if porch else 14
            for i in range(count):
                y = front+.15+(rear-front-.30)*i/(count-1)
                prism(k0,k1,y-.042,y+.042,profile(k0,k1,-.283),profile(k0,k1,-.15),'Wood')
            # Thin cap on either side of the ridge.
            k0,k1 = sorted((cx, cx+.19*hand))
            prism(k0,k1,y0-.058,y1+.058,profile(k0,k1,-.013),profile(k0,k1,.049),'Charcoal')
        for x in (cx-w, cx+w):
            prism(x-.051,x+.051,front-.05,front+.05,.35,side-.01,'Bone')

    def window(x, y, sill, width, height, side=0, split=False):
        # Window coordinates run right along the wall and then outwards.
        def rect(a,b,p,q,lo,hi,mat):
            if side == 0: prism(x+a,x+b,y-q,y-p,lo,hi,mat)
            if side == 1: prism(x+p,x+q,y+a,y+b,lo,hi,mat)
            if side == 2: prism(x-b,x-a,y+p,y+q,lo,hi,mat)
            if side == 3: prism(x-q,x-p,y-b,y-a,lo,hi,mat)
        w=width/2
        head=sill+height
        rect(-w-.025,w+.025,-.03,.024,sill-.022,head+.022,'Onyx')
        rect(-w,w,.018,.036,sill,head,'Glass')
        for k in (-w,w-.071):
            rect(k,k+.071,.03,.107,sill,head,'Bone')
        for k in (sill,head-.07):
            rect(-w+.07,w-.07,.03,.107,k,k+.07,'Bone')
        if split:
            rect(-.027,.027,.035,.086,sill+.07,head-.07,'Bone')
        rect(-w-.063,w+.063,.005,.186,sill-.052,sill,'LightBrick')
        rect(-w+.07,w-.07,.036,.041,head-.36,head-.07,'SkyGlass')

    w, d = HALF_WIDTH, HALF_DEPTH
    structure(0.,w,-d,d,4.55,7.17,.77,.84)
    front = -d-2.52
    structure(-.56,1.36,front,-d+.035,2.52,3.54,.35,.41,True)
    # Visible group in the photograph: paired high gable windows, narrow porch
    # light and a single elevated opening near the corner of the long wall.
    for x in (-.87,.87):
        window(x,-d,4.02,1.01,1.28)
    window(-.56,front,1.31,.76,1.16)
    window(w,-d+1.79,2.57,1.24,1.34,1,True)

    # Unseen elevations retain modest secondary glazing and a sheltered door.
    for x in (-1.53,1.53):
        window(x,d,1.26,1.32,1.44,2,True)
    for y in (-3.38,.05,3.48):
        window(-w,y,1.33,1.2,1.39,3,True)
    doorx = -1.92
    mid = front+1.29
    prism(doorx-.1,doorx+.03,mid-.577,mid+.577,.355,2.52,'Bone')
    prism(doorx-.123,doorx-.08,mid-.491,mid+.491,.36,2.43,'Wood')
    prism(doorx-.19,doorx-.116,mid+.311,mid+.431,1.28,1.329,'Charcoal')
    for i, z in enumerate((.355,.191,.027,-.137)):
        edge = doorx-.8-i*.33
        prism(edge,edge+.33 if i else doorx-.026,mid-.734,mid+.734,-.65,z,'Stone')


