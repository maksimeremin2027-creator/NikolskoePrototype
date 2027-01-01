"""Near-camera replacement of existing large Tree10_06/07 proxies only.
Flight13+ candidate source stage; read-only --dry-run permitted everywhere.
Must run after small shrub/grass stage (size bands are disjoint).
"""
import argparse,hashlib,json,math,re
from pathlib import Path
from collections import Counter,defaultdict
PROJECT=Path(__file__).resolve().parents[2]
# Actual Flight12 fly.py tour coordinates and UE yaw; R03/R05/R06/R07 are
# the street-length views corresponding to inspected 00133/135/136/137.
# Group first-house R01/R02, long Druzby, Molodezhnaya, central views.
VIEWS={
 'DruzhbyFirst':[(-202.64,238.55,-157),(-202.64,238.55,-105)],
 'DruzhbyLongA':[(-162.46,249.01,-3)],
 'DruzhbyLongB':[(-74.33,272.5,33),(-74.33,272.5,-49)],
 'MolodezhnayaA':[(-154,131.55,-44)],
 'MolodezhnayaB':[(-54.32,158.73,-13)],
 'Central':[ (169.65,118.13,-116),(85.47,92.78,95),(85.47,92.78,170)]}
QUOTAS={'DruzhbyFirst':4,'DruzhbyLongA':7,'DruzhbyLongB':7,'MolodezhnayaA':7,'MolodezhnayaB':7,'Central':4}
HOUSE_SEQUENCES=(2,3,6,7,10,12,13,14,15,16,17,23)
KEYS=('Tree10_06','Tree10_07');EXPECTED={'bush_leafy_a':[2535,1554,777],'bush_leafy_b':[1830,983,433],'hazel':[11672,2554,1070]};BUDGET=280000
MAX_HAZEL=12;MAX_B=12

def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def view_score(x,y,poses):
 best=None
 for pose in poses:
  cx,cy,yaw=pose[:3];limit=pose[3] if len(pose)>3 else 55;dx,dy=x-cx,y-cy;d=math.hypot(dx,dy)
  if d<.2 or d>limit:continue
  # UE yaw direction x+ east, y+ south; convert to GIS north-positive y.
  a=math.radians(yaw);cos=(math.cos(a)*dx-math.sin(a)*dy)/d
  if cos<math.cos(math.radians(57)) and d>9:continue
  # Prefer near, central view; allow very near foreground side shrubs.
  score=d+(1-cos)*max(2,d*.4)
  if best is None or score<best:best=score
 return best

def prepare(data,assets,dry=False):
 data=Path(data).resolve();assets=Path(assets).resolve();assert dry or (data.parent==(PROJECT/'GeoSource').resolve() and re.fullmatch(r'Flight(?:1[3-9]|[2-9]\d+)',data.name)),'refusing protected/noncandidate location'
 manifest=read(assets/'large_shrub_manifest.json');assert len(manifest)==9 and all(m['roundtrip']=='PASS' for m in manifest);files=read(assets/'FILES_SHA256.json')
 for name,h in files.items():
  p=(assets/name).resolve();assert p.is_relative_to(assets) and p.is_file() and sha(p)==h,name
 defs={}
 for k,tri in EXPECTED.items():
  lods=[m for m in manifest if m['source']==k];lods.sort(key=lambda m:m['file']);assert [m['triangles'] for m in lods]==tri
  defs[k]={'lods':lods,'dims':[b-a for a,b in zip(*lods[0]['bounds_m'])]}
 mp=data/'geometry_manifest.json';g=read(mp);assert 'large_shrubs_v1' not in g,'regenerate scene before retry';before={k:len(v) for k,v in g['groves'].items()};proxy={}
 for key in KEYS:
  vs=read(data/(key+'.mesh.json'))['v'];proxy[key]=[max(v[i] for v in vs)-min(v[i] for v in vs) for i in range(3)]
 selected=defaultdict(set);rows={k:[] for k in defs};audit=[];zones=Counter();types=Counter();candidates=defaultdict(list);cost=0
 # Reserve 24 placements for the actual 12 obstructed facade viewpoints in
 # gallery13_houses contact sheets (sequence positions ordered by house_index).
 house_index=read(data/'house_index.json');assert len(house_index)==26,'actual house gallery index missing'
 views={};quotas={}
 for seq in HOUSE_SEQUENCES:
  h=house_index[seq-1];cx,cy,cz,yaw,pitch=h['camera'];dist=math.hypot(h['x']-cx,h['y']-cy);key='House%02d_%s'%(seq,h['id']);views[key]=[(cx,cy,yaw,min(55,max(10,dist+6)))];quotas[key]=2
 views.update(VIEWS);quotas.update(QUOTAS);assert sum(quotas.values())==60
 for key in KEYS:
  for i,t in enumerate(g['groves'][key]):
   x,y,z,yaw,s=t
   if not .95<=s<=3.5:continue # earlier branch upgrade handles .45..90
   for zone,poses in views.items():
    score=view_score(x,y,poses)
    if score is not None:
     # Prefer visible, larger stone-like blobs, not outlying foliage.
     oldh=s*proxy[key][2];candidates[zone].append((score-1.6*min(oldh,2.2),score,key,i,t))
 ranked={k:iter(sorted(candidates[k],key=lambda q:q[:4])) for k in quotas};active=list(quotas);roots=set()
 while active:
  for zone in list(active):
   if zones[zone]>=quotas[zone]:active.remove(zone);continue
   try:_,score,key,i,t=next(ranked[zone])
   except StopIteration:active.remove(zone);continue
   if i in selected[key] or tuple(t[:3]) in roots:continue
   x,y,z,yaw,s=t;pd=proxy[key];oldh=s*pd[2];oldw=s*(pd[0]+pd[1])/2
   # Keep one full low dense bush or foliage-branch silhouette. Hazel is
   # reserved for larger bushes with visible stems and capped count; sparse
   # yellowish B inserted occasionally (September reference plausibility).
   variant='hazel' if s>1.3 and types['hazel']<MAX_HAZEL and (zones[zone]+i)%4==0 else 'bush_leafy_b' if types['bush_leafy_b']<MAX_B and (zones[zone]+i)%6==0 else 'bush_leafy_a'
   if cost+EXPECTED[variant][0]>BUDGET:variant='bush_leafy_a'
   if cost+EXPECTED[variant][0]>BUDGET:active.remove(zone);continue
   # Lower old facades-obscuring huge shrubs, never widen beyond previous
   # footprint or above safe 1.65m. Scale dimensions relative to real meshes.
   dims=defs[variant]['dims'];want_h=min(1.65,max(.62,oldh*.74));want_w=min(2.20,oldw*.78);sz=want_h/dims[2];sxy=min(want_w/((dims[0]+dims[1])*.5),sz*1.32)
   assert 0.1<sxy<2.5 and .1<sz<2.5 and all(math.isfinite(a) for a in t)
   row=[x,y,z,yaw,sxy,sxy,sz];rows[variant].append(row);selected[key].add(i);roots.add(tuple(t[:3]));zones[zone]+=1;types[variant]+=1;cost+=EXPECTED[variant][0]
   audit.append(dict(zone=zone,source_key=key,source_index=i,source_transform=t,new_transform=row,variant=variant,old_height_m=oldh,new_height_m=want_h,old_width_m=oldw,new_width_m=sxy*(dims[0]+dims[1])*.5))
 for key in KEYS:g['groves'][key]=[t for i,t in enumerate(g['groves'][key]) if i not in selected[key]]
 n=sum(map(len,rows.values()));after={k:len(v) for k,v in g['groves'].items()};assert n==sum(before.values())-sum(after.values())==len(audit) and n<=60 and cost<=BUDGET and n>0
 assert all(before[k]==after[k] for k in before if k not in KEYS);assert all(q['source_transform'][:4]==q['new_transform'][:4] and q['old_width_m']>=q['new_width_m'] and q['new_height_m']<=1.65 for q in audit);assert len(roots)==n
 out=dict(version=data.name,source_manifest_sha256=sha(assets/'large_shrub_manifest.json'),before=before,after=after,zone_counts=dict(zones),variant_counts=dict(types),n=n,lod_triangles=[sum(len(rows[k])*EXPECTED[k][i] for k in rows) for i in range(3)],budget=BUDGET,rows=rows,audit=audit,assets=defs,note='Only preexisting large Tree10_06/07 roots; two foliage-card shrubs and whole multi-stem hazel scaled; no claim exact plant species.')
 print(json.dumps({k:v for k,v in out.items() if k not in ('rows','audit','assets')},indent=2))
 if not dry:
  g['large_shrubs_v1']={'placement_file':'large_shrubs_placement.json','count':n,'triangles_lod0':cost}
  for p,body in ((data/'large_shrubs_placement.json',out),(mp,g)):
   temp=p.with_suffix(p.suffix+'.shrubs13tmp');temp.write_text(json.dumps(body,separators=(',',':')),encoding='utf-8');temp.replace(p)
 return out
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--assets',default=str(Path(__file__).resolve().parent));p.add_argument('--dry-run',action='store_true');a=p.parse_args();prepare(a.data,a.assets,a.dry_run)
