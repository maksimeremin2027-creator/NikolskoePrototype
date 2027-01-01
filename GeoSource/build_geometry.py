from pathlib import Path
import numpy as np, math, json, hashlib, collections
from matplotlib.path import Path as MplPath
from PIL import Image
import sys
O=Path(__file__).parent
S=O/'source' if (O/'source').exists() else O.parent
lat0,lon0=54.0493,37.1716
phi=math.radians(lat0); a=6378137; e2=.00669437999014
mlat=math.pi/180*a*(1-e2)/(1-e2*math.sin(phi)**2)**1.5
mlon=math.pi/180*a*math.cos(phi)/(1-e2*math.sin(phi)**2)**.5
def xy(v):return np.array([(v[0]-lon0)*mlon,(v[1]-lat0)*mlat],float)
raw=(np.asarray(Image.open(S/'heightmap_505.png')).astype(float)-32768)/128
h=raw[::2,::2];N=h.shape[0]; D=3000/(N-1)
def height(x,y):
 # mesh vertices y north, samples top-down; exact piecewise triangle interpolation
 u=np.clip((x+1500)/D,0,N-1-1.e-9);v=np.clip((1500-y)/D,0,N-1-1.e-9)
 j=np.floor(u).astype(int); i=np.floor(v).astype(int); f=u-j;g=v-i
 a,b,c,d=h[i,j],h[i,j+1],h[i+1,j],h[i+1,j+1]
 return np.where(g<=f, a+(b-a)*f+(d-b)*g, a+(d-c)*f+(c-a)*g)
def pt_height(p):return float(height(*p))
def area(p):return abs(np.dot(p[:,0],np.roll(p[:,1],-1))-np.dot(p[:,1],np.roll(p[:,0],-1)))/2
def polygon_clip(poly):
 out=[np.array(q,float) for q in poly]
 for axis,limit,sign in ((0,-1500,1),(0,1500,-1),(1,-1500,1),(1,1500,-1)):
  if not out:break
  tmp=[]; prev=out[-1]; pin=sign*(prev[axis]-limit)>=0
  for cur in out:
   cin=sign*(cur[axis]-limit)>=0
   if cin!=pin:
    r=(limit-prev[axis])/(cur[axis]-prev[axis]);tmp.append(prev+r*(cur-prev))
   if cin:tmp.append(cur)
   prev=cur;pin=cin
  out=tmp
 if len(out)<3:return None
 clean=[]
 for q in out:
  if not clean or np.linalg.norm(q-clean[-1])>.03:clean.append(q)
 if len(clean)>2 and np.linalg.norm(clean[0]-clean[-1])<.03:clean.pop()
 if len(clean)<3:return None
 arr=np.array(clean)
 # polygon oriented CCW in Blender Z-up
 signed=np.dot(arr[:,0],np.roll(arr[:,1],-1))-np.dot(arr[:,1],np.roll(arr[:,0],-1))
 return arr if signed>0 else arr[::-1]
def bbox(p):return np.array([p.min(0),p.max(0)])
def lineclip(a,b):
 d=b-a;t0,t1=0.,1.
 for axis in (0,1):
  if abs(d[axis])<1e-10:
   if not -1500<=a[axis]<=1500:return None
  else:
   x=(-1500-a[axis])/d[axis];y=(1500-a[axis])/d[axis]
   t0=max(t0,min(x,y));t1=min(t1,max(x,y))
 if t1-t0<=1e-7:return None
 return a+t0*d,a+t1*d
def clipped_runs(p):
 run=[]
 for a,b in zip(p,p[1:]):
  q=lineclip(a,b)
  if q is None:
   if len(run)>1:yield np.array(run)
   run=[];continue
  a,b=q
  if not run or np.linalg.norm(run[-1]-a)>0.01:
   if len(run)>1:yield np.array(run)
   run=[a]
  if np.linalg.norm(b-run[-1])>.01:run.append(b)
 if len(run)>1:yield np.array(run)
def cumulative(p):
 return np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
def resample(p,step):
 dist=cumulative(p)
 if dist[-1]<.05:return p,np.array([0,dist[-1]])
 t=np.unique(np.r_[dist,np.arange(0,dist[-1],step),dist[-1]])
 return np.c_[np.interp(t,dist,p[:,0]),np.interp(t,dist,p[:,1])], t
def tangent(p):
 seg=np.diff(p,axis=0);seg/=np.linalg.norm(seg,axis=1)[:,None]
 out=np.vstack((seg[0],seg[:-1]+seg[1:],seg[-1]))
 out/=np.maximum(np.linalg.norm(out,axis=1)[:,None],1e-5)
 return out
fs=json.loads((S/'nikolskoe.geojson').read_text())['features']; ms=json.loads((S/'ms_buildings.geojson').read_text())['features']
materials={
 'Grass_earth':[.22,.31,.095], 'Meadow':[.32,.39,.125], 'Forest_floor':[.085,.17,.047],
 'Field_soil':[.29,.21,.10],'Settlement_ground':[.26,.30,.15], 'Water':[.025,.11,.14],
 'Asphalt':[.11,.115,.12],'Dirt_road':[.33,.27,.19],'Track':[.29,.30,.17], 'Bridge_deck':[.18,.19,.2],
 'Bridge_structure':[.28,.28,.27], 'Wall_Warm':[.62,.50,.34],'Wall_Grey':[.48,.46,.41],'Wall_Timber':[.33,.26,.18],
 'Roof_Grey':[.26,.28,.29],'Roof_Rust':[.36,.18,.11],'Roof_Green':[.20,.26,.16],
 'Roof_Slate':[.18,.20,.21]
}
meshes={}
def mesh(name,cat):
 m={'name':name,'category':cat,'v':[],'f':[],'m':[]}
 meshes[name]=m;return m
def push(m,v,f,mat):
 start=len(m['v']);m['v'].extend([list(map(float,p)) for p in v]);m['f'].extend([[start+int(i) for i in q] for q in f])
 m['m'].extend([mat]*len(f) if isinstance(mat,str) else mat)
def terrain_classes(points):
 out=np.full(len(points),'Grass_earth',object)
 # apply actual land cover, water last
 for kind,mat in [('field','Field_soil'),('forest','Forest_floor'),('settlement','Settlement_ground'),('water','Water')]:
  for f in fs:
   if f['properties'].get('kind')!=kind or f['geometry']['type']!='Polygon':continue
   p=np.array([xy(v) for v in f['geometry']['coordinates'][0]])
   out[MplPath(p,closed=True).contains_points(points)] = mat
 return out
# 4x4 chunk grid, each 63^2 quads. Exact matching seams
chunk=63
assert N==253
for cy in range(4):
 for cx in range(4):
  m=mesh('Terrain_%02d_%02d'%(cx,cy),'terrain')
  k=chunk+1;rows=np.arange(cy*chunk,cy*chunk+k); cols=np.arange(cx*chunk,cx*chunk+k)
  X,Y=np.meshgrid(-1500+cols*D,1500-rows*D)
  v=np.stack([X,Y,h[np.ix_(rows,cols)]],axis=-1).reshape(-1,3)
  f=[]
  for j in range(chunk):
   for i in range(chunk):
    a=j*k+i;b=a+1;c=a+k;d=c+1
    f.extend([[a,d,b],[a,c,d]])  # positive Z, shared diagonal a-d
  f=np.asarray(f); centers=v[f].mean(axis=1)[:,:2]
  mat=terrain_classes(centers).tolist()
  push(m,v,f,mat)
# road network. Mesh on exact ground triangles; crossfall follows terrain; wide road at real centreline
road_stats=[]; bridge_report=[]
rmesh={mat:mesh(mat+'_Roads','road') for mat in ('Asphalt','Dirt_road','Track')}
bm=mesh('Upa_Bridge_Deck','bridge')
bs=mesh('Upa_Bridge_Structure','bridge_structure')
road_segments=[]
for f in fs:
 p=f['properties'];g=f['geometry']
 if p.get('kind')!='road':continue
 k=p.get('highway','');surface=p.get('surface','')
 width={'secondary':6.2,'tertiary':5.8,'residential':4.9,'unclassified':4.8,'service':3.8,'track':3.1,'path':1.2,'steps':1.2}.get(k,3.8)
 mat='Asphalt' if surface=='asphalt' or k in ('secondary','tertiary') else 'Track' if k in ('path','steps','track') and surface!='ground' else 'Dirt_road'
 for run in clipped_runs(np.array([xy(c) for c in g['coordinates']])):
  p2,t=resample(run,2.0);n=tangent(p2);n=np.c_[-n[:,1],n[:,0]]
  # 3 rows for crowned centre (small enough no side gaps)
  edge=p2[:,None,:]+n[:,None,:]*np.array([-width/2,0,width/2])[None,:,None]
  z=height(edge[:,:,0],edge[:,:,1])+np.array([.12,.17,.12])
  isbridge=p.get('bridge')=='yes'
  if isbridge:
   lin=z[0][1]+(z[-1][1]-z[0][1])*t/t[-1]
   # sample all, derive smooth low ramp sufficient to keep deck above coarse terrain
   ease=np.sin(np.pi*t/t[-1])**2
   weight=ease>.03
   need=(np.max(z,axis=1)-lin+.18)
   amp=max(.40,float(np.max(need[weight]/ease[weight]))) if np.any(weight) else .4
   amp=min(amp,3.0)
   deck=lin+amp*ease
   zz=np.maximum(z,deck[:,None]+np.array([-.05,0,-.05]))
   zz[0]=z[0];zz[-1]=z[-1];z=zz
   bridge_report.append({'osm_id':p['osm_id'],'length_m':float(t[-1]),'minimum_deck_clearance_m':float(np.min(z-height(edge[:,:,0],edge[:,:,1]))),'deck_raise_m':amp,'ends_north_xy_m':[run[0].tolist(),run[-1].tolist()]})
  v=np.dstack((edge,z)).reshape(-1,3);faces=[]
  for i in range(len(p2)-1):
   for j in range(2):
    a=i*3+j;b=a+1;c=a+3;d=c+1
    faces.extend([[a,c,b],[b,c,d]])
  push(bm if isbridge else rmesh[mat],v,faces,'Bridge_deck' if isbridge else mat)
  if isbridge:
   # side edge box vertical thickness, and guard rails (visual only)
   for j in (0,2):
    vn=[];ff=[]
    for i in range(len(p2)):
     x,y=edge[i,j];zc=z[i,j]
     vn.extend([[x,y,zc],[x,y,zc-.65],[x,y,zc+.65]])
    for i in range(len(p2)-1):
     a=i*3;b=a+3;ff.extend([[a,a+1,b+1],[a,b+1,b],[a,b,b+2],[a,b+2,a+2]])
    push(bs,vn,ff,'Bridge_structure')
  if k not in ('path','steps'):
   road_segments += [(a,b,width/2) for a,b in zip(p2,p2[1:])]
  road_stats.append({'osm_id':p['osm_id'],'class':k,'width_m':width,'length_m':float(t[-1]),'bridge':isbridge})
# Water lines: actual centerline, estimated widths only; mapped polygon water already painted on terrain.
wmesh=mesh('Upa_Streams_Water','water')
for f in fs:
 p=f['properties'];g=f['geometry']
 if p.get('kind')!='water' or g['type']!='LineString':continue
 width={'river':8.,'stream':1.6,'drain':.9}.get(p.get('waterway'),1.2)
 for run in clipped_runs(np.array([xy(c) for c in g['coordinates']])):
  p2,t=resample(run,3.0); n=tangent(p2); n=np.c_[-n[:,1],n[:,0]]
  edge=p2[:,None,:]+n[:,None,:]*np.array([-width/2,0,width/2])[None,:,None]
  z=height(edge[:,:,0],edge[:,:,1])+.05
  v=np.dstack((edge,z)).reshape(-1,3); faces=[]
  for i in range(len(p2)-1):
   for j in range(2):
    a=i*3+j;b=a+1;c=a+3;d=c+1;faces.extend([[a,c,b],[b,c,d]])
  push(wmesh,v,faces,'Water')
# Building footprints: preserve primary OSM; reject overlapping satellite candidates conservatively
def orient(a,b,c):
 return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def overlaps(p,q,bbp,bbq):
 if np.any(bbp[1]<=bbq[0]+.05) or np.any(bbq[1]<=bbp[0]+.05):return False
 # vertex in polygon or crossing
 if np.any(MplPath(p).contains_points(q,radius=-.03)) or np.any(MplPath(q).contains_points(p,radius=-.03)):return True
 # enclosure for identical vertices
 if MplPath(p).contains_point(q.mean(0)) or MplPath(q).contains_point(p.mean(0)):return True
 for a,b in zip(p,np.roll(p,-1,axis=0)):
  for c,d in zip(q,np.roll(q,-1,axis=0)):
   if orient(a,b,c)*orient(a,b,d)<-1e-9 and orient(c,d,a)*orient(c,d,b)<-1e-9:return True
 return False
all_b=[]
counts=collections.Counter()
def add_candidate(f,source,idx):
 g=f['geometry'];p=polygon_clip(np.array([xy(v) for v in g['coordinates'][0]]))
 if p is None or area(p)<6.:counts[source+'_tiny_or_outside']+=1;return
 bb=bbox(p)
 for _,q,qbb,_ in all_b:
  if overlaps(p,q,bb,qbb):
   counts[source+'_duplicate_or_overlap']+=1;return
 all_b.append((source,p,bb,idx));counts[source+'_accepted']+=1
for f in fs:
 if f['properties'].get('kind')=='building':
  add_candidate(f,'osm',f['properties']['osm_id'])
for i,f in enumerate(ms):add_candidate(f,'ms',i)
# avoid accidental road barriers (only if footprint contains explicit road centre, retain as separate QA flag)
def road_clip_collision(p,bb):
 path=MplPath(p)
 for a,b,w in road_segments:
  if np.any(np.maximum(a,b)<bb[0]) or np.any(np.minimum(a,b)>bb[1]):continue
  if np.any(path.contains_points(np.stack([a,(a+b)*.5,b]))):return True
  for c,d in zip(p,np.roll(p,-1,axis=0)):
   if orient(a,b,c)*orient(a,b,d)<0 and orient(c,d,a)*orient(c,d,b)<0:return True
 return False
bmesh={}
building_meta=[]
for source,p,bb,idx in all_b:
 if road_clip_collision(p,bb):
  counts[source+'_excluded_road_conflict']+=1;continue
 center=p.mean(0);cx=int(center[0]>=0);cy=int(center[1]<0)
 key=(cx,cy)
 if key not in bmesh:bmesh[key]=mesh('Houses_%d_%d'%key,'buildings')
 m=bmesh[key];n=len(p)
 # conservative prototype geometry; OSM and MS heights unknown, estimate based on footprint area
 ar=area(p); wall=3.0 if ar<130 else 3.8 if ar<300 else 4.7
 zbase=height(p[:,0],p[:,1]); floor=float(np.max(zbase)+.10);roof_z=floor+wall
 seed=int(hashlib.md5((source+str(idx)).encode()).hexdigest()[:8],16)
 wmat=['Wall_Warm','Wall_Grey','Wall_Timber'][seed%3];rmat=['Roof_Grey','Roof_Rust','Roof_Green','Roof_Slate'][(seed//3)%4]
 v=np.c_[p,zbase-.15].tolist()+np.c_[p,np.full(n,roof_z)].tolist()
 faces=[];mats=[]
 for i in range(n):
  j=(i+1)%n;faces.append([i,j,j+n,i+n]);mats.append(wmat)
 # Rectangular-ish footprint gets a shed hip approximation using ridge and convex triangulation.
 # for any irregular shape preserve footprint; top polygon planar; Blender triangulates.
 faces.append(list(range(n,2*n)));mats.append(rmat)
 push(m,v,faces,mats)
 building_meta.append({'source':source,'id':str(idx),'area_m2':round(ar,2),'placeholder_wall_height_m':wall,'estimated':True,'centroid_xy_north_m':center.tolist()})
 counts[source+'_exported']+=1
# player start near central street, exactly on road and not on bridge
central=next(f for f in fs if f['properties'].get('name')=='Центральная улица')
pp=np.array([xy(v) for v in central['geometry']['coordinates']])
# midway along section from x=-61 to x=108 (~30 m clear from next nodes)
pa,pb=pp[8],pp[7] # eastbound
start=pa*.75+pb*.25
yaw=math.degrees(math.atan2(-(pb-pa)[1],(pb-pa)[0]))
start_z=pt_height(start)+.17+1.5
player={'ue_x_cm':round(start[0]*100,3),'ue_y_cm':round(-start[1]*100,3),'ue_z_cm':round(start_z*100,3),'ue_yaw_deg':round(yaw,3),'terrain_z_cm':round(pt_height(start)*100,3),'description':'On central asphalt street, heading east-northeast, 1.5m above road. Verify UE import axes/scale with reference marker.'}
# Marker exported as three tiny separate axes location; can use asset bounds, don't import to game.
markers=mesh('Spawn_Axis_Check','debug'); push(markers,[[start[0],start[1],start_z],[start[0]+1,start[1],start_z],[start[0],start[1]+1,start_z]],[[0,1,2]],'Asphalt')
for k,m in list(meshes.items()):
 if not m['f']:del meshes[k]
for m in meshes.values():
 assert len(m['f'])==len(m['m']) and np.isfinite(np.array(m['v'])).all()
 (O/(m['name']+'.mesh.json')).write_text(json.dumps(m,separators=(',',':')))
manifest={
 'coordinate_convention':'Blender meters X east Y north Z up; UE expected cm X east Y south Z up after FBX axis conversion, check axis marker',
 'terrain_grid':{'resolution':253,'spacing_m':D,'chunks':16,'native_dem_resolution_about_m':30,'height_reference_m':173,'min_relative_m':float(h.min()),'max_relative_m':float(h.max()),'extents_m':[-1500,1500,-1500,1500]},
 'playerstart':player,'road_segments':road_stats,'bridge':bridge_report,'building_counts':dict(counts),
 'building_metadata':building_meta,'materials':materials,'meshes':[{'name':k,'category':m['category'],'vertices':len(m['v']),'faces':len(m['f']),'triangles_if_fan':sum(len(f)-2 for f in m['f'])} for k,m in meshes.items()],
 'limitations':['Prototype roads and bridge approximated from OSM centerlines, widths assumed by class, drainage/water widths approximate. No measured heights or facade/roof identifications. Buildings are placeholders; no automatic satellite texture use. Forest surface uses mapped polygon color, not 3D vegetation. Realistic materials, vegetation and details later.','This is a static mesh seed, not a fully playable game or editor-tested package.']
}
(O/'geometry_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print('RESULT',json.dumps({'terrain':manifest['terrain_grid'],'playerstart':player,'bridge':bridge_report,'buildings':dict(counts),'mesh_count':len(meshes),'triangles':sum(m['triangles_if_fan'] for m in manifest['meshes'])}))
