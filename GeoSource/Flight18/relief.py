from data import *
from scipy.ndimage import distance_transform_edt, gaussian_filter
from shapely import contains_xy
from parcels import homes
from central_reference11 import CENTRAL_DRIVEWAY,CENTRAL_GRAVEL_APRON,DRUZHBY_OSM_ID,CENTRAL_OSM_ID,segments,field_east,build_dirt_replacement
M=json.loads((O/'geometry_manifest.json').read_text())
M['meshes']=[m for m in M['meshes'] if m['category'] not in ['terrain','road','water']]
def save(name,cat,v,f,slots):
 (O/(name+'.mesh.json')).write_text(json.dumps(dict(v=v,f=f,m=slots),separators=(',',':')))
 M['meshes'].append(dict(name=name,category=cat))
def mask(shape,mode='roads'):
 im=Image.new('L',(3001,3001),0)
 d=ImageDraw.Draw(im)
 def points(seq):return [(round(1500+x*2),round(1500-y*2)) for x,y in seq]
 if mode=='roads':
  for s,w,p in visible_roads:d.line(points(s.coords),255,width=max(1,round(w*2)),joint='curve')
 else:
  for s in shape:
   d.polygon(points(s.exterior.coords),255)
 return np.asarray(im)>0
def distmap(m):return distance_transform_edt(~m).astype('f')*.5
# Reduce the ditch depth at driveways and stop it at pads and junctions.
r=distmap(mask([]))
m=mask([h.s.buffer(.7) for h in homes]+[p.buffer(w+1.3) for h in homes for p,w in h.paths]+[CENTRAL_DRIVEWAY.buffer(1.7),CENTRAL_GRAVEL_APRON.buffer(2.8)],'poly')
z=-.31*np.exp(-((r-1.92)/.91)**2)*np.minimum(1,distmap(m)/2)
z+=np.clip(gaussian_filter(np.random.default_rng(2027).normal(0,.27,z.shape).astype('f'),2.3),-.07,.07)*np.clip(r/4,0,1)
z[:,0:22]=0;z[:,-22:]=0;z[0:22,:]=0;z[-22:,:]=0
# Subtle bank below the lip of each pond. Broad river profile retained from the height data.
wm=mask(water,'poly')
z-=np.minimum(1,distmap(~wm)/4)*.36
def relief(x,y):
 pix=np.clip(np.rint(1500+x*2).astype(int),0,3000)
 row=np.clip(np.rint(1500-y*2).astype(int),0,3000)
 return height(x,y)+z[row,pix]*np.clip((750-np.maximum(np.abs(x),np.abs(y)))/15,0,1)
def axis(sign,edge):
 a=np.r_[np.arange(0,edge*8),np.arange(edge*8,504,4),504]*750/504
 return a*sign
for i in [-1,1]:
 for j in [-1,1]:
  xs=axis(i,24 if i<0 else 31);ys=axis(j,34 if j>0 else 23)
  x,y=np.meshgrid(np.sort(xs),np.sort(ys)[::-1])
  zv=relief(x,y)
  v=np.stack([x,y,zv],axis=2).reshape(-1,3)
  a=np.arange(x.size).reshape(x.shape)[:-1,:-1].ravel()
  f=np.stack([a,a+len(xs)+1,a+1,a,a+len(xs),a+len(xs)+1],axis=1).reshape(-1,3)
  print('Terrain',i,j,x.shape,len(f))
  save('Relief10_'+str(int(i>0))+str(int(j>0)),'terrain',v.round(4).tolist(),f.tolist(),['Hedge']*len(f))
# Water uses the per-pond low shore, with a continuous surface at the edge.
v=[];f=[]
for s in water:
 if s.area>11000 or not s.intersects(box(-400,-550,400,530)):continue
 c=np.array(s.exterior.coords[:-1])
 if not s.contains(s.centroid):continue
 center=s.centroid.coords[0];hc=pt_height(center)
 idx=len(v);v.append([*center,hc-.10])
 for x,y in c:v.append([x,y,pt_height((x,y))+.08])
 for i in range(len(c)):
  a=idx+1+i;b=idx+1+(i+1)%len(c)
  f.append([idx,a,b] if s.exterior.is_ccw else [idx,b,a])
M['materials'].update(Pond=[.017,.061,.071],OldPavement=[.218,.195,.16],Chalk=[.55,.50,.40],Bank=[.122,.096,.065],Tarmac=[.125,.117,.11])
save('Ponds10','water',v,f,['Pond']*len(f))
# Cracked minor roads and the faded centre stripe.
v=[];f=[];m=[]
def roadsegment(q,width,mat,delta,offset=0):
 pts=np.array(q.coords)
 for a,b in zip(pts,pts[1:]):
  length=np.linalg.norm(b-a)
  if length<.1:continue
  t=(b-a)/length;n=np.array([-t[1],t[0]])
  points=np.linspace(a,b,int(length/1.1)+2)
  runs=points[:,None,:]+n[None,None,:]*(np.array([-width/2,0,width/2])+offset)[None,:,None]
  zv=height(runs[:,:,0],runs[:,:,1])+delta+np.array([-.019,0,-.019])
  start=len(v);v.extend(np.dstack((runs,zv)).reshape(-1,3).round(5).tolist())
  for i in range(len(points)-1):
   for j in [0,1]:
    u=start+i*3+j;f.extend([[u,u+3,u+1],[u+1,u+3,u+4]]);m.extend([mat,mat])
for s,w,p in visible_roads:
 if p.get('name')=='Центральная улица':
  roadsegment(s,6.21,'Tarmac',.215)
  # R08--R10 (Sept 2013): no visible painted centreline in the populated segment.
  # Preserve older outside segments; do not make a claim about present-day markings.
  for part in segments(s.difference(box(-234,-40,378,185))):
   roadsegment(part,.117,'Chalk',.247)
 if p.get('highway')=='residential' and s.intersects(box(-229,233,54,312)):
  for part in segments(s.intersection(box(-226,200,90,345))):
   roadsegment(part,5.63,'Bank',.078)
   roadsegment(part,5.02,'OldPavement',.228)
 if p.get('highway')=='lane':
  roadsegment(s,4.25,'Bank',.064)
  roadsegment(s,3.8,'OldPavement',.16)
# Local dirt entry and gravel shoulder are visual estimates, not new mapped road links.
roadsegment(CENTRAL_DRIVEWAY,2.7,'Mud',.085)
roadsegment(CENTRAL_DRIVEWAY,.58,'Bank',.102,-.83)
roadsegment(CENTRAL_DRIVEWAY,.62,'Bank',.102,.83)
roadsegment(CENTRAL_GRAVEL_APRON,4.4,'Dust',.108)
# The shared whole dirt mesh is replaced in Flight11 only. All other source geometry is retained.
M['materials'].update(BaseDirt11=[.33/1.29,.27/1.29,.19/1.29],WheelTrack11=[.139,.110,.074],Mud=[.087,.069,.049],Dust=[.19,.168,.132])
base_v,base_f,base_m=build_dirt_replacement(roads,height,relief)
save('VillageDirt11','road',base_v,base_f,base_m)
# Irregular edge repairs, dirt and shallow wheel wear on the two village streets.
wear=random.Random(749)
M['materials'].update(Patch=[.108,.099,.085],Dust=[.19,.168,.132],Mud=[.087,.069,.049])
for start,end,width,dz,number in [((-204,120),(-131,139),3.8,.16,158),((-131,139),(12,176),3.8,.16,147),((-208.4,238.1),(28.4,299.8),5.02,.228,132)]:
 tangent=np.subtract(end,start)
 L=np.linalg.norm(tangent); tangent=tangent/L
 norm=np.array([-tangent[1],tangent[0]])
 for i in range(number):
  edge=i%4!=0
  dist=wear.uniform(.8,L-.8)
  off=wear.choice([-1,1])*width*wear.uniform(.41,.5) if edge else wear.uniform(-1.25,1.25)
  radius=wear.uniform(.18,1.23) if edge else wear.uniform(.075,.52)
  slot=wear.choice(['Patch','Dust','Dust','Mud']) if edge else wear.choice(['Patch','Dust'])
  origin=len(v)
  for angle in np.linspace(0,math.tau,10,endpoint=False):
   side=off+math.sin(angle)*radius*wear.uniform(.21,.42)
   pos=start+tangent*(dist+math.cos(angle)*radius*wear.uniform(.64,1.19))+norm*side
   v.append([*pos,pt_height(pos)+dz+.012-.019*abs(side)*2/width])
  for k in range(1,9):
   f.append([origin,origin+k,origin+k+1]);m.append(slot)
save('StreetSurface10','road',v,f,m)
(O/'geometry_manifest.json').write_text(json.dumps(M,separators=(',',':')))


# Grass tufts on road banks. Keep entries, asphalt, gates and open water free.
from shapely import prepare
M['meshes']=[a for a in M['meshes'] if a['name']!='Verge10']
M['materials'].update(Hay=[.286,.249,.082],Sedge=[.108,.147,.025],GrassTip=[.196,.237,.048])
rng=random.Random(4377)
U=rng.uniform
bounds=box(-315,-176,432,350)
near=[(q,w) for q,w,p in visible_roads if q.intersects(bounds)]
avoid=unary_union([q.buffer(w/2+.24) for q,w in near]+[p.buffer(w*.5+.32) for h in homes for p,w in h.paths]+[h.s.buffer(.55) for h in homes]+water+[CENTRAL_DRIVEWAY.buffer(1.45),CENTRAL_GRAVEL_APRON.buffer(2.4)])
prepare(avoid)
v=[];f=[];m=[]
for q,w in near:
 for i in range(int(q.length*1.35)):
  d=U(0,q.length)
  pt=q.interpolate(d)
  if not bounds.contains(pt):continue
  t=q.interpolate(min(q.length,d+.24))
  theta=math.atan2(t.y-pt.y,t.x-pt.x)+rng.choice([-1,1])*math.pi/2
  offset=w/2+U(.22,2.52)
  x=pt.x+math.cos(theta)*offset;y=pt.y+math.sin(theta)*offset
  scale=U(.12,.37)*(1.4 if 53<x<202 and 81<y<140 else 1.)
  color=rng.choice(['Sedge','Sedge','GrassTip','Hay'])
  for j in range(rng.randint(2,5)):
   cx=x+U(-.63,.63);cy=y+U(-.45,.45)
   if contains_xy(avoid,cx,cy):continue
   cz=float(relief(np.array(cx),np.array(cy)))
   for k in range(5):
    ang=U(0,6.284)
    a,b=math.sin(ang),math.cos(ang)
    length=scale*U(.48,1.26);bend=U(.07,.24)
    start=len(v)
    v.extend([(cx-.05*a,cy-.05*b,cz-.13),(cx+.05*a,cy+.05*b,cz-.13),(cx-bend*b,cy+bend*a,cz+length)])
    f.append([start,start+1,start+2]);m.append(color if k else 'Sedge')
save('Verge10','detail',np.round(v,4).tolist(),f,m)
print('Verge10',len(f))
(O/'geometry_manifest.json').write_text(json.dumps(M,separators=(',',':')))

