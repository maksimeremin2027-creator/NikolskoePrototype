"""Eight visible remaining Flight14 forecourt stones; candidate only, reuse installed assets."""
import argparse,json,hashlib,math,re
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[2]
# exact Flight14 geometry root rows, NOT positional indices (may shift after stage regeneration).
# seq, source key, exact root, confirmed house id, screen side, source variant.
TARGETS=[(7,'Tree10_07',[-124.301,264.757,-9.764,133.7,1.863],'1415972756','right','bush_leafy_a'),(12,'Tree10_06',[-43.868,276.182,-11.049,152.6,2.14],'1415972750','right','hazel'),(13,'Tree10_07',[-21.982,291.296,-11.486,298.7,1.946],'1415972759','far-right','bush_leafy_a'),(14,'Tree10_07',[-10.576,285.206,-11.699,114.0,1.556],'1415972751','right','bush_leafy_a'),(15,'Tree10_06',[5.81,298.601,-11.957,192.6,1.829],'1415972760','right','bush_leafy_b'),(16,'Tree10_07',[-180.281,130.329,-7.787,57.7,1.356],'1415972732','right-center','bush_leafy_a'),(17,'Tree10_07',[-144.456,139.657,-8.526,8.8,2.211],'1415972733','right','hazel'),(23,'Tree10_07',[-33.723,160.0,-10.716,135.1,2.005],'1415972740','right','bush_leafy_a')]
TYPES={'bush_leafy_a':[2535,1554,777],'bush_leafy_b':[1830,983,433],'hazel':[11672,2554,1070]}
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def prepare(data,dry=False):
 data=Path(data).resolve();assert dry or (data.parent==(PROJECT/'GeoSource').resolve() and re.fullmatch(r'Flight(?:1[5-9]|[2-9]\d+)',data.name)),'protected/noncandidate'
 assets=PROJECT/'Review13/large_shrubs';manifest=read(assets/'large_shrub_manifest.json');assert len(manifest)==9 and all(r['roundtrip']=='PASS' for r in manifest)
 for name,digest in read(assets/'FILES_SHA256.json').items():assert sha(assets/name)==digest,name
 dims={};
 for sp,counts in TYPES.items():
  lods=sorted([m for m in manifest if m['source']==sp],key=lambda m:m['file']);assert [m['triangles'] for m in lods]==counts;dims[sp]=[b-a for a,b in zip(*lods[0]['bounds_m'])]
 path=data/'geometry_manifest.json';g=read(path);assert 'large_shrubs_residual_v1' not in g;assert g['large_shrubs_v1']['count']==60
 prior=read(data/'large_shrubs_placement.json');assert prior['n']==60;prev={tuple(a['source_transform'][:3]) for a in prior['audit']};assert len(prev)==60
 h=read(data/'house_index.json');before={k:len(v) for k,v in g['groves'].items()};keys=['Tree10_06','Tree10_07'];proxy={}
 for key in keys:
  vs=read(data/(key+'.mesh.json'))['v'];proxy[key]=[max(v[i] for v in vs)-min(v[i] for v in vs) for i in range(3)]
 selected={k:set() for k in keys};rows={sp:[] for sp in TYPES};audit=[]
 for seq,key,t,house,side,sp in TARGETS:
  assert tuple(t[:3]) not in prev;entry=h[seq-1];assert entry['id']==house
  matches=[i for i,row in enumerate(g['groves'][key]) if row==t];assert len(matches)==1,(seq,key,t,matches);idx=matches[0];assert idx not in selected[key];selected[key].add(idx)
  x,y,z,yaw,s=t;cx,cy,cz,ca,cp=entry['camera'];a=math.radians(ca);dx=x-cx;dy=y-cy;d=math.cos(a)*dx-math.sin(a)*dy;r=-math.sin(a)*dx-math.cos(a)*dy;assert 3.5<d<5.2 and .20<r/d<1.10,(seq,d,r/d)
  old_h=s*proxy[key][2];old_w=s*sum(proxy[key][:2])/2;want_h=min(1.40,max(.90,old_h*.68));want_w=min(2.40,old_w*.70);md=dims[sp];sz=want_h/md[2];sxy=min(want_w/(sum(md[:2])/2),sz*1.35);assert .1<sxy<2.5 and .1<sz<2.5
  new=[x,y,z,yaw,sxy,sxy,sz];rows[sp].append(new);new_w=sxy*sum(md[:2])/2
  audit.append(dict(seq=seq,house_id=house,source_link=entry['link'],camera=entry['camera'],key=key,source_index=idx,source_transform=t,new_transform=new,variant=sp,visible_side=side,camera_depth_m=d,camera_right_ratio=r/d,old_height_m=old_h,new_height_m=want_h,old_width_m=old_w,new_width_m=new_w,source_screenshot=f'house_{seq:03}.png',evidence='Actual Flight14 screenshot and exact projected root; source link for review, current species/height not proven. Preserve other hedges.'))
 for key in keys:g['groves'][key]=[r for i,r in enumerate(g['groves'][key]) if i not in selected[key]]
 after={k:len(v) for k,v in g['groves'].items()};n=sum(map(len,rows.values()));assert n==8==sum(before.values())-sum(after.values())==len(audit);assert all(before[k]==after[k] for k in before if k not in keys);assert all(r['source_transform'][:4]==r['new_transform'][:4] and r['new_width_m']<r['old_width_m'] and r['new_height_m']<r['old_height_m'] for r in audit)
 tris=[sum(len(rows[k])*TYPES[k][i] for k in rows) for i in range(3)];assert tris[0]<40000
 out=dict(version=data.name,source_sha256=sha(assets/'large_shrub_manifest.json'),prior_sha256=sha(data/'large_shrubs_placement.json'),n=n,before=before,after=after,rows=rows,audit=audit,lod_triangles=tris,note='8 exact visible front roots replaced; remaining hedges untouched; no current botanical accuracy claim.')
 print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2,ensure_ascii=True))
 if not dry:
  g['large_shrubs_residual_v1']={'placement_file':'large_shrubs_residual_placement.json','count':n,'triangles_lod0':tris[0]}
  for p,body in ((data/'large_shrubs_residual_placement.json',out),(path,g)):
   tmp=p.with_suffix(p.suffix+'.residualtmp');tmp.write_text(json.dumps(body,separators=(',',':')),encoding='utf8');tmp.replace(p)
 return out
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--dry-run',action='store_true');a=p.parse_args();prepare(a.data,a.dry_run)