"""Light-only A/B duplicate of verified Flight15. Mesh/material assets shared read-only."""
from pathlib import Path
import unreal,json,hashlib
PROJECT=Path(unreal.Paths.project_dir()).resolve();DATA=PROJECT/'GeoSource/Flight16'
MESHROOT='/Game/Nikolskoe/Flight16';SOURCE='/Game/Nikolskoe/Maps/Lvl_Nikolskoe_Flight15';LEVEL='/Game/Nikolskoe/Maps/Lvl_Nikolskoe_Flight16'
LIB=unreal.EditorAssetLibrary;LEV=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);ED=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem);ACT=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert LEV and ED and ACT and LIB.does_asset_exist(SOURCE) and not LIB.does_asset_exist(LEVEL)
source_file=PROJECT/'Content/Nikolskoe/Maps/Lvl_Nikolskoe_Flight15.umap';old_sha=hashlib.sha256(source_file.read_bytes()).hexdigest()
assert LEV.load_level(SOURCE)
def vec(v):return [round(float(v.x),5),round(float(v.y),5),round(float(v.z),5)]
def rot(r):return [round(float(r.pitch),5),round(float(r.yaw),5),round(float(r.roll),5)]
def snapshot(version):
 out={};instances=0;paths=set()
 for a in ACT.get_all_level_actors():
  key=a.get_actor_label().removeprefix(version+'_');assert key not in out,key
  row={'class':a.get_class().get_name(),'location':vec(a.get_actor_location()),'rotation':rot(a.get_actor_rotation()),'scale':vec(a.get_actor_scale3d()),'mesh_components':[]}
  for c in a.get_components_by_class(unreal.StaticMeshComponent):
   mesh=c.get_editor_property('static_mesh'); mp=mesh.get_path_name() if mesh else None;ms=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())];paths.update(x for x in [mp,*ms] if x)
   z=dict(mesh=mp,materials=ms,collision=str(c.get_collision_enabled()),relative=[vec(c.get_editor_property('relative_location')),rot(c.get_editor_property('relative_rotation')),vec(c.get_editor_property('relative_scale3d'))])
   if isinstance(c,unreal.InstancedStaticMeshComponent):
    n=c.get_instance_count();inst=[]
    for i in range(n):
     tr=c.get_instance_transform(i,True);assert tr is not None
     inst.append([vec(tr.translation),rot(tr.rotation.rotator()),vec(tr.scale3d)])
    z.update(instances=n,instance_transform_sha=hashlib.sha256(json.dumps(inst,separators=(',',':')).encode()).hexdigest());instances+=n
   row['mesh_components'].append(z)
  out[key]=row
 return out,len(out),instances,sorted(paths)
before,count,inst,assets=snapshot('Flight15')
assert inst>7900 and all('/Game/Nikolskoe/Flight16/' not in a for a in assets)
assert LIB.duplicate_asset(SOURCE,LEVEL),'Duplicate level failed; do not mutate source'
assert LEV.load_level(LEVEL);assert 'Lvl_Nikolskoe_Flight16' in ED.get_editor_world().get_path_name()
for actor in ACT.get_all_level_actors():
 label=actor.get_actor_label()
 if label.startswith('Flight15_'):actor.set_actor_label('Flight16_'+label[len('Flight15_'):])
after,count2,inst2,assets2=snapshot('Flight16')
assert before==after and count==count2 and inst==inst2 and assets==assets2,'Duplicated level differs from source geometry/transform/material snapshot'
# Existing photo sky is shared read-only; derived report is a reference, not a new import.
source_report=PROJECT/'Saved/QA_RealSky_Flight15_Import.json';sky=json.loads(source_report.read_text(encoding='utf-8-sig'));assert sky['version']=='Flight15';sky['source_version']='Flight15';sky['shared_readonly']=True;sky['source_report_sha256']=hashlib.sha256(source_report.read_bytes()).hexdigest();sky['version']='Flight16';(PROJECT/'Saved/QA_RealSky_Flight16_Import.json').write_text(json.dumps(sky,ensure_ascii=False,indent=2),encoding='utf-8')
exec((PROJECT/'Tools/Flight16/install_daylight_refine.py').read_text(encoding='utf-8-sig'))
final,count3,inst3,assets3=snapshot('Flight16');assert before==final and count==count3 and inst==inst3 and assets==assets3,'Light-only hook altered source geometry or material references'
assert LEV.save_current_level();assert hashlib.sha256(source_file.read_bytes()).hexdigest()==old_sha,'Original Flight15 map changed'
report={'source':SOURCE,'candidate':LEVEL,'source_map_sha256':old_sha,'geometry_snapshot_sha256':hashlib.sha256(json.dumps(before,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'actors':count,'instances':inst,'distinct_mesh_material_paths':assets,'exact_snapshot_before_duplicate_after_daylight':True,'new_mesh_material_assets':0,'shared_readonly':True,'runtime_visual_pending':True}
(PROJECT/'Saved/QA_Flight16_DaylightClone.json').write_text(json.dumps(report,indent=2),encoding='utf-8');unreal.log('FLIGHT16_DAYLIGHT_CLONE_SAVED '+str(count)+' '+str(inst)+' '+LEVEL)