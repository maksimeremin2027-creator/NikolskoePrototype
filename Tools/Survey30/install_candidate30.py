"""Survey30 isolated candidate map derived from frozen Survey29, NOT Flight27 regeneration. Never launch here. Refuse all changes without exact final SourceReady and selected native FBX proof. Only integrator-owned guarded commandlet may invoke."""
from pathlib import Path
import hashlib,json,runpy
P=Path(__file__).resolve().parents[2]; G=P/'GeoSource/Survey30'; I=P/'ReviewSurvey30'; READY=I/'Survey30_source_ready_receipt.json'
H=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
assert READY.is_file(),'Survey30 SourceReady missing; candidate skeleton only'
Q=json.loads(READY.read_bytes());assert Q['status']=='SURVEY30_SOURCE_READY_NATIVE_BUILD_AUTHORIZED' and Q['parent_map_sha256']=='df4855282c1eec2fd28caf75a3dba616084a4607c6e881ae3b0e08371bd40043' and Q['native_build_authorized'] is True
assert H(P/'Content/Nikolskoe/Maps/Lvl_Nikolskoe_Survey29.umap')==Q['parent_map_sha256']
for rel,expected in Q['source_hashes'].items():
 q=(P/rel).resolve();assert q.is_relative_to(P) and H(q)==expected,(rel,expected)
selected=Q['changed_meshes'];assert selected and set(selected)<=set(['Fences10','Gardens10','Street10','StreetSurface10','VillageDirt11','Verge10','Homes10']) and len(selected)==len(set(selected))
assert set(Q['native_export_sha256'])=={n+'.fbx' for n in selected}
for n,h in Q['native_export_sha256'].items():assert H(G/'fbx'/n)==h
# Exact source dependency helper defines import_one/assign_collision; do not execute its original main.
src=P/'Tools/import_nikolskoe.py';assert H(src)=='6115d5eeb0e8387ea278d4c524db3ad46b67dd42a9362e465696902ce0612c58';exec(src.read_text(encoding='utf-8-sig').split('try:\n    manifest=')[0])
DATA=G;MESHROOT='/Game/Nikolskoe/Survey30';LEVEL='/Game/Nikolskoe/Maps/Lvl_Nikolskoe_Survey30';BASE='/Game/Nikolskoe/Maps/Lvl_Nikolskoe_Survey29';assert not LIB.does_asset_exist(LEVEL) and not LIB.does_directory_exist(MESHROOT),'Fresh isolated candidate required; archive only verified candidate output before retry'
assert LIB.make_directory(MESHROOT);assert LEV.load_level(BASE);world=ED.get_editor_world();assert world.get_path_name().startswith(BASE+'.')
unreal.SystemLibrary.execute_console_command(world,'Interchange.FeatureFlags.Import.FBX 0')
actors=ACT.get_all_level_actors();by={}
for name in selected:
 matches=[a for a in actors if a.get_actor_label()=='Flight27_'+name];assert len(matches)==1,(name,len(matches));by['Flight27_'+name]=matches[0]
manifest=json.loads((G/'geometry_manifest.json').read_bytes());entries={v['name']:v for v in manifest['meshes']};report={};approved_new=Q['approved_new_material_roles'];assert set(approved_new)<=set(['DR2756GatePaving'])
for name in selected:
 entry=entries[name];a=by['Flight27_'+name];c=a.get_component_by_class(unreal.StaticMeshComponent);assert c
 prior=c.get_editor_property('static_mesh');assert prior.get_path_name().startswith('/Game/Nikolskoe/Survey29/'+name+'.')
 old_materials={str(k):c.get_material(i) for i,k in enumerate(c.get_material_slot_names())};assert all(old_materials.values())
 previous_profile=str(c.get_collision_profile_name());previous_enum=c.get_collision_enabled();tx=c.get_world_transform();expected_profile='BlockAll' if entry['category'] in ('terrain','road','bridge','buildings') else 'NoCollision';assert previous_profile==expected_profile
 mesh,center,extent=import_one(name);assert mesh.get_path_name().startswith(MESHROOT+'/'+name+'.');keys=[str(k.get_editor_property('material_slot_name'))for k in mesh.get_editor_property('static_materials')];assert len(set(keys))==len(keys)
 mats=dict(old_materials)
 if name=='Fences10' and 'DR2756GatePaving' in approved_new:
  role='DR2756GatePaving';g=approved_new[role];hp=P/g['hook_path'];assert H(hp)==g['hook_sha256'];assert H(DATA/'Fences10.mesh.json')==g['approved_source_fences_sha256'];mats[role]=runpy.run_path(str(hp))['create_material'](P,DATA,g['approved_source_fences_sha256'],g['approved_face_indices'])
 assert set(keys)==set(mats),(name,set(keys)-set(mats),set(mats)-set(keys))
 for i,k in enumerate(keys):mesh.set_material(i,mats[k])
 assign_collision(mesh,entry['category']);assert LIB.save_loaded_asset(mesh,False)
 c.modify();assert c.set_static_mesh(mesh)
 for i,k in enumerate(keys):
  if c.get_material(i)!=mats[k]:c.set_material(i,mats[k])
 assert all(c.get_material(i)==mats[k] for i,k in enumerate(keys));assert str(c.get_collision_profile_name())==previous_profile and c.get_collision_enabled()==previous_enum
 assert c.get_world_transform().translation==tx.translation and c.get_world_transform().rotation==tx.rotation and c.get_world_transform().scale3d==tx.scale3d
 report[name]={'actor_label':a.get_actor_label(),'old_mesh':prior.get_path_name(),'new_mesh':mesh.get_path_name(),'material_slots':{k:mats[k].get_path_name() for k in keys},'collision':previous_profile,'collision_enum':str(previous_enum),'transform_unchanged':True}
# Future approved native-only candidate patches are explicit exact module hashes and named methods; never re-run Survey29 broad vegetation.
assert not Q.get('native_optional_hooks'),'Native-only hooks require separately reviewed exact integration; no generic exec'
assert unreal.EditorLoadingAndSavingUtils.save_map(world,LEVEL) and LIB.does_asset_exist(LEVEL);assert H(P/'Content/Nikolskoe/Maps/Lvl_Nikolskoe_Survey29.umap')==Q['parent_map_sha256']
(P/'Saved/QA_Survey30_Install.json').write_text(json.dumps({'status':'NATIVE_EDITOR_INSTALL_PASS_VISUAL_PENDING','changed_meshes':report,'old_parent_map_sha256':Q['parent_map_sha256'],'sourceReady_sha256':H(READY)},indent=2),encoding='utf8')
unreal.log('SURVEY30_LEVEL_SAVED '+LEVEL)
