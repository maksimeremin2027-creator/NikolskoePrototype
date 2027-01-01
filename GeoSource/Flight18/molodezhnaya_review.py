"""Flight11 Molodezhnaya, independently replace eleven street views.
The source is a visually checked historic panorama (2013-09); all dimensions
are inferred from existing footprint and are NOT surveyed. No image pixels.
Install before the first house mesh build. Optional vegetation hook below.
"""
import math
from copy import copy

# left, right walls; roof halves left/right; visible window (frac,w,h,trim);
# porch finishes left,right; frontage left,right; approximation rationale in SOURCE.md.
# fraction is w.r.t. A (half footprint length), view convention local -Y.
SPECS={
2732:(('Whitewash','Whitewash'),('Tile','Tin'),[(-.77,2.55,1.43,'Wood'),(-.24,1.43,1.39,'OldWood'),(.63,2.4,1.40,'Pale')],('Whitewash','OldWood'),(('picket','OldWood'),('picket','Pewter'))),
2733:(('Whitewash','Whitewash'),('MR6RoofWeathered','MR6RoofWeathered'),[(-.77,2.42,1.43,'OldWood'),(-.25,.84,1.37,'OldWood'),(.63,2.1,1.35,'Trim')],('OldWood','PickBlue'),(('picket','OldWood'),('mesh','Aqua'))),
2734:(('Whitewash','Whitewash'),('MR6RoofWeathered','Tin'),[(-.76,2.48,1.38,'Sage'),(-.27,1.48,1.4,'Sage'),(.52,1.31,1.33,'Trim')],('OldWood',None),(('wire','Pole'),('slatmetal','MR3FenceBlue'))),
2738:(('Whitewash','Whitewash'),('MR6RoofWeathered','MR6RoofWeathered'),[(-.76,2.4,1.42,'Pale'),(-.24,1.5,1.36,'Trim')],('Tin',None),(('mesh','Pewter'),('picket','OldWood'))),
2735:(('Whitewash','Whitewash'),('MR6RoofWeathered','MR6RoofWeathered'),[(-.73,2.4,1.38,'Sage'),(-.22,1.48,1.43,'Sage'),(.68,2.02,1.35,'Trim')],(None,None),(('picket','DR5SeaGreen'),('wire','Pole'))),
2739:(('Ice','Whitewash'),('MR6RoofWeathered','MR6RoofWeathered'),[(.19,1.43,1.36,'Trim'),(.69,2.4,1.4,'Trim')],(None,'RedMasonry'),(('picket','Wood'),('mesh','Rust'))),
2736:(('Sage','Whitewash'),('MR6RoofWeathered','MR6RoofWeathered'),[(-.76,2.45,1.36,'Trim'),(-.24,1.43,1.36,'Trim'),(.25,1.43,1.36,'Trim'),(.74,2.45,1.36,'Trim')],('OldWood','OldWood'),(('mesh','Pewter'),('picket','OldWood'))),
2740:(('Whitewash','Whitewash'),('Slate','Pewter'),[(-.77,2.22,1.32,'Trim'),(-.24,1.34,1.32,'Trim'),(.23,1.65,1.32,'Trim'),(.55,1.35,1.3,'Trim')],(None,None),(None,None)),
2737:(('Whitewash','Whitewash'),('MR6RoofBlue','MR6RoofBlue'),[(-.75,2.4,1.4,'Sage'),(-.25,1.45,1.4,'Sage'),(.25,1.45,1.4,'Trim'),(.75,2.4,1.4,'Trim')],(None,None),(('mesh','Pewter'),('picket','OldWood'))),
2741:(('Whitewash','Whitewash'),('MR6RoofWeathered','MR6RoofWeathered'),[(-.75,2.4,1.4,'Trim'),(-.25,1.45,1.4,'Trim'),(.25,1.45,1.4,'Trim'),(.75,2.4,1.4,'Trim')],(None,None),(('picket','Wood'),('picket','Pale'))),
2742:(('Whitewash','Whitewash'),('Slate','Stone'),[],(None,None),(None,None)),
}
# camera position of corner house observation (lon,lat); House index maps this
# to the end of the long axis. Select nearest gable instead of guessing X sign.
CORNER_VIEW=(37.1717832,54.0508812)

def model(g,h,s):
    code=g['code'](h)
    base,block,roof,vertex,face,basis,panel,window,door=(g[k] for k in ('base','block','roof','vertex','face','basis','panel','window','door'))
    A,D=h.a*.5,h.d*.5
    walls,metals,front,porch,_=s
    level=2.98
    ridge=min(2.24,D*.41)
    base(h)
    # Continuous footprint: adjoining half volumes meet with common seam.
    for i,wall in enumerate(walls):
        block((-1 if i==0 else 1)*A/2,0,-1.98,A,h.d,level+1.98,wall)
        # Recolor only street-facing rectangle (second face in block's ring),
        # not hidden back, returns, side annexes or roofs.
        frontmat={2733:('MR3Chalk','MR3Chalk'),2734:('MR3Chalk','MR3Chalk'),
                  2736:('MR3Mint','MR3Chalk'),2739:('MR3Blue','MR3Chalk'),
                  2738:('MR3Chalk','MR3Chalk'),2735:('MR3Chalk','MR3Chalk'),2741:('DR5BrickChalk','DR5BrickChalk'),2737:('MR3Chalk','MR3Chalk')}.get(code)
        if frontmat:g['slots'][-4]=frontmat[i]
    block(0,0,-2.16,h.a+.13,h.d+.13,2.48,'Charcoal')
    if code in (2733,2734,2736,2739,2738,2735,2741,2737):g['slots'][-4]='MR3Base'
    corner=g['xy'](CORNER_VIEW) if code==2742 else None
    end_sign=(1 if h.local(g['Point'](*corner)).x>=0 else -1) if corner is not None else 0
    for i,mat in enumerate(metals):
        x0=-A-.36 if i==0 else 0;x1=0 if i==0 else A+.36
        y=D+.34
        p,q,r,t=[vertex(x,yy,level) for x,yy in ((x0,-y),(x1,-y),(x1,y),(x0,y))]
        u,v=vertex(x0,0,level+ridge),vertex(x1,0,level+ridge)
        face([p,q,v,u],mat);face([u,v,r,t],mat)
        if i==0:face([p,u,t],'OldWood' if end_sign==-1 else walls[0])
        else:face([q,r,v],'OldWood' if end_sign==1 else walls[1])
    block(0,0,level+ridge-.035,h.a+.73,.18,.11,'Pewter')
    if code in (2738,2735):
        # One small weathered brick chimney at observed central ridge.
        block(.10*A,.18,level+ridge-.15,.42,.46,.74,'Brick')
        block(.10*A,.18,level+ridge+.56,.50,.53,.075,'Charcoal')
    if code==2737:
        # One visible brick stack at about the midpoint; no guessed rear details.
        block(.02*A,.10,level+ridge-.14,.39,.45,.72,'Brick')
        block(.02*A,.10,level+ridge+.55,.47,.52,.06,'Charcoal')
    for side in (-1,1):
        block(0,(D+.31)*side,level-.12,h.a+.72,.11,.14,'OldWood')
    def styled_window(x,y,z,w,ht,trim):
        block(x,y,z,w+.19,.14,ht+.17,trim)
        panel(x,y-.076,z+.085,w,0,ht,'Glass')
        panel(x,y-.080,z+.085+ht*.54,w,0,ht*.46,'SkyGlass')
        for d in (-.26,.26) if w>=2 else (0,):
            panel(x+w*d,y-.09,z+.075,.07,0,ht+.04,trim)
        if code!=2741:panel(x,y-.095,z+.085+ht*.69,w,0,.065,trim)
        block(x,y-.045,z-.015,w+.27,.22,.085,'Bone')
    # visible facade windows. Other sides deliberately use approximate baseline
    # openings only, never assert them observed.
    base(h)
    for fraction,w,ht,trim in front:
        styled_window(fraction*A,-D,.89,min(w,A*.29),ht,trim)
    if code==2733:
        # The oblique R06 reveals a narrow infilled opening beside the remaining
        # left window. Rectangular old masonry patch, not a guessed new opening.
        panel(-.36*A,-D-.024,.92,1.16,0,1.37,'MR3PatchBrick')
    # If obscured, avoid adding fabricated decorative facing windows; visible
    # blank regions will be occluded by local trees. For 2742 front is gable.
    for side in (-1,1):
        basis(h.x,h.y,h.floor,h.angle+side*math.pi/2)
        end=side
        if code==2742 and end==end_sign:
            # Project convention: basis ±pi/2 has local front -Y = world ±X.
            # Four scattered pale bands on red masonry. No number plate.
            block(0,-A-.018,.32,h.d,.026,level-.32,'MR3WarmBrick')
            # Pale masonry courses on observed left gable half, and full upper
            # course. The right has pale window/corner jambs, not huge stripes.
            for z in (.52,.88,1.24,1.60,1.96,2.32,2.68):
                panel(-D*.52,-A-.039,z,D*.94,0,.12,'MR3PaleBrick')
            panel(0,-A-.039,2.80,h.d-.04,0,.11,'MR3PaleBrick')
            for xx in (-D+.20,D-.20,-1.19,1.19):
                panel(xx,-A-.041,.41,.30,0,2.37,'MR3PaleBrick')
            panel(0,-A-.041,2.40,2.67,0,.16,'MR3PaleBrick')
            w=min(2.22,D*.65);zz=1.02;ht=1.33
            block(0,-A-.044,zz,w+.14,.105,ht+.14,'Trim')
            panel(0,-A-.101,zz+.071,w,0,ht,'Glass')
            for xx in (-w/6,w/6):panel(xx,-A-.109,zz+.073,.045,0,ht,'Trim')
            block(0,-A-.09,zz-.025,w+.22,.15,.062,'Bone')
            for x in (-D*.8,-D*.6,-D*.4,-D*.2,0,D*.2,D*.4,D*.6,D*.8):
                t=1-abs(x)/(D+.34)
                if t>.1:panel(x,-A-.372,level+.03,.045,0,ridge*t-.03,'Charcoal')
        else:
            for x in (-D*.4,D*.4) if D>3.1 else (0,):window(x,-A,.94,1.14,1.27)
    basis(h.x,h.y,h.floor,h.angle+math.pi)
    # Rear is a conservative retained building-type inference, not source evidence.
    for k in range(max(2,round(h.a/3.15))):
        n=max(2,round(h.a/3.15))
        window(-A+(k+.5)*h.a/n,-D,.96,1.15,1.3)
    base(h)
    for side,wall in zip((-1,1),porch):
        if wall is None:continue
        x=side*(A+.95);y=-D+1.62
        if code==2732 and side==1:
            # Visible open wood lean-to, rather than a solid generic annex.
            for xx in (x-.88,x+.88):
                for yy in (y-1.10,y+1.10):block(xx,yy,-.10,.10,.10,2.24,'OldWood')
            for yy in (y-1.10,y+1.10):block(x,yy,2.06,2.02,.11,.14,'OldWood')
            pts=[vertex(x+xx,y+yy,z) for xx,yy,z in [(-1.15,-1.35,2.20),(1.15,-1.35,2.20),(1.15,1.35,2.47),(-1.15,1.35,2.47)]]
            face(pts,'Pewter')
            continue
        if code==2738 and side==-1:
            x=-A-1.42;y=-D+1.42
            block(x,y,-1.55,2.87,2.84,3.64,'Pewter')
            pts=[vertex(x+xx,y+yy,z) for xx,yy,z in [(-1.54,-1.52,2.08),(1.54,-1.52,2.08),(1.54,1.54,2.34),(-1.54,1.54,2.34)]]
            face(pts,'Slate')
            # Gray vertically folded blind extension; no fabricated front window.
            for j in range(19):
                xx=x-1.34+.149*j
                block(xx,y-1.428,.04,.021,.022,2.0,'Pewter')
            continue
        block(x,y,-1.4,2.05,2.47,3.8,wall)
        roof(x,y,2.4,2.42,2.78,.44,'Pewter' if code!=2733 else 'Zinc',wall)
        styled_window(x+side*.4,y-1.25,1.04,.7,.96,'Trim')
        door(x-side*.46,y-1.247,.10,'OldWood')
    if code==2742:
        # Only the observed blue enclosed annex on left of photographed gable.
        basis(h.x,h.y,h.floor,h.angle+end_sign*math.pi/2)
        x=-D*.72;y=-A-.66
        block(x,y,-1.5,2.1,1.36,3.91,'PickBlue')
        roof(x,y,2.41,2.38,1.69,.31,'Pewter','PickBlue')
        styled_window(x,y-.69,1.15,1.3,1.05,'Pale')
    base(h)

def _discard(g,fn,h):
    old=tuple(g[k] for k in ('vert','faces','slots'))
    for k in ('vert','faces','slots'):g[k]=[]
    try:fn(h)
    finally:
        for k,v in zip(('vert','faces','slots'),old):g[k]=v

def fence_model(g,h,original,spec):
    old_count=g['counts'].copy();before=g['random'].getstate()
    _discard(g,original,h)
    after=g['random'].getstate()
    final_count=g['counts'].copy()
    # Existing rear/side paths and gates remain in original parcel coordinates.
    # Only visible-front segments are remodeled; fence segment endpoints and
    # approximate gate gaps stay as Flight10.
    g['counts'].clear();g['counts'].update(old_count)
    g['random'].setstate(before)
    other=copy(h);other.lines=[];other.gates=[]
    front=[]
    line=g['LineString']
    for obj in h.lines:
        pts=list(obj.coords)
        for a,b in zip(pts,pts[1:]):
            if min(a[1],b[1])<-h.d*.5-1.6:front.append((a,b))
            else:other.lines.append(line((a,b)))
    original(other)
    b=g['block'];f=g['face'];v=g['vertex'];basis=g['basis'];height=g['pt_height']
    def strip(a0,b0,design,gate=False):
        if design is None:return
        typ,mat=design
        a=h.point(*a0);e=h.point(*b0)
        dx,dy=e[0]-a[0],e[1]-a[1]
        l=math.hypot(dx,dy)
        if l<.24:return
        n=max(1,math.ceil(l/2.5)) if not gate else 1
        theta=math.atan2(dy,dx)
        for i in range(n):
            x,y=a[0]+dx*i/n,a[1]+dy*i/n
            xx,yy=a[0]+dx*(i+1)/n,a[1]+dy*(i+1)/n
            z,zz=height((x,y)),height((xx,yy))
            delta=zz-z;L=l/n
            H=(1.16 if g['code'](h)==2735 and mat=='DR5SeaGreen' else 1.04) if typ=='picket' else 1.10 if typ in ('sheet','slatmetal') else .94
            basis(x,y,z,theta)
            b(0,0,-.17,.085,.085,H+.2,'Onyx')
            if i==n-1:b(L,0,delta-.17,.085,.085,H+.2,'Onyx')
            def quad(x0,z0,x1,z1,w,slot):
                # side-facing slanted ribbon
                f([v(x0,-.043,z0),v(x1,-.043,z1),v(x1,-.043,z1+w),v(x0,-.043,z0+w)],slot)
            if typ in ('sheet','slatmetal'):
                quad(0,.05,L,.05+delta,H-.05,mat)
                if typ=='slatmetal':
                    nslat=max(1,round(L/.135))
                    for j in range(nslat):
                        sx=(j+.5)*L/nslat
                        b(sx,-.047,.07+delta*sx/L,.018,.018,H-.10,mat)
                    quad(0,.52,L,.52+delta,.033,'Pole')
            elif typ=='picket':
                for z0 in (.27,.79):quad(0,z0,L,z0+delta,.075,'Wood')
                fine=g['code'](h)==2735 and mat=='DR5SeaGreen'
                boards=max(1,round(L/(.115 if fine else .165)))
                for j in range(boards):
                    x0=(j+.5)*L/boards
                    zz0=delta*x0/L
                    hh=H+(.045 if j%5==1 else -.028 if j%4==0 else 0)
                    b(x0,0,zz0+.085,.065 if fine else .111,.036 if fine else .045,hh-.085,mat)
            else:
                for z0 in ((.18,.54,.88) if typ=='wire' else (.10,.88)):
                    quad(0,z0,L,z0+delta,.025,mat)
                if typ=='mesh':
                    m=max(1,round(L/.19))
                    for j in range(m):
                        sx=(j+.5)*L/m
                        b(sx,0,.10+delta*sx/L,.021,.022,H-.10,mat)
                    for z0 in (.35,.60):quad(0,z0,L,z0+delta,.019,mat)
    for a,e in front:
        # split left/right styles at projected X=0 only if the segment crosses.
        if a[0]*e[0]<0:
            t=-a[0]/(e[0]-a[0]);mid=(0,a[1]+t*(e[1]-a[1]))
            strip(a,mid,spec[int(a[0]>0)]);strip(mid,e,spec[int(e[0]>0)])
        else:strip(a,e,spec[int(a[0]+e[0]>0)])
    for x,y in h.gates:
        design=spec[int(x>0)]
        if g['code'](h)==2734 and x<0:continue # visible dirt entry; no inferred closed gate
        strip((x-1.81,y),(x+1.81,y),design,True)
    g['counts'].clear();g['counts'].update(final_count)
    g['random'].setstate(after)

def install(g):
    old_house,old_fence=g['house'],g['fence']
    def house(h):
        s=SPECS.get(g['code'](h))
        if s is None:return old_house(h)
        # Discarded baseline preserves exact caller RNG sequence for all other homes.
        _discard(g,old_house,h)
        model(g,h,s)
    def fence(h):
        s=SPECS.get(g['code'](h))
        if s is None or s[-1]==(None,None):return old_fence(h)
        fence_model(g,h,old_fence,s[-1])
    g['house']=house;g['fence']=fence

# local apparent screening of visible trees, not a surveyed position.
TREE={2733:(-.32,6.6),2738:(.61,7.3),2740:(.57,7.8),2737:(-.49,6.5)}
def install_trees(g):
    state=g['random'].getstate()
    try:
        for h in g['homes']:
            entry=TREE.get(g['code'](h))
            if entry is None or h.lot is None:continue
            u,H=entry
            for v in (h.d*.5+3.1,h.d*.5+4.4,h.d*.5+5.7):
                x,y=h.point(u*h.a*.5,-v);p=g['Point'](x,y)
                if not h.lot.covers(p) or g['keepout'].contains(p):continue
                if any(math.hypot(x-a,y-b)<2.2 for a,b in h.trees):continue
                g['plant'](x,y,H,0);break
    finally:g['random'].setstate(state)
