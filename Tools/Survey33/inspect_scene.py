import unreal as u,json
from pathlib import Path
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/Nikolskoe/Maps/Lvl_Nikolskoe_Survey31')
out={}
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 c=a.get_component_by_class(u.InstancedStaticMeshComponent)
 label=a.get_actor_label()
 if c:
  rows=[]
  for i in range(c.get_instance_count()):
   t=c.get_instance_transform(i,True);p=t.translation
   if -31000<p.x<40000 and -4000<-p.y<35000:rows.append([i,p.x*.01,-p.y*.01,p.z*.01,*[getattr(t.scale3d,k) for k in 'xyz']])
  sm=c.get_editor_property('static_mesh')
  if rows:out[label]=[sm.get_path_name(),str(sm.get_bounding_box()),rows]
 else:
  c=a.get_component_by_class(u.StaticMeshComponent)
  if c and label in ['Flight27_'+s for s in 'Homes10 Fences10 Gardens10 Street10 StreetSurface10 VillageDirt11 Verge10'.split()]:
   out[label]=[c.get_editor_property('static_mesh').get_path_name(),[str(k) for k in c.get_material_slot_names()],[m.get_name() for m in c.get_materials()]]
(Path(__file__).parent/'original.json').write_text(json.dumps(out))
u.log('INSPECTED '+str(len(out))+' '+str(u.EditorLoadingAndSavingUtils.save_map.__doc__))
