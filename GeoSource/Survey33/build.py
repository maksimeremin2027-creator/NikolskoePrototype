from pathlib import Path
import sys,json,shutil,importlib,math
base=Path(__file__).resolve().parent
src=base.parent/'Survey31'
manifest=json.loads((src/'geometry_manifest.json').read_bytes())
export=(src/'export_fbx.py').read_text(encoding='utf-8')
export=export.replace("  pole_style=mats[poly.material_index]","""  if mats[poly.material_index].startswith('RFRRoof_') and len(poly.vertices)==4:
   delta=mesh.vertices[poly.vertices[3]].co-mesh.vertices[poly.vertices[0]].co
   if delta.z>2.0 and (mesh.vertices[poly.vertices[1]].co-mesh.vertices[poly.vertices[0]].co).length<.2:
    tangent=Vector((delta.y,-delta.x,0)).normalized()
    bitangent=delta.normalized()
    oblique=True
  pole_style=mats[poly.material_index]""")
export=export.replace("elif mats[poly.material_index].startswith('RFRRoof_'):","elif mats[poly.material_index].startswith('RFRRoof_') and oblique:")
(base/'export_fbx.py').write_text(export,encoding='utf-8')
ops=[importlib.import_module(n) for n in ('memorial','north','central','molo','druzhby','lanes','rut') if (base/(n+'.py')).exists()]
for entry in manifest['meshes']:
 name=entry['name']
 if sys.argv[1:] and name not in sys.argv[1:]: continue
 f=name+'.mesh.json'
 m=json.loads((src/f).read_bytes());mats=set(m['m']);nf=len(m['f'])
 for op in ops:op.apply(name,m)
 remove=set(m.pop('remove',[]))
 if len(m['f'])==nf and not remove:continue
 assert len(m['m'])==len(m['f'])
 assert all(0<=i<nf for i in remove)
 for k in ('m','f'):m[k]=[v for i,v in enumerate(m[k]) if i not in remove]
 assert set(m['m'])==mats,(name,mats^set(m['m']))
 used=sorted({v for face in m['f'] for v in face})
 assert used[0]>=0 and used[-1]<len(m['v'])
 vi={k:i for i,k in enumerate(used)}
 m['v']=[m['v'][i] for i in used]
 m['f']=[[vi[i]for i in face]for face in m['f']]
 (base/f).write_text(json.dumps(m,separators=(',',':'),allow_nan=False))
 print(name,len(remove),len(m['f'])-nf+len(remove),len(m['f']))
manifest['meshes']=[e for e in manifest['meshes'] if (base/(e['name']+'.mesh.json')).exists()]
(base/'geometry_manifest.json').write_text(json.dumps(manifest))

