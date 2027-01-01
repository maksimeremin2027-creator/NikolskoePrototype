"""Survey33 Molodezhnaya, measured from Survey31, local units metres.
Evidence: Review11/molodezhnaya/SOURCE.md, ReviewVisual23/reference/
SOURCE2742_optional.md and MOLO016_020_SOURCE_F27_HOLD.md.
Profiles, board spacing, small damage, gate construction, porch depths,
chimney offsets and fence finish boundaries are visual approximations.
All IDs here refer to original Survey31 faces. No renumbering in this pass.
"""
import math

FRONT = (7921,8221,8526,9614,8794,9944,9038,10198,9356,10445,10689)
PORCH = {16:(-1,),17:(-1,1),18:(-1,),21:(1,),22:(-1,1)}
NET = {
    17:(8432,8501,8565,8634,8703,8777,11477),
    19:(23954,24023,24092,24166,24235,24294,24358,26067),
    21:(29976,30035,30099,30158,30227,30296,30370,30988),
    22:(17324,17393,17462,17536,17605,17659,17718,17777),
    24:(19090,19159,19228,19302,19371,19445,22649)
}
GATES = {16:(7747,7869),17:(11355,),18:(12416,),19:(26176,),
         20:(16219,),21:(30866,),22:(17886,),24:(22758,),25:(34688,34810)}

def face(m,i):
    return [m['v'][j] for j in m['f'][i]]

class Axis:
    def __init__(self,m,a,b):
        self.m=m
        self.a=a
        dx,dy=b[0]-a[0],b[1]-a[1]
        self.L=math.hypot(dx,dy)
        self.c,self.s=dx/self.L,dy/self.L
        self.dz=(b[2]-a[2])/self.L

    def point(self,x,y,z):
        return [self.a[0]+x*self.c-y*self.s,self.a[1]+x*self.s+y*self.c,self.a[2]+z]

    def surface(self,slot,pts,indices):
        m=self.m
        start=len(m['v'])
        m['v'].extend(self.point(*p) for p in pts)
        for idx in indices:
            m['f'].append([start+j for j in idx])
            m['m'].append(slot)

    def quad(self,slot,*pts):
        self.surface(slot,pts,[(0,1,2,3)])

    def box(self,slot,x,y,z,w,d,h):
        pts=[(x+i*w/2,y+j*d/2,z+k*h) for k in (0,1)
             for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.surface(slot,pts,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),
                               (4,5,6,7),(3,2,1,0)])

def casing(m,j,house):
    # Face-aligned local origin at actual glazing. Surround the existing
    # pane; neither the centres nor the number of openings changes.
    p,q,r,_=face(m,j)
    a=Axis(m,p,q)
    w,h=a.L,r[2]-p[2]
    trim='Trim' if house==26 else m['m'][j-1]
    assert trim in ('Wood','OldWood','MR3Blue','Sage','Trim','Pale'),trim
    for x in (-.033,w+.033):
        a.box(trim,x,-.018,-.018,.073,.086,h+.095)
    a.box(trim,w*.5,-.029,h+.023,w+.175,.098,.080)
    for t in ((1/3,2/3) if house==26 else (.24,.76) if w>=2 else (.5,)):
        a.box(trim,w*t,-.026,0,.048 if house==26 else .069,.068,h)
    if house not in (25,26):
        a.box(trim,w*.5,-.039,h*.69,w,.066,.065)
    # Downturned sill, past the face of the frame.
    a.quad('Bone',(-.15,-.158,-.029),(w+.15,-.158,-.029),
           (w+.15,-.022,.009),(-.15,-.022,.009))
    a.box('Bone',w*.5,-.154,-.065,w+.30,.016,.037)

def houses(m):
    for house,i in enumerate(FRONT,16):
        p,q=face(m,i)[:2]
        A=math.dist(p,q)
        o=[q[0],q[1],q[2]+1.98]
        a=Axis(m,o,[2*q[0]-p[0],2*q[1]-p[1],o[2]])
        assert abs(A-11.62)<.02
        for j in range(i+28,i+110):
            if m['m'][j]!='Glass':continue
            u=face(m,j)[0]
            y=-(u[0]-q[0])*a.s+(u[1]-q[1])*a.c
            if abs(y+.076)<.005 or j==10747:
                casing(m,j,house)
        # Rolled drip edge, folded lap joints on the street slope. Main
        # roof sheets and their surveyed material UVs remain unchanged.
        e=A+.36
        depth=math.dist(*face(m,i+1)[:2])/2
        a.box('Pewter',0,-.372,2.944,2*e,.065,.060)
        a.quad('OldWood',(-e,-.35,2.87),(-e,.025,2.87),(e,.025,2.87),(e,-.35,2.87))
        sheets=12 if house==24 else 11
        for k in range(-sheets,sheets+1):
            x=k*(e-.024)/sheets
            mat=('Rust' if house==16 and k<0 else 'Tin' if house==18 and k>0
                 else 'Slate' if house in (23,24,26) else 'Pewter')
            h=.042 if k in (-sheets,0,sheets) else .022
            for sign in (-1,1):
                a.quad(mat,(x+sign*.021,-.345,2.976),(x,-.345,2.98+h),
                    (x,depth,5.22+h),(x+sign*.021,depth,5.216)) if sign<0 else a.quad(
                    mat,(x,-.345,2.98+h),(x+sign*.021,-.345,2.976),
                    (x+sign*.021,depth,5.216),(x,depth,5.22+h))
        # Thresholds at the existing annex doors. Narrow step down to the
        # yard; no guessed doors in the blind lean-to on #019.
        for side in PORCH.get(house,()):
            x=side*(A+.49)
            a.box('Stone',x,-.05,-.75,1.27,.79,.842)
            a.box('Stone',x,-.60,-.75,1.42,.335,.687)
            a.box('OldWood',x,.281,.092,1.095,.21,.046)
            for s in (-1,1):
                a.box('Trim',x+s*.355,.255,1.34,.04,.063,.67)
            for z in (1.34,1.964):
                a.box('Trim',x,.255,z,.69,.059,.046)
        if house==16:
            # Open, framed lean-to at the right, protect the exposed roof edge.
            for x in (A-.09,A+1.99):
                a.quad('OldWood',(x,.27,2.20),(x,2.97,2.47),(x,2.97,2.36),(x,.27,2.09))
            a.box('OldWood',A+.95,.295,2.09,2.29,.061,.11)
        if house==17:
            # Upright board joints of the blue enclosure below the window.
            for k in range(7):
                a.box('PickBlue',A+1.15+.12*k,.375,.05,.024,.044,.96)
        if house==26:
            # Two aged stacks project on the LEFT in end-on view (-X).
            for x,y,z in ((-8.55,7.53,5.73),(-7.98,8.22,5.57)):
                a.box('Brick',x,y,3.98,.43,.45,z-3.98)
                a.box('RedMasonry',x,y,z-.11,.47,.49,.11)
                a.box('Pewter',x,y,z,.54,.56,.069)
                a.box('Charcoal',x,y,z+.065,.27,.25,.033)

def lattice(a,slot,y=.043):
    # Diamond weave clipped to each sloping bay. One ribbon per diagonal,
    # separated front/back. Retain the perimeter rails.
    L=a.L
    rise=.78
    n=max(1,round(L/.176))
    pitch=L/n
    for sign in (-1,1):
        for k in range(-6,n+7):
            bottom=k*pitch
            z0=max(0,-bottom*sign if sign==1 else bottom-L)
            z1=min(rise,L-bottom if sign==1 else bottom)
            if z1-z0<.04:continue
            u,v=bottom+sign*z0,bottom+sign*z1
            r,t=z0+a.dz*u,z1+a.dz*v
            dy=y+sign*.004
            a.quad(slot,(u-.006,dy,r),(u+.006,dy,r),(v+.006,dy,t),(v-.006,dy,t))

def bracing(a,slot,y,z,thick):
    for start,end in ((.05,a.L/2-.025),(a.L-.05,a.L/2+.025)):
        pts=[]
        for x,t in ((start,z),(end,z+.53),(end,z+.53+thick),(start,z+thick)):
            pts.append((x,y,t+a.dz*x))
        if start>end:pts.reverse()
        a.quad(slot,*pts)
        a.box(slot,end,y,z+a.dz*end-.065,.047,.05,.79)

def fences(m):
    remove=m.setdefault('remove',[])
    for house,bays in NET.items():
        for j in bays:
            a=Axis(m,*face(m,j)[:2])
            slot=m['m'][j]
            n=round(a.L/.19)
            assert slot in ('Aqua','Pewter','Rust')
            assert all(i==slot for i in m['m'][j:j+4+5*n])
            remove.extend(range(j+2,j+4+5*n))
            lattice(a,slot)
            if a.L>3:
                bracing(a,slot,.009,.109,.032)
    for house,gates in GATES.items():
        for j in gates:
            a=Axis(m,*face(m,j)[:2])
            assert 3.60<a.L<3.64
            if house==18:
                # The blue sheet pair only, keep the left dirt drive open.
                for side in (-1,1):
                    a.box('Pole',a.L/2+.03*side,-.04,.02+a.dz*a.L/2,.048,.067,1.034)
                continue
            slot={16:'DR2GreyTimber',20:'DR5SeaGreen'}.get(house,'OldWood')
            bracing(a,slot,-.009,0,.068)
    # #017 weathered fence: shorten, tilt or lose selected original boards.
    # No damage on the inferred gate.
    for bay,j in enumerate((8846,8918,8990,9067,9139,9226)):
        a=Axis(m,*face(m,j)[:2])
        for k in range(round(a.L/.165)):
            t=j+2+5*k
            assert m['m'][t]=='OldWood'
            if (bay,k) in ((0,6),(2,8),(2,9),(3,2),(4,7)):
                remove.extend(range(t,t+5))
                continue
            tilt=.031*math.sin(1.7*bay+k*.77)
            loss=(.30 if (bay,k) in ((0,7),(2,7),(3,3),(4,6)) else
                  .036*(1+math.sin(k*2.7+bay*.69)))
            for ix in m['f'][t+4]:
                v=m['v'][ix]
                v[0]+=tilt*a.c
                v[1]+=tilt*a.s
                v[2]-=loss
    # Short blue return on #025, existing gate left jamb -> first side post.
    p,q=face(m,34688)[0],face(m,34410)[0]
    a=Axis(m,p,q)
    assert 1.8<a.L<2.5
    for z in (0,.52):
        a.quad('OldWood',(0,0,z),(a.L,0,z+q[2]-p[2]),
               (a.L,0,z+q[2]-p[2]+.072),(0,0,z+.072))
    for k in range(13):
        x=(k+.5)*a.L/13
        a.box('PickBlue',x,-.017,a.dz*x-.19,.102,.049,.95)
    # #026 end lot. Keep the 6 existing posts and original line.
    # Blue slats to viewer right, low wire in the middle and to the left.
    for k,j in enumerate((35560,35594,35628,35662,35696)):
        assert m['m'][j]=='Wood' and m['m'][j+6:j+29]==['Charcoal']*23
        a=Axis(m,*face(m,j)[:2])
        remove.extend(range(j+6,j+29))
        if k<2:
            for n in range(21):
                x=(n+.5)*a.L/21
                a.box('PickBlue',x,.105,-.2+a.dz*x,.093,.052,1.03)
        else:
            remove.extend(range(j,j+6))
            for z in (-.166,.612):
                a.quad('Rust',(0,.04,z),(a.L,.04,z+a.L*a.dz),
                       (a.L,.04,z+a.L*a.dz+.025),(0,.04,z+.025))
            shifted=Axis(m,a.point(0,0,-.166),a.point(a.L,0,-.166+a.L*a.dz))
            lattice(shifted,'Rust')
            for n in range(6):
                x=(n+.5)*a.L/6
                a.box('Rust',x,.042,-.19+a.dz*x,.024,.024,.955)

def apply(name,m):
    if name=='Homes10':
        houses(m)
    elif name=='Fences10':
        fences(m)

