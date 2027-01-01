"""Street-facing details. Face numbers refer to the unchanged Survey31 meshes.
Observations: Review11 village_remaining_a, village_outskirts and village_landmarks;
Review13 historic_coverage43; ReviewSurvey30 western_central survey and
ReviewSurvey32 central_west. Profiles and dimensions are visual approximations.
No paths, lot boundaries, vegetation or concealed elevations are relocated.
"""
import math


def points(m, face):
    return [m['v'][j] for j in m['f'][face]]


def poly(m, mat, *pts):
    start = len(m['v'])
    m['v'].extend([[round(c, 5) for c in p] for p in pts])
    m['f'].append(list(range(start, start + len(pts))))
    m['m'].append(mat)


class Front:
    """Horizontal station, height above base, offset towards road in metres."""
    def __init__(self, m, face):
        self.m = m
        self.a, b, *rest = points(m, face)
        self.length = L = math.dist(self.a[:2], b[:2])
        self.u, self.v, self.grade = [(y-x)/L for x,y in zip(self.a,b)]
        self.h = rest[-1][2]-self.a[2]

    def p(self, x, z, d=0):
        a,b,c = self.a
        return (a+x*self.u+d*self.v, b+x*self.v-d*self.u, c+x*self.grade+z)

    def bar(self, material, x1, x2, z1, z2, back, front):
        # Four continuous sides and closed ends. Rails follow the terrain.
        vertices = [self.p(x,z,d) for d in [front, back]
                    for x,z in [(x1,z1),(x2,z1),(x2,z2),(x1,z2)]]
        for face in [(0,1,2,3),(7,6,5,4),(1,5,6,2),(4,0,3,7),
                     (2,6,7,3),(0,4,5,1)]:
            poly(self.m,material,*(vertices[i] for i in face))

    def fold(self, material, x, bottom, top, half, depth):
        profile = [(x-half,-.003),(x-.46*half,depth),(x+.46*half,depth),(x+half,-.003)]
        for (u,d),(v,e) in zip(profile,profile[1:]):
            poly(self.m, material, self.p(u,bottom,d),self.p(v,bottom,e),
                 self.p(v,top,e),self.p(u,top,d))


def sheet(m, first, old, color, gate=False):
    # The leaves have opposite winding to the fixed fence sections.
    assert m['m'][first:first+2] == [old,old]
    m['m'][first:first+2] = [color,color]
    side = Front(m,first if gate else first+1)
    n = round(side.length / .169)
    for k in range(n):
        side.fold(color,(k+.5)*side.length/n,.012,side.h-.01,.033,.021)
    side.bar(color,.004,side.length-.004,side.h-.04,side.h+.009,-.082,.025)
    if gate:
        for x in [.034,side.length-.034]:
            side.bar('Charcoal',x-.025,x+.025,.016,side.h-.04,-.006,.032)


def open_span(m, first, green):
    assert m['m'][first:first+3] == ['Aqua','Aqua','Onyx']
    side = Front(m,first+1)
    L = side.length
    # Retain corner posts shared with the side fence. Replace internal tall posts.
    m.setdefault('remove',[]).extend(range(first, first+3))
    if first not in (489,69346):
        m['remove'].extend(range(first+3,first+8))
        side.bar('Fir' if green else 'Onyx',-.047,.047,-.13,1.30 if green else 1.05,-.092,.014)
    for z in ([.22,.93] if green else [.16,.88]):
        side.bar('Fir' if green else 'Charcoal',0,L,z,z+.073,-.073,-.012)
    n = round((L-.10)/(.155 if green else .19))
    w = .049 if green else .014
    for k in range(n):
        x = .05+(k+.5)*(L-.10)/n
        top = 1.19 if green else .978
        side.bar('DR5GreenFence' if green else 'Aqua',x-w,x+w,.048,top,-.014,.016)


def fences(m):
    # 2716: from the road, tall grey on the right, open green to the left.
    for i in (412,420,428,441,449):
        sheet(m,i,'Aqua','Pewter')
    for i in (712,717):
        sheet(m,i,'Aqua','Pewter',True)
    for i in range(457,490,8):
        open_span(m,i,True)
    for i in (1316,1324,1337,1345,1353,1361):
        sheet(m,i,'Wood','Rust')
    for i in (1578,1583):
        sheet(m,i,'Wood','Rust',True)
    # 2721: probable grey corrugated section. Only the frontage.
    for i in range(2057,2130,8):
        sheet(m,i,'Rust','Pewter')
    # 2770, 2771, 2772, on the opposite side of the road.
    for i in range(68972,68997,8):
        sheet(m,i,'Rust','Rust')
    for i in range(69314,69347,8):
        open_span(m,i,False)
    for i in range(69556,69581,8):
        sheet(m,i,'Pewter','Pewter')


def roof(m, face, expected, finish, pitch):
    assert m['m'][face] == expected
    m['m'][face] = finish
    a,b,c,d = points(m,face)
    frame = Front(m,face)
    L = frame.length
    # Ends of ridge projected to eave; shorten ribs at the two hips.
    left = (d[0]-a[0])*frame.u + (d[1]-a[1])*frame.v
    right = (c[0]-a[0])*frame.u + (c[1]-a[1])*frame.v
    depth = (d[1]-a[1])*frame.u - (d[0]-a[0])*frame.v
    n = round(L/pitch)
    for k in range(n):
        x = (k+.5)*L/n
        end = min(1., (x-.04)/max(.001,left), (L-x-.04)/max(.001,L-right))
        z = end*(d[2]-a[2])
        # Each rib returns into the underlying sheet.
        profile = [(-.030,-.003),(-.009,.023),(.009,.023),(.030,-.003)]
        for (u,h),(v,j) in zip(profile,profile[1:]):
            poly(m,finish,frame.p(x+u,h),frame.p(x+v,j),
                 frame.p(x+v,z+j,-depth*end),frame.p(x+u,z+h,-depth*end))


def homes(m):
    assert m['m'][3714]=='Brick' and m['m'][20642]=='Brick'
    m['m'][3714] = 'DR2Plaster'
    m['m'][20642] = 'DR2Plaster'
    for face,old in [(3723,'Pewter'),(4402,'Stone'),(4670,'Blue'),(4673,'Oxide')]:
        roof(m,face,old,'RFRRoof_Weathered2746',.198)
    roof(m,5048,'Wine','Wine',.244)
    # 2721: expose a weathered vertical plank gable over the red brick.
    for i in [5030,5031]:
        assert m['m'][i]=='RedMasonry'
        m['m'][i]='OBBoard_Gable2742'
        frame = Front(m,i)
        a,b,c,d = (points(m,i)+[points(m,i)[-1]])[:4]
        h1 = d[2]-a[2]
        h2 = c[2]-b[2] if i==5030 else 0
        count = round(frame.length/.165)
        for k in range(1,count):
            x = frame.length*k/count
            frame.fold('OldWood',x,.006,h1+(h2-h1)*k/count-.018,.015,.013)
        frame.bar('OldWood',0,frame.length,-.048,.042,-.011,.041)
    # 2722: profiled lap siding; stays behind the existing door and window trim.
    side = Front(m,5039)
    L = side.length
    for k in range(17):
        z = side.h - 3.11 + 3.11*k/17
        end = z+3.11/17
        p = side.p
        poly(m,'Whitewash',p(0,z,.025),p(L,z,.025),p(L,end,.006),p(0,end,.006))
        poly(m,'Pale',p(0,z),p(L,z),p(L,z,.025),p(0,z,.025))
    for x in [0,L-.092]:
        side.bar('Trim',x,x+.092,side.h-3.12,side.h,-.004,.044)
    # 810456766: retain the 2024 shopfront, flesh out the two slab doors
    # beneath the canopy and the green split service door already present.
    for face,mat in [(2855,'OldWood'),(2860,'Pale'),(2926,'Sage')]:
        assert m['m'][face] == mat
        side = Front(m,face)
        w,h = side.length,side.h
        for x in [0,w-.058]:
            side.bar(mat,x,x+.058,0,h,-.024,.048)
        for z in [0,h-.065]:
            side.bar(mat,.058,w-.058,z,z+.065,-.022,.042)
        x = .43*w if face==2926 else w-.145
        side.bar('Charcoal',x-.028,x+.028,.87,1.06,0,.026)
        side.bar('Tin',x-.015,x+.015,.895,1.037,.018,.070)
    canopy = Front(m,2865)
    canopy.bar('Pewter',0,canopy.length,-.04,.117,-.01,.026)
    for fraction in [.08,.44,.91]:
        x = canopy.length*fraction
        canopy.bar('Charcoal',x-.033,x+.033,-.074,.0,-1.23,.005)


def apply(name,m):
    if name == 'Homes10':
        homes(m)
    elif name == 'Fences10':
        fences(m)
