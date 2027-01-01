"""Build the separate 10% overview map. Original level and vehicle assets are read-only."""
from pathlib import Path
import json as _f27_gate_json
_f27_ready=Path(__file__).resolve().parents[2]/"ReviewVisual27/integration/F27_source_ready_receipt.json"
assert _f27_ready.is_file() and _f27_gate_json.loads(_f27_ready.read_text(encoding="utf-8-sig"))["status"]=="F27_SOURCE_READY_NO_NATIVE_BUILD", "Flight27 is staged only: final source-ready guard not issued"
src=Path(__file__).resolve().parents[1]/'import_nikolskoe.py'
def changed(source,name):
 saved=PROJECT/'Content/Nikolskoe/Flight27'/(name+'.uasset')
 return not saved.exists() or source.stat().st_mtime>saved.stat().st_mtime
exec(src.read_text(encoding='utf-8-sig').split('try:\n    manifest=')[0].replace('if existing is not None:', 'if existing is not None and not changed(source,name):'))
DATA=PROJECT/'GeoSource/Flight27'
MESHROOT=MATROOT='/Game/Nikolskoe/Flight27'
LEVEL='/Game/Nikolskoe/Maps/Lvl_Nikolskoe_Flight27'
LIB.make_directory(MESHROOT)
unreal.SystemLibrary.execute_console_command(ED.get_editor_world(),'Interchange.FeatureFlags.Import.FBX 0')
def texture(name):
 tex=get_asset(MESHROOT+'/'+name)
 if not tex or changed(DATA/(name+'.png'),name):
  t=unreal.AssetImportTask()
  for k,v in dict(filename=str(DATA/(name+'.png')),destination_path=MESHROOT,destination_name=name,automated=True,replace_existing=True,save=True).items():t.set_editor_property(k,v)
  TOOLS.import_asset_tasks([t])
  tex=get_asset(MESHROOT+'/'+name)
 assert tex,name
 if name in ['T_Area','T_Centre','T_Pointer']:
  tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_EDITOR_ICON)
 tex.set_editor_property('never_stream',True)
 tex.set_editor_property('srgb',True)
 LIB.save_loaded_asset(tex,False)
 return tex
pbr_cache={}
def pbr_attach(m, surface):
 ed=unreal.MaterialEditingLibrary
 for channel,compression,sampler,prop,out,xy in (
 ('NormalDX',unreal.TextureCompressionSettings.TC_NORMALMAP,unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL,unreal.MaterialProperty.MP_NORMAL,'RGB',(-900,620)),
 ('Roughness',unreal.TextureCompressionSettings.TC_MASKS,unreal.MaterialSamplerType.SAMPLERTYPE_MASKS,unreal.MaterialProperty.MP_ROUGHNESS,'R',(-900,810))):
  key=surface+'_'+channel
  if key not in pbr_cache:
   tx=texture('T_PBR_'+key)
   tx.set_editor_property('srgb',False);tx.set_editor_property('compression_settings',compression)
   tx.set_editor_property('never_stream',False);assert LIB.save_loaded_asset(tx,False)
   pbr_cache[key]=tx
  tx=pbr_cache[key]
  node=ed.create_material_expression(m,unreal.MaterialExpressionTextureSample,*xy)
  node.set_editor_property('texture',tx);node.set_editor_property('sampler_type',sampler)
  assert ed.connect_material_property(node,out,prop)
def ground_mat(tex):
 ed=unreal.MaterialEditingLibrary
 name='M_RiverValley'
 m=get_asset(MATROOT+'/'+name) or TOOLS.create_asset(name,MATROOT,unreal.Material,unreal.MaterialFactoryNew())
 ed.delete_all_material_expressions(m)
 def node(kind,pos,**kwargs):
  e=ed.create_material_expression(m,getattr(unreal,'MaterialExpression'+kind),*pos)
  for k,v in kwargs.items():e.set_editor_property(k,v)
  return e
 def join(a,b,name):assert ed.connect_material_expressions(a,'',b,name),name
 pos=node('WorldPosition',(-1200,0))
 mask=node('ComponentMask',(-980,0),r=True,g=True,b=False,a=False);join(pos,mask,'')
 mul=node('Multiply',(-750,0),const_b=1/300000);join(mask,mul,'A')
 add=node('Add',(-550,0),const_b=.5);join(mul,add,'A')
 sample=node('TextureSample',(-320,0),texture=tex);join(add,sample,'UVs')
 detail=node('TextureSample',(-310,420),texture=texture('T_Lawn'))
 product=node('Multiply',(-80,270));join(sample,product,'A');join(detail,product,'B')
 gain=node('Multiply',(140,200),const_b=1.38);join(product,gain,'A')
 assert ed.connect_material_property(gain,'',unreal.MaterialProperty.MP_BASE_COLOR)
 rough=node('Constant',(-320,280),r=.95);assert ed.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS)
 pbr_attach(m,'Lawn')
 assert LIB.save_loaded_asset(m,False)
 return m
texture('T_Pointer');texture('T_Area');texture('T_Centre');ground=ground_mat(texture('T_Ground'))
info=json.loads((DATA/'geometry_manifest.json').read_text())
finish_map={
 'Brick':'Brick RedMasonry LightBrick CentralRoseBrick MR3PatchBrick MR3WarmBrick MR3PaleBrick DR4BeigeBrick DR4PaleBrick DR5BrickChalk MVBrick_RedMasonry MVBrick_DR4PaleBrick MVBrick_MR3WarmBrick MVBrick_MR3PaleBrick',
 'Ribs':'Panel Fir Blue Rust Zinc Pewter Oxide Tile Slate Tin MR6RoofWeathered MR6RoofBlue RFRRoof_Weathered2746 RFRRoof_Modern2746 RFRRoof_Weathered2756 RFRRoof_Modern2756 RFRRoof_Weathered2758 RFRRoof_Weathered2759 RFRRoof_Weathered2740 OBRoof_Shed2747','RedFence':'Wine',
 'Lime':'Whitewash Stucco Plaster Ivory Ochre',
 'Siding':'Ice Sage Aqua DR4AnnexGold DR5SidingCream',
 'Boards':'Bark','BoardFence':'OldWood PickBlue Wood Larch Timber DR2GreyTimber CentralSageWood OBBoard_Shed2747 OBBoard_Gable2742 OBBoard_Porch2742',
 'Leaves':'LeafDark LeafMid LeafPale LeafGreen LeafSun Greens Cabbage',
 'Water':'Pond','Asphalt':'Tarmac OldPavement BridgeRoadVisual MoloPavement13 MoloWearPatch13 MoloWearDust13 MoloWearMud13','Gravel':'BaseDirt11 WheelTrack11 Dust Mud Bank Sand Stone BridgeEdgeGrit',
 'BridgeConcrete':'BridgeConcretePaint BridgeConcreteWear BridgeConcreteDark VLMPaving2024 VLMStela2024'}
finish_map['PoleWood']='DruzhbyPoleWood CentralPoleWood'
finish_map['MVPlaster']='MVPlaster_Whitewash'
texmaps={t:texture('T_'+t) for t in finish_map}
def finish_mat(k,v):
 m=build_mat(k,v)
 ed=unreal.MaterialEditingLibrary
 ed.delete_all_material_expressions(m)
 m.set_editor_property('two_sided',True)
 if k.startswith('Leaf') or k in ['Bone','Charcoal','Bark']:
  m.set_editor_property('used_with_instanced_static_meshes',True)
 def node(cls,x,y):return ed.create_material_expression(m,cls,x,y)
 tint=node(unreal.MaterialExpressionConstant3Vector,-660,0)
 tint.set_editor_property('constant',unreal.LinearColor(*[min(1.0,a*1.29) for a in v],1))
 albedo=tint
 for t,keys in finish_map.items():
  if k not in keys.split():continue
  sample=node(unreal.MaterialExpressionTextureSample,-660,180)
  sample.set_editor_property('texture',texmaps[t]);prod=node(unreal.MaterialExpressionMultiply,-314,44)
  assert ed.connect_material_expressions(tint,'',prod,'A')
  assert ed.connect_material_expressions(sample,'RGB',prod,'B')
  albedo=prod;break
 assert ed.connect_material_property(albedo,'',unreal.MaterialProperty.MP_BASE_COLOR)
 rough=node(unreal.MaterialExpressionConstant,-320,440)
 rough.set_editor_property('r',.21 if k in ['SkyGlass','Glass','Pond'] else .61 if k in finish_map['Ribs'].split() else .88)
 assert ed.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS)
 for surface,keys in finish_map.items():
  if surface in ('Brick','Ribs','Lime','MVPlaster','Asphalt','Gravel','RedFence','BoardFence','BridgeConcrete','PoleWood') and k in keys.split():
   pbr_attach(m,surface);break
 if k=='DR5GreenFence':
  # Unique 2757 material; no albedo or roughness change.
  tx=texture('T_PBR_RFRGreenFence_NormalDX')
  tx.set_editor_property('srgb',False)
  tx.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
  tx.set_editor_property('never_stream',False);assert LIB.save_loaded_asset(tx,False)
  soft=node(unreal.MaterialExpressionTextureSample,-900,620)
  soft.set_editor_property('texture',tx)
  soft.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
  assert ed.connect_material_property(soft,'RGB',unreal.MaterialProperty.MP_NORMAL)
 assert LIB.save_loaded_asset(m,False)
 return m
mats={k:finish_mat(k,v) for k,v in info['materials'].items()}
exec(compile(Path(__file__).with_name('install_dusty_street.py').read_text(encoding='utf8'),'install_dusty_street.py','exec'),globals())
exec(compile((PROJECT/'ReviewVisual27/terrain_forecourt/install_terrain27_forecourt.py').read_text(encoding='utf-8-sig'),'install_terrain23.py','exec'),globals())
extra=[]
for item in info['meshes']:
 name=item['name']
 mesh,center,extent=import_one(name)
 for index,slot in enumerate(mesh.get_editor_property('static_materials')):
  key=str(slot.get_editor_property('material_slot_name'))
  mesh.set_material(index,mats[key])
 assign_collision(mesh,item['category'])
 assert LIB.save_loaded_asset(mesh,False)
 extra.append((mesh,name,item['category']))
if LIB.does_asset_exist(LEVEL):
 assert LEV.load_level(LEVEL)
 prev=[a for a in ACT.get_all_level_actors() if a.get_actor_label().startswith('Flight27_')]
 if prev:assert ACT.destroy_actors(prev)
else:assert LEV.new_level(LEVEL,False)
world=ED.get_editor_world()
assert 'Lvl_Nikolskoe_Flight27' in world.get_path_name()
world.get_world_settings().set_editor_property('default_game_mode',unreal.GameModeBase)
def put(mesh,name,cat):
 a=spawn(unreal.StaticMeshActor,'Flight27_'+name)
 comp=a.get_editor_property('static_mesh_component')
 comp.set_mobility(unreal.ComponentMobility.STATIC)
 assert comp.set_static_mesh(mesh)
 if cat=='terrain':
  for idx in range(comp.get_num_materials()):comp.set_material(idx,ground)
 comp.set_collision_profile_name('BlockAll' if cat in ['terrain','road','bridge','buildings'] else 'NoCollision')
for item in json.loads((DATA.parent/'geometry_manifest.json').read_text(encoding='utf-8-sig'))['meshes']:
 name,cat=item['name'],item['category']
 if name in ['Terrain_01_01','Terrain_02_01','Terrain_01_02','Terrain_02_02','Dirt_road_Roads','Upa_Bridge_Structure']:continue
 if cat not in ['terrain','road','bridge','bridge_structure']:continue
 put(LIB.load_asset('/Game/Nikolskoe/Geo/'+name),name,cat)
cls=unreal.load_class(None,'/Game/Nikolskoe/Flight10/BP_Canopy10.BP_Canopy10_C')
assert cls
for mesh,name,cat in extra:
 if cat!='canopy':
  put(mesh,name,cat);continue
 tree=spawn(cls,'Flight27_'+name)
 comp=tree.get_component_by_class(unreal.InstancedStaticMeshComponent)
 comp.modify()
 comp.set_static_mesh(mesh)
 comp.set_collision_profile_name('NoCollision')
 tr=[unreal.Transform(location=[x*100,-y*100,z*100],rotation=unreal.Rotator(yaw=float(yaw)),scale=[sz,sz,sz]) for x,y,z,yaw,sz in info['groves'][name]]
 comp.add_instances(tr,False,True,False)
 assert comp.get_instance_count()==len(tr)
 zup=comp.get_instance_transform(0,True).rotation.rotator()
 unreal.log('UPRIGHT '+str(zup))
 assert abs(zup.pitch)<.1 and abs(zup.roll)<.1
 unreal.log('CANOPY '+str(comp.get_instance_count()))
exec((PROJECT/'Tools/Flight27/install_real_plants.py').read_text(encoding='utf-8-sig'))
exec((PROJECT/'Tools/Flight27/install_real_trees.py').read_text(encoding='utf-8-sig'))
exec((PROJECT/'Tools/Flight27/install_verge.py').read_text(encoding='utf-8-sig'))
install_verge(DATA,MESHROOT,spawn)
exec((PROJECT/'Tools/Flight27/install_house015.py').read_text(encoding='utf-8-sig'))
install_house015(DATA,MESHROOT,spawn)
exec((PROJECT/'Tools/Flight27/install_far_foliage.py').read_text(encoding='utf-8-sig'))
install_far_foliage(DATA,MESHROOT,spawn)
exec((PROJECT/'Tools/Flight27/install_large_shrubs.py').read_text(encoding='utf-8-sig'))
exec((PROJECT/'Tools/Flight27/install_residual.py').read_text(encoding='utf-8-sig'))
install_residual(DATA,MESHROOT,spawn)
exec((PROJECT/'Tools/Flight27/install_street.py').read_text(encoding='utf-8-sig'))
install_street(DATA,MESHROOT,spawn)
exec((PROJECT/'Tools/Flight27/install_orchard.py').read_text(encoding='utf-8-sig'))
exec((PROJECT/'Tools/Flight27/install_garden.py').read_text(encoding='utf-8-sig'))
install_garden(DATA,MESHROOT,spawn)
exec((PROJECT/'Tools/Flight27/install_four.py').read_text(encoding='utf-8-sig'))
install_four(DATA,MESHROOT,spawn)
exec((PROJECT/'Tools/Flight27/install_temple_trees.py').read_text(encoding='utf-8-sig'))
install_temple_four(DATA,MESHROOT,spawn)
exec((PROJECT/'Tools/Flight27/install_raised.py').read_text(encoding='utf8'))
install_raised(DATA,MESHROOT,spawn)
exec((PROJECT/'Tools/Flight27/install_flowers.py').read_text(encoding='utf-8-sig'))
install_flowers(DATA,MESHROOT,spawn)
exec((PROJECT/'Tools/Flight27/install_tall_roses.py').read_text(encoding='utf-8-sig'))
install_tall_roses(DATA,MESHROOT,spawn)
_fol23={'__name__':'foliage23_install'}
exec(compile((PROJECT/'ReviewVisual27/integration/carry_F26_features/install_foliage26_base.py').read_text(encoding='utf8'),'install_foliage23.py','exec'),_fol23)
_fol23['install_foliage23'](DATA,MESHROOT,spawn)
_fol24={'__name__':'foliage24_install'}
exec(compile((PROJECT/'ReviewVisual27/integration/carry_F26_features/install_foliage26_tevy_base.py').read_text(encoding='utf8'),'install_foliage24.py','exec'),_fol24)
_fol24['install_foliage24'](DATA,MESHROOT,spawn)
_fol25={'__name__':'foliage25_install'}
exec(compile((PROJECT/'ReviewVisual27/integration/carry_F26_features/install_foliage26_snap_base.py').read_text(encoding='utf8'),'install_foliage25.py','exec'),_fol25)
_fol25['install_foliage25'](DATA,MESHROOT,spawn)
# Final F26 source canopy pilot: actual ground and original transforms, no broad changes.
_forest26={'__name__':'forest26_install'}
exec(compile((PROJECT/'ReviewVisual27/integration/carry_F26_features/install_forest26_runtime.py').read_text(encoding='utf8'),'install_forest26.py','exec'),_forest26)
_forest26['install_forest26'](DATA,MESHROOT,spawn)
_local26={'__name__':'local26_integration'}
exec(compile((PROJECT/'ReviewVisual27/integration/carry_F26_features/install_local_final26.py').read_text(encoding='utf8'),'install_local_final26.py','exec'),_local26)
_local26['install_local_final26'](DATA,MESHROOT,spawn)
# F27 exact two conflicting estimated native shrubs: suppress only, no source row changes or relocation.
import hashlib as _f27_hashlib
_h13root=PROJECT/'ReviewVisual27/integration/house013_exact_suppress_source'
_h13hook=_h13root/'install_House013_suppress2_guard.py';_h13plan=_h13root/'F27_House013_suppress2_EXACT_PLAN.json'
assert _f27_hashlib.sha256(_h13hook.read_bytes()).hexdigest()=='48ee8efcb2743b833185d112f193155f0b3368646a20586df02f0937da8d6354' and _f27_hashlib.sha256(_h13plan.read_bytes()).hexdigest()=='83f50c795518d04cd32402cc249d060ffe55ab5514147b8244bdabce0ca45d4a'
_h13ns={'__name__':'house013_f27_guarded'};exec(compile(_h13hook.read_text(encoding='utf8'),str(_h13hook),'exec'),_h13ns)
_h13r=_h13ns['run'](DATA,MESHROOT,_h13plan,PROJECT/'Saved/QA_House013_Flight27_ExactSuppress2.json');assert _h13r['status']=='PASS' and _h13r['remove_exact_count']==2 and _h13r['add_count']==_h13r['move_count']==0
unreal.log('HOUSE013_F27_EXACT_SUPPRESS2_INSTALLED')


spawn_lights()
for a in ACT.get_all_level_actors():
 name=a.get_actor_label()
 if name in ['Sky_Atmosphere','Sun','Sky_Ambient','Fill_Ambient','Horizon_Fog']:
  a.set_actor_label('Flight27_'+name)
 if name=='Sun':
  light=a.get_component_by_class(unreal.DirectionalLightComponent)
  light.set_editor_property('forward_shading_priority',1)
  light.set_editor_property('dynamic_shadow_distance_movable_light',57000.0)
  light.set_editor_property('dynamic_shadow_cascades',4)
 if name=='Fill_Ambient':a.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property('intensity',.55)
exec((PROJECT/'Tools/Flight27/install_real_sky.py').read_text(encoding='utf-8-sig'))
spawn(unreal.PlayerStart,'Flight27_Overview',unreal.Vector(0,44000,38000),unreal.Rotator(pitch=-42,yaw=-90,roll=0))
exec((PROJECT/'Tools'/DATA.name/'install_real_water.py').read_text(encoding='utf-8-sig'))
exec((PROJECT/'Tools'/DATA.name/'install_distant_horizon.py').read_text(encoding='utf-8-sig'))
exec((PROJECT/'Tools/Flight27/install_glass_roof_materials.py').read_text(encoding='utf-8-sig'))
exec((PROJECT/'Tools'/DATA.name/'install_shore_grass.py').read_text(encoding='utf-8-sig'))
exec((PROJECT/'Tools'/DATA.name/'install_daylight_refine.py').read_text(encoding='utf-8-sig'))
exec(compile((PROJECT/'ReviewVisual27/integration/carry_F26_features/install_materials26_base.py').read_text(encoding='utf8'),'install_materials23.py','exec'),{'__name__':'__main__'})
exec(compile((PROJECT/'ReviewVisual27/integration/carry_F26_features/install_soft_plaster26.py').read_text(encoding='utf8'),'install_soft_plaster24.py','exec'),{'__name__':'__main__'})
exec(compile((PROJECT/'ReviewVisual27/integration/carry_F26_features/install_gable2742_board26.py').read_text(encoding='utf-8-sig'),'install_gable2742_board25.py','exec'),globals())
exec(compile((PROJECT/'ReviewVisual27/integration/carry_F26_features/install_veranda_post26_carried.py').read_text(encoding='utf8'),'install_veranda_post.py','exec'),{'__name__':'__main__'})
exec(compile((PROJECT/'ReviewVisual27/integration/carry_F26_features/install_landmarks26_carried.py').read_text(encoding='utf8'),'install_landmarks.py','exec'),{'__name__':'__main__'})
exec(compile((PROJECT/'ReviewVisual27/integration/carry_F26_features/install_church_material26_v3.py').read_text(encoding='utf8'),'install_church_material26_v3.py','exec'),{'__name__':'__main__'})
exec(compile((PROJECT/'ReviewVisual27/integration/carry_F26_features/install_church_mainroof_smooth26.py').read_text(encoding='utf8'),'install_church_mainroof_smooth26.py','exec'),{'__name__':'__main__'})

# F27 selected D2 visible brick and weathered gable, exactly five source faces. Fence held.
import runpy as _d2run
_d2root=PROJECT/'ReviewVisual27/integration/d2_gable_brick_material_source_STAGE_HOLD'
_d2receipt=_d2root/'D2_gable_brick_source_stage_receipt.json';assert _f27_hashlib.sha256(_d2receipt.read_bytes()).hexdigest()=='75fa302fe8a3630abaff66237b010d3850977868240b26dc3c2d020482206006'
_d2j=json.loads(_d2receipt.read_text(encoding='utf8'));assert _d2j['selection']==['brick','gable'] and _d2j['fence_unchanged_held'] and _d2j['new_geometry']==0
for _n,_h in _d2j['source_final_sha256'].items():assert _f27_hashlib.sha256((DATA/_n).read_bytes()).hexdigest()==_h
_d2hook=PROJECT/'ReviewVisual23/materials/optional_landmarks/install_d2_material27_HOLD.py';assert _f27_hashlib.sha256(_d2hook.read_bytes()).hexdigest()==_d2j['native_hook_sha256']
_d2res=_d2run.run_path(str(_d2hook))['install_d2_material27'](_d2j);assert {_x['option'] for _x in _d2res}=={'brick','gable'}
_d2actors=[a for a in ACT.get_all_level_actors() if a.get_actor_label()=='Flight27_Homes10'];assert len(_d2actors)==1
_d2mesh=_d2actors[0].get_editor_property('static_mesh_component').get_editor_property('static_mesh');_d2slots=[x.get_editor_property('material_interface').get_path_name() for x in _d2mesh.get_editor_property('static_materials')]
assert all(any(s.endswith('/M_'+n+'.M_'+n) for s in _d2slots) for n in ('D2VisibleRedBrick2753','OBBoard_D2Gable2753'))
(PROJECT/'Saved/QA_D2BrickGable_Flight27_Import.json').write_text(json.dumps({'roles':_d2res,'selection':_d2j['selection'],'source_sha256':_d2j['source_final_sha256'],'native_material_slot_paths':_d2slots,'new_geometry':0},indent=2),encoding='utf8')
unreal.log('D2_BRICK_GABLE27_INSTALLED exact5 visible source faces; fence held')

# F27 local Track texture only, actual candidate component guarded and shared geometry/collision immutable.
_track27=PROJECT/'ReviewVisual27/integration/track_local_source/install_track27_local_commandlet_guarded_HOLD.py'
assert _f27_hashlib.sha256(_track27.read_bytes()).hexdigest()=='7ab27751f251c8a7e2ebd95d705f8f9a5a0d6ed095b51fcc13df704b5af4510e'
_track27ns={'__name__':'track27_local_guarded'};exec(compile(_track27.read_text(encoding='utf8'),str(_track27),'exec'),_track27ns)
_track27r=_track27ns['run'](PROJECT,PROJECT/'Saved/QA_Track27_Local_Import.json');assert _track27r['geometry_changes']==_track27r['collision_changes']==_track27r['other_material_assignments_changed']==0
_skirt_records=[]
for _label,_profile in [('RoadShoulderSkirt23','NoCollision'),('RoadShoulderSkirtFullMap25','NoCollision'),('StreetSurface10','BlockAll'),('VillageDirt11','BlockAll')]:
 _matches=[a for a in ACT.get_all_level_actors() if a.get_actor_label()=='Flight27_'+_label];assert len(_matches)==1,_label
 _c=_matches[0].get_editor_property('static_mesh_component');_actual=str(_c.get_collision_profile_name());assert _actual==_profile,(_label,_profile,_actual)
 _skirt_records.append(dict(actor=_matches[0].get_actor_label(),collision=_actual,mesh=_c.get_editor_property('static_mesh').get_path_name(),enabled=str(_c.get_collision_enabled())))
(PROJECT/'Saved/QA_Flight27_RoadCollisionVisual.json').write_text(json.dumps(_skirt_records,indent=2),encoding='utf8');unreal.log('FLIGHT27_VISUAL_ROAD_COLLISION '+str(_skirt_records))
assert LEV.save_current_level()
unreal.log('FLIGHT27_LEVEL_SAVED '+world.get_path_name())







