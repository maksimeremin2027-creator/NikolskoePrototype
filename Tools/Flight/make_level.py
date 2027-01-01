"""Build the separate 5% overview map. Original level and vehicle assets are read-only."""
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'import_nikolskoe.py'
exec(src.read_text(encoding='utf-8-sig').split('try:\n    manifest=')[0])
DATA=PROJECT/'GeoSource/Flight'
MESHROOT=MATROOT='/Game/Nikolskoe/Flight'
LEVEL='/Game/Nikolskoe/Maps/Lvl_Nikolskoe_Flight'
LIB.make_directory(MESHROOT)
unreal.SystemLibrary.execute_console_command(ED.get_editor_world(),'Interchange.FeatureFlags.Import.FBX 0')
def texture(name):
 tex=get_asset(MESHROOT+'/'+name)
 if not tex:
  t=unreal.AssetImportTask()
  for k,v in dict(filename=str(DATA/(name+'.png')),destination_path=MESHROOT,destination_name=name,automated=True,replace_existing=False,save=True).items():t.set_editor_property(k,v)
  TOOLS.import_asset_tasks([t])
  tex=get_asset(MESHROOT+'/'+name)
 assert tex,name
 if name!='T_Ground':
  tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_EDITOR_ICON)
 tex.set_editor_property('never_stream',True)
 tex.set_editor_property('srgb',True)
 LIB.save_loaded_asset(tex,False)
 return tex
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
 assert ed.connect_material_property(sample,'RGB',unreal.MaterialProperty.MP_BASE_COLOR)
 rough=node('Constant',(-320,280),r=.95);assert ed.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS)
 assert LIB.save_loaded_asset(m,False)
 return m
texture('T_Pointer');texture('T_Area');texture('T_Centre');ground=ground_mat(texture('T_Ground'))
info=json.loads((DATA/'geometry_manifest.json').read_text())
mats={k:build_mat(k,v) for k,v in info['materials'].items()}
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
 prev=[a for a in ACT.get_all_level_actors() if a.get_actor_label().startswith('Flight05_')]
 if prev:assert ACT.destroy_actors(prev)
else:assert LEV.new_level(LEVEL,False)
world=ED.get_editor_world()
assert 'Lvl_Nikolskoe_Flight' in world.get_path_name()
world.get_world_settings().set_editor_property('default_game_mode',unreal.GameModeBase)
def put(mesh,name,cat):
 a=spawn(unreal.StaticMeshActor,'Flight05_'+name)
 comp=a.get_editor_property('static_mesh_component')
 comp.set_mobility(unreal.ComponentMobility.STATIC)
 assert comp.set_static_mesh(mesh)
 if cat=='terrain':
  for idx in range(comp.get_num_materials()):comp.set_material(idx,ground)
 comp.set_collision_profile_name('BlockAll' if cat in ['terrain','road','bridge','buildings'] else 'NoCollision')
for item in json.loads((DATA.parent/'geometry_manifest.json').read_text(encoding='utf-8-sig'))['meshes']:
 name,cat=item['name'],item['category']
 if cat not in ['terrain','road','bridge','bridge_structure']:continue
 put(LIB.load_asset('/Game/Nikolskoe/Geo/'+name),name,cat)
for spec in extra:put(*spec)
spawn_lights()
for a in ACT.get_all_level_actors():
 name=a.get_actor_label()
 if name in ['Sky_Atmosphere','Sun','Sky_Ambient','Fill_Ambient','Horizon_Fog']:
  a.set_actor_label('Flight05_'+name)
 if name=='Sun':
  light=a.get_component_by_class(unreal.DirectionalLightComponent)
  light.set_editor_property('forward_shading_priority',1)
  light.set_editor_property('dynamic_shadow_distance_movable_light',92000.0)
  light.set_editor_property('dynamic_shadow_cascades',4)
 if name=='Fill_Ambient':a.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property('intensity',.55)
spawn(unreal.PlayerStart,'Flight05_Overview',unreal.Vector(0,44000,38000),unreal.Rotator(pitch=-42,yaw=-90,roll=0))
assert LEV.save_current_level()
unreal.log('FLIGHT05_LEVEL_SAVED '+world.get_path_name())



