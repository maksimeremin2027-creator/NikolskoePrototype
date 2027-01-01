"""Survey31 candidate-local D2 stale road material mask, no source geometry changes.
Source-only until independently approved SourceReady. Parent map never saved.
"""
from pathlib import Path
import hashlib,json,runpy
P=Path(__file__).resolve().parents[2];I=P/'ReviewSurvey31';READY=I/'Survey31_source_ready_receipt.json'
H=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
assert READY.is_file(),'Survey31 mask source ready not authorized'
Q=json.loads(READY.read_bytes());assert Q['status']=='SURVEY31_MASK_ONLY_NATIVE_BUILD_AUTHORIZED' and Q['native_build_authorized'] is True and Q['changed_meshes']==[] and Q['parent_map_sha256']=='42a6839aae9f777bf1eee9f1ebb74efaf3f260994c441629445f31439cdfb903'
for rel,expected in Q['source_hashes'].items():
 f=(P/rel).resolve();assert f.is_relative_to(P) and H(f)==expected,(rel,expected)
old=P/'Content/Nikolskoe/Maps/Lvl_Nikolskoe_Survey30.umap';assert H(old)==Q['parent_map_sha256']
assert not (P/'Content/Nikolskoe/Maps/Lvl_Nikolskoe_Survey31.umap').exists() and not (P/'Content/Nikolskoe/Survey31').exists()
import unreal as u
LIB=u.EditorAssetLibrary;LEV=u.get_editor_subsystem(u.LevelEditorSubsystem);ED=u.get_editor_subsystem(u.UnrealEditorSubsystem);AS=u.get_editor_subsystem(u.EditorActorSubsystem)
assert LEV and ED and AS
BASE='/Game/Nikolskoe/Maps/Lvl_Nikolskoe_Survey30';LEVEL='/Game/Nikolskoe/Maps/Lvl_Nikolskoe_Survey31';ROOT='/Game/Nikolskoe/Survey31'
assert not LIB.does_asset_exist(LEVEL) and not LIB.does_directory_exist(ROOT)
assert LEV.load_level(BASE)
world=ED.get_editor_world();assert world and world.get_path_name().startswith(BASE+'.')
# First save a separate candidate copy; never a release until final marker and exact receipt.
assert u.EditorLoadingAndSavingUtils.save_map(world,LEVEL) and LIB.does_asset_exist(LEVEL);assert H(old)==Q['parent_map_sha256']
assert LEV.load_level(LEVEL);world=ED.get_editor_world();assert world and world.get_path_name().startswith(LEVEL+'.')
assert LIB.make_directory(ROOT)
hook=P/Q['mask_hook_path'];proof=P/Q['mask_receipt_path'];overlap=P/Q['approved_overlap_path']
assert H(hook)==Q['mask_hook_sha256'] and H(proof)==Q['mask_receipt_sha256'] and H(overlap)==Q['approved_overlap_sha256']
approval=json.loads(overlap.read_bytes());assert approval['status']=='FINAL_NATIVE_SCOPE_APPROVED'
expected={'Relief10_01':('/Game/Nikolskoe/Flight27/Relief10_01.Relief10_01','BlockAll'), 'StreetSurface10':('/Game/Nikolskoe/Survey29/StreetSurface10.StreetSurface10','BlockAll'), 'VillageDirt11':('/Game/Nikolskoe/Survey29/VillageDirt11.VillageDirt11','BlockAll'), 'RoadShoulderSkirt16':('/Game/Nikolskoe/Flight27/RoadShoulderSkirt16.RoadShoulderSkirt16','NoCollision')}
def snapshot():
 actors=AS.get_all_level_actors();out={}
 for sem,(mesh,profile) in expected.items():
  a=[a for a in actors if a.get_actor_label()==approval['actor_labels'][sem]];assert len(a)==1,(sem,len(a))
  c=a[0].get_component_by_class(u.StaticMeshComponent);assert c
  assert c.get_editor_property('static_mesh').get_path_name()==mesh and str(c.get_collision_profile_name())==profile,(sem,mesh,profile)
  tx=c.get_world_transform();rot=tx.rotation
  out[sem]={'mesh':mesh,'collision':profile,'collision_enum':str(c.get_collision_enabled()),'transform':([float(tx.translation.x),float(tx.translation.y),float(tx.translation.z)],[float(rot.x),float(rot.y),float(rot.z),float(rot.w)],[float(tx.scale3d.x),float(tx.scale3d.y),float(tx.scale3d.z)]),'slots':{str(k):c.get_material(i).get_path_name() for i,k in enumerate(c.get_material_slot_names())}}
 return out
before=snapshot()
ret=runpy.run_path(str(hook))['install_d2_mask31'](P,proof,Q['mask_receipt_sha256'],approval)
after=snapshot()
for sem,prior in before.items():
 now=after[sem];assert all(prior[k]==now[k] for k in ('mesh','collision','collision_enum','transform'))
 assert set(prior['slots'])==set(now['slots'])
 desired=approval['semantic_slots'][sem]
 for slot,path in prior['slots'].items():
  if slot in desired:
   target=ROOT+'/M_D2LocalMask31_'+desired[slot]
   assert now['slots'][slot]==target+'.'+target.rsplit('/',1)[1]
  else:assert now['slots'][slot]==path,(sem,slot)
assert ret['status']=='NATIVE_MASK_INSTALL_PENDING_WARM_AB' and ret['only_component_overrides'] and ret['shared_parent_hashes_intact']
assert u.EditorLoadingAndSavingUtils.save_map(world,LEVEL) and LIB.does_asset_exist(LEVEL);assert H(old)==Q['parent_map_sha256']
(P/'Saved/QA_Survey31_Mask_Install.json').write_text(json.dumps({'status':'NATIVE_MASK_ONLY_PASS_VISUAL_PENDING','parent_map_sha256':Q['parent_map_sha256'],'sourceReady_sha256':H(READY),'before':before,'after':after,'mask':ret},indent=2),encoding='utf8')
u.log('SURVEY31_MASK_LEVEL_SAVED '+LEVEL)
