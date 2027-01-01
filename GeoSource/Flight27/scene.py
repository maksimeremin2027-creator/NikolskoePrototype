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
from central_reference11 import CENTRAL_DRIVEWAY,CENTRAL_GRAVEL_APRON,clipped_fence_lines,central_plant
def code(h):return int(h.id[-4:]) if h.id.startswith('141597') else 0
def local_row(h):return 2732<=code(h)<=2742 or 2746<=code(h)<=2760
def brickwork(h):return code(h) in (2753,2749,2758,2759,2742,2738,2736,2732,2769)

import collections
colors.update(Wine='8d3534',PickBlue='386e8a',OldWood='817561',Whitewash='dbd9d3',RedMasonry='a66047',LightBrick='bbbaa6',Pole='938979',Wire='221e1e',Pink='c46381',Marigold='db9a3e',Sage='829987',Ice='7394a0',Ivory='bfb9a2',Earth='5b3924',Soil='41301e',Cabbage='789643',Greens='3d6628',Sprout='7c9141',Sand='beaa84',Pale='aebdb6',Aqua='5b858b',Onyx='3d3833',Rust='733e34',Bone='c5c6b6',Wood='7b5c42',Panel='405f58',Larch='896548',SkyGlass='425f6d',Charcoal='48484b',Tin='aaa9a1',LeafDark='254025',LeafMid='425e27',LeafPale='648043',LeafGreen='33552b',LeafSun='799345')
mats.update({k:[(int(v[i:i+2],16)/255)**2.2 for i in [0,2,4]] for k,v in colors.items()})
# Three verified street-front finishes, separate from generic shared materials.
for _n,_v in dict(CentralRoseBrick='b58e80',CentralCreamMetal='c9b9a2',CentralSageWood='9ca38a').items():
 colors[_n]=_v;mats[_n]=[(int(_v[i:i+2],16)/255)**2.2 for i in [0,2,4]]
roofnames=['Zinc','Tile','Oxide','Fir','Slate','Pewter','Blue','Stone','Tin','Rust']
# Observed facade-specific plain matte materials, avoiding the excessive
# inherited brick/PBR corrugation on R01/R02. Geometry defines subtle ribs.
for _n,_v in dict(D2MatteWine='884b48',D2Plaster='ece9e1',D2WhiteBase='d3d0c8',D2BrickWhite='e8d8ba',D2Glass='3c3a36',D2GlassTop='625c54',D2BrickChimney='b9b9ae').items():
 colors[_n]=_v;mats[_n]=[(int(_v[i:i+2],16)/255)**2.2 for i in [0,2,4]]
# Front-only observed plaster and pale weathered timber on Druzhby.
for _n,_v in dict(DR2Plaster='dedbd2',DR2Base='a5a29a',DR2GreyTimber='b3ae9f',DR2WhiteLintel='eee6d4').items():
 colors[_n]=_v;mats[_n]=[(int(_v[i:i+2],16)/255)**2.2 for i in [0,2,4]]
# Specific historical visible facade finishes; no blanket shader changes.
for _n,_v in dict(MR3Chalk='e0ded4',MR3Mint='b4cbb6',MR3Blue='adc8cd',MR3Base='aaa69a',MR3PatchBrick='a68b73',MR3WarmBrick='bb8873',MR3PaleBrick='e4d7c6',MR3FenceBlue='a3bbc1').items():
 colors[_n]=_v;mats[_n]=[(int(_v[i:i+2],16)/255)**2.2 for i in [0,2,4]]
# Specific finishes for observed details in the fourth architectural review.
for _n,_v in dict(DR4Wine='903f3c',DR4BeigeBrick='c7b38f',DR4White='dfddd5',DR4BlueBase='32607e',DR4AnnexGold='b59a58',DR4AnnexBlue='8d9ea1',DR4PaleBrick='dfd2b9',DR4PicketBlue='5185ab').items():
 colors[_n]=_v;mats[_n]=[(int(_v[i:i+2],16)/255)**2.2 for i in [0,2,4]]
# Specific finishes for observed street-side geometry only.
for _n,_v in dict(DR5Mint='bed4cb',DR5SidingCream='e8e4d7',DR5GreenFence='35544c',DR5PicketBlue='76a1b1',DR5PaleLintel='e4dcca',DR5BrickChalk='ece9de',DR5SeaGreen='88a79c').items():
 colors[_n]=_v;mats[_n]=[(int(_v[i:i+2],16)/255)**2.2 for i in [0,2,4]]
# Observational roof tints, only explicitly selected eight main roof shells.
for _n,_v in dict(MR6RoofWeathered='615b50',MR6RoofBlue='536779').items():
 colors[_n]=_v;mats[_n]=[(int(_v[i:i+2],16)/255)**2.2 for i in [0,2,4]]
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
 if code(h)==2768:wall='Whitewash';metals=['Stone'];level=2.62
 if h.id=='1415972715':metals=['Stone'];level=2.69
 if h.id=='1415972745':metals=['Slate'];level=2.84
 ridge=min(3.3,D*R(.43,.64))
 if h.id=='1415972768':ridge=1.78
 if h.id=='1415972715':ridge=1.84
 if h.id=='1415972745':ridge=1.91
 block(0,0,-2.0,h.a,h.d,level+2,wall)
 block(0,0,-2.16,h.a+.13,h.d+.13,2.49,'Charcoal')
 # Hip ends on selected individual homes. Joined long houses can have two roofing finishes.
 hip=min(2.1,A*.45) if not h.dual and not shed and len(metals)==1 and R(0,1)<.43 else 0
 if h.id=='1415972768':hip=0
 if h.id=='1415972715':hip=min(2.15,A*.40)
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
  if h.id=='1415972768':
   # R08: low green enclosed glazed veranda with mono-pitch roof.
   ax=-1.52;y0=-D-1.11
   block(ax,y0,-1.7,3.8,2.33,3.78,'Sage')
   roofpts=[vertex(ax+x,y0+y,z) for x,y,z in [(-2.04,-1.31,2.13),(2.04,-1.31,2.13),(2.04,1.31,2.41),(-2.04,1.31,2.41)]]
   face(roofpts,'Fir')
   window(ax-.93,y0-1.17,.82,1.02,1.10)
   window(ax+.79,y0-1.17,.88,1.31,1.03)
   # Rear entry not visible in photo: leave the concealed side rather than invent a front door.
   continue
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
   if side==-1 and h.id=='1415972768':continue
   if not local_row(h) and side==-1 and (abs((abs(x) if h.dual else x)-A*(.57 if h.dual else .48))<1.89):continue
   window(x,-D,.97,1.23 if sections>2 else 1.07,1.38)
  if side==-1 and h.id=='1415972768':
   for xx in (.28*A,.70*A):window(xx,-D,1.02,.92,.89)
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
 tall=1.84 if code(h)==2753 else (1.07 if code(h)==2754 else (1.14 if local_row(h) or code(h)==2768 else R(1.26,1.68)))
 if h.id=='1415972768':tall=.94
 if h.id=='1415972745':tall=1.44
 _d2_street_posts=set()
 def post(x,y,ht,sz):
  z=pt_height((x,y));basis(x,y,z,h.angle)
  if h.id=='1415972745' and abs(ht-tall)<.02:
   block(0,0,-.17,.35,.35,ht+.28,'CentralRoseBrick')
   block(0,0,ht+.10,.40,.40,.075,'Bone')
  else:block(0,0,-.17,sz,sz,ht+.18 if code(h) in (2753,2754) else ht+.28,'Pewter' if code(h)==2754 else 'Onyx')
 def strip(a,b,ht,mat,gate=False):
  dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
  if l<.24:return
  theta=math.atan2(dy,dx)
  # Only street-parallel frontage; preserve unknown side and rear fence.
  d2front=False
  if h.id=='1415972753':
   la,lb=h.local(Point(*a)),h.local(Point(*b))
   d2front=max(la.y,lb.y)<-10.85 and abs(la.x-lb.x)>1.0 and abs(la.y-lb.y)<.22*abs(la.x-lb.x)
  picket=(local_row(h) or code(h)==2768) and mat==tint and mat not in ('Wine','Rust') and not gate and ht!=1.19
  count=2 if gate else max(1,math.ceil(l/(2.65 if h.id=='1415972745' and mat=='CentralCreamMetal' else 3.8)))
  coords=[(a[0]+dx*i/count,a[1]+dy*i/count) for i in range(count+1)]
  zs=height(*np.array(coords).T)
  for i,(x,y) in enumerate(coords):
   if d2front:
    key=(round(x,3),round(y,3))
    if key not in _d2_street_posts:
     _d2_street_posts.add(key);basis(x,y,float(zs[i]),theta)
     block(0,0,-.12,.060,.055,ht+.081,'D2MatteWine')
   elif not gate or i!=1:post(x,y,ht,.16 if gate else .115)
   if i==count:break
   length=l/count
   basis(x,y,zs[i],theta)
   delta=zs[i+1]-zs[i]
   w=.026 if d2front else (.055 if gate else .039)
   def band(z,d,color):
    s=[vertex(x,y,z+q) for x,y,q in [(0,-w,0),(length,-w,delta),(length,w,delta),(0,w,0)]]
    e=[vertex(x,y,z+d+q) for x,y,q in [(0,-w,0),(length,-w,delta),(length,w,delta),(0,w,0)]]
    face([s[0],s[1],e[1],e[0]],color);face([s[2],s[3],e[3],e[2]],color);face(e,'D2MatteWine' if d2front else 'Onyx')
   # The first neighbour's blue street-facing enclosure is a light wire lattice.
   # It is not a solid plank picket fence. Preserve the old random draws.
   if code(h)==2754 and mat==tint and (gate or ht!=1.19):
    band(.10,.040,'PickBlue');band(ht-.05,.040,'PickBlue')
    if gate:
     band(.43,.025,'PickBlue')
    if picket:
     for unused in range(max(1,round(length/.165))):R(-.055,.065)
    # Thin geometry at roughly wire-grid cadence, light enough for this one frontage.
    columns=max(1,int(round(length/.14)))
    for k in range(1,columns):
     xx=k*length/columns;zz=delta*xx/length
     block(xx,-.046,zz+.12,.013,.012,max(.05,ht-.16),'PickBlue')
    for zz in np.arange(.24,ht-.08,.15):
     band(float(zz),.013,'PickBlue')
    continue
   if h.id=='1415972768' and gate:
    # Street-visible matching open timber gate, not a generic solid sheet.
    band(.23,.075,'CentralSageWood');band(.75,.075,'CentralSageWood')
    boards=max(1,round(length/.165))
    for j in range(boards):
     xx=(j+.5)*length/boards;zz=delta*xx/length
     block(xx,0,zz+.045,length/boards*.83,.036,ht-.055,'CentralSageWood')
    continue
   if picket:
    band(.26,.09,'CentralSageWood' if h.id=='1415972768' else 'Wood');band(.81,.09,'CentralSageWood' if h.id=='1415972768' else 'Wood')
    boards=max(1,round(length/.165))
    for j in range(boards):
     xx=(j+.5)*length/boards
     zz=delta*xx/length
     hh=ht+R(-.055,.065)*(1.75 if h.id=='1415972768' else 1.)
     if h.id=='1415972768':
      block(xx,0,zz+.04,length/boards*.83,.036,hh-.04,'CentralSageWood')
     else:face([vertex(xx+dx,-.051,zz+dz) for dx,dz in [(-.059,.06),(.059,.06),(.059,hh),(-.059,hh)]],mat)
    continue
   band(-.045 if d2front else (.065 if gate else -.08),ht+.045 if d2front else (ht-.08 if gate else ht+.08),'D2MatteWine' if code(h)==2753 and mat==tint and ht>1.3 else mat)
   if code(h)==2753 and mat==tint and ht>1.3:
    # Narrow standing ribs on the red metal street gate/frontage only.
    cadence=.105 if d2front else .16
    for k in range(max(1,round(length/cadence))):
     xx=(k+.5)*length/max(1,round(length/cadence))
     # Real folds are visible on both sides; a thick planar dark frame was misleading.
     for yy in (-w-.005,w+.005):
      block(xx,yy,delta*xx/length+.025,.020 if d2front else .034,.010 if d2front else .018,max(.1,ht-.075 if d2front else ht-.11),'D2MatteWine')
   if gate:
    for z in [.17,ht-.21]:
     if code(h)==2753:
      # Keep the seam but use shallow matching metal rather than a black frame.
      face([vertex(x,-.067,z+q) for x,q in [(0,0),(length,delta),(length,delta+.026),(0,.026)]],'D2MatteWine')
     else:face([vertex(x,-.067,z+q) for x,q in [(0,0),(length,delta),(length,delta+.065),(0,.065)]],'Charcoal')
    if i==1:block(.02,0,.07,.07,.135,ht-.07,'Charcoal')
  counts['fence_m']+=l
 for source_line in h.lines:
  for line in clipped_fence_lines(h,source_line):
   for a,b in zip(line.coords,list(line.coords)[1:]):
    front=min(a[1],b[1])<-h.d*.5-1.6
    pa,pb=h.point(*a),h.point(*b)
    if h.id=='1415972745':
     # Only the street-adjacent fence receives the observed light panels.
     isfront=any(q.distance(Point((pa[0]+pb[0])*.5,(pa[1]+pb[1])*.5))<14 for q,w,p in roads if p.get('osm_id')=='1415972714')
     strip(pa,pb,tall if isfront else 1.19,'CentralCreamMetal' if isfront else rear)
    else:
     nv,nf=len(vert),len(faces)
     strip(pa,pb,tall if front else 1.19,tint if front else rear)
     if h.id=='1415972717' and len(h.gates)==1 and max(abs(a[1]-h.gates[0][1]),abs(b[1]-h.gates[0][1]))<.02:
      del vert[nv:];del faces[nf:];del slots[nf:]
 for x,y in h.gates:
  if h.id=='1415972753':
   # Heal both synthetic 3.64m gaps at the actual cut endpoints.
   ends=[p for ln in h.lines for p in (ln.coords[0],ln.coords[-1])]
   aa=[p for p in ends if abs(p[0]-(x-1.82))<.002 and abs(p[1]-y)<.50]
   bb=[p for p in ends if abs(p[0]-(x+1.82))<.002 and abs(p[1]-y)<.50]
   assert len(aa)==len(bb)==1,(x,y,aa,bb)
   strip(h.point(*aa[0]),h.point(*bb[0]),tall,tint,False)
  else:
   nv,nf=len(vert),len(faces)
   strip(h.point(x-1.81,y),h.point(x+1.81,y),tall+.1,tint,True);counts['gates']+=1
   if h.id=='1415972717':
    assert len(h.gates)==1 and y<-h.d*.5-1.6
    del vert[nv:];del faces[nf:];del slots[nf:]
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
# Flight11 manual visible-detail pass: verified Street View September 2013.
# IDs and footprint dimensions stay tied to OSM. Hidden facades remain approximate.
def d2_window(x,y,z,w,h,panes=3,front=False):
 # Narrow weathered sash instead of identical thick four-square windows.
 block(x,y,z,w+.14,.105,h+.14,'Trim')
 panel(x,y-.056,z+.071,w,0,h,'D2Glass' if front else 'Glass')
 panel(x,y-.059,z+.075+h*.72,w,0,h*.27,'D2GlassTop' if front else 'SkyGlass')
 for i in range(1,panes):
  panel(x-w/2+w*i/panes,y-.064,z+.08,.042,0,h-.01,'Trim')
 panel(x,y-.064,z+.08+h*.72,w,0,.043,'Trim')
 block(x,y-.041,z-.024,w+.24,.19,.075,'Bone')
def d2_gable(A,D,level,ridge,wall,metals):
 # Two lengths represent visible contrasting roof materials, not measured sheet boundaries.
 for i,mat in enumerate(metals):
  x0=-A-.31+(2*A+.62)*i/len(metals)
  x1=-A-.31+(2*A+.62)*(i+1)/len(metals)
  v1,v2,v3,v4=[vertex(x,y,level) for x,y in [(x0,-D-.39),(x1,-D-.39),(x1,D+.39),(x0,D+.39)]]
  u1=vertex(x0,0,level+ridge);u2=vertex(x1,0,level+ridge)
  face([v1,v2,u2,u1],mat);face([u1,u2,v3,v4],mat)
  if i==0:face([v1,u1,v4],wall)
  if i==len(metals)-1:face([v2,v3,u2],wall)
 block(0,0,level+ridge-.035,2*A+.64,.13,.115,'Charcoal')
 for side in (-1,1):
  block(0,(D+.33)*side,level-.12,2*A+.68,.09,.13,'Onyx')
def d2_steps(x,y):
 # Simple timber steps and a narrow landing; no changes to path or terrain.
 for i in range(3):
  block(x,y-.34*i,-.47,1.19,.39,.70-.23*i,'OldWood')
def d2_house(h):
 base(h);A=h.a/2;D=h.d/2
 brick=h.id=='1415972753'
 wall='RedMasonry' if brick else 'Whitewash'
 level=3.04 if brick else 2.93
 ridge=2.23 if brick else 2.05
 block(0,0,-2.0,h.a,h.d,level+2,wall)
 if not brick:slots[-4]='D2Plaster' # block front face only
 block(0,0,-2.05,h.a+.065,h.d+.065,2.38,'Charcoal' if brick else 'Ivory')
 if not brick:slots[-4]='D2WhiteBase'
 d2_gable(A,D,level,ridge,wall,['Pewter','Slate'] if brick else ['Tin'])
 # Keep the existing rectangle; vary only visible front details. The six/sixth
 # partly occluded openings and exact widths are model estimates, not a survey.
 if brick:
  fronts=[(-8.67,1.14,1.28,2),(-5.65,1.33,1.34,3),(-2.51,1.39,1.28,3),
          (1.72,1.48,1.32,3),(5.32,1.48,1.38,3),(8.64,1.28,1.27,3)]
  for i,(x,w,ht,n) in enumerate(fronts):
   d2_window(x,-D,1.08+(.06 if i in (0,3) else 0),w,ht,n,True)
   # Pale brick jambs and lintels, with separated mortar courses.
   for sign in (-1,1):
    for k in range(15):
     panel(x+sign*(w*.5+.115),-D-.019,1.0+k*.098,.145,0,.073,'Ivory')
   for k in range(max(4,round(w/.19))):
    panel(x-w*.5+.1+k*.188,-D-.019,2.56,.158,0,.082,'Ivory')
  for x in [-7.15,-3.95,.05,3.54,7.02]:
   # Small white diamond masonry motif. Keep actual brick joints visible.
   for k in range(-4,5):
    ww=(4-abs(k))*.144
    for sign in (-1,1):
     if ww==0 and sign==1:continue # no coincident duplicate at tip
     panel(x+sign*ww,-D-.024,1.75+k*.098,.18,0,.078,'D2BrickWhite')
   panel(x,-D-.024,1.75,.15,0,.078,'D2BrickWhite')
  for k in range(19):
   panel(-A+.72+k*(2*A-1.44)/18,-D-.018,level-.34,.17,0,.077,'Ivory')
 else:
  # Pale rendered facade and varied two/three-leaf windows visible in R02.
  fronts=[(-8.61,1.61,1.37,3),(-5.48,1.04,1.31,2),(-1.64,.94,1.38,2),
          (2.24,1.54,1.32,3),(5.96,1.30,1.36,3),(8.78,1.15,1.25,2)]
  for i,(x,w,ht,n) in enumerate(fronts):d2_window(x,-D,.99+(.07 if i in (1,4) else 0),w,ht,n,True)
  block(.62,.54,level+ridge-.26,.63,.61,.64,'Brick')
 # Back wall and end wall are hidden in the saved street panoramas; retain
 # simple conventional openings rather than assert exact rear appearance.
 basis(h.x,h.y,h.floor,h.angle+math.pi)
 for x in [-8.7,-5.5,-2.2,1.9,5.3,8.5]:d2_window(x,-D,1.02,1.19,1.30,2)
 for side in [-1,1]:
  basis(h.x,h.y,h.floor,h.angle+side*math.pi/2)
  for x in [-D*.38,D*.44]:d2_window(x,-A,.99,1.12,1.31,2)
  d2_window(0,-A-.018,level+.27,.49,.59,2)
 # Two narrow attached entrances. The front-west neighbor entrance is clearly
 # blue-green glazed, with a red shallow lean-to and vertical slats.
 base(h)
 for side in (-1,1):
  ax=side*(A+1.19); y0=-D+1.58
  if not brick and side==-1:
   block(ax,y0,-1.55,2.44,2.76,3.91,'Aqua')
   roof(ax,y0,2.39,2.76,3.05,.40,'Pewter','Aqua')
   d2_window(ax-.57,y0-1.39,.94,.93,1.27,3)
   door(ax+.57,y0-1.40,.17,'Panel')
   for xx in np.linspace(ax-1.0,ax+.96,10):
    block(float(xx),y0-1.405,.16,.042,.065,.66,'Trim')
   # Shallow awning along facade, with three independent thin supports.
   xx0=ax-.04; yy=y0-1.67
   a,b,c,d=[vertex(xx0+x,yy+y,z) for x,y,z in [(-1.27,-.55,2.18),(1.27,-.55,2.18),(1.27,.28,2.39),(-1.27,.28,2.39)]]
   face([a,b,c,d],'Oxide')
   for x in [xx0-1.17,xx0+1.17]:block(x,yy-.44,-.16,.045,.045,2.35,'PickBlue')
   d2_steps(ax+.48,yy-.36)
  else:
   tint='RedMasonry' if brick and side==1 else ('OldWood' if brick else 'Aqua')
   block(ax,y0,-1.57,2.38,2.68,3.79,tint)
   roof(ax,y0,2.25,2.67,2.99,.42,'Pewter',tint)
   door(ax-.43,y0-1.35,.17,'Wood' if brick else 'Panel')
   d2_window(ax+.60,y0-1.35,.96,.68,1.03,2)
   d2_steps(ax-.43,y0-1.81)
# Replacement is limited to these two OSM IDs. Consume the same original RNG
# sequence first and discard only their generated geometry; other houses stay stable.
_d2_house_before=house
def house(h):
 if h.id not in ('1415972753','1415972754'):
  return _d2_house_before(h)
 nv,nf,ns=len(vert),len(faces),len(slots)
 _d2_house_before(h)
 del vert[nv:];del faces[nf:];del slots[ns:]
 d2_house(h)

exec(compile(Path(__file__).with_name('druzhby_rest_overrides.py').read_text(encoding='utf-8'), 'druzhby_rest_overrides.py','exec'), globals())
from molodezhnaya_review import install as _install_molodezhnaya
_install_molodezhnaya(globals())
exec(compile(Path(__file__).with_name('church_overrides.py').read_text(encoding='utf-8-sig'),'church_overrides.py','exec'),globals())
from river_club_review import install as _install_river_club
_install_river_club(globals())
from river_club_next_review import install as _install_river_club_next
_install_river_club_next(globals())
colors.update(VLMPaving2024='aaa9a4',VLMStela2024='c4c6c6')
mats.update({k:[(int(colors[k][i:i+2],16)/255)**2.2 for i in (0,2,4)] for k in ('VLMPaving2024','VLMStela2024')})
exec(compile(Path(__file__).with_name('village_landmarks_overrides.py').read_text(encoding='utf-8-sig'),'village_landmarks_overrides.py','exec'),globals())
from village_outskirts_review import install as _install_village_outskirts
_install_village_outskirts(globals())

# Scoped 2013 frontage + imagery visibility review. Keep parcel lines, roads,
# trees, gates, paths and house footprints untouched. Do not invent rear props.
_f2751_extras_before=extras
def extras(h):
 if h.id not in ('1415972751','241'):return _f2751_extras_before(h)
 from copy import copy
 lens=(len(vert),len(faces),len(slots));state0=random.getstate();c0=counts.copy()
 _f2751_extras_before(h);state1=random.getstate()
 del vert[lens[0]:];del faces[lens[1]:];del slots[lens[2]:]
 counts.clear();counts.update(c0);random.setstate(state0)
 other=copy(h)
 # 2751: generated 'rear' props mistakenly sit in visible street-facing garden.
 # Neither distinct roofs nor raised beds confirmed; do not obstruct facade.
 # Keep all hypothetical objects on opposite side if future data supplies them.
 if h.id=='1415972751':
  other.sheds=[v for v in h.sheds if v[1]<=h.d*.5]
  other.beds=[v for v in h.beds if v[1]<=h.d*.5]
 if h.id=='241':
  # Imagery shows broad bare earth/low ground cover, not raised crop rows.
  # Keep the separate original shed and make no new terrain/land-ownership claims.
  other.beds=[]
 try:return _f2751_extras_before(other)
 finally:random.setstate(state1)

# Scope material aliases to the confirmed street-facing wall/end only.
_mv_old_house=house
def house(h):
 start=len(faces)
 _mv_old_house(h)
 if h.id not in ('1415972758','1415972760','1415972742','1415972746','1415972750','1415972740'):return
 c,si=math.cos(h.angle),math.sin(h.angle)
 axis=0 if h.id=='1415972742' else 1
 target=-(h.a if axis==0 else h.d)/2
 for i in range(start,len(faces)):
  mat=slots[i]
  brick=h.id in ('1415972758','1415972760','1415972742')
  if brick and mat not in ('RedMasonry','DR4PaleBrick','MR3WarmBrick','MR3PaleBrick'):continue
  if not brick and mat!='Whitewash':continue
  vv=[vert[k] for k in faces[i]]
  xy=[((x-h.x)*c+(y-h.y)*si,-(x-h.x)*si+(y-h.y)*c) for x,y,z in vv]
  zz=[v[2] for v in vv]
  if max(abs(x[axis]-target) for x in xy)>=.23 or max(zz)-min(zz)<=.03:continue
  # Only full-bodied plaster frontage, not lintels, gables or rear walls.
  if not brick and (max(zz)-min(zz)<2 or max(x[1-axis] for x in xy)-min(x[1-axis] for x in xy)<h.a*.3):continue
  alias=('MVBrick_' if brick else 'MVPlaster_')+mat
  mats[alias]=mats[mat];colors[alias]=colors[mat];slots[i]=alias

# MS304: the synthetic bed is on a visibly open curved dirt track, and the
# invented standalone shed on visibly open field. Rectangular vegetation beds
# and shed omitted, no exact boundary or road correction asserted.
_ms304_old_extras=extras
def extras(h):
 if h.id!='304':return _ms304_old_extras(h)
 lens=(len(vert),len(faces),len(slots));state0=random.getstate();c0=counts.copy()
 _ms304_old_extras(h);state1=random.getstate()
 del vert[lens[0]:];del faces[lens[1]:];del slots[lens[2]:]
 counts.clear();counts.update(c0);random.setstate(state1)

# Visible source-confirmed *front* roof slopes only. No mass/shape change.
_rfr_tints={'RFRRoof_Weathered2746':'55534a','RFRRoof_Modern2746':'4a5b63',
            'RFRRoof_Weathered2756':'64614e','RFRRoof_Modern2756':'743941',
            'RFRRoof_Weathered2758':'686149','RFRRoof_Weathered2759':'545549',
            'RFRRoof_Weathered2740':'5c5547'}
_rfr_old_house=house
def house(h):
 start=len(faces)
 _rfr_old_house(h)
 if h.id not in ('1415972746','1415972756','1415972758','1415972759','1415972740'):return
 c,si=math.cos(h.angle),math.sin(h.angle);D=h.d*.5;num=code(h)
 candidates={2746:('Stone','Slate'),2756:('Stone','Tile'),2758:('Stone',),2759:('Stone',),2740:('Slate','Pewter')}[num]
 for i in range(start,len(faces)):
  if slots[i] not in candidates or len(faces[i])!=4:continue
  vv=[vert[k] for k in faces[i]]
  xx=[(x-h.x)*c+(y-h.y)*si for x,y,z in vv]
  yy=[-(x-h.x)*si+(y-h.y)*c for x,y,z in vv]
  zz=[z-h.floor for x,y,z in vv]
  if max(xx)-min(xx)<h.a*.4 or min(yy)>-D-.25 or abs(max(yy))>.025 or max(zz)-min(zz)<.6 or min(zz)<2.7:continue
  modern=num in (2746,2756) and sum(xx)>0
  alias='RFRRoof_'+('Modern' if modern else 'Weathered')+str(num)
  if alias not in mats:
   value=_rfr_tints[alias];colors[alias]=value;mats[alias]=[(int(value[k:k+2],16)/255)**2.2 for k in [0,2,4]]
  slots[i]=alias
# Exact visible historical outbuilding materials, no geometry or footprint.
_ob_tints={'OBBoard_Shed2747':'9a9b96','OBRoof_Shed2747':'56534b',
           'OBBoard_Gable2742':'777571','OBBoard_Porch2742':'52778c'}
_ob_old_house=house
def house(h):
 start=len(faces);_ob_old_house(h)
 if h.id not in ('1415972747','1415972742'):return
 c,si=math.cos(h.angle),math.sin(h.angle);A=h.a*.5;D=h.d*.5;found=[]
 for i in range(start,len(faces)):
  mat=slots[i]
  if mat not in ('OldWood','Stone','PickBlue'):continue
  q=[vert[k] for k in faces[i]]
  x=[(wx-h.x)*c+(wy-h.y)*si for wx,wy,wz in q]
  y=[-(wx-h.x)*si+(wy-h.y)*c for wx,wy,wz in q]
  z=[wz-h.floor for wx,wy,wz in q];alias=None
  def same(actual,target):return abs(actual-target)<.003
  if h.id=='1415972747' and len(q)==4:
   if mat=='OldWood' and same(min(x),A-.03) and same(max(x),A+3.13) and all(same(v,-D-.005) for v in y) and same(min(z),-1.58) and same(max(z),2.10):alias='OBBoard_Shed2747'
   if mat=='Stone' and same(min(x),A-.17) and same(max(x),A+3.27) and same(min(y),-D-.12) and same(max(y),-D+3.04) and same(min(z),2.08) and same(max(z),2.36):alias='OBRoof_Shed2747'
  if h.id=='1415972742':
   if mat=='OldWood' and len(q)==3 and all(same(v,-A-.36) for v in x) and same(min(y),-D-.34) and same(max(y),D+.34) and same(min(z),2.98):alias='OBBoard_Gable2742'
   if mat=='PickBlue' and len(q)==4 and all(same(v,-A-1.34) for v in x) and same(min(y),D*.72-1.05) and same(max(y),D*.72+1.05) and same(min(z),-1.5) and same(max(z),2.41):alias='OBBoard_Porch2742'
  if alias:
   value=_ob_tints[alias];colors[alias]=value;mats[alias]=[(int(value[k:k+2],16)/255)**2.2 for k in [0,2,4]];slots[i]=alias;found.append(alias)
 assert len(found)==2 and len(set(found))==2,(h.id,found)
# Two high-visibility extra street objects, re-author geometry
# against current layout, never import an older whole scene/module.
_ast_prev_house=house
def house(h):
 if h.id not in ('1415972717','1415972769'):return _ast_prev_house(h)
 nv,nf=len(vert),len(faces)
 _ast_prev_house(h)
 # Preserve original random draw sequence, counters, all previous wrappers.
 del vert[nv:];del faces[nf:];del slots[nf:]
 base(h)
 A,D=h.a*.5,h.d*.5
 if h.id=='1415972717':
  # Verified one-storey low gable, front local -Y. Two green centre
  # doors and two larger grilled windows, not a generic residence.
  L=3.0
  block(0,0,-2,h.a,h.d,L+2,'DR2Plaster')
  block(0,0,-2.16,h.a+.10,h.d+.10,2.4,'Charcoal')
  roof(0,0,L,h.a+.45,h.d+.48,2.05,'Slate','DR2Plaster')
  yy=-D-.04
  def green_frame(x,z,w,t):
   block(x,yy,z,w+.14,.12,t+.14,'Panel')
   panel(x,yy-.071,z+.07,w,0,t,'Glass')
   panel(x,yy-.075,z+.07+t*.5,w,0,t*.50,'SkyGlass')
   panel(x,yy-.087,z+.055,.07,0,t+.03,'Trim')
   panel(x,yy-.09,z+.07+t*.50,w,0,.06,'Trim')
   for j in range(7):
    xx=x-w*.46+j*w*.14
    panel(xx,yy-.095,z+.09,.018,0,t-.04,'Pewter')
  green_frame(-A*.57,.53,2.63,1.66);green_frame(A*.57,.53,2.63,1.66)
  for xx in (-.62,.62):
   block(xx,yy,.23,1.0,.13,2.0,'Panel')
   panel(xx,yy-.08,.29,.88,0,1.85,'Fir')
   block(xx+.30,yy-.15,1.13,.09,.08,.04,'Tin')
  block(0,-D-.46,-.15,3.05,.86,.37,'Stone')
 else:
  # Source camera views local +X gable. Two stories and attic,
  # beige masonry, low gray semi-hip. Hidden side openings not invented.
  L=5.8;ridge=2.12
  block(0,0,-2,h.a,h.d,L+2,'LightBrick')
  block(0,0,-2.16,h.a+.12,h.d+.12,2.59,'Charcoal')
  y=D+.28;x=A+.28
  p,q,r,s=[vertex(xx,yy,L) for xx,yy in ((-x,-y),(x,-y),(x,y),(-x,y))]
  u,v=vertex(-x+.70,0,L+ridge),vertex(x-.70,0,L+ridge)
  qa,ra=vertex(x,-y*.29,L+ridge*.71),vertex(x,y*.29,L+ridge*.71)
  pa,sa=vertex(-x,-y*.29,L+ridge*.71),vertex(-x,y*.29,L+ridge*.71)
  face([p,q,qa,v,u,pa],'Zinc');face([u,v,ra,r,s,sa],'Zinc')
  face([qa,ra,v],'Zinc');face([pa,u,sa],'Zinc')
  face([q,r,ra,qa],'LightBrick');face([p,pa,sa,s],'LightBrick')
  block(0,0,2.94,h.a+.041,h.d+.041,.055,'Ivory')
  basis(h.x,h.y,h.floor,h.angle+math.pi/2)
  for z in (.95,3.62):
   for xx in (-D*.41,D*.41):window(xx,-A,z,1.39,1.43)
  window(0,-A-.29,L+.35,1.24,.94)
# Historic House026: source pZpF4hPBrYMEO0eKcqJlGw (September 2013).
# Only the already-modelled annex is moved, not the mapped main house.
_m26_prev=house
def house(h):
 nf,nv=len(faces),len(vert);_m26_prev(h)
 if h.id!='1415972742':return
 A,D=h.a*.5,h.d*.5;theta=h.angle-math.pi/2
 assert abs(A-11.619893947586363)<.002 and abs(D-5.524265764816998)<.002
 assert len(faces)-nf==225 and len(vert)-nv==518
 oldslots=['PickBlue','OBBoard_Porch2742','PickBlue','PickBlue','PickBlue','Pewter','Pewter','PickBlue','PickBlue']+['Pale']*5+['Glass','SkyGlass','Pale','Pale']+['Bone']*5
 assert slots[-23:]==oldslots
 affected=set(k for f in faces[-23:] for k in f)
 assert affected==set(range(nv+472,nv+518))
 assert not any(k in affected for f in faces[nf:-23] for k in f)
 # The measured historic frontage shows blue addition wholly on left and
 # recessed (originally placed within front wall silhouette). Approximate
 # pose, keep real mapped main footprint and existing annex dimensions.
 dx=-D-.86+D*.72;dy=1.68 # old center (-.72D,-A-.66) -> (-D-.86,-A+1.02)
 from shapely import affinity as _m26_aff
 x,y=-D-.86,-A+1.02
 q=h.world(_m26_aff.rotate(box(x-1.19,y-.845,x+1.19,y+.845),-math.pi/2,(0,0),use_radians=True))
 assert h.lot.covers(q) and min(q.distance(k.s) for k in homes if k is not h)>18
 assert min(q.distance(r)-w/2 for r,w,p in roads)>13
 assert min(q.distance(h.world(line)) for line in h.lines)>5
 c,si=math.cos(theta),math.sin(theta)
 for k in affected:
  wx,wy,wz=vert[k];vert[k]=[round(wx+dx*c-dy*si,3),round(wy+dx*si+dy*c,3),wz]
 # Source clearly shows one closed same-board hatch, centered at lower gable.
 # No glass, hinges, hidden opening, invented trim or changes to main window.
 basis(h.x,h.y,h.floor,theta)
 block(0,-A-.398,3.04,.80,.028,.85,'OBBoard_Gable2742')
 base(h)
begin()
for item in homes:house(item)
village_memorial()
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
  dish(A*.93 if code(item)==2756 else -A*.61,-D-.34,3.01)
  if code(item)==2753:dish(-A*.42,-D-.34,3.12);dish(A*.86,-D-.34,3.0)
 if code(item)==2757:
  dish(.78*A,-D-.34,2.67);dish(.93*A,-D-.34,2.67)
 if code(item)==2753:
  # Small roof-mounted curved/ring aerial seen in the westward panorama.
  rod((-1.4,0,5.18),(-1.4,0,6.00),.020,'Onyx',5)
  ringpts=[(-1.40+.16*math.cos(a),0,6.08+.22*math.sin(a)) for a in np.linspace(0,math.pi*2,9)]
  for a,b in zip(ringpts,ringpts[1:]):rod(a,b,.012,'Onyx',4)
 elif code(item)==2754:
  rod((4.8,0,4.87),(4.8,0,5.87),.018,'Onyx',5)
  for z,w in [(5.66,.47),(5.80,.32)]:block(4.8,0,z,w,.018,.024,'Onyx')
 else:
  z=6.18;block(A*.16,0,4,.038,.038,3.6,'Onyx')
  for k in range(3):block(A*.16,0,z+1.04+k*.13,1.3-k*.22,.027,.034,'Onyx')
 if code(item)==2753:
  for xx in [A-.35,A+1.61]:
   block(xx,-1.69,2.4,.51,.48,3.58,'D2BrickChimney')
   block(xx,-1.69,5.97,.59,.56,.14,'Onyx')
  # The eastern gate's small gabled timber enclosure runs back into the yard.
  # Build a restrained low shed roof oriented perpendicular to the street.
  x,y=item.point(9.78,-10.65);basis(x,y,pt_height((x,y)),item.angle+math.pi/2)
  roof(0,0,1.99,4.76,3.53,.55,'Pewter','D2MatteWine')
  for side in (-1,1):
   block(0,side*1.63,-.18,4.38,.08,2.17,'Wood')
   for k in range(1,7):block(0,side*1.682,k*.30,4.41,.03,.022,'Rust')
  for sy in [-1.63,1.63]:
   block(-2.2,sy,-.18,.08,.105,2.17,'Rust')
  # Modest mailbox on the street panel, not oversized.
  x,y=item.point(7.84,-13.08);basis(x,y,pt_height((x,y)),item.angle)
  block(0,-.03,.96,.25,.10,.26,'Zinc')
  block(0,-.092,1.14,.176,.027,.023,'Onyx')
  for sx in [-5.7,-3.65]:
   drum(sx,-1.34,[(-.23,.093),(.43,.093)],'Rust',8)
   drum(sx,-1.34,[(.43,.094),(.49,.083)],'Marigold',8)
 if code(item) in [2749,2752,2754,2739,2747]:
  x,y=item.point(-A*.42 if code(item)==2752 else 0,-16.2 if code(item)==2754 else -19.48)
  basis(x,y,pt_height((x,y)),item.angle)
  if code(item)==2752:
   for xx in [-.64,.64]:block(xx,0,-.23,.09,.26,.62,'DR2GreyTimber')
   block(0,0,.39,1.66,.35,.065,'DR2GreyTimber')
   for xx in [-.64,.64]:block(xx,.17,.39,.07,.07,.32,'DR2GreyTimber')
   for z in [.57,.69]:block(0,.17,z,1.66,.045,.072,'DR2GreyTimber')
  else:
   for xx in [-.77,.77]:block(xx,0,-.23,.105,.315,.68,'Onyx')
   for z in [.44,.73,.92]:block(0,.12 if z>.6 else 0,z,2.04,.082 if z>.6 else .42,.079,'Sage' if code(item)==2754 else 'OldWood')
# Geometric blue garden railing and flowering border beside the first gate.
x0,y0=-208.0,242.0
basis(x0,y0,pt_height((x0,y0)),.252)
rail(0,0,6.52,.62,'PickBlue')
for dx in [0,6.52]:
 basis(x0+dx*.969,y0+dx*.249,pt_height((x0+dx*.969,y0+dx*.249)),1.823)
 rail(0,0,3.47,.62,'PickBlue')
flower_scene_rows=[]
for x,y in [(-208,242),(-165,253),(-141,258),(-126,142),(-73,157),(-28,169),(-86,36)]:
 for j in range(93):
  a=x+R(.28,6.04);b=y+(a-x)*.26+R(.2,2.7);flower_z=pt_height((a,b));flower_angle=R(0,6);basis(a,b,flower_z,flower_angle)
  ht=R(.3,1.08);leafmat=C(['Greens','LeafMid','LeafGreen'])
  flowermat=C(['Marigold','Pink','Trim','Pink','LeafSun'])
  if x in (-208,-165) and not (x==-208 and j%5==0):
   flower_type='Dandelion' if flowermat in ('Marigold','LeafSun') else 'Periwinkle'
   flower_old_h=ht*(.66+.18*math.sin(j*2.35)) if x==-208 else ht
   flower_scene_rows.append(dict(bed=[x,y],j=j,source_xyz=[a,b,flower_z],source_yaw=-math.degrees(flower_angle),source_height_m=flower_old_h,source_color=flowermat,variant=flower_type))
   continue
  if x==-208:
   # R02 first bed: thin stems and small dispersed petals, never giant conical flowers.
   ht*=.66+.18*math.sin(j*2.35)
   lean=.08*math.sin(j*2.1)
   rod((0,0,0),(lean,.024,ht),.012,'Greens',4)
   for zz,sign in [(ht*.27,-1),(ht*.52,1),(ht*.71,-1)]:
    xx=lean*zz/max(ht,.01)
    face([vertex(xx,0,zz-.025),vertex(xx+sign*.085,.042,zz+.069),
          vertex(xx+sign*.13,0,zz+.042),vertex(xx+sign*.054,-.031,zz+.009)],leafmat)
   rad=.039+.013*(j%3)
   if j%5!=0:
    for k in range(5):
     th=k*2*math.pi/5
     dx,dy=math.cos(th)*rad,math.sin(th)*rad
     face([vertex(lean,.024,ht),vertex(lean+dx*.7-dy*.31,.024+dy*.7+dx*.31,ht+.024),
           vertex(lean+dx*1.45,.024+dy*1.45,ht+.033),
           vertex(lean+dx*.7+dy*.31,.024+dy*.7-dx*.31,ht+.012)],flowermat)
    drum(lean,.024,[(ht,.020),(ht+.021,.017)],'Marigold',5)
  else:
   drum(0,0,[(0,.042),(ht*.62,.18),(ht,.074)],leafmat,5)
   drum(0,0,[(ht-.02,.13),(ht+.11,.045)],flowermat,5)
# Wooden poles with concrete footings, lamps and span-by-span sag.
support=[]
druzhby_pole_refined=[]
mats['DruzhbyPoleWood']=[.72,.68,.60]
mats['CentralPoleWood']=[.65,.60,.53]
local_pole_refined=[]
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
  # R06/R08 only: match exact existing positions and preserve all RNG/tips.
  molo_concrete=i==2 and abs(x+131.04506477875017)<.002 and abs(y-143.38058420376575)<.002
  central_wood=i==10 and abs(x-169.63184427533255)<.002 and abs(y-126.35818188402294)<.002
  # R01/R02: one weathered wooden cylindrical pole between burgundy gate and blue flowerbed.
  # Exact existing support coordinate/height; keep RNG draws and all subsequent wire tip code identical.
  if i==1 and abs(x+209.448972081092)<.002 and abs(y-242.043637118408)<.002:
   druzhby_pole_refined.append((x,y,z,theta,ht))
   drum(0,0,[(-.38,.14),(.48,.135),(ht,.088)],'DruzhbyPoleWood',20)
   # Short exposed concrete splice at the foot, not the original 1.82 m exposed rectangular block.
   block(.085,0,-.30,.155,.19,.87,'Bone')
   for bandz in (.51,.88):
    r0=.135 if bandz<=.48 else .135-(.135-.088)*(bandz-.48)/(ht-.48)
    drum(0,0,[(bandz,r0+.002),(bandz+.028,r0+.002)],'Onyx',16)
  elif central_wood:
   # Visible R08 support is a thin aged round timber pole, no streetlamp.
   local_pole_refined.append(dict(view='R08',x=x,y=y,z=z,theta=theta,height=ht,index=i))
   drum(0,0,[(-.38,.11),(.92,.106),(ht,.088)],'CentralPoleWood',20)
   # Short pale splice and two dark ties; dimensions estimated, not survey.
   block(.065,0,-.30,.135,.18,1.22,'Bone')
   for bandz in (.40,.86):
    rad=.11-(.11-.106)*(bandz+.38)/1.30
    drum(0,0,[(bandz,rad+.003),(bandz+.027,rad+.003)],'Onyx',16)
  elif molo_concrete:
   # Real R06 pale single concrete support with two short dark crossarms, no lamp.
   local_pole_refined.append(dict(view='R06',x=x,y=y,z=z,theta=theta,height=ht,index=i))
   drum(0,0,[(-.38,.14),(ht,.088)],'Bone',8)
   # Arms at existing upper/lower insulator bracket levels; tips remain exactly old.
   for hh in (ht-.22,ht-1.02):
    block(0,0,hh-.04,.063,.76,.072,'Onyx')
  else:
   drum(0,0,[(-.38,.14),(ht,.088)],'Pole' if i%3 else 'Wood',8)
   block(.1,0,-.3,.21,.23,2.12,'Bone')
  if i%4==0:rod((1.87,.05,-.2),(0,0,ht-1.42),.095,'Pole')
  if i%2==0 and not (central_wood or molo_concrete):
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
assert len(druzhby_pole_refined)==1,druzhby_pole_refined
(O/'druzhby_pole_pose.json').write_text(json.dumps(druzhby_pole_refined))
assert sorted(p['view'] for p in local_pole_refined)==['R06','R08'],local_pole_refined
(O/'local_pole_refined_pose.json').write_text(json.dumps(local_pole_refined,indent=2))
counts['poles']=len(support)
basis(-194,235,pt_height((-194,235)))
drum(0,0,[(-.25,.84),(.41,.84)],'Pole',16);drum(0,0,[(.41,.91),(.52,.91)],'Stone',16)
exec(compile(Path(__file__).with_name('village_landmarks_next.py').read_text(encoding='utf-8-sig'),'village_landmarks_next.py','exec'),globals())
village_bus_stop()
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
 revised=central_plant(x,y,size,kind)
 if revised is None:return
 size,kind=revised
 
 # Only the first visible front garden; avoid overgrowing the low fence in R02.
 # Preserve every instance and yaw draw; the silhouette becomes finer.
 if -212<x<-197 and 237<y<251 and kind>=6:
  size=min(size*.52,.83)
 if -211<x<-190 and 235<y<253 and kind<6:
  size=min(size,6.05)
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
from molodezhnaya_review import install_trees as _molodezhnaya_trees
_molodezhnaya_trees(globals())
# Recognisable breaks in the tree line, the well birch and the thickets along the central descent.
for x,y,H in [(-193,234,10),(-207,251,7),(-157,143,6),(-73,153,9),(-52,168,9),(-34,269,10),(-86,284,9),(-112,285,8),(-105,298,8),(-119,94,8),(180,116,11),(321,174,10)]:
 if not keepout.contains(Point(x,y)):
  plant(x,y,min(H,6.05) if (x,y)==(-207,251) else H,2 if (x,y)==(-207,251) else 0)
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
# R09/R10: continuous tall, uneven roadside growth in place of low clipped lumps.
# Preserve road clearance and never insert plants on mapped building outlines.
central_rng=random.Random(49817)
central_buildings=unary_union([k.s.buffer(.8) for k in homes])
for ix in range(76):
 x=central_rng.uniform(56,112);y=central_rng.uniform(81,95)
 pt=Point(x,y)
 if central_buildings.contains(pt) or any(q.distance(pt)<w*.5+1.3 for q,w,p in roads):continue
 if ix%5==0:plant(x,y,central_rng.uniform(4.0,6.4),C([2,4,5]))
 else:plant(x,y,central_rng.uniform(1.35,2.4),C([6,7]))
counts.update(dict(lots=len(lotlist),buildings=len(homes),estimated_added=len(homes)-388))
print(counts)
from regional_landscape11 import regional_trees
regional_trees(groves,forest,water,fields)
def write():
 assert len(flower_scene_rows)==167, len(flower_scene_rows)
 (O/'flower_scene_roots.json').write_text(json.dumps(flower_scene_rows,separators=(',',':')))
 (O/'geometry_manifest.json').write_text(json.dumps(dict(materials=mats,meshes=specs,counts=counts,groves=groves),separators=(',',':')))
write()




