"""Run with standard Python then export_fbx.py via Blender. Base Flight27 stays immutable."""
from pathlib import Path
import json,sys,shutil
import streets,field,facade,frontage,junction,approaches
out=Path(__file__).resolve().parent
src=out.parent/'Flight27'
shutil.copyfile(src/'house_index.json',out/'house_index.json')
names='Street10 StreetSurface10 VillageDirt11 Homes10 Fences10 Gardens10 Verge10'.split()
manifest=json.loads((src/'geometry_manifest.json').read_bytes())
manifest['meshes']=[d for d in manifest['meshes'] if d['name'] in names]
(out/'geometry_manifest.json').write_text(json.dumps({k:manifest[k] for k in ('meshes','materials')}))
for name in sys.argv[1:] or names:
 path=name+'.mesh.json'
 m=json.loads((src/path).read_bytes());mats=set(m['m'])
 old=len(m['f'])
 streets.apply(name,m)
 frontage.apply(name,m)
 if name=='Homes10':facade.apply(m)
 if name=='Street10':facade.apply_street(m)
 field.apply(name,m)
 junction.apply(name,m)
 approaches.apply(name,m)
 streets.cleanup(name,m)
 assert len(m['f'])==len(m['m']) and set(m['m'])<=mats
 order=sorted(set(j for f in m['f'] for j in f));index={i:j for j,i in enumerate(order)}
 m['v']=[m['v'][j] for j in order]
 m['f']=[[index[i] for i in f] for f in m['f']]
 (out/path).write_text(json.dumps(m,separators=(',',':'),allow_nan=False))
 print(name,old,'->',len(m['f']),mats-set(m['m']),flush=True)

