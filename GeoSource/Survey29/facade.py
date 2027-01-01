"""Druzhby 2753. Local coordinates in m. Survey29 changes Flight27 meshes only.

Reference: user street-view Sept 2013, 1490px desktop screenshot, elevations
and hidden sides estimated. The four-window main elevation runs from image
x=754..1090. There are two additional windows in lower lean-to wings.
Base OSM centre, wall alignment, overall street elevation length retained.
"""
import math

CX, CY, CZ = -224.88175, 254.40625, -6.635
THETA = math.atan2(4.6555,20.8685)
C,S = math.cos(THETA), math.sin(THETA)

def world(x,y,z):
    return [round(CX+x*C-y*S,4), round(CY+x*S+y*C,4), round(CZ+z+max(0,min(.50,(z-.19)*.132)),4)]

def local(point):
    x,y,z = point
    x-=CX
    y-=CY
    return (x*C+y*S,-x*S+y*C,z-CZ)

def apply_street(mesh):
    """Move original dishes, aerial and capped chimneys in lockstep with roof."""
    v=mesh['v']
    assert math.dist(v[870],[*world(-6.521+.303,-5.273,3.01)[:2], CZ+3.01]) < .02
    # Satellite dish order from left to right. Extend supports into brick.
    for i,old,x,z in [(860,-6.521,-1.13,3.035),(896,-4.491,.14,2.795),(932,9.194,8.48,2.94)]:
        for j in range(i,i+36):
            u,b,h=local(v[j])
            v[j]=world(x+(u-old)*1.055,b-(.17 if b<-5 else -.03),z+(h-[3.01,3.12,3.0][(i-860)//36])*1.06)
    for j in range(968,1042):
        x,y,z=local(v[j])
        v[j]=world(x-3.54,y,5.63+(z-5.18)*1.5)
    for i,old,x,y,top in [(1042,10.34,6.12,-.93,6.37),(1058,12.30,7.46,-3.84,5.26)]:
        for j in range(i,i+16):
            u,b,h=local(v[j])
            v[j]=world(x+u-old,y+b+1.69,top+h-6.11 if h>4 else h)
    return 860,1074

def apply(mesh):
    """Replace the single house. Caller compacts unreferenced vertices later."""
    v,f,m = mesh['v'],mesh['f'],mesh['m']
    assert math.dist(v[33288],world(-10.69,-4.933,-2))<.01
    keep=[i for i,face in enumerate(f) if not 33288<=face[0]<35432]
    assert len(f)-len(keep)==715
    f[:]=[f[i] for i in keep]
    m[:]=[m[i] for i in keep]
    start=len(v)
    def polygon(mat,*points):
        f.append(list(range(len(v),len(v)+len(points))))
        v.extend(world(*p) for p in points)
        m.append(mat)
    def box(x0,x1,y0,y1,z0,z1,mat,front=None):
        assert x0<x1 and y0<y1 and z0<z1
        a=len(v)
        v.extend(world(x,y,z) for z in (z0,z1) for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
        for k,face in enumerate([(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)]):
            f.append([a+j for j in face])
            m.append(front if k==0 and front else mat)
    def tile(x0,x1,y,z0,z1,mat):
        polygon(mat,(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1))
    def frame(x,w,b,t,n,transom,outer=False):
        a=x-w/2
        d=x+w/2
        # White stepped reveals with a deep, shaded sash.
        box(a-.062,d+.062,-4.966,-4.85,b-.055,t+.068,'Bone')
        tile(a,d,-4.97,b,t,'Glass' if outer else 'D2Glass')
        if transom:
            tile(a,d,-4.973,t-.30,t,'SkyGlass' if outer else 'D2GlassTop')
            box(a,d,-4.995,-4.974,t-.325,t-.28,'Trim')
        for s in [a,d]+[a+w*j/n for j in range(1,n)]:
            box(s-.032,s+.032,-5.004,-4.977,b,t,'Trim')
        for s in (b,t):
            box(a-.04,d+.04,-5.009,-4.977,s-.032,s+.032,'Trim')
        box(a-.133,d+.133,-5.122,-4.85,b-.117,b-.041,'D2WhiteBase')
        box(a-.127,d+.127,-5.075,-4.92,t+.04,t+.115,'DR2WhiteLintel')
    brick='D2VisibleRedBrick2753'
    L,R = -8.51,7.81
    D=4.933
    eave,ridge=3.325,5.795
    # Main load-bearing outer walls. Front brick plane is relieved at windows.
    box(L,R,-D+.24,D,-1.8,eave,'RedMasonry')
    windows=[(-6.78,1.26,1.10,2.49,2,False),(-2.39,1.35,1.095,2.51,2,False),
             (1.70,1.43,1.04,2.51,3,True),(5.97,1.39,1.07,2.54,2,False)]
    cursor=L
    for x,w,b,t,n,transom in windows:
        a,d=x-w/2-.117,x+w/2+.117
        box(cursor,a,-D,-D+.24,-1.8,eave,'RedMasonry',brick)
        box(a,d,-D,-D+.24,-1.8,b-.097,'RedMasonry',brick)
        box(a,d,-D,-D+.24,t+.085,eave,'RedMasonry',brick)
        frame(x,w,b,t,n,transom)
        for k in range(16):
            z=.957+k*.098
            wt=.115 if k%2 else .213
            tile(a-wt,a,-4.95,z,z+.08,'D2BrickWhite')
            tile(d,d+wt,-4.95,z,z+.08,'D2BrickWhite')
        cursor=d
    box(cursor,R,-D,-D+.24,-1.8,eave,'RedMasonry',brick)
    box(L-.015,R+.015,-4.991,D+.01,-2,.142,'DR2Base')
    # Two distinct paired rows in pale running bond. Small projecting plinth.
    for z in (.365,.463,.758,.856,2.647,2.745):
        x=L
        while x<R-.02:
            end=min(x+.242,R)
            tile(x,end,-4.947,z,z+.081,'D2BrickWhite')
            x=end+.013
    box(L,R,-5.001,-4.916,.256,.317,'Bone')
    for x in [-4.62,-.25,3.82]:
        for k in range(-4,5):
            z=1.829+k*.098
            dx=(4-abs(k))*.159
            for u in sorted({x-dx,x+dx}):
                tile(u-.104,u+.104,-4.954,z,z+.083,'D2BrickWhite')
        tile(x-.081,x+.081,-4.952,1.824,1.91,'D2BrickWhite')
    for x in [L+.19,R-.19]:
        for k in range(26):
            w=.156 if k%2 else .19
            tile(x-w,x+w,-4.972,.38+k*.098,.46+k*.098,'Ivory')
    # Narrow double-pitched central roof and overhanging fascia.
    A,B=L-.295,R+.288
    E=D+.48
    for x0,x1,mat in [(A,-1.43,'Tin'),(-1.43,B,'Slate')]:
        polygon(mat,(x0,-E,eave),(x1,-E,eave),(x1,0,ridge),(x0,0,ridge))
        polygon(mat,(x0,0,ridge),(x1,0,ridge),(x1,E,eave),(x0,E,eave))
    polygon('RedMasonry',(L,-E,eave),(L,0,ridge),(L,E,eave))
    polygon('OBBoard_D2Gable2753',(R,-E,eave),(R,E,eave),(R,0,ridge))
    box(A,B,-.083,.083,ridge-.038,ridge+.05,'Charcoal')
    for y in [-E,E]:
        box(A,B,y-.042,y+.042,eave-.126,eave+.015,'Onyx')
    box(A,B,-E,-D,eave-.083,eave-.016,'OldWood')
    for j in range(28):
        x=A+.25+j*(B-A-.5)/27
        box(x-.042,x+.042,-E+.05,-D,eave-.228,eave-.084,'OldWood')
    # The outer windows belong to the two lower brick wings. Roof falls
    # away from the core. Enclosed side porches sit behind the front plane.
    for side,wall,outer,tip,center in [(-1,L,-10.80,-12.97,-9.61),(1,R,10.58,12.89,9.26)]:
        a,b=sorted([wall,outer])
        box(a,b,-D,D,-1.7,2.57,'RedMasonry',brick)
        box(a-.017,b+.017,-4.977,D+.022,-1.81,.16,'DR2Base')
        frame(center,1.30,1.08,2.468,2,side>0,True)
        yfront=-4.477
        a,b=sorted([outer,tip-side*.367])
        box(a,b,yfront,-1.015,-1.41,2.509,'OldWood')
        dx=(a+b)/2
        box(dx-.51,dx+.51,yfront-.072,yfront,.109,2.237,'Onyx')
        box(dx-.445,dx+.445,yfront-.105,yfront-.073,.134,2.18,'Wood')
        for z in (.32,1.17):
            box(dx-.332,dx+.332,yfront-.119,yfront-.108,z,z+.704,'OldWood')
        box(dx+.289,dx+.383,yfront-.174,yfront-.113,1.07,1.118,'Bone')
        for k in range(3):
            y=yfront-.43-k*.339
            box(dx-.583,dx+.583,y,y+.339,-.81,.14-k*.193,'Stone')
        top,low=3.232,2.455
        edge=((outer-wall)/(tip-wall))*(low-top)+top
        for y in (-D,D):
            tri=[(wall,y,2.57),(outer,y,2.57),(outer,y,edge),(wall,y,top)]
            if side*y>0: tri.reverse()
            polygon(brick,*tri)
        sheet=[(wall,-D-.34,top),(tip,-D-.34,low),(tip,D+.24,low),(wall,D+.24,top)]
        if side<0: sheet.reverse()
        polygon('Pewter' if side<0 else 'Oxide',*sheet)
        fascia=[(wall,-D-.342,top-.125),(tip,-D-.342,low-.125),(tip,-D-.342,low),(wall,-D-.342,top)]
        if side<0: fascia.reverse()
        polygon('Onyx',*fascia)
        # Weathered boards on rear continuation of the side porch.
        a,b=sorted([outer,tip-side*.367])
        box(a,b,-1.015,D,-1.42,2.509,'OldWood')
        for j in range(20):
            y=-.92+j*.297
            x=tip-side*.367
            box(x-.036,x+.036,y,y+.05,-.51,2.45,'Wood')
        for y in (-D,D):
            pts=[(outer,y,2.509),(tip-side*.367,y,2.509),(tip-side*.367,y,low+.058),(outer,y,edge)]
            if side*y>0: pts.reverse()
            if y<0:pts=[(x,yfront,z) for x,_,z in pts]
            polygon('OldWood',*pts)
    # Back not visible in photo. Keep the previous conventional treatment.
    for x in (-9.3,-6.4,-2.14,1.56,5.84,9.02):
        box(x-.68,x+.68,D-.02,D+.066,1.00,2.49,'Bone')
        box(x-.602,x+.602,D+.066,D+.073,1.076,2.413,'Glass')
        box(x-.03,x+.03,D+.073,D+.106,1.076,2.413,'Trim')
        box(x-.739,x+.739,D+.03,D+.15,.94,1.04,'Trim')
    return start,len(v)
