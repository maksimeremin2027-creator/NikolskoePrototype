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
begin()
for i,poly,b in buildings:
 if i=='291375673':church();continue
 coords=np.array(poly.minimum_rotated_rectangle.exterior.coords[:4])
 edges=np.roll(coords,-1,axis=0)-coords;v=max(edges,key=np.linalg.norm)
 a=np.linalg.norm(v);d=poly.minimum_rotated_rectangle.area/a
 x,y=coords.mean(axis=0);z=max(height(*coords.T))
 basis(x,y,z,math.atan2(v[1],v[0]))
 wall=C(['Timber','Ochre','Plaster','Stucco','Stucco','Brick']);metal=C(['Zinc','Zinc','Tile','Oxide','Slate','Fir','Pewter','Blue','Slate'])
 h0=b['placeholder_wall_height_m']
 block(0,0,-2,a,d,h0+2,wall);roof(0,0,h0,a+.55,d+.6,min(3,d*.28),metal,wall)
 if 4<d and a<28:
  block(a*.24,.85,h0+min(3,d*.28)-.75,.57,.67,1.45,'Brick')
  for side in (-1,1):
   for j in range(max(1,int(a/3))):
    xx=a*((j+.5)/int(a/3)-.5)
    block(xx,side*d*.5,.83,1.35,.13,1.52,'Trim');block(xx,side*(d*.5+.08),.94,1.1,.08,1.3,'Glass')
   block(side*a*.5,0,1,.14,1.3,1.42,'Trim');block(side*(a*.5+.1),0,1.1,.08,1.1,1.2,'Glass')
finish('Village05','buildings')
# Woodland, backyard trees, hedgerows along the river. Keep lanes and roofs clear.
begin()
rng=np.random.default_rng(2026)
roadmask=unary_union([s.buffer(w/2+2) for s,w,p in roads])
blocked=unary_union(water+[roadmask]+[s.buffer(2.5) for i,s,b in buildings])
banks=unary_union([s.buffer(27) for s in water])
woods=unary_union(forest)
for s in (blocked,banks,woods):shapely.prepare(s)
def trees(x,y,lo,hi):
 ok=~contains_xy(blocked,x,y)
 for px,py in zip(x[ok],y[ok]):
  if abs(px)>1499 or abs(py)>1499:continue
  basis(px,py,pt_height((px,py)),R(0,6.28));h=R(lo,hi);r=R(.23,.41)*h
  drum(0,0,[(-.55,h*.036),(h*.53,h*.016)],'Bark',4)
  mat=C(['Pine','Willow','Birch','Lime','Aspen','Willow'])
  for j in range(2 if abs(px)<730 and abs(py)<570 else 1):
   dx,dy=(0,0) if not j else (r*.6,r*.35)
   radius=r if not j else r*.67
   z=h if not j else h*.81
   drum(dx,dy,[(z*.21,.48*radius),(z*.47,radius),(z*.79,.85*radius),(z,.22*radius)],mat,6 if not j else 5)
def scatter(n,w,h):
 x=rng.uniform(-w,w,n);y=rng.uniform(-h,h,n)
 ok=contains_xy(woods,x,y)|contains_xy(banks,x,y)
 trees(x[ok],y[ok],5,14)
scatter(14400,1500,1500);scatter(12700,750,650)
pts=[]
for i,p,b in buildings:
 x,y=p.centroid.coords[0]
 if abs(x)>600 or abs(y)>590:continue
 for j in range(random.randint(4,10)):
  angle=R(0,6.28);r=R(9,23);pts.append((x+math.cos(angle)*r,y+math.sin(angle)*r))
for j in range(740):
 x=R(-270,340);y=R(-440,510)
 if x>100 or y>330 or y<-200:pts.append((x,y))
trees(*np.array(pts).T,3.6,9.3)
finish('Groves05','foliage')
(O/'geometry_manifest.json').write_text(json.dumps(dict(materials=mats,meshes=specs)))

