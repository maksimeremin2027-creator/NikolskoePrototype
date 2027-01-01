"""Flight21-only deterministic replacement of select existing plants.

Uses source manifest from downloaded CC0 models. Does not read Google images,
alter vehicle maps, or invent precise botanical species. Dry run on Flight10 is read-only.
"""
import argparse, hashlib, json, math, random
from pathlib import Path
from collections import Counter, defaultdict
from copy import deepcopy

PROJECT=Path(__file__).resolve().parents[2]
ALLOWED=(PROJECT/'GeoSource/Flight21').resolve()
SHAPE={
 'GrassA':(714,(.119,.120,.157)),
 'GrassB':(1215,(.262,.250,.232)),
 'ShrubA':(2048,(.136,.109,.195)),
 'ShrubB':(2965,(.143,.166,.208)),
 'WeedA':(1235,(.142,.143,.055)),
 'WeedB':(1349,(.154,.108,.039)),
}
BUDGET=550000
# Existing village center lines used as priority corridors only; geometry and
# world coordinates are not changed by this module.
CORRIDORS={
 'Druzhby':[(-245,225),(-208,238),(28,300)],
 'Molodezhnaya':[(-205,120),(-131,139),(12,176),(65,186)],
 'Central':[(-240,-15),(-158,24),(-61,51),(109,103),(285,154),(378,173)],
}
QUOTAS={'Druzhby':(15,100,20),'Molodezhnaya':(10,65,13),'Central':(10,65,12)}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dseg(x,y,a,b):
 ax,ay=a;bx,by=b;dx=bx-ax;dy=by-ay
 t=max(0.,min(1.,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
 return math.hypot(x-ax-t*dx,y-ay-t*dy)
def near(x,y):
 ds={k:min(dseg(x,y,a,b) for a,b in zip(line,line[1:])) for k,line in CORRIDORS.items()}
 zone=min(ds,key=ds.get);return zone,ds[zone]
def priority(zone,x,y):
 # Deterministic west-to-east sequence within Druzby; prefer first home/yard.
 if zone=='Druzhby':return math.hypot(x+215,y-245)
 if zone=='Molodezhnaya':return math.hypot(x+180,y-145)
 return math.hypot(x-85,y-95)
def rand_for(*args):
 seed=int.from_bytes(hashlib.sha256(repr(args).encode()).digest()[:8],'big')
 return random.Random(seed)
def load_assets(base=None):
 if base is None:
  return {n:dict(name=n,triangles=t,dimensions_m=list(d),source='DRY-RUN') for n,(t,d) in SHAPE.items()},None
 base=Path(base).resolve();m=base/'plant_manifest.json'
 obj=json.loads(m.read_text(encoding='utf-8-sig'))
 assert isinstance(obj,list) and len(obj)==6,'Expected six exact Poly Haven records'
 defs={}
 for rec in obj:
  name=Path(rec['file']).stem
  assert name in SHAPE and name not in defs
  t,d=SHAPE[name]
  assert rec['triangles']==t and rec['uv_count']>=1 and rec['materials']==1,(name,rec)
  assert len(rec['dimensions_m'])==3 and all(abs(x-y)<.006 for x,y in zip(rec['dimensions_m'],d)),rec
  p=(base/rec['file']).resolve()
  assert p.is_relative_to(base) and p.is_file(),p
  for n in ('AlbedoAlpha.png','NormalDX.png','Roughness.png'):assert (p.parent/n).is_file()
  defs[name]=rec
 assert set(defs)==set(SHAPE)
 return defs,sha(m)
def mesh_without_faces(mesh,exclude):
 assert all(0<=i<len(mesh['f']) for i in exclude)
 used=set()
 fs=[];ms=[]
 for i,(f,m) in enumerate(zip(mesh['f'],mesh['m'])):
  if i not in exclude:fs.append(f);ms.append(m);used.update(f)
 keep=sorted(used);idx={v:i for i,v in enumerate(keep)}
 assert len(keep)>0
 return {'v':[mesh['v'][i] for i in keep],'f':[[idx[v] for v in f] for f in fs],'m':ms}
def prepare(data,assets=None,dry=False):
 data=Path(data).resolve()
 assert dry or data==ALLOWED,'Only writable candidate GeoSource/Flight21 is allowed'
 mpath=data/'geometry_manifest.json';vpath=data/'Verge10.mesh.json'
 info=json.loads(mpath.read_text(encoding='utf-8-sig'))
 assert 'real_plants_v1' not in info,'Already prepared: rebuild scene and relief fresh before retry'
 defs,asset_hash=load_assets(assets)
 grove_keys=('Tree10_06','Tree10_07')
 assert all(k in info['groves'] for k in grove_keys)
 prior_groves={k:len(v) for k,v in info['groves'].items()}
 result={k:[] for k in defs};used_tri=0;log=[]
 def add(asset,x,y,z,yaw,scale):
  nonlocal used_tri
  assert -1497<=x<=1497 and -1497<=y<=1497 and -45<z<45
  assert math.isfinite(yaw) and .65<=scale<=3.
  used_tri+=defs[asset]['triangles']
  assert used_tri<=BUDGET,(asset,used_tri)
  result[asset].append([round(x,4),round(y,4),round(z,4),round(yaw%360,4),round(scale,4)])
 # Select small existing shrubs nearest the three streets, never enlarge or
 # move a large bush across a road/fence. True branch scans are grouped at
 # the unchanged original center. Keep all unselected shrub/tree instances.
 candidates=defaultdict(list)
 for key in grove_keys:
  for i,t in enumerate(info['groves'][key]):
   x,y,z,yaw,s=t
   if not .45<=s<=.90:continue
   zone,dist=near(x,y)
   if dist>22. or not (-295<x<400 and -55<y<355):continue
   candidates[zone].append((priority(zone,x,y),dist,key,i,t))
 chosen=defaultdict(set);shrub_zones=Counter()
 # Exact slope at branch offsets via the already-existing elevation grid.
 # On Flight10 dry run pure math is sufficient, no external dependencies.
 hfun=None
 if not dry:
  import sys
  sys.path.insert(0,str(data))
  try:
   from data import pt_height
   hfun=pt_height
  finally:sys.path.pop(0)
 for zone in QUOTAS:
  cells=set()
  for _,dist,key,i,t in sorted(candidates[zone],key=lambda q:(q[0],q[1],q[2],q[3])):
   if shrub_zones[zone]>=QUOTAS[zone][0]:break
   x,y,z,yaw,s=t;cell=(int(math.floor(x/3.3)),int(math.floor(y/3.3)))
   if cell in cells:continue
   cells.add(cell);chosen[key].add(i);shrub_zones[zone]+=1
   rng=rand_for(zone,key,i,t);phase=math.radians(yaw)
   # Three twigs around unchanged logical root: no unrecoverable model
   # reconstruction. Largest twig scan is only about .21 m high.
   for j in range(3):
    th=phase+j*math.tau/3.
    offset=.09+min(.12,s*.13)
    bx=x+math.cos(th)*offset;by=y+math.sin(th)*offset
    bz=z+(hfun((bx,by))-hfun((x,y)) if hfun else 0.)
    asset='ShrubA' if (i+j)%3 else 'ShrubB'
    add(asset,bx,by,bz,yaw+j*120+rng.uniform(-15,15),max(2.2,min(3.,1.9+s*1.35+rng.uniform(-.13,.13))))
   log.append({'type':'shrub_group','zone':zone,'source_key':key,'source_index':i,'original_transform':t,'instances_added':3})
 for key in grove_keys:info['groves'][key]=[q for i,q in enumerate(info['groves'][key]) if i not in chosen[key]]
 assert all(len(info['groves'][k])==v for k,v in prior_groves.items() if k not in grove_keys)
 assert all(len(info['groves'][k])==prior_groves[k]-len(chosen[k]) for k in grove_keys)

 # Recover the exact root of each original verge stem. relief.py emits
 # five triangles per stem, with the first two vertices centered on root.
 verge=json.loads(vpath.read_text(encoding='utf-8-sig'));nv,nf=len(verge['v']),len(verge['f'])
 assert nf%5==0 and len(verge['m'])==nf and all(len(f)==3 for f in verge['f'])
 roots=[]
 for i in range(0,nf,5):
  f=verge['f'][i];a,b=(verge['v'][f[j]] for j in (0,1))
  assert abs(a[2]-b[2])<1e-4,(i,a,b)
  x=(a[0]+b[0])/2;y=(a[1]+b[1])/2;z=(a[2]+b[2])/2+.13
  roots.append((x,y,z))
 groups=defaultdict(list);all_cells=defaultdict(list)
 for i,(x,y,z) in enumerate(roots):
  all_cells[(math.floor(x/.32),math.floor(y/.32))].append(i)
  zone,d=near(x,y)
  if d<=7.5 and -300<x<410 and -55<y<355:
   groups[zone].append((priority(zone,x,y),d,i))
 used_stems=set();counts=Counter()
 for zone in QUOTAS:
  cells=set();want_g,want_w=QUOTAS[zone][1:]
  for _,dist,i in sorted(groups[zone],key=lambda q:(q[0],q[1],q[2])):
   x,y,z=roots[i];cell=(int(math.floor(x/1.6)),int(math.floor(y/1.6)))
   if cell in cells or i in used_stems:continue
   if counts[(zone,'grass')]>=want_g and counts[(zone,'weed')]>=want_w:break
   cells.add(cell)
   rng=rand_for('verge',zone,i,(round(x,3),round(y,3)))
   weed=counts[(zone,'weed')]<want_w and ((counts[(zone,'grass')]+counts[(zone,'weed')])%5==4 or counts[(zone,'grass')]>=want_g)
   group='weed' if weed else 'grass'
   asset=('WeedA' if i%2 else 'WeedB') if weed else ('GrassA' if i%3 else 'GrassB')
   scale=rng.uniform(1.6,2.1) if weed else rng.uniform(1.15,1.8)
   add(asset,x,y,z,rng.uniform(0,360),scale)
   counts[(zone,group)]+=1
   # Remove only original stems inside this scanned clump's small footprint.
   # All neighbors beyond radius are retained for existing distant texture/detail.
   rad=.14 if weed else .23;cx,cy=math.floor(x/.32),math.floor(y/.32)
   for a in range(cx-1,cx+2):
    for b in range(cy-1,cy+2):
     for k in all_cells.get((a,b),()):
      if math.hypot(roots[k][0]-x,roots[k][1]-y)<=rad:used_stems.add(k)
   used_stems.add(i)
   log.append({'type':group,'zone':zone,'source_mesh':'Verge10','source_stem_index':i,'original_root':[x,y,z],'asset':asset})
 excluded={5*i+j for i in used_stems for j in range(5)}
 reduced=mesh_without_faces(verge,excluded)
 assert len(reduced['f'])==nf-5*len(used_stems)
 assert len(reduced['f'])>nf*.80,'Too much vegetation replaced'
 assert sum(len(v) for v in result.values())>0 and used_tri<=BUDGET
 assert all(len(v)>0 for v in result.values())
 placement=dict(schema=1,coordinate_system='east north meters; Unreal x*100,-y*100,z*100',source_license='CC0 Poly Haven',source_manifest_sha256=asset_hash,
  assets=defs,instances=result,old_groves_before=prior_groves,old_groves_after={k:len(v) for k,v in info['groves'].items()},
  verge_before=dict(vertices=nv,faces=nf),verge_after=dict(vertices=len(reduced['v']),faces=len(reduced['f'])),removed_verge_stems=len(used_stems),
  total_instance_triangles_lod0=used_tri,instance_triangle_budget=BUDGET,observed_position_replacements=log,
  note='Shrub groups replace only small procedural shrubs, grass/weed use original verge roots; tree crowns and old flower beds preserved; placement approximate as in baseline, not evidence of actual species.')
 summary={k:v for k,v in placement.items() if k not in ('assets','instances','observed_position_replacements')}
 summary.update(instance_counts={k:len(v) for k,v in result.items()},shrub_groups=dict(shrub_zones),grass_weed_counts={zone+'_'+group:n for (zone,group),n in counts.items()})
 print(json.dumps(summary,ensure_ascii=False,indent=2))
 if dry:return summary
 assert asset_hash
 # Source-stage is explicitly opt-in. Write self-contained placement first,
 # then meshes/manifest, and record input hashes. If interrupted rebuild
 # scene/relief before retry to avoid any accidental duplicate planting.
 placement['original_sha256']={'geometry_manifest':sha(mpath),'Verge10':sha(vpath)}
 out=data/'real_plants_placement.json'
 info['real_plants_v1']={'placement_file':out.name,'counts':summary['instance_counts'],'logical_shrub_replacements':sum(shrub_zones.values()),'removed_verge_stems':len(used_stems),'triangles_lod0':used_tri}
 for p,body in ((out,placement),(vpath,reduced),(mpath,info)):
  tmp=p.with_suffix(p.suffix+'.rp11tmp');tmp.write_text(json.dumps(body,ensure_ascii=False,separators=(',',':')),encoding='utf-8');tmp.replace(p)
 return summary
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--data',required=True);p.add_argument('--assets');p.add_argument('--dry-run',action='store_true')
 a=p.parse_args()
 assert a.dry_run or a.assets,'Actual asset package required before replacing anything'
 prepare(a.data,a.assets,a.dry_run)
