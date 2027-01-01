from data import *
from shapely import contains_xy
from shapely.strtree import STRtree
import shapely
random.seed(507)
R=random.uniform
C=random.choice
# Measured plan extent, approximate elevations and detailing.
colors=dict(
 Pine='354725',Willow='445e2d',Aspen='597139',Birch='718344',Lime='4d6428',Bark='59412c',
 Zinc='868f92',Tile='8d3c31',Oxide='964b37',Fir='31594c',Slate='414d52',Pewter='63717d',Blue='335779',
 Plaster='dbd2b9',Timber='98744e',Ochre='c5986b',Stucco='c6bba3',Glass='203541',Trim='eee8cf',
 Brick='9d4730',Patina='357482',Gilt='f2b83e',Stone='756b56',Hedge='515e36')
mats={k:[(int(v[i:i+2],16)/255)**2.2 for i in [0,2,4]] for k,v in colors.items()}
specs=[]
def begin():
 global vert,faces,slots
 vert=[];faces=[];slots=[]
def finish(name,cat):
 specs.append(dict(name=name,category=cat))
 (O/(name+'.mesh.json')).write_text(json.dumps(dict(v=vert,f=faces,m=slots),separators=(',',':')))
 print(name,len(faces))
def basis(x,y,z,theta=0):
 global o,t,l
 o=(x,y,z);t=math.cos(theta);l=math.sin(theta)
def vertex(x,y,z):
 vert.append([round(o[0]+x*t-y*l,3),round(o[1]+x*l+y*t,3),round(o[2]+z,3)])
 return len(vert)-1
def face(indices,mat):faces.append(indices);slots.append(mat)
def connect(low,hi,mat):
 for j in range(len(low)):face([low[j-1],low[j],hi[j],hi[j-1]],mat)
def block(x,y,z,a,b,h,mat):
 def ring(k):return [vertex(x+i*a/2,y+j*b/2,k) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 low,hi=ring(z),ring(z+h);connect(low,hi,mat);face(hi,mat)
def roof(x,y,z,a,b,h,mat,wall):
 p,q,r,s=[vertex(x+i*a/2,y+j*b/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 u,v=vertex(x-a/2,y,z+h),vertex(x+a/2,y,z+h)
 face([p,q,v,u],mat);face([u,v,r,s],mat);face([p,u,s],wall);face([q,r,v],wall)
def drum(x,y,layers,mat,n=12):
 prev=[]
 for z,r in layers:
  cur=[vertex(x+r*math.cos(2*j*math.pi/n),y+r*math.sin(2*j*math.pi/n),z) for j in range(n)]
  if prev:connect(prev,cur,mat)
  prev=cur
 face(prev,mat)
def church():
 basis(83,-76.5,pt_height((83,-76.5))+.35,.227)
 block(-4,0,-2,28,13.9,9,'Brick')
 block(-4,0,6.65,28.5,14.4,.4,'Trim')
 roof(-4,0,7.05,29,14.8,2.4,'Patina','Brick')
 block(9,0,-2,11,14,13,'Brick')
 block(9,0,10.6,11.6,14.6,.5,'Trim')
 roof(9,0,11.1,11.9,15,2,'Patina','Brick')
 drum(14,0,[(-1,4.7),(6.4,4.7)],'Brick')
 drum(14,0,[(6.4,5),(8.2,1.3)],'Patina')
 for side in (-1,1):
  for x in [-15,-11,-7,-3,1,6,9,12]:
   block(x,side*7.04,1.5,1.72,.22,3.8,'Trim');block(x,side*7.18,1.7,1.35,.1,3.4,'Glass')
   block(x,side*7.26,1.7,.1,.07,3.4,'Trim')
  for x in [-17.2,3.5,14]:
   block(x,side*7.1,0,.7,.5,7,'Brick')
 block(-15,0,-1.7,7.3,8.2,13,'Brick')
 for k,w in [(10.5,6.7),(15,5.7)]:
  block(-15,0,k,w,w,4.6,'Brick')
  block(-15,0,k-.1,w+.6,w+.6,.45,'Trim')
  for s in (-1,1):
   block(-15,s*w*.5,k+1,2.25,.25,3,'Glass');block(-15+s*w*.5,0,k+1,.25,2.25,3,'Glass')
 block(-15,0,19.5,6.4,6.4,.45,'Trim')
 drum(-15,0,[(19.95,4.45),(21.2,2.5),(24,1.1),(26,.5)],'Patina',8)
 drum(9,0,[(12,4.6),(14,3.5),(16,2.25)],'Patina',16)
 drum(9,0,[(16,1.8),(18,1.8)],'Brick')
 for x,z,r in [(9,18,2.1),(-15,26,.95)]:
  drum(x,0,[(z,r*.7),(z+r*.5,r),(z+r*.9,r*.83),(z+r*1.65,.18)],'Gilt')
  top=z+r*1.65;block(x,0,top,.16,.16,2.4,'Gilt');block(x,0,top+1.4,.14,1.4,.14,'Gilt')

from parcels import homes,blocks,lotlist
def code(h):return int(h.id[-4:]) if h.id.startswith('141597') else 0
def local_row(h):return 2732<=code(h)<=2742 or 2746<=code(h)<=2760
def brickwork(h):return code(h) in (2753,2749,2758,2759,2742,2738,2736,2732,2769)

import collections
colors.update(Wine='8d3534',PickBlue='386e8a',OldWood='817561',Whitewash='dbd9d3',RedMasonry='a66047',LightBrick='bbbaa6',Pole='938979',Wire='221e1e',Pink='c46381',Marigold='db9a3e',Sage='829987',Ice='7394a0',Ivory='bfb9a2',Earth='5b3924',Soil='41301e',Cabbage='789643',Greens='3d6628',Sprout='7c9141',Sand='beaa84',Pale='aebdb6',Aqua='5b858b',Onyx='3d3833',Rust='733e34',Bone='c5c6b6',Wood='7b5c42',Panel='405f58',Larch='896548',SkyGlass='425f6d',Charcoal='48484b',Tin='aaa9a1',LeafDark='254025',LeafMid='425e27',LeafPale='648043',LeafGreen='33552b',LeafSun='799345')
mats.update({k:[(int(v[i:i+2],16)/255)**2.2 for i in [0,2,4]] for k,v in colors.items()})
roofnames=['Zinc','Tile','Oxide','Fir','Slate','Pewter','Blue','Stone','Tin','Rust']
counts=collections.Counter()
def base(h):basis(h.x,h.y,h.floor,h.angle)
def panel(x,y,z,w,d,h,mat):
 # A thin front-facing detail quad. Negative Y is the street side.
 face([vertex(x-w/2,y,z),vertex(x+w/2,y,z),vertex(x+w/2,y+d,z+h),vertex(x-w/2,y+d,z+h)],mat)
def window(x,y,z,w=1.35,h=1.49):
 block(x,y,z,w+.19,.14,h+.17,'Trim')
 panel(x,y-.076,z+.085,w,0,h,'Glass')
 panel(x,y-.08,z+.087+h*.55,w,0,h*.45-.01,'SkyGlass')
 panel(x,y-.09,z+.075,.065,0,h+.04,'Bone')
 panel(x,y-.09,z+.08+h*.72,w,0,.065,'Trim')
 block(x,y-.04,z-.015,w+.3,.23,.09,'Bone')
def door(x,y,z,mat):
 block(x,y,z,1.22,.13,2.29,'Trim')
 panel(x,y-.08,z,1.04,0,2.16,mat)
 panel(x,y-.09,z+1.27,.71,0,.60,'Glass')
 block(x+.34,y-.13,z+.96,.15,.11,.06,'Tin')
def house(h):
 if h.id=='291375673':church();return
 base(h)
 A=h.a/2;D=h.d/2
 shed=h.s.area<46 or D<2.1
 level=R(2.22,2.6) if shed else R(3.12,3.54) if h.s.area<310 else 3.92
 wall=C(['Ivory','Ochre','Timber','Sage','Ice','Plaster','Stucco','Brick','Ivory'])
 if h.dual:wall=C(['Stucco','Ivory','Ochre','Plaster'])
 if shed:wall=C(['Wood','Charcoal','Ivory'])
 metals=(h.roof or C(['Zinc','Fir','Slate','Pewter','Oxide','Stone','Pewter','Charcoal'])).split()
 if math.cos(h.angle)<0:metals.reverse()
 if local_row(h):
  wall='RedMasonry' if brickwork(h) else 'Whitewash'
  if code(h)==2733:wall='LightBrick'
  level=3.48
  if code(h) in [2753,2754,2746,2749,2752,2733,2734,2738,2758]:
   metals={2753:['Zinc','Pewter'],2754:['Tin'],2746:['Stone'],2749:['Stone'],2752:['Slate'],2733:['Stone'],2734:['Stone'],2738:['Pewter'],2758:['Stone']}[code(h)]
 if code(h)==2768:wall='Whitewash';metals=['Stone']
 ridge=min(3.3,D*R(.43,.64))
 block(0,0,-2.0,h.a,h.d,level+2,wall)
 block(0,0,-2.16,h.a+.13,h.d+.13,2.49,'Charcoal')
 # Hip ends on selected individual homes. Joined long houses can have two roofing finishes.
 hip=min(2.1,A*.45) if not h.dual and not shed and len(metals)==1 and R(0,1)<.43 else 0
 for n,mat in enumerate(metals):
  x0=-A-.36+(h.a+.72)*n/len(metals);x1=x0+(h.a+.72)/len(metals)
  v1,v2,v3,v4=[vertex(x,y,level) for x,y in [(x0,-D-.46),(x1,-D-.46),(x1,D+.46),(x0,D+.46)]]
  u1=vertex(x0+hip,0,level+ridge);u2=vertex(x1-hip,0,level+ridge)
  face([v1,v2,u2,u1],mat);face([u1,u2,v3,v4],mat)
  if n==0:face([v1,u1,v4],mat if hip else wall)
  if n==len(metals)-1:face([v2,v3,u2],mat if hip else wall)
 if not h.core:return
 block(0,0,level+ridge-.035,h.a+.78-hip*2,.21,.115,'Charcoal')
 for side in (-1,1):block(0,(D+.39)*side,level-.14,h.a+.72,.14,.18,'Onyx')
 if shed:
  door(0,-D,.06,'Wood');return
 for j in ([-1,1] if h.dual else [1]):
  ax=A*(.57 if h.dual else .48)*j
  base(h)
  material=C(['Panel','Wood','Rust','Aqua','Fir','Pewter'])
  block(ax,.54,level+ridge-.97,.51,.55,1.69,'Brick')
  block(ax,.54,level+ridge+.7,.69,.73,.11,'Charcoal')
  if local_row(h) or code(h)==2768:
   ax=j*(A+1.18) if local_row(h) else -1.68
   y0=-D+1.72 if local_row(h) else -D-1.24
   porch={2753:'RedMasonry',2754:'Aqua',2746:'OldWood',2738:'Sage',2768:'Sage',2733:'OldWood'}.get(code(h),C(['OldWood','Whitewash','Panel','Sage']))
   block(ax,y0,-1.7,2.52,2.8,4.36,porch)
   roof(ax,y0,2.66,2.95,3.31,.57,'Pewter',porch)
   door(ax-.49,y0-1.41,.25,material);window(ax+.62,y0-1.41,.97,.76,1.14)
   block(ax-.49,y0-1.79,-.67,1.45,.76,.93,'Stone')
   continue
  door(ax,-D,.28,material)
  block(ax,-D-.55,-1,2.05,1.12,1.3,'Stone')
  block(ax,-D-1.30,-1,2.14,.42,1.16,'Stone')
  for vx in [-.84,.84]:block(ax+vx,-D-.96,.25,.095,.095,2.31,'Trim')
  roof(ax,-D-.6,2.56,2.36,1.52,.38,material,'Trim')
  block(ax,-D-.65,2.49,2.39,1.47,.10,'Wood')
 for side in [-1,1]:
  basis(h.x,h.y,h.floor,h.angle+(math.pi if side==1 else 0))
  sections=max(2,round(h.a/2.75))
  for k in range(sections):
   x=-A+(k+.5)*h.a/sections
   if not local_row(h) and side==-1 and (abs((abs(x) if h.dual else x)-A*(.57 if h.dual else .48))<1.89):continue
   window(x,-D,.97,1.23 if sections>2 else 1.07,1.38)
  if brickwork(h) and side==-1:
   for j in range(1,sections):
    xx=-A+j*h.a/sections
    for k in range(-4,5):
     for sign in [-1,1]:
      panel(xx+sign*(4-abs(k))*.135,-D-.024,1.57+k*.092,.193,0,.082,'Ivory')
    panel(xx,-D-.024,1.57,.14,0,.082,'Trim')
   for j in range(0,sections*3):
    panel(-A+.43+(j*h.a/(sections*3)),-D-.018,level-.32,.225,0,.095,'Ivory')
  for xx in [-A+.2,A-.2]:block(xx,-D-.09,.21,.094,.1,level-.3,'Pewter')
  basis(h.x,h.y,h.floor,h.angle+side*math.pi/2)
  if D>3.1:
   for x in [-D*.41,D*.41]:window(x,-A,.94,1.24,1.38)
  else:window(0,-A,.98,1.07,1.3)
  if not hip and ridge>1.3:window(0,-A-.377,level+.25,.61,.65)
def fence(h):
 base(h)
 tint=C(['Panel','Wood','Rust','Aqua','Pewter','Larch','Fir','Charcoal','Rust'])
 tint={2753:'Wine',2754:'PickBlue',2746:'PickBlue',2749:'OldWood',2750:'OldWood',2752:'OldWood',2757:'Wine',2758:'Panel',2760:'PickBlue',2733:'OldWood',2734:'OldWood',2735:'OldWood',2738:'Larch',2739:'Wood',2768:'Sage'}.get(code(h),tint)
 rear=C(['Wood','Panel','Larch','Pewter','Wood'])
 tall=1.99 if code(h)==2753 else (1.14 if local_row(h) or code(h)==2768 else R(1.26,1.68))
 def post(x,y,ht,sz):
  z=pt_height((x,y));basis(x,y,z,h.angle)
  block(0,0,-.17,sz,sz,ht+.28,'Onyx')
 def strip(a,b,ht,mat,gate=False):
  dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
  if l<.24:return
  theta=math.atan2(dy,dx)
  picket=(local_row(h) or code(h)==2768) and mat==tint and mat not in ('Wine','Rust') and not gate and ht!=1.19
  count=2 if gate else max(1,math.ceil(l/3.8))
  coords=[(a[0]+dx*i/count,a[1]+dy*i/count) for i in range(count+1)]
  zs=height(*np.array(coords).T)
  for i,(x,y) in enumerate(coords):
   if not gate or i!=1:post(x,y,ht,.16 if gate else .115)
   if i==count:break
   length=l/count
   basis(x,y,zs[i],theta)
   delta=zs[i+1]-zs[i]
   w=.055 if gate else .039
   def band(z,d,color):
    s=[vertex(x,y,z+q) for x,y,q in [(0,-w,0),(length,-w,delta),(length,w,delta),(0,w,0)]]
    e=[vertex(x,y,z+d+q) for x,y,q in [(0,-w,0),(length,-w,delta),(length,w,delta),(0,w,0)]]
    face([s[0],s[1],e[1],e[0]],color);face([s[2],s[3],e[3],e[2]],color);face(e,'Onyx')
   if picket:
    band(.26,.09,'Wood');band(.81,.09,'Wood')
    boards=max(1,round(length/.165))
    for j in range(boards):
     xx=(j+.5)*length/boards
     zz=delta*xx/length
     hh=ht+R(-.055,.065)
     face([vertex(xx+dx,-.051,zz+dz) for dx,dz in [(-.059,.06),(.059,.06),(.059,hh),(-.059,hh)]],mat)
    continue
   band(.065 if gate else -.08,ht-.08 if gate else ht+.08,mat)
   if gate:
    for z in [.17,ht-.21]:
     face([vertex(x,-.067,z+q) for x,q in [(0,0),(length,delta),(length,delta+.065),(0,.065)]],'Charcoal')
    if i==1:block(.02,0,.07,.07,.135,ht-.07,'Charcoal')
  counts['fence_m']+=l
 for line in h.lines:
  for a,b in zip(line.coords,list(line.coords)[1:]):
   front=min(a[1],b[1])<-h.d*.5-1.6
   strip(h.point(*a),h.point(*b),tall if front else 1.19,tint if front else rear)
 for x,y in h.gates:
  strip(h.point(x-1.81,y),h.point(x+1.81,y),tall+.1,tint,True);counts['gates']+=1
def extras(h):
 for sx,sy,a,d in h.sheds:
  x,y=h.point(sx,sy);basis(x,y,pt_height((x,y)),h.angle)
  ht=R(1.96,2.34)
  block(0,0,-.55,a,d,ht+.55,C(['Timber','Wood','Charcoal','Larch','Ivory']))
  roof(0,0,ht,a+.33,d+.36,.71,C(['Rust','Tin','Pewter','Stone','Fir']),'Wood')
  block(-a*.16,-d/2,.01,1.42,.12,1.85,'Onyx')
  panel(-a*.16,-d/2-.078,.07,1.28,0,1.74,'Wood')
  counts['sheds']+=1
 for sx,sy,a,d in h.beds:
  counts['gardens']+=1
  nr=max(3,round(a/1.04))
  greenhouse=nr>=5 and R(0,1)<.34
  if greenhouse:
   x,y=h.point(sx-a/2+1.25,sy)
   basis(x,y,pt_height((x,y)),h.angle)
   length=min(6,d-.35)
   def hoop(y):
    return [vertex(u,y,z) for u,z in [(-1.18,-.34),(-1.18,1),(-.94,1.61),(-.46,1.96),(0,2.03),(.46,1.96),(.94,1.61),(1.18,1),(1.18,-.34)]]
   prev=None
   for j in range(13):
    ring=hoop((j/12-.5)*length)
    if prev:
     for k in range(8):face([prev[k],ring[k],ring[k+1],prev[k+1]],'Pale' if j%2 else 'Bone')
    else:face(ring[::-1],'Aqua')
    prev=ring
   face(ring,'Aqua');block(0,-length*.5,.02,.84,.06,1.78,'Bone')
   counts['greenhouses']+=1
  for j in range(3 if greenhouse else 0,nr):
   px=sx-a/2+(j+.5)*a/nr;py=sy-d/2
   mat=C(['Greens','Sprout','Cabbage','LeafMid','Earth'])
   n=math.ceil(d/1.25)
   for i in range(n):
    x,y=h.point(px,py+(i+.5)*d/n)
    basis(x,y,pt_height((x,y)),h.angle)
    block(0,0,-.18,.79,d/n+.01,.29,'Earth')
    if mat!='Earth':
     drum(0,.15,[(.06,.31),(.26,.39),(.39,.2)],mat,5)
     block(0,-.29,.09,.43,.48,R(.11,.26),mat)
begin()
for item in homes:house(item)
finish('Homes10','buildings')
begin()
for item in homes:
 if item.lot is not None:fence(item)
finish('Fences10','detail')
begin()
for item in homes:
 if item.lot is not None:extras(item)
finish('Gardens10','detail')


# Roadside details from panoramas. Each row has its own pitch, offsets and frontage.
begin()
def rod(p,q,r,mat,n=5):
 a=np.array(p);b=np.array(q);v=b-a
 if np.linalg.norm(v)<.001:return
 v=v/np.linalg.norm(v)
 u=np.cross(v,[0,0,1] if abs(v[2])<.9 else [1,0,0]);u=u/np.linalg.norm(u)
 w=np.cross(v,u)
 def ring(pt):return [vertex(*(pt+r*(u*math.cos(j*2*math.pi/n)+w*math.sin(j*2*math.pi/n)))) for j in range(n)]
 lo=ring(a);hi=ring(b);connect(lo,hi,mat);face(hi,mat)
def dish(x,y,z):
 rod((x,y+.34,z-.18),(x,y,z),.041,'Charcoal')
 p=[vertex(x+.303*math.cos(t),y+.08*math.sin(t),z+.318*math.sin(t)) for t in np.arange(0,6.27,math.pi/8)]
 face(p,'Trim')
 rod((x,y,z-.19),(x,y-.25,z),.014,'Onyx')
def rail(x,y,length,ht,mat):
 n=int(length/1.53)
 for k in range(n):
  a=x+k*length/n;w=length/n
  block(a,y,-.29,.046,.054,ht+.35,mat)
  for z in [.09,ht]:block(a+w/2,y,z,w,.032,.031,mat)
  for z in [.22,ht-.13]:block(a+w/2,y,z,w*.69,.027,.024,mat)
  for i in [-.345,.345]:block(a+w/2+w*i,y,.22,.025,.027,ht-.32,mat)
 block(x+length,y,-.29,.046,.054,ht+.35,mat)
for item in homes:
 if not local_row(item):continue
 base(item);A=item.a/2;D=item.d/2
 if code(item) in [2753,2754,2758,2735,2738,2746,2756]:
  dish(-A*.61,-D-.34,3.01)
  if code(item)==2753:dish(-A*.42,-D-.34,3.12);dish(A*.86,-D-.34,3.0)
 z=6.18;block(A*.16,0,4,.038,.038,3.6,'Onyx')
 for k in range(3):block(A*.16,0,z+1.04+k*.13,1.3-k*.22,.027,.034,'Onyx')
 if code(item)==2753:
  for xx in [A-.35,A+1.61]:
   block(xx,-1.69,2.4,.51,.48,3.58,'Tin')
   block(xx,-1.69,5.97,.59,.56,.14,'Onyx')
  x,y=item.point(9.78,-13.04);basis(x,y,pt_height((x,y)),item.angle)
  roof(0,.27,2.08,3.92,1.5,.4,'Slate','Wine')
  for sx in [-1.76,1.76]:block(sx,0,-.17,.131,.16,2.27,'Rust')
  block(-2.01,-.088,1.16,.33,.13,.39,'Zinc')
  block(-2.01,-.162,1.42,.235,.034,.034,'Onyx')
  for sx in [-5.7,-3.65]:
   drum(sx,-1.34,[(-.23,.093),(.43,.093)],'Rust',8)
   drum(sx,-1.34,[(.43,.094),(.49,.083)],'Marigold',8)
 if code(item) in [2749,2752,2754,2739,2747]:
  x,y=item.point(0,-16.2 if code(item)==2754 else -19.48)
  basis(x,y,pt_height((x,y)),item.angle)
  for xx in [-.77,.77]:block(xx,0,-.23,.105,.315,.68,'Onyx')
  for z in [.44,.73,.92]:block(0,.12 if z>.6 else 0,z,2.04,.082 if z>.6 else .42,.079,'Sage' if code(item)==2754 else 'OldWood')
# Geometric blue garden railing and flowering border beside the first gate.
x0,y0=-208.0,242.0
basis(x0,y0,pt_height((x0,y0)),.252)
rail(0,0,6.52,.62,'PickBlue')
for dx in [0,6.52]:
 basis(x0+dx*.969,y0+dx*.249,pt_height((x0+dx*.969,y0+dx*.249)),1.823)
 rail(0,0,3.47,.62,'PickBlue')
for x,y in [(-208,242),(-165,253),(-141,258),(-126,142),(-73,157),(-28,169),(-86,36)]:
 for j in range(93):
  a=x+R(.28,6.04);b=y+(a-x)*.26+R(.2,2.7);basis(a,b,pt_height((a,b)),R(0,6))
  ht=R(.3,1.08);drum(0,0,[(0,.042),(ht*.62,.18),(ht,.074)],C(['Greens','LeafMid','LeafGreen']),5)
  drum(0,0,[(ht-.02,.13),(ht+.11,.045)],C(['Marigold','Pink','Trim','Pink','LeafSun']),5)
# Wooden poles with concrete footings, lamps and span-by-span sag.
support=[]
def powerline(points,side,spacing):
 line=LineString(points);prev=None;num=round(line.length/spacing)
 for i in range(num+1):
  dist=line.length*i/num;a=line.interpolate(dist);b=line.interpolate(min(line.length,dist+.5) if i<num else dist-.5)
  theta=math.atan2(b.y-a.y,b.x-a.x)+(math.pi if i==num else 0)
  x=a.x-side*math.sin(theta);y=a.y+side*math.cos(theta);z=pt_height((x,y))
  if any(k.s.distance(Point(x,y))<.8 for k in homes):prev=None;continue
  if any(s.distance(Point(x,y))<w*.5+.58 for s,w,p in visible_roads):
   R(7.6,8.35)
   prev=None;continue
  support.append([x,y]);basis(x,y,z,theta)
  ht=R(7.6,8.35)
  drum(0,0,[(-.38,.14),(ht,.088)],'Pole' if i%3 else 'Wood',8)
  block(.1,0,-.3,.21,.23,2.12,'Bone')
  if i%4==0:rod((1.87,.05,-.2),(0,0,ht-1.42),.095,'Pole')
  if i%2==0:
   d=-math.copysign(1,side)
   rod((0,0,ht-1.58),(0,d*.95,ht-.98),.04,'Charcoal')
   block(0,d*.93,ht-1.09,.22,.57,.144,'Pewter')
   block(0,d*.94,ht-1.15,.18,.51,.067,'Trim')
  tips=[]
  for j in range(3):
   off=.31*(-1 if j==1 else 1)
   hh=ht-.22-j*.40
   block(0,off*.5,hh,.058,.42,.056,'Onyx');drum(0,off,[(hh,.056),(hh+.11,.066)],'Bone',6)
   tips.append(np.array([x-off*math.sin(theta),y+off*math.cos(theta),z+hh+.11]))
  if prev:
   basis(0,0,0)
   for p,q in zip(prev,tips):
    last=p
    for t1 in np.linspace(.1,1,10):
     nextpt=p+(q-p)*t1-[0,0,t1*(1-t1)*2.12]
     rod(last,nextpt,.013,'Wire',4);last=nextpt
  prev=tips
for line,ofs,step in [
 ([(-244,235),(-208,238),(28,300)],4.15,35),
 ([(-195,242),(9,296)],-5.3,36),
 ([(-201,121),(12,176)],4.18,36),([(-184,125),(10,176)],-5.1,38),
 ([(-129,139),(-98,40)],4,34),([(-223,235),(-204,120)],4.1,35),
 ([(-232,-15),(-158,24),(-61,51),(109,103),(285,154),(378,173)],5.56,43)]:
 powerline(line,ofs,step)
counts['poles']=len(support)
basis(-194,235,pt_height((-194,235)))
drum(0,0,[(-.25,.84),(.41,.84)],'Pole',16);drum(0,0,[(.41,.91),(.52,.91)],'Stone',16)
finish('Street10','detail')

# Reusable crown meshes and instance transforms, in metres in the geodetic frame.
groves={}
def crown(x,y,z,rx,ry,rz,mat):
 rings=[];n=8;phi=R(0,6.28)
 for j,(k,r) in enumerate([(-.94,.37),(-.49,.89),(.18,1),(.67,.81),(.96,.32)]):
  ring=[]
  for i in range(n):
   th=phi+math.pi*2*i/n+j*.31
   rr=R(.79,1.19)*r
   ring.append(vertex(x+math.cos(th)*rr*rx,y+math.sin(th)*rr*ry,z+rz*(k+R(-.12,.12))))
  if j:connect(rings[-1],ring,mat)
  rings.append(ring)
 face(rings[0][::-1],mat);face(rings[-1],mat)
def tree_type(n):
 name='Tree10_%02d'%n;groves[name]=[]
 begin();basis(0,0,0)
 birch=n in (0,1);fruit=n in (4,5);shrub=n in (6,7)
 bark='Bone' if birch else 'Bark'
 angle=R(0,6)
 width=[.21,.235,.31,.375,.385,.43,.67,.95][n]
 if not shrub:
  drum(0,0,[(-.09,.025),(.2,.017),(.67,.009)],bark,7)
  if birch:
   for k in range(14):
    drum(0,0,[(.03*k,.025-k*.00066),(.03*k+.005,.025-k*.00066)],'Charcoal',5)
 color=[['LeafMid','LeafPale','LeafSun'],['LeafGreen','LeafMid','LeafPale'],['LeafDark','LeafGreen','LeafMid'],['LeafGreen','LeafMid','LeafPale'],['LeafMid','LeafPale','LeafGreen'],['LeafDark','LeafGreen','LeafMid'],['LeafMid','LeafPale','LeafSun'],['LeafDark','LeafMid','LeafGreen']][n]
 crown(0,0,.62,width*.74,width*.74,.36,color[1])
 for j in range(12 if not shrub else 6):
  ang=j*2.4+angle
  k=(j%6)/6
  px,py=(math.cos(ang)*width*(.69-.33*k),math.sin(ang)*width*(.69-.33*k))
  pz=.41+.55*k if not shrub else R(.28,.65)
  if not shrub:
   rod((0,0,.14+k*.41),(px,py,pz),.007,bark,4)
  size=R(.33,.56)*width
  crown(px,py,pz,size,size*R(.7,1.24),R(.13,.21) if not shrub else .31,C(color))
 finish(name,'canopy')
for j in range(8):tree_type(j)
def plant(x,y,size,kind):
 if abs(x)>1497 or abs(y)>1497:return
 groves['Tree10_%02d'%kind].append([round(x,3),round(y,3),round(pt_height((x,y))-.03,3),round(R(0,360),1),round(size,3)])
 counts['trees' if kind<6 else 'bushes']+=1
rng=np.random.default_rng(328)
keepout=unary_union([k.s.buffer(2.2) for k in homes]+water+[q.buffer(w/2+1.5) for q,w,p in roads])
shapely.prepare(keepout)
for h0 in homes:
 for x,y in h0.trees:
  if code(h0) in (2753,2754,2733,2746) and h0.local(Point(x,y)).y<0:continue
  if not keepout.contains(Point(x,y)):plant(x,y,R(3.2,6.3),C([4,5]))
 for line in h0.lines:
  if line.length<4 or R(0,1)<.53:continue
  for j in range(int(line.length/1.94)):
   x,y=line.interpolate(j*1.94+.5).coords[0]
   if y<-h0.d/2 and code(h0)==2753:continue
   x,y=h0.point(x,y)
   if not keepout.contains(Point(x,y)):plant(x,y,R(.7,2.38),C([6,7]))
# Recognisable breaks in the tree line, the well birch and the thickets along the central descent.
for x,y,H in [(-193,234,10),(-207,251,7),(-157,143,6),(-73,153,9),(-52,168,9),(-34,269,10),(-86,284,9),(-112,285,8),(-105,298,8),(-119,94,8),(180,116,11),(321,174,10)]:
 if not keepout.contains(Point(x,y)):plant(x,y,H,0)
dense=unary_union(forest+[s.buffer(30) for s in water]+[Point(x,y).buffer(r) for x,y,r in [(121,-10,62),(205,69,55),(357,100,64),(226,-201,85),(291,-285,86),(320,12,70),(101,141,25),(-325,369,68)]])
barrier=unary_union([keepout]+lotlist)
for q in (dense,barrier):shapely.prepare(q)
def grove(n,w,h):
 xs=rng.uniform(-w,w,n);ys=rng.uniform(-h,h,n)
 ok=contains_xy(dense,xs,ys)&~contains_xy(barrier,xs,ys)
 for x,y in zip(xs[ok],ys[ok]):
  plant(x,y,R(4.5,13.8),C([0,1,2,2,3,3,3]))
grove(19800,1500,1500);grove(16500,720,590)
for q,w,p in roads:
 if p.get('name')!='Центральная улица':continue
 for j in range(530):
  t0=R(.001,q.length-.001)
  a=q.interpolate(t0);b=q.interpolate(t0+.001);side=C([-1,1])*R(6,13)
  x=a.x-(b.y-a.y)*1000*side;y=a.y+(b.x-a.x)*1000*side
  if barrier.contains(Point(x,y)):continue
  if x>87 and j%5==1:plant(x,y,R(4.9,9.3),C([1,2,4,5]))
  else:plant(x,y,R(.66,2.9),C([6,7]))
for j in range(270):
 x=R(-226,-138);y=R(79,116)
 if not barrier.contains(Point(x,y)):plant(x,y,R(.54,1.74),C([6,7]))
# A low scrub line at the western field edge, the wooded horizon, and roadside birches.
for x0,y0,height0 in [(-193,232,10.4),(-198,245,8.5),(-182,250,8),(-163,244,10),(-136,261,8),(-153,140,8),(-125,134,9),(-78,145,7),(-75,161,9),(-54,166,10),(164,123,12),(149,117,10),(175,127,11),(183,128,9),(146,103,10),(98,88,9),(120,96,10)]:
 for trial in range(24):
  x=x0+R(-2.2,2.2);y=y0+R(-2.2,2.2)
  if not keepout.contains(Point(x,y)):
   plant(x,y,height0,0);break
for j in range(690):
 x=R(-805,-520);y=R(115,618)+.26*(x+680)
 if not barrier.contains(Point(x,y)):plant(x,y,R(6.6,14),C([1,2,2,3]))
for j in range(400):
 x=R(-294,-219);y=R(241,275)+(x+218)*.12
 if not barrier.contains(Point(x,y)):plant(x,y,R(.48,2.16),C([6,7]))
for j in range(300):
 x=R(-173,-115);y=R(165,168)+.26*x
 if not keepout.contains(Point(x,y)):plant(x,y,R(.48,1.81),C([6,7]))
counts.update(dict(lots=len(lotlist),buildings=len(homes),estimated_added=len(homes)-388))
print(counts)
def write():
 (O/'geometry_manifest.json').write_text(json.dumps(dict(materials=mats,meshes=specs,counts=counts,groves=groves),separators=(',',':')))
write()




