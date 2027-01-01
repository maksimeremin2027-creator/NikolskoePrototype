"""Staged source selection for shore/road woods; original roots only.
Default shore <=200 real high trees. Explicit extended adds <=650 lower LOD
roots after a verified previous release. Never auto-upgrade whole 3km forest.
"""
import argparse,hashlib,json,math,re
from pathlib import Path
from collections import Counter,defaultdict
PROJECT=Path(__file__).resolve().parents[2]
# Four existing source kinds represent slim light birch-like or wider
# broadleaf-like templates; approximate species only, not a plant survey.
KINDS={f'Tree10_{i:02}':('birch' if i<2 else 'oak') for i in range(4)}
HERO={'birch':[2832,1676,757,6],'oak':[4384,2626,1191,6]};FAR={'birch':[757,6],'oak':[1191,6]}
HERO_MAX=200;HERO_BUDGET=760000;FAR_MAX=650;FAR_BUDGET=760000
BRIDGE_CAMERA=(577,157.83) # verified actual Flight13 Bridge_Water_A / Bridge_Close capture midpoint
CAMERAS=[BRIDGE_CAMERA,(721,46),(-184,10),(-149,101),(169.65,118.13),(85.47,92.78),(-202.64,238.55),(-162.46,249.01),(-74.33,272.5),(-154,131.55),(-54.32,158.73)]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dseg(x,y,s):
 (ax,ay),(bx,by),offset=s;dx=bx-ax;dy=by-ay;d=dx*dx+dy*dy
 if d<1.e-10:return max(0,math.hypot(x-ax,y-ay)-offset)
 t=max(0.,min(1.,((x-ax)*dx+(y-ay)*dy)/d));return abs(math.hypot(x-ax-t*dx,y-ay-t*dy)-offset)
def intersection(a,b,c,d):
 ax,ay=a;bx,by=b;cx,cy=c;dx,dy=d;rx,ry=bx-ax,by-ay;sx,sy=dx-cx,dy-cy;den=rx*sy-ry*sx
 if abs(den)<1.e-9:return None
 qx,qy=cx-ax,cy-ay;t=(qx*sy-qy*sx)/den;u=(qx*ry-qy*rx)/den
 if 0<=t<=1 and 0<=u<=1:return (ax+t*rx,ay+t*ry)
 return None
def geo(data):
 # Same coordinate projection as current project data.py, no dependency on
 # external GIS services or changing geographic geometry.
 source=data.parent/'source/nikolskoe.geojson';fs=read(source)['features'];lat0,lon0=54.0493,37.1716;phi=math.radians(lat0);a=6378137;e2=.00669437999014;mlat=math.pi/180*a*(1-e2)/(1-e2*math.sin(phi)**2)**1.5;mlon=math.pi/180*a*math.cos(phi)/(1-e2*math.sin(phi)**2)**.5
 def xy(v):return ((v[0]-lon0)*mlon,(v[1]-lat0)*mlat)
 waters=[];rivers=[];roads=[];bridge=[]
 for f in fs:
  p=f['properties'];g=f['geometry'];typ=g['type'];kind=p.get('kind');c=g['coordinates']
  if typ=='Polygon':c=c[0]
  if typ not in ('LineString','Polygon'):continue
  pts=[xy(v) for v in c];seg=[(a,b,0) for a,b in zip(pts,pts[1:])]
  if kind=='water':
   if typ=='LineString' and p.get('waterway')=='river':rivers.extend((a,b,16) for a,b,_ in seg);waters.extend((a,b,16) for a,b,_ in seg)
   elif typ=='Polygon':waters.extend(seg)
  elif kind=='road' and p.get('highway') in ('secondary','tertiary','residential','unclassified','service','track'):
   roads.extend(seg)
   if p.get('bridge') not in (None,'no','false',False,0):bridge.extend(seg)
 # Deterministic main road crossing nearest official existing bridge camera.
 crossings=[]
 for a,b,_ in (bridge or roads):
  for c,d,_ in rivers:
   q=intersection(a,b,c,d)
   if q is not None:crossings.append(q)
 if not crossings:
  # fallback crossing of polygon shoreline; label estimate in report.
  for a,b,_ in (bridge or roads):
   for c,d,_ in waters:
    q=intersection(a,b,c,d)
    if q is not None:crossings.append(q)
 assert waters and roads,'source water and roads missing'
 q=min(crossings,key=lambda z:math.hypot(z[0]-BRIDGE_CAMERA[0],z[1]-BRIDGE_CAMERA[1])) if crossings else None
 return waters,roads,BRIDGE_CAMERA,{'source_sha256':sha(source),'crossings':len(crossings),'bridge_tagged_segments':len(bridge),'nearest_geographic_crossing':q,'selection_camera_xy':BRIDGE_CAMERA,'method':'Actual Flight13 Bridge_Water_A/Close midpoint (577,157.83), exact screenshot capture camera; geographic water/road distance from existing source GeoJSON only.'}
def spatial_bound(rows,triangles,radius):
 # Guaranteed upper bound for any viewer xy in a 3km square: nearest
 # 35m grid sample lies <= 35/sqrt(2)m away; expand radius accordingly.
 step=35;pad=step/math.sqrt(2);r2=(radius+pad)**2
 # Sparse cells for calculation efficiency. Aggregate every sampled disk.
 cell=80;bins=defaultdict(list)
 for x,y,z,yaw,sx,sy,sz,tier,species in rows:bins[(math.floor(x/cell),math.floor(y/cell))].append((x,y,triangles[tier][species][0]))
 best=(0,0,None)
 samples=list(range(-1500,1501,step));
 if samples[-1]!=1500:samples.append(1500)
 for x in samples:
  for y in samples:
   n=cost=0
   for a in range(math.floor((x-radius-pad)/cell),math.floor((x+radius+pad)/cell)+1):
    for b in range(math.floor((y-radius-pad)/cell),math.floor((y+radius+pad)/cell)+1):
     for xx,yy,t in bins.get((a,b),()):
      if (xx-x)**2+(yy-y)**2<=r2:n+=1;cost+=t
   if cost>best[1]:best=(n,cost,[x,y])
 return dict(radius_m=radius,grid_step_m=step,expanded_radius_m=radius+pad,max_count=best[0],max_potential_base_triangles=best[1],sample_center=best[2])
def prepare(data,assets,tier,dry=False):
 data=Path(data).resolve();assets=Path(assets).resolve();assert dry or (data.parent==(PROJECT/'GeoSource').resolve() and re.fullmatch(r'Flight(?:1[5-9]|[2-9]\d+)',data.name)),'protected/noncandidate location'
 manifest=read(assets/'far_cards_manifest.json');assert len(manifest)==2 and all(r['roundtrip']=='PASS' and r['triangle_count']==6 for r in manifest);files=read(assets/'FILES_SHA256.json')
 for n,h in files.items():
  p=(assets/n).resolve();assert p.is_relative_to(assets) and p.is_file() and sha(p)==h,n
 card_defs={r['species']:r for r in manifest};source_defs={}
 # Reuse exact already downloaded tested 3D assets, no duplicate fetch.
 old_assets=PROJECT/'Review11/real_trees_assets';old=read(old_assets/'tree_manifest.json')
 for sp,n in HERO.items():
  lods=[m for m in old if m['file'].startswith(sp+'_tree_LOD')];lods.sort(key=lambda m:m['file']);assert [m['triangles'] for m in lods]==n[:3] and all(m['roundtrip']=='PASS' for m in lods);source_defs[sp]=dict(lods=lods,dims=[b-a for a,b in zip(*lods[0]['bounds_m'])])
 mp=data/'geometry_manifest.json';g=read(mp);assert 'far_foliage_v1' not in g,'regenerate candidate scene before retry';before={k:len(v) for k,v in g['groves'].items()};proxy={}
 for k in KINDS:
  vs=read(data/(k+'.mesh.json'))['v'];proxy[k]=[max(v[i] for v in vs)-min(v[i] for v in vs) for i in range(3)]
 waters,roads,bridge,geo_report=geo(data);candidates=[]
 for k,sp in KINDS.items():
  for i,t in enumerate(g['groves'][k]):
   x,y,z,yaw,s=t;assert all(math.isfinite(a) for a in t);assert -1497<=x<=1497 and -1497<=y<=1497
   wd=min(dseg(x,y,seg) for seg in waters);rd=min(dseg(x,y,seg) for seg in roads);bd=math.hypot(x-bridge[0],y-bridge[1]);cd=min(math.hypot(x-a,y-b) for a,b in CAMERAS)
   candidates.append(dict(key=k,index=i,source=t,species=sp,water_dist=wd,road_dist=rd,bridge_dist=bd,camera_dist=cd))
 rows={'shore':{'birch':[],'oak':[]},'far':{'birch':[],'oak':[]}};selected=defaultdict(set);roots=set();audit=[];group_counts=Counter();cost=Counter()
 def add(c,stage,group):
  sp=c['species'];t=c['source'];x,y,z,yaw,s=t;k=c['key'];idx=c['index'];tris=(HERO if stage=='shore' else FAR)[sp][0];cap=HERO_BUDGET if stage=='shore' else FAR_BUDGET
  if idx in selected[k] or tuple(t[:3]) in roots or cost[stage]+tris>cap:return False
  md=source_defs[sp]['dims'];pd=proxy[k];h=s*pd[2];w=s*(pd[0]+pd[1])/2;sz=h/md[2];srcw=(md[0]+md[1])/2;sxy=max(sz*.68,min(sz*1.14,w/srcw))
  assert 0.1<sxy<5.2 and .1<sz<5.2
  tr=[x,y,z,yaw,sxy,sxy,sz];rows[stage][sp].append(tr);selected[k].add(idx);roots.add(tuple(t[:3]));cost[stage]+=tris;group_counts[group]+=1;audit.append(dict(stage=stage,group=group,source_key=k,source_index=idx,source_transform=t,new_transform=tr,species_approx=sp,water_dist_m=c['water_dist'],bridge_dist_m=c['bridge_dist'],road_dist_m=c['road_dist'],old_height_m=h,new_height_m=md[2]*sz));return True
 def use(group,spec,ranking,quota):
  for c in sorted((q for q in candidates if spec(q)),key=ranking):
   if group_counts[group]>=quota or sum(len(a) for a in rows['shore'].values())>=HERO_MAX:return
   add(c,'shore',group)
 # Prioritize the actual close bridge banks, then distribute along visible
 # shoreline, then road/overview positions. No inferred extra roots.
 use('BridgeBanks',lambda c:c['bridge_dist']<=210 and c['water_dist']<=48,lambda c:(c['bridge_dist']+.9*c['water_dist'],c['key'],c['index']),95)
 # Spread along water rather than concentrating at one corner. Buckets 120m
 # by map x/y, then nearest bank in each; round-robin existing water roots.
 wb=defaultdict(list)
 for c in candidates:
  if c['water_dist']<=45 and c['bridge_dist']<=950:
   x,y,*_=c['source'];wb[(math.floor(x/120),math.floor(y/120))].append(c)
 its={k:iter(sorted(v,key=lambda c:(c['water_dist'],c['bridge_dist'],c['key'],c['index']))) for k,v in wb.items()};active=sorted(its,key=lambda p:math.hypot(p[0]*120+60-bridge[0],p[1]*120+60-bridge[1]))
 while active and group_counts['RiverBanks']<75:
  for key in list(active):
   if group_counts['RiverBanks']>=75:break
   try:c=next(its[key])
   except StopIteration:active.remove(key);continue
   add(c,'shore','RiverBanks')
 use('RoadViews',lambda c:c['road_dist']<=45 and c['camera_dist']<=260,lambda c:(c['camera_dist']+.6*c['road_dist'],c['key'],c['index']),30)
 # Reallocate an underfilled group only to real nearby visible water/road.
 use('Reserve',lambda c:c['water_dist']<=55 or (c['road_dist']<=50 and c['camera_dist']<=300),lambda c:(min(c['bridge_dist'],c['camera_dist'])+.45*min(c['water_dist'],c['road_dist']),c['key'],c['index']),HERO_MAX)
 if tier=='extended':
  # Explicit second stage only, capped geographically distributed lower LOD
  # roots. The remaining untouched forest still stays in original form.
  cells=defaultdict(list)
  for c in candidates:
   if c['index'] in selected[c['key']]:continue
   if c['water_dist']<=80 or c['road_dist']<=85 or c['camera_dist']<=500:
    x,y,*_=c['source'];cells[(math.floor(x/95),math.floor(y/95))].append(c)
  its={k:iter(sorted(v,key=lambda c:(min(c['water_dist'],c['road_dist']),c['camera_dist'],c['key'],c['index']))) for k,v in cells.items()};active=sorted(its,key=lambda p:math.hypot(p[0]*95+47.5-bridge[0],p[1]*95+47.5-bridge[1]))
  while active and sum(len(a) for a in rows['far'].values())<FAR_MAX:
   progressed=False
   for key in list(active):
    if sum(len(a) for a in rows['far'].values())>=FAR_MAX:break
    try:c=next(its[key]);progressed=True
    except StopIteration:active.remove(key);continue
    add(c,'far','Extension')
   if not progressed:break
 for k in KINDS:g['groves'][k]=[t for i,t in enumerate(g['groves'][k]) if i not in selected[k]]
 n=sum(len(v) for p in rows.values() for v in p.values());after={k:len(v) for k,v in g['groves'].items()};assert n==sum(before.values())-sum(after.values())==len(audit)==len(roots) and all(before[k]==after[k] for k in before if k not in KINDS);assert all(a['source_transform'][:4]==a['new_transform'][:4] for a in audit)
 nhero=sum(len(v) for v in rows['shore'].values());nfar=sum(len(v) for v in rows['far'].values());assert 0<nhero<=HERO_MAX and nfar<=FAR_MAX and cost['shore']<=HERO_BUDGET and cost['far']<=FAR_BUDGET;assert tier=='extended' or nfar==0
 levels={'shore':HERO,'far':FAR};totals={stage:[sum(len(rows[stage][sp])*levels[stage][sp][i] for sp in ('birch','oak')) for i in range(len(levels[stage]['birch']))] for stage in rows}
 spatial=[r+[stage,sp] for stage in rows for sp in rows[stage] for r in rows[stage][sp]];bounds=[spatial_bound(spatial,levels,r) for r in (50,100,140)]
 report=dict(version=data.name,tier=tier,source_manifest_sha256=sha(assets/'far_cards_manifest.json'),source_3d_manifest_sha256=sha(old_assets/'tree_manifest.json'),geo=geo_report,old_before=before,old_after=after,count_by_tier={'shore':nhero,'far':nfar},count_by_species={k:{sp:len(rr) for sp,rr in v.items()} for k,v in rows.items()},group_counts=dict(group_counts),lod_triangle_totals=totals,base_budgets={'shore':HERO_BUDGET,'far':FAR_BUDGET},spatial_upper_bounds=bounds,overhead_assuming_all_cards_triangles=n*6,untouched_forest=sum(after[k] for k in KINDS),rows=rows,audit=audit,card_defs=card_defs,real_source_defs=source_defs,note='Bounds are conservative XY potential base triangle estimates for NEW replacements only, not actual GPU FPS or total world cost. Actual HISM screen size, view and alpha overdraw still require runtime QA. Root XYZ+yaw unchanged, inferred category only.')
 print(json.dumps({k:v for k,v in report.items() if k not in ('rows','audit','card_defs','real_source_defs')},indent=2))
 if not dry:
  g['far_foliage_v1']={'placement_file':'far_foliage_placement.json','tier':tier,'count':n,'shore':nhero,'far':nfar}
  for p,body in ((data/'far_foliage_placement.json',report),(mp,g)):
   temp=p.with_suffix(p.suffix+'.far15tmp');temp.write_text(json.dumps(body,separators=(',',':')),encoding='utf-8');temp.replace(p)
 return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--assets',default=str(Path(__file__).resolve().parent));p.add_argument('--tier',choices=('shore','extended'),default='shore');p.add_argument('--dry-run',action='store_true');a=p.parse_args();prepare(a.data,a.assets,a.tier,a.dry_run)
