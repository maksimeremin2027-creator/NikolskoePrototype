"""Deterministic source-stage selection of plausible source-derived deciduous trees.
Never writes Flight10; only explicit Flight11/12 source-stage; dry-run read-only.
"""
import argparse,hashlib,json,math
from pathlib import Path
from collections import Counter,defaultdict
PROJECT=Path(__file__).resolve().parents[2]
CORRIDORS={'Druzhby':[(-245,225),(-208,238),(28,300)],'Molodezhnaya':[(-205,120),(-131,139),(12,176),(65,186)],'Central':[(-240,-15),(-158,24),(-61,51),(109,103),(285,154),(378,173)]}
QUOTAS={'Druzhby':48,'Molodezhnaya':38,'Central':48}
KINDS={f'Tree10_{i:02}':('birch' if i<2 else 'oak') for i in range(4)}
BUDGET=510000
EXPECTED={'birch':[2832,1676,757],'oak':[4384,2626,1191]}

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def seg(x,y,a,b):
 ax,ay=a;bx,by=b;dx=bx-ax;dy=by-ay;t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
 return math.hypot(x-ax-t*dx,y-ay-t*dy)
def nearest(x,y):
 distances={k:min(seg(x,y,a,b) for a,b in zip(line,line[1:])) for k,line in CORRIDORS.items()}
 k=min(distances,key=distances.get);return k,distances[k]
def models(folder):
 folder=Path(folder).resolve();m=folder/'tree_manifest.json';rows=read(m);files=read(folder/'FILES_SHA256.json')
 for name,h in files.items():
  p=(folder/name).resolve();assert p.is_relative_to(folder) and p.is_file() and sha(p)==h,name
 assert len(rows)==6 and all(r['roundtrip']=='PASS' for r in rows)
 defs={}
 for species,counts in EXPECTED.items():
  lods=[next(r for r in rows if r['file']==f'{species}_tree_LOD{i}.fbx') for i in range(3)]
  assert [r['triangles'] for r in lods]==counts and all(len(r['materials'])==2 and all(p['uv']==1 for p in r['parts']) for r in lods)
  bounds=lods[0]['bounds_m'];dims=[b-a for a,b in zip(*bounds)]
  defs[species]={'lods':lods,'dimensions_m':dims,'texture_files':{'bark':f'{species}_tree_0.png','normal':f'{species}_tree_1_NormalDX.png','rough':f'{species}_tree_2.png','leaves':f'{species}_tree_3.png'}}
 return defs,sha(m)
def prepare(data,folder,dry=False):
 data=Path(data).resolve();allowed=[(PROJECT/'GeoSource'/v).resolve() for v in ('Flight11','Flight25')];assert dry or data in allowed,'Refusing writes outside candidate GeoSource'
 mp=data/'geometry_manifest.json';info=read(mp);assert 'real_trees_v1' not in info,'Already prepared: rebuild scene before retry'
 defs,mhash=models(folder);groves=info['groves'];before=Counter({k:len(v) for k,v in groves.items()});proxy={}
 for key in KINDS:
  vv=read(data/(key+'.mesh.json'))['v'];bounds=[[min(v[i] for v in vv) for i in range(3)],[max(v[i] for v in vv) for i in range(3)]];proxy[key]=[b-a for a,b in zip(*bounds)]
 candidates=defaultdict(list)
 for key,species in KINDS.items():
  for i,t in enumerate(groves[key]):
   x,y,z,yaw,s=t;zone,d=nearest(x,y)
   if d>33 or not (-295<x<420 and -70<y<355) or not 4.0<=s<=14.0:continue
   # Explicit well birch and visible first-house specimens are always first.
   hero=zone=='Druzhby' and (math.hypot(x+193,y-234)<1.5 or math.hypot(x+207,y-251)<1.5)
   candidates[zone].append((not hero,d,key,i,t))
 selected=defaultdict(set);instances={k:[] for k in defs};log=[];zone_counts=Counter();cost=0;cells=set()
 # Round-robin zones to avoid overspending all geometry in one street.
 ranked={k:iter(sorted(candidates[k],key=lambda q:q[:4])) for k in QUOTAS};active=list(QUOTAS)
 while active:
  for zone in list(active):
   if zone_counts[zone]>=QUOTAS[zone]:active.remove(zone);continue
   try:hero,d,key,i,t=next(ranked[zone])
   except StopIteration:active.remove(zone);continue
   x,y,z,yaw,s=t;species=KINDS[key];cell=(int(math.floor(x/4)),int(math.floor(y/4)))
   if cell in cells:continue
   tri=EXPECTED[species][0]
   if cost+tri>BUDGET:active.remove(zone);continue
   # Preserve old proxy HEIGHT and nearest original canopy width; modest XY
   # anisotropy avoids widening too much into houses or road. No new roots.
   pd=proxy[key];md=defs[species]['dimensions_m'];height=s*pd[2];sz=height/md[2]
   srcw=(md[0]+md[1])/2;want=s*(pd[0]+pd[1])/2;sxy=max(sz*.68,min(sz*1.14,want/srcw))
   assert .5<sz<4.2 and .35<sxy<4.6 and all(math.isfinite(a) for a in t)
   row=[x,y,z,yaw,sxy,sxy,sz];instances[species].append(row);selected[key].add(i);cells.add(cell);zone_counts[zone]+=1;cost+=tri
   log.append(dict(zone=zone,source_key=key,source_index=i,source_transform=t,new_transform=row,species_approx=species,old_height_m=height,new_height_m=md[2]*sz,old_width_m=want,new_width_m=srcw*sxy))
 for key in KINDS:groves[key]=[t for i,t in enumerate(groves[key]) if i not in selected[key]]
 n=sum(map(len,instances.values()));after=Counter({k:len(v) for k,v in groves.items()})
 assert n==sum(before.values())-sum(after.values())==len(log) and n<=sum(QUOTAS.values()) and cost<=BUDGET
 assert all(before[k]==after[k] for k in before if k not in KINDS)
 assert all(q['source_transform'][:4]==q['new_transform'][:4] for q in log)
 assert len({tuple(q['source_transform'][:3]) for q in log})==n
 counts={k:len(v) for k,v in instances.items()}
 assert n>0 and all(counts.values()),counts
 report=dict(schema=1,version=data.name,coordinate_system='east north meters; Unreal x*100,-y*100,z*100',source_license='CC0 TerrainTale, ambientCG; ez-tree MIT attribution',source_manifest_sha256=mhash,assets=defs,instances=instances,original_groves_before=dict(before),original_groves_after=dict(after),replacement_audit=log,instance_counts=counts,zone_counts=dict(zone_counts),total_lod_triangles=[sum(counts[k]*EXPECTED[k][i] for k in counts) for i in range(3)],instance_triangle_budget=BUDGET,original_sha256=sha(mp),note='Only source kinds 00–03 selected; 04/05 existing fruit trees and 06/07 bushes remain untouched. Existing positions/yaw exactly preserved. Tree identities/colors are plausible approximations, not known species.')
 print(json.dumps({k:v for k,v in report.items() if k not in ('assets','instances','replacement_audit')},ensure_ascii=False,indent=2))
 if dry:return report
 info['real_trees_v1']={'placement_file':'real_trees_placement.json','counts':counts,'triangle_cost_lod0':cost}
 for p,v in [(data/'real_trees_placement.json',report),(mp,info)]:
  temp=p.with_suffix(p.suffix+'.rt11tmp');temp.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')),encoding='utf-8');temp.replace(p)
 return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--assets',default=str(PROJECT/'Review11/real_trees_assets'));p.add_argument('--dry-run',action='store_true');a=p.parse_args();prepare(a.data,a.assets,a.dry_run)
