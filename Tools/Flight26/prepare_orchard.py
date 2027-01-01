"""Candidate-only selective orchard upgrade; existing roots retained exactly.
Place this file in Review13/orchard or any ReviewXX/orchard folder. It only
writes GeoSource/Flight12+ under the same project when explicitly invoked.
"""
import argparse,hashlib,json,math,re
from pathlib import Path
from collections import Counter,defaultdict
PROJECT=Path(__file__).resolve().parents[2]
CORRIDORS={'Druzhby':[(-245,225),(-208,238),(28,300)],'Molodezhnaya':[(-205,120),(-131,139),(12,176),(65,186)],'Central':[(-240,-15),(-158,24),(-61,51),(109,103),(285,154),(378,173)]}
QUOTAS={'Druzhby':10,'Molodezhnaya':8,'Central':10};KEYS=('Tree10_04','Tree10_05');BUDGET=440000
EXPECTED=[15338,5772,1302]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seg(x,y,a,b):
 ax,ay=a;bx,by=b;dx=bx-ax;dy=by-ay;t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
 return math.hypot(x-ax-t*dx,y-ay-t*dy)
def near(x,y):
 d={k:min(seg(x,y,a,b) for a,b in zip(line,line[1:])) for k,line in CORRIDORS.items()};k=min(d,key=d.get);return k,d[k]
def prepare(data,assets,dry=False):
 data=Path(data).resolve();assets=Path(assets).resolve();assert dry or (data.parent==(PROJECT/'GeoSource').resolve() and re.fullmatch(r'Flight(?:1[2-9]|[2-9]\d+)',data.name)),'refusing protected/noncandidate location'
 manifest=read(assets/'orchard_manifest.json');assert [m['triangles'] for m in manifest]==EXPECTED and all(m['roundtrip']=='PASS' for m in manifest)
 files=read(assets/'FILES_SHA256.json')
 for name,h in files.items():
  p=(assets/name).resolve();assert p.is_relative_to(assets) and p.is_file() and sha(p)==h,name
 mp=data/'geometry_manifest.json';g=read(mp);assert 'orchard_v1' not in g,'regenerate scene before retry';before={k:len(v) for k,v in g['groves'].items()};proxy={}
 for key in KEYS:
  vs=read(data/(key+'.mesh.json'))['v'];proxy[key]=[max(v[i] for v in vs)-min(v[i] for v in vs) for i in range(3)]
 src=manifest[0]['bounds_m'];dims=[b-a for a,b in zip(*src)];chosen=defaultdict(set);rows=[];audit=[];zones=Counter();candidates=defaultdict(list);cells=set()
 for key in KEYS:
  for i,t in enumerate(g['groves'][key]):
   x,y,z,yaw,s=t;zone,d=near(x,y)
   if d<=35 and -295<x<420 and -70<y<355 and 2.8<=s<=7.5:
    # House 2753 priority first selection if its existing orchard proxies fit.
    hero=zone=='Druzhby' and -230<x<-175 and 220<y<265
    candidates[zone].append((not hero,d,key,i,t))
 ranked={k:iter(sorted(candidates[k],key=lambda q:q[:4])) for k in QUOTAS};active=list(QUOTAS)
 while active:
  for zone in list(active):
   if zones[zone]>=QUOTAS[zone] or (len(rows)+1)*EXPECTED[0]>BUDGET:active.remove(zone);continue
   try:hero,d,key,i,t=next(ranked[zone])
   except StopIteration:active.remove(zone);continue
   x,y,z,yaw,s=t;cell=(math.floor(x/3.5),math.floor(y/3.5))
   if cell in cells:continue
   pd=proxy[key];sz=s*pd[2]/dims[2];sxy=s*(pd[0]+pd[1])/(dims[0]+dims[1]);sxy=max(sz*.68,min(sz*1.12,sxy));assert .2<sxy<2 and .4<sz<2
   row=[x,y,z,yaw,sxy,sxy,sz];rows.append(row);chosen[key].add(i);cells.add(cell);zones[zone]+=1;audit.append(dict(zone=zone,source_key=key,source_index=i,source_transform=t,new_transform=row,old_height_m=s*pd[2],new_height_m=sz*dims[2]))
 for key in KEYS:g['groves'][key]=[t for i,t in enumerate(g['groves'][key]) if i not in chosen[key]]
 n=len(rows);after={k:len(v) for k,v in g['groves'].items()};assert n==sum(before.values())-sum(after.values())==len(audit) and n<=28 and n*EXPECTED[0]<=BUDGET and n>0
 assert all(before[k]==after[k] for k in before if k not in KEYS);assert all(q['source_transform'][:4]==q['new_transform'][:4] for q in audit);assert len({tuple(q[:3]) for q in rows})==n
 out=dict(version=data.name,source_manifest_sha256=sha(assets/'orchard_manifest.json'),before=before,after=after,zone_counts=dict(zones),n=n,lod_triangles=[n*t for t in EXPECTED],budget=BUDGET,rows=rows,audit=audit,source_dimensions=dims,approximation='Existing garden types 04/05 were generic fruit trees; plausible apple silhouette, not confirmed individual species.')
 print(json.dumps({k:v for k,v in out.items() if k not in ('rows','audit')},indent=2))
 if not dry:
  g['orchard_v1']={'placement_file':'orchard_placement.json','count':n,'triangles_lod0':n*EXPECTED[0]}
  for p,body in ((data/'orchard_placement.json',out),(mp,g)):
   temp=p.with_suffix(p.suffix+'.orchardtmp');temp.write_text(json.dumps(body,separators=(',',':')),encoding='utf-8');temp.replace(p)
 return out
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--assets',default=str(Path(__file__).resolve().parent));p.add_argument('--dry-run',action='store_true');a=p.parse_args();prepare(a.data,a.assets,a.dry_run)
