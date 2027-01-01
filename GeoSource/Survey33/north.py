"""Northern Central, based on the six September 2013 viewpoints described in
ReviewSurvey32/materials/central_north_HOLD/SURVEY29_NORTH_CENTRAL_AND_MEMORIAL_SOURCE_HOLD.md.
Anchors are Survey31 face indices. Sizes and depths are visual estimates.
"""
from math import hypot, sin, cos, pi, dist, ceil

def face(m,i):
    return [m['v'][j] for j in m['f'][i]]

def middle(m,i):
    return tuple(sum(axis)/len(axis) for axis in zip(*face(m,i)))

class Batch:
    def __init__(self,m):
        self.m=m
    def poly(self,material,coords):
        ps=[[round(v,5) for v in p] for p in coords]
        assert len(set(map(tuple,ps)))==len(ps),ps
        j=len(self.m['v'])
        self.m['v'].extend(ps)
        self.m['m'].append(material)
        self.m['f'].append(list(range(j,j+len(ps))))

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

def window(p,x,w,z,h,arch=False):
    a,b,u=x-w/2,x+w/2,z+h
    p.box('D2Glass',x,-.041,z,w,.049,h)
    for edge in (a,b):
        p.box('Trim',edge,-.051,z-.06,.088,.121,h+.1)
    p.box('Bone',x,-.084,z-.105,w+.34,.274,.097)
    p.box('Trim',x,-.083,z,.055,.05,h)
    p.box('Trim',x,-.091,u-.33,w,.045,.054)
    if not arch:
        p.box('Trim',x,-.067,u,w+.17,.171,.09)
        p.box('Bone',x,-.079,u+.09,w+.32,.193,.055)
        return
    p.box('Trim',x,-.078,u-.025,w,.122,.05)
    # Elliptical fanlight, voussoirs and radial glazing bars.
    def arc(i,y,r=0):
        t=i*pi/12
        return (x+cos(t)*(w/2+r),y,u+sin(t)*(.46+r))
    for k in range(12):
        p.poly('D2GlassTop',[(x,-.066,u),arc(k,-.066),arc(k+1,-.066)])
        p.poly('Trim',[arc(k,-.112),arc(k,-.112,.105),
                       arc(k+1,-.112,.105),arc(k+1,-.112)])
        p.poly('Bone',[arc(k,-.112,.105),arc(k,0,.105),
                       arc(k+1,0,.105),arc(k+1,-.112,.105)])
    for k in (3,6,9):
        X,_,Z=arc(k,0)
        p.strip('Bone',x,-.101,u,X,Z,.032)
    p.box('Trim',x,-.076,u+.421,.162,.178,.212)

def dish(p,x,y,z,r):
    p.box('Charcoal',x,y+.22,z-.32,.053,.51,.052)
    p.box('Pewter',x,y,z-.32,.05,.05,.36)
    def rim(k):
        a=k*pi/16
        return x+r*cos(a),y-.092+r*.29*sin(a),z+r*.957*sin(a)
    for k in range(32):
        p.poly('Bone',[(x,y,z),rim(k),rim(k+1)])
        p.poly('Pewter',[(x,y+.015,z),rim(k+1),rim(k)])
    p.box('Pewter',x,y-.33,z-r*.79,.025,.345,.027)
    p.box('Charcoal',x,y-.48,z-r*.82,.073,.083,.086)

def attic(p):
    # 2745: cross-gable intersects hip, with projecting eaves and glazed apex.
    x=5.91
    p.poly('DR4BeigeBrick',[(1.81,-.485,4.78),(10.01,-.485,4.78),(x,-.485,7.58)])
    p.box('Bone',x,-.29,4.682,8.24,.54,.128)
    for side in (-1,1):
        a=x+4.40*side
        roof=[(a,-.79,4.75),(x,-.79,7.77),(x,4.36,7.77),(a,4.36,4.75)]
        p.poly('Slate',roof if side<0 else roof[::-1])
        p.strip('Bone',a,-.80,4.69,x,7.71,.155,True)
        p.strip('Charcoal',a,-.806,4.78,x,7.80,.077,True)
        p.poly('DR4BeigeBrick',[(x,4.36,6.69),(x,4.36,7.77),
                                  (x+side*1.57,4.36,6.69)][::side])
    p.box('Charcoal',x,1.79,7.716,.12,5.25,.092)
    p.poly('D2GlassTop',[(x-2.91,-.511,5.11),(x+2.91,-.511,5.11),(x,-.511,7.1)])
    for side in (-1,1):
        p.strip('Trim',x+side*2.99,-.557,5.095,x,7.164,.138)
    p.box('Trim',x,-.529,5.045,6.13,.132,.124)
    for j in range(-3,4):
        p.box('Trim',x+j*.742,-.534,5.1,.084,.085,2.0-abs(j)*.508)
    p.box('Trim',x,-.565,6.08,2.99,.062,.07)
    dish(p,9.25,-.854,5.143,.256)

def homes(m):
    def front(i,mat):
        m['m'][i]=mat
        return Line(Batch(m),*face(m,i)[:2])
    def drop(first,end):
        m.setdefault('remove',[]).extend(range(first,end))
    p=front(7329,'MR3Chalk')
    m['m'][7338:7342]=['RFRRoof_Weathered2746']*4
    p.box('MR3WarmBrick',4.551,-.012,2.34,9.102,.021,2.92)
    drop(7408,7450)
    for x in (1.462,4.386,7.31):
        window(p,x,.943,2.985,1.488)
    p.box('Trim',4.55,-.037,4.998,9.1,.11,.08)
    p.box('Trim',4.55,-.06,5.12,9.1,.16,.126)
    # Green twin garage leaves, approximate relative to the right-hand gate.
    p.box('LightBrick',17.24,1.88,1.45,4.26,4.36,3.015)
    p.box('Slate',17.24,1.88,4.46,4.51,4.67,.132)
    for x in (16.386,18.094):
        p.box('Fir',x,-.343,1.895,1.69,.122,2.286)
        for u in (-.802,.802): p.box('Sage',x+u,-.425,1.9,.067,.052,2.27)
        for z in (2.008,3.974): p.box('Sage',x,-.43,z,1.65,.066,.079)
    p.box('Charcoal',17.24,-.464,2.934,.32,.067,.059)
    p=front(7611,'D2Plaster')
    m['m'][7620:7622]=['MR6RoofWeathered']*2
    # Deepen the existing small hood into a covered entrance.
    p.poly('Zinc',[(9.42,-2.61,4.26),(12.22,-2.61,4.26),(12.22,-1.2,4.7),(9.42,-1.2,4.7)])
    p.box('Bone',10.82,-2.58,4.15,2.804,.12,.13)
    for x in (9.591,12.049):
        p.box('OldWood',x,-2.457,1.58,.116,.127,2.655)
        p.strip('OldWood',x,-2.509,3.719,10.82+(x-10.82)*.658,4.18,.08,True)
    p=front(10919,'D2BrickWhite')
    m['m'][10928:10930]=['Fir']*2
    drop(10957,11026)
    for x in (1.492,4.418,7.355,10.299):window(p,x,1.049,3.11,1.292)
    # Narrow standing corrugation on the broad green front slope.
    for j in range(74):
        x=-.325+j*.17
        for sign,mat in ((-1,'Sage'),(1,'Fir')):
            p.poly(mat,[(x,-.47,5.436),(x+.018*sign,-.46,5.398),
                        (x+.018*sign,4.27,7.823),(x,4.26,7.861)][::sign])
    p=front(11187,'Whitewash')
    drop(11266,11294)
    for x in (1.48,4.43,6.528,10.844):
        window(p,x,1.236 if x<5 else 1.028,2.992,1.176,True)
    m['m'][11196:11200]=['Wine']*4
    def row(t,dz):
        y=-.46+t*4.73
        z=5.12+2.69*t+dz
        return (-.36+2.10*t,y,z),(12.19-2.10*t,y,z)
    for i in range(15):
        a,b=row(i/15,.051)
        c,d=row((i+1)/15,.011)
        e,f=row(i/15,.009)
        p.poly('Wine',[a,b,d,c])
        p.poly('Oxide',[e,f,b,a])
    p=front(11429,'DR4BeigeBrick')
    m['m'][11426:11429]=['DR4BeigeBrick']*3
    attic(p)
    p=front(19217,'Whitewash')
    m['m'][19226:19228]=['RFRRoof_Weathered2740']*2
    m['m'][19228]='OBBoard_D2Gable2753'
    p.box('OldWood',-.367,4.207,5.302,.086,9.339,.111)
    for x in (8.21,9.865):
        p.box('Fir',x,-.55,2.32,.097,1.004,.095)
        for j in range(7):
            p.box('Fir',x,-.96+j*.143,2.352,.083,.09,.725)
        p.box('Sage',x,-.55,3.061,.124,1.035,.111)
    p.box('Fir',9.04,-1.385,4.485,2.395,.077,.138)
    dish(p,6.99,-.398,4.76,.348)

def fences(m):
    def span(posts,remove):
        # Sample each old post base separately, preserving uneven ground.
        pts=[]
        for i in posts:
            x,y,_=middle(m,i)
            z=min(v[2] for v in face(m,i-1))
            pts.append((x,y,z))
        for first,end in remove:
            m.setdefault('remove',[]).extend(range(first,end))
        return [Line(Batch(m),a,b) for a,b in zip(pts,pts[1:])]
    def post(p,x,h,mat,w=.102):
        p.box(mat,x,0,-.099,w,w,h+.14)
        p.box('Pewter',x,0,h+.04,w+.028,w+.028,.035)
    def lattice(p,u,v,h,mat,style):
        if v-u<.2:return
        mid=(u+v)/2
        for z in (.243,h-.216):
            p.box(mat,mid,.025,z,v-u,.045,.059)
        n=round((v-u)/(.147 if style=='iron' else .161))
        for j in range(n):
            x=u+(v-u)*(j+.5)/n
            top=h-.095+(.04*sin(j*4.14159) if style!='iron' else 0)
            if style=='iron':
                p.box(mat,x,-.021,.151,.031,.027,top-.151)
            else:
                w=.051
                p.box(mat,x,-.021,.126,2*w,.042,top-.126)
                p.poly(mat,[(x-w,-.042,top),(x+w,-.042,top),(x,-.042,top+.066)])
                p.poly(mat,[(x+w,0,top),(x-w,0,top),(x,0,top+.066)])
    def panel(p,u,v,h,mat):
        p.box(mat,(u+v)/2,0,.112,v-u,.06,h-.133)
        p.box('Pewter',(u+v)/2,0,h-.021,v-u,.09,.028)
    def gate(p,h,mat,style):
        # Pedestrian wicket on left, two braced leaves on right.
        left=1.103
        post(p,left,h,'Charcoal',.073)
        for a,b in ((.064,left-.052),(left+.055,(p.L+left)/2-.015),((p.L+left)/2+.015,p.L-.065)):
            if style=='solid':panel(p,a,b,h,mat)
            else:lattice(p,a,b,h,mat,style)
            for x in (a,b):p.box(mat,x,-.041,.118,.043,.071,h-.135)
            for z in (.143,h-.086):p.box(mat,(a+b)/2,-.067,z,b-a,.055,.06)
            p.strip(mat,a,-.072,.176,b,h-.108,.047,True)
        p.box('Charcoal',left-.158,-.122,min(.913,h-.192),.167,.075,.037)
    def standard(posts,remove,gi,h,mat,style):
        spans=span(posts,remove)
        for j,p in enumerate(spans):
            post(p,0,h,mat)
            if j==gi:
                if style!='open':gate(p,h,mat,style)
                continue
            lattice(p,.061,p.L-.061,h,mat,style)
        post(p,p.L,h,mat)
    standard([4718,4710,4702,4694,4686,4678,4673,4665,4657],[(4648,4744)],5,1.173,'Pale','iron')
    standard([4902,4894,4886,4878,4870,4862,4857],[(4853,4908),(5073,5098)],5,1.101,'Wood','open')
    standard([35887,35879,35871,35863,35855,35847,35842,35834,35826,35818],[(35814,35893),(36154,36184)],5,1.113,'OldWood','timber')
    standard([65600,65592,65584,65576,65568,65563,65555,65547],[(65538,65606),(65779,65804)],4,1.048,'DR5GreenFence','timber')
    spans=span([36358,36350,36342,36334,36326,36318,36313,36305,36297,36289],
               [(36280,36364),(36529,36554)])
    for i,p in enumerate(spans):
        post(p,0,1.36,'Bone',.145)
        if i==5:
            gate(p,1.35,'DR5PicketBlue','solid')
            continue
        panel(p,.068,p.L-.068,1.34,'DR5PicketBlue')
        for z in (.142,1.196):p.box('Bone',p.L*.5,-.047,z,p.L-.114,.061,.099)
        for j in range(3):
            x=p.L*(j+.5)/3
            w=p.L/6-.064
            for sign in (-1,1):
                for up in (-1,1):
                    p.strip('Whitewash',x+sign*w,-.069,.717,x,.717+up*.429,.061)
            p.poly('Whitewash',[(x-.093,-.064,.717),(x,-.064,.565),
                                (x+.093,-.064,.717),(x,-.064,.869)])
    post(p,p.L,1.36,'Bone',.145)
    spans=span([36688,36675,36662,36649,36636,36623,36610,36597,36584,36571,36558],
               [(36554,36694)])
    for i,p in enumerate(spans):
        for x in ((0,p.L) if i==9 else (0,)):
            p.box('Bone',x,0,-.15,.347,.355,1.965)
            p.box('Pewter',x,0,1.811,.423,.433,.076)
            p.box('CentralCreamMetal',x,0,1.882,.37,.391,.052)
            for j in range(1,16):
                p.strip('Pewter',x-.172,-.179,j*.11,x+.172,j*.11,.007)
        panel(p,.169,p.L-.169,1.713,'Wood')
        for j in range(19):
            x=.24+j*(p.L-.48)/18
            p.box('Wood',x,-.046,.117,.046,.039,1.572)
        if i==6:
            for x in (.202,1.272):p.box('Charcoal',x,-.082,.118,.061,.066,1.637)
            p.box('Charcoal',.737,-.083,1.7,1.13,.067,.053)
            p.box('Pewter',1.117,-.129,.937,.195,.055,.044)

def apply(name,m):
    if name=='Homes10':homes(m)
    elif name=='Fences10':fences(m)


