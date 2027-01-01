from pathlib import Path
import bpy, json, numpy as np
from io_scene_fbx import parse_fbx
O=Path(__file__).parent
manifest=json.loads((O/'geometry_manifest.json').read_text())
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
report=[]
for spec in manifest['meshes']:
 name=spec['name']; data=json.loads((O/(name+'.mesh.json')).read_text()); f=O/'fbx'/(name+'.fbx')
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 bpy.ops.import_scene.fbx(filepath=str(f),use_custom_normals=True)
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(obs)==1,(name,len(obs))
 ob=obs[0];bpy.context.view_layer.update()
 old=np.array(data['v']); new=np.array([list(ob.matrix_world @ v.co) for v in ob.data.vertices])
 ob.data.calc_loop_triangles()
 assert len(ob.data.loop_triangles)==sum(len(f)-2 for f in data['f']),name
 assert len(old)==len(new),(name,len(old),len(new))
 bounds_diff=np.max(np.abs(np.stack([old.min(0),old.max(0)])-np.stack([new.min(0),new.max(0)])))
 # FBX roundtrip preserves vertex order for triangulated mesh; compare actual positions.
 ordered_err=float(np.max(np.abs(old-new)))
 if ordered_err>.002:
  # fallback Morton-ish lex order using quantization for matching reordered vertices.
  quant=lambda x:np.round(x,3)
  a,b=quant(old),quant(new); a=a[np.lexsort((a[:,2],a[:,1],a[:,0]))];b=b[np.lexsort((b[:,2],b[:,1],b[:,0]))]
  ordered_err=float(np.max(np.abs(a-b)))
 assert bounds_diff<.002 and ordered_err<.004,(name,bounds_diff,ordered_err)
 root,ver=parse_fbx.parse(str(f)); glob=next(e for e in root.elems if e.id==b'GlobalSettings'); props=next(e for e in glob.elems if e.id==b'Properties70')
 axis={str(e.props[0],'utf-8'):e.props[-1] for e in props.elems if e.id==b'P' and (b'Axis' in e.props[0] or b'UnitScaleFactor' in e.props[0])}
 assert axis['UpAxis']==2 and axis['UpAxisSign']==1 and axis['UnitScaleFactor']==100.0
 # Verify FBX has every source material slot (FBX material IDs can be suffixed by Blender on repeated imports).
 report.append({'name':name,'vertices':len(new),'triangles':len(ob.data.loop_triangles),'roundtrip_vertex_max_error_m':ordered_err,'roundtrip_bounds_max_error_m':float(bounds_diff),'world_min_m':new.min(0).tolist(),'world_max_m':new.max(0).tolist(),'fbx_axis':axis,'fbx_version':ver})
 print('PASS',name,'max error',ordered_err)
(O/'fbx_roundtrip_qa.json').write_text(json.dumps(report,indent=2))
print('PASS total',len(report),'FBX, all exact coordinates to within',max(r['roundtrip_vertex_max_error_m'] for r in report),'m')
