"""Survey29 local frontage revisions, in world metres against Flight27.
Evidence: ReviewVisual23/reference/{DR*,MOLO*,HISTORIC*,CENTRAL*}.md,
source2756_frontage_HOLD.json, ReviewVisual28/planning/central_windows_source_only.
All dimensions are historical visual estimates. Keep old vertex indices stable
until the caller compacts the complete scene after all other revisions.
"""
from math import hypot, sin, cos, pi, dist, floor, ceil

def face(m,i):
    return [m['v'][j] for j in m['f'][i]]

def middle(m,i):
    return tuple(sum(axis)/len(axis) for axis in zip(*face(m,i)))

class Batch:
    """Replace selected polygon slots in place, append overflow."""
    def __init__(self,m,indices=()):
        self.m=m
        self.indices=list(reversed(list(indices)))
    def poly(self,material,coords):
        ps=[[round(v,5) for v in p] for p in coords]
        assert len(set(map(tuple,ps)))==len(ps), ps
        j=len(self.m['v'])
        self.m['v'].extend(ps)
        f=list(range(j,j+len(ps)))
        if self.indices:
            i=self.indices.pop()
            self.m['m'][i]=material
            self.m['f'][i]=f
        else:
            self.m['m'].append(material)
            self.m['f'].append(f)

class Line:
    """Local positive Y is towards the plot. Z follows the ground slope."""
    def __init__(self,batch,a,b):
        self.batch=batch
        self.a=a
        self.L=dist(a[:2],b[:2])
        self.ux,self.uy,self.slope=[(y-x)/self.L for x,y in zip(a,b)]
    def at(self,x,y,z):
        return (self.a[0]+x*self.ux-y*self.uy,self.a[1]+x*self.uy+y*self.ux,self.a[2]+z+self.slope*x)
    def poly(self,mat,ps):
        self.batch.poly(mat,[self.at(*p) for p in ps])
    def box(self,mat,x,y,z,w,d,h):
        lo=[(x+u*w*.5,y+v*d*.5,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
        hi=[(a,b,c+h) for a,b,c in lo]
        self.poly(mat,hi)
        self.poly(mat,lo[::-1])
        for k in range(4):self.poly(mat,[lo[k-1],lo[k],hi[k],hi[k-1]])
    def strip(self,mat,x,y,z,X,Z,width,both=False):
        r=.5*width/hypot(X-x,Z-z)
        dx,dz=(z-Z)*r,(X-x)*r
        ps=[(x-dx,y,z-dz),(X-dx,y,Z-dz),(X+dx,y,Z+dz),(x+dx,y,z+dz)]
        self.poly(mat,ps)
        if both:self.poly(mat,[(a,b+.001,c) for a,b,c in reversed(ps)])

def _central_grilles(m):
    # Direct 0vY6qcadrgESmCl2cZ2yVg. Retain steel centre cross, replace
    # F27 vertical bars by approximate fan grilles and a green lower shutter.
    for i in [4084,4100]:
        assert m['m'][i]=='Glass' and m['m'][i+4:i+11]==['Pewter']*7
        batch=Batch(m,range(i+4,i+11))
        a,b,c,_=face(m,i)
        line=Line(batch,a,b)
        assert abs(line.L-2.63)<.005 and abs(c[2]-a[2]-1.66)<.005
        mid=line.L/2
        if i==4084:
            for j in range(7):
                line.box('Panel',mid,-.025,.003+j*.117,line.L-.006,.016,.115)
        for low,high in ([(.907,1.64)] if i==4084 else [(.024,.81),(.907,1.64)]):
            for sign in (-1,1):
                start=mid+sign*.046
                outer=mid+sign*(mid-.024)
                targets=[(outer,low+(high-low)*t) for t in (.20,.37,.54,.71,.88)]
                targets+=[(start+sign*(.09+1.145*j/6),high) for j in range(7)]
                for x,z in targets:
                    line.strip('Tin',start,-.042,low,x,z,.016)
        assert not batch.indices

def _homes(m):
    _central_grilles(m)
    # HVv7-lHtuOjuQzbkzfavBQ, tjTVHbsVcM4LRPUb5dA31w. Keep two vertical
    # sashes at all five openings. Reuse horizontal transom slots as drip caps.
    for i in (20757,20771,20785,20799,20813):
        assert m['m'][i]=='Trim' and m['m'][i-3]=='Glass'
        a,b,c,_=face(m,i-3)
        p=Line(Batch(m,[i]),a,b)
        p.box('Bone',p.L*.5,-.043,c[2]-a[2]+.057,p.L+.245,.109,.032)
    # 2759, Y_1KuJpn62-IPsKcjsLr_Q. From left to right, 3/2/2/3.
    for i in (17738,17780):
        assert m['m'][i+2:i+4]==['Bone','Trim']
        a,b,c,_=face(m,i)
        p=Line(Batch(m,[i+2,i+3]),a,b)
        for x in (p.L/3,2*p.L/3):
            p.box('Trim',x,-.021,-.013,.051,.030,1.34)
        outer=0 if i==17738 else 2*p.L/3
        p.box('Trim',outer+p.L/6,-.021,.937,p.L/3-.01,.026,.046)
    # Panoramas #004/#008/#014/#015 and #016/#020. Local front
    # roof and facade materials only. Reuse F27 weathered wave-sheet UVs.
    changes={12079:('Stone','RFRRoof_Weathered2746'),
             12906:('Stone','RFRRoof_Weathered2759'),
             13833:('Stone','RFRRoof_Weathered2740'),
             18029:('Pewter','MR6RoofBlue'),
             7921:('Whitewash','MR3Chalk'),7926:('Whitewash','MR3Chalk'),
             7935:('Tile','RFRRoof_Modern2756'),7938:('Tin','MR6RoofWeathered'),
             8808:('MR6RoofWeathered','RFRRoof_Weathered2746'),
             8811:('MR6RoofWeathered','RFRRoof_Weathered2740')}
    for i,(before,after) in changes.items():
        assert m['m'][i]==before
        m['m'][i]=after
    for i in list(range(7985,7990))+list(range(7992,7995)):
        assert m['m'][i]=='Pale'
        m['m'][i]='MR3Blue'
    # #009 (vI4VE91_l4lBSxuaMNeByQ), green step-profile roof. Model
    # successive sheet rows with overlapping edges and small step fascias.
    assert m['m'][16760]=='Fir'
    a,b,c,d=face(m,16760)
    steps=round(dist(a,d)/.386)
    batch=Batch(m,[16760])
    def row(p,q,n,z):
        r=[x+(y-x)*n/steps for x,y in zip(p,q)]
        r[2]+=z
        return r
    for k in range(steps):
        p,q=row(a,d,k,.039),row(b,c,k,.039)
        batch.poly('Fir',[p,q,row(b,c,k+1,0),row(a,d,k+1,0)])
        batch.poly('Fir',[row(a,d,k,0),row(b,c,k,0),q,p])
        batch.poly('Fir',[row(a,d,k,0),p,row(a,d,k+1,0)])
        batch.poly('Fir',[row(b,c,k,0),row(b,c,k+1,0),q])

def _wire(line,h,mat,rods=False,gate=False):
    L=line.L
    lo,hi=.135,h-.049
    for z in [lo,hi]:
        line.box(mat,L/2,0,z-.019,L-.020,.042,.038)
    if gate:
        for x in (.035,L*.5-.021,L*.5+.021,L-.035):
            line.box(mat,x,0,lo,.037,.044,hi-lo)
        line.box('Onyx',L*.5+.102,-.043,.78,.135,.06,.025)
    if rods:
        line.box(mat,L/2,0,h*.53,L-.025,.026,.024)
        n=round(L/.117)
        for j in range(1,n):line.strip(mat,L*j/n,-.007,lo,L*j/n,hi,.011,True)
        return
    # Fine diamond chain link. Two independent wire layers, no opaque fill.
    H=hi-lo
    n=round((L+H)/.113)
    for k in range(n):
        t=(k+.5)*(L+H)/n
        x0,x1=max(0,t-H),min(L,t)
        line.strip(mat,x0,-.005,lo+t-x0,x1,lo+t-x1,.0046,True)
        line.strip(mat,L-x1,.004,lo+t-x1,L-x0,lo+t-x0,.0046,True)

def _run(m,posts,height,material,gate=False,rods=False,skip=()):
    # Legacy post tops are on a line .11m above the top of each section.
    coords=[]
    for i in posts:
        assert m['m'][i]=='Onyx'
        x,y,z=middle(m,i)
        coords.append((x,y,z-height-.11))
    batch=Batch(m,range(posts[0]-4,posts[-1]+1))
    for j,(a,b) in enumerate(zip(coords,coords[1:])):
        p=Line(batch,a,b)
        if j==0 and 0 not in skip:p.box(material,0,0,-.145,.058,.058,height+.211)
        if j+1 not in skip:p.box(material,p.L,0,-.145,.058,.058,height+.211)
        _wire(p,height,material,rods,gate)
    assert not batch.indices

def _pickets(m):
    # Limit post/rail changes to street-facing pickets and gates.
    for a,b,mat in [(38787,39067,'DR5PicketBlue'),(39153,39240,'DR5PicketBlue'),
                    (68831,69102,'DR4PicketBlue'),(69655,69742,'DR4PicketBlue')]:
        for i in range(a,b+1):
            if m['m'][i]=='Onyx':
                vs=face(m,i)
                if len({r[2] for r in vs})==1:
                    ids=set(j for f in m['f'][i-4:i+1] for j in f)
                    assert len(ids)==8
                    x,y,_=middle(m,i)
                    for j in ids:
                        v=m['v'][j]
                        v[0]=round(x+.61*(v[0]-x),5)
                        v[1]=round(y+.61*(v[1]-y),5)
            if m['m'][i] in ('Wood','Onyx'):m['m'][i]=mat
    # Molodezhnaya, #016. Match both picket sections to pale grey
    # weathered timber and reduce thickness at original anchoring points.
    for a,b in [(5546,6583),(7737,7980)]:
        for i in range(a,b+1):
            if m['m'][i] not in ('Pewter','OldWood','Wood','Onyx'):continue
            if m['m'][i] in ('Pewter','OldWood') and len({r[2] for r in face(m,i)})==1:
                ids=set(j for f in m['f'][i-4:i+1] for j in f)
                assert len(ids)==8
                x,y,_=middle(m,i)
                for j in ids:
                    v=m['v'][j]
                    v[0]=round(x+.77*(v[0]-x),5)
                    v[1]=round(y+.77*(v[1]-y),5)
            m['m'][i]='DR2GreyTimber'


    # F27 has a coincident pair where the two old picket styles met.
    assert face(m,5930)==face(m,6002)
    x,y,z=middle(m,5930)
    p=Line(Batch(m,range(5998,6003)),(x,y,z),(x+.963,y+.266,z))
    p.box('DR2GreyTimber',0,0,.001,.108,.108,.024)

def _central_gate(m):
    # Three views place the red brick pillar near station 8.485m from
    # the west corner. Unseen gate end is estimated on the existing line.
    a=middle(m,74936); b=middle(m,74920)
    assert abs(a[0]-197.58)<.01 and abs(b[0]-204.31)<.01
    batch=Batch(m,range(74921,74932))
    p=Line(batch,(*a[:2],a[2]-1.736),(*b[:2],b[2]-1.736))
    # Left approach, two slab-width leaves between the existing posts.
    gate=Line(Batch(m,[74937,74938,74939]),(194.2154,135.9319,-15.129),(*a[:2],a[2]-1.736))
    for j in (0,1):
        cx=(j+.5)*gate.L/2
        gate.box('Larch',cx,0,.115,gate.L/2-.086,.066,1.379)
        for k in (-1,1):
            gate.box('Rust',cx+k*(gate.L/4-.045),-.036,.087,.042,.053,1.461)
            gate.box('Rust',cx,-.033,.12 if k<0 else 1.49,gate.L/2-.07,.05,.046)
        for n in range(8):
            gate.box('Wood',cx+(n-3.5)*.198,-.036,.138,.016,.018,1.338)
    u,v=2.40,4.71
    for lo,hi in [(0,u),(v,p.L)]:
        p.box('Larch',(lo+hi)/2,0,-.08,hi-lo,.077,1.705)
    p.box('Rust',u,0,-.10,.094,.094,1.78)
    p.box('CentralRoseBrick',v+.203,0,-.14,.406,.406,1.944)
    p.box('Bone',v+.203,0,1.80,.468,.468,.082)
    p.box('Pale',v+1.052,-.258,-.075,1.415,.375,.327)
    p.box('Bone',v+1.052,-.258,.25,1.482,.418,.051)
    for start in (u+.048,(u+v)/2+.008):
        end=start+(v-u)/2-.054
        p.box('Rust',(start+end)/2,0,.048,end-start,.032,.257)
        for z in (.30,1.125,1.481):
            p.box('Rust',(start+end)/2,0,z,end-start,.046,.039)
        for i in range(9):
            x=start+.012+(end-start-.024)*i/8
            w=.027 if i in (0,8) else .015
            p.box('Rust',x,0,.292,w,.021,1.275+.067*sin(i*pi/8))
        for i in range(4):
            cx=start+(end-start)*(i+.5)/4
            qs=[(cx+.115*cos(j*pi/9),1.322+.131*sin(j*pi/9)) for j in range(19)]
            for (x,y),(X,Y) in zip(qs,qs[1:]):
                p.strip('Rust',x,-.013,y,X,Y,.017,True)
    assert not batch.indices

def _double_gate(m):
    # jY5qU-8RZZLbcHBXLf_N1A + a_saFR17IKVE5Ytf6GI8hw. Historic
    # observed frontage projected onto a single line ending at the 2757
    # divider. The old divider and guessed western return are joined here.
    assert m['m'][60755]=='DR4Wine' and m['m'][62395]=='DR5PicketBlue'
    batch=Batch(m,[*range(60750,61170),*range(61402,61563)])
    p=Line(batch,(-125.1762,266.7858,-9.682),(-112.6013,270.4100,-10.024))
    w=Line(batch,(-127.80,263.93,-9.62),p.a)
    w.box('DR4Wine',w.L/2,0,-.08,w.L,.055,1.984)
    for i in range(26):
        w.box('DR4Wine',(i+.5)*w.L/26,-.033,.01,.025,.02,1.88)
    # Road-facing pressed sheet panels, two distinct double gates, wicket.
    knots=[0,2.025,3.8,5.575,8.084,9.24,10.899,12.718,p.L]
    for j,(a,b) in enumerate(zip(knots,knots[1:])):
        opening=j in (1,2,4,5,6)
        bottom=.103 if opening else -.04
        top=2.052 if j in (5,6) else 1.905
        span=b-a-.038
        p.box('DR4Wine',(a+b)/2,0,bottom,span,.044,top-bottom)
        n=round(span/.138)
        for k in range(n):
            x=(a+b-span)/2+(k+.5)*span/n
            p.box('DR4Wine',x,-.032,bottom+.007,.029,.022,top-bottom-.019)
        for x in (a+.016,b-.016):
            p.box('Rust',x,0,bottom,.026,.072,top-bottom+.012)
        for z in [top-.021,bottom]:
            p.box('Rust',(a+b)/2,0,z,span,.086,.029)
    for j,x in enumerate(knots):
        if j in (2,6):continue
        p.box('Rust',x,.031,-.148,.074,.102,2.405 if j in (5,7) else 2.094)
    for x in (3.77,8.88,10.91):
        p.box('Charcoal',x,-.080,.929,.144,.052,.03)
    # Blue mailbox and small folded weather cover.
    u=7.745
    p.box('PickBlue',u,-.100,1.012,.345,.148,.367)
    p.box('PickBlue',u,-.114,1.372,.389,.193,.037)
    p.box('Charcoal',u,-.178,1.291,.264,.017,.024)
    p.box('Bone',u,-.18,1.185,.127,.013,.046)
    for x in (9.24,12.718):
        p.box('Rust',x,.082,2.167,.073,1.05,.075)
    for lo,hi,za,zb in [(-.548,.085,2.23,2.352),(.085,.818,2.352,2.23)]:
        p.poly('Pale',[(9.031,lo,za),(12.925,lo,za),(12.925,hi,zb),(9.031,hi,zb)])
        p.poly('Pewter',[(9.031,hi,zb-.022),(12.925,hi,zb-.022),(12.925,lo,za-.022),(9.031,lo,za-.022)])
    p.box('Pewter',10.978,-.545,2.18,3.894,.037,.053)
    # Interlocking diagonal red-grey paving approximation on the DEM.
    # The return of the blue adjoining fence stays just outside the east edge.
    n=56
    for k in range(n):
        for j in range(11):
            a=p.L*k/n+.0025
            b=p.L*(k+1)/n-.0025
            y0=-2.04+j*.185+.002
            y1=y0+.181
            p.poly('Pale' if (k+j)%4<2 else 'CentralRoseBrick',
                   [(x,y,.081+.022*y) for x,y in [(a,y0),(b,y0),(b,y1),(a,y1)]])
    p.box('Bone',p.L/2,-2.059,-.385,p.L,.107,.427)
    p.box('DR2GreyTimber',p.L/2,-1.022,-.387,p.L,2.035,.417)
    for x in (.024,p.L-.024):
        p.box('Bone',x,-1.013,-.385,.065,2.034,.465)
    assert not batch.indices

def _fences(m):
    _pickets(m)
    _central_gate(m)
    _double_gate(m)
    # #008 (iRMdk3lkAD837Cne4h4GvA) teal net and gates.
    for ids in ((42078,42125,42172),(42177,42236,42295,42354,42413,42472),(42477,42526,42575)):
        _run(m,ids,1.22,'Aqua')
    for ids in ((42580,42653),(42658,42731)):
        _run(m,ids,1.26,'Aqua',gate=True,skip=(0,1))
    # #013 (Y_1KuJpn62-IPsKcjsLr_Q) blue net with green entrance.
    for ids in ((66294,66341),(66346,66399,66452,66505),(66510,66563,66616,66669),(66674,66727,66780)):
        _run(m,ids,1.42,'DR4PicketBlue',skip=(0,) if ids[0]==66510 else ())
    for ids in ((68532,68605),(68610,68683)):
        _run(m,ids,1.46,'Fir',gate=True,skip=(0,1))
    # #014 (BK2gJS4QE-p4JbMcHgLO2A), fine blue wire on one side,
    # rusty thin uprights and horizontal supports on the other.
    _run(m,(44125,44182,44239,44296,44353,44410),1.18,'Rust',rods=True)
    _run(m,(44415,44474,44533,44592,44651,44710),1.18,'PickBlue',skip=(0,))

def _last_fronts(name,m):
    # East approach, Review13/architecture_after_F20/handoff.json.
    # PMmiE5lP0NRsIF2z7bWyng, VeqIdNBZB7wHsfnS3VaKuQ, 3pSlcdD8YtHLz2Uw2uRHsA.
    if name=='Fences10':
        for base,old,new in [(75179,'Charcoal','Rust'),(75763,'Rust','Pewter')]:
            for j in range(4):
                i=base+8*j
                assert m['m'][i:i+2]==[old,old]
                m['m'][i:i+2]=[new,new]
        return
    for i in [21089,21100]:
        assert m['m'][i]=='Timber'
        m['m'][i]='DR2Plaster'
    assert m['m'][13376]=='Stone'
    m['m'][13376]='RFRRoof_Weathered2746'
    # The left mount of #009 and both ends of #013, positions estimated.
    for i,offset in [(16746,1.05),(17623,.94),(17623,-.91)]:
        a,b,c,_=face(m,i)
        p=Line(Batch(m),a,b)
        x=offset if offset>0 else p.L+offset
        z=c[2]-a[2]-.56
        p.box('Charcoal',x,-.154,z-.09,.038,.317,.057)
        p.box('Charcoal',x,-.31,z-.09,.036,.035,.149)
        def dish_pt(r,t,y):
            return (x+r*cos(t),y+.21*r*sin(t),z+r*sin(t))
        for k in range(20):
            t=k*pi/10; u=t+pi/10
            p.poly('Trim',[(x,-.328,z),dish_pt(.276,t,-.395),dish_pt(.276,u,-.395)])
            p.poly('Pale',[(x,-.314,z),dish_pt(.276,u,-.385),dish_pt(.276,t,-.385)])
            p.poly('Trim',[dish_pt(.276,t,-.395),dish_pt(.276,t,-.385),dish_pt(.276,u,-.385),dish_pt(.276,u,-.395)])
        p.box('Onyx',x,-.54,z-.203,.019,.251,.02)
        p.box('Charcoal',x,-.649,z-.203,.025,.025,.19)
        p.box('Bone',x,-.65,z-.032,.064,.076,.064)

def apply(name,mesh):
    if name not in ('Homes10','Fences10'):return
    slots=set(mesh['m'])
    (_homes if name=='Homes10' else _fences)(mesh)
    _last_fronts(name,mesh)
    assert set(mesh['m'])==slots and len(mesh['f'])==len(mesh['m'])

def cleanup(name,mesh):
    pass

