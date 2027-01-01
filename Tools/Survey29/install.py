"""UE Python commandlet. Recreate Survey29 from Flight27 without saving into the original package."""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import vegetation
src=(here.parent/'import_nikolskoe.py').read_text(encoding='utf-8-sig').split('try:\n    manifest=')[0]
exec(src.replace('if existing is not None:',"if existing is not None and (DATA/'fbx'/(name+'.fbx')).stat().st_mtime < (PROJECT/'Content/Nikolskoe/Survey29'/(name+'.uasset')).stat().st_mtime:"))
DATA=PROJECT/'GeoSource/Survey29'
MESHROOT='/Game/Nikolskoe/Survey29'
base='/Game/Nikolskoe/Maps/Lvl_Nikolskoe_Flight27'
level='/Game/Nikolskoe/Maps/Lvl_Nikolskoe_Survey29'
LIB.make_directory(MESHROOT)
assert LEV.load_level(base)
world=ED.get_editor_world()
assert world.get_path_name().startswith(base+'.')
unreal.SystemLibrary.execute_console_command(world,'Interchange.FeatureFlags.Import.FBX 0')
actors=ACT.get_all_level_actors()
by={a.get_actor_label():a for a in actors}
report={}
for entry in json.loads((DATA/'geometry_manifest.json').read_bytes())['meshes']:
 name=entry['name'];c=by['Flight27_'+name].get_component_by_class(unreal.StaticMeshComponent)
 mats={str(k):c.get_material(i) for i,k in enumerate(c.get_material_slot_names())}
 mesh,center,extent=import_one(name)
 assert mesh.get_path_name().startswith(MESHROOT+'/')
 keys=[str(q.get_editor_property('material_slot_name')) for q in mesh.get_editor_property('static_materials')]
 assert set(keys)==set(mats),(name,set(keys)-set(mats),set(mats)-set(keys))
 for i,k in enumerate(keys):mesh.set_material(i,mats[k])
 assign_collision(mesh,entry['category'])
 assert LIB.save_loaded_asset(mesh,False)
 c.modify()
 assert c.set_static_mesh(mesh)
 for i,k in enumerate(keys):
  if c.get_material(i)!=mats[k]:c.set_material(i,mats[k])
 report[name]=[len(keys),str(c.get_collision_profile_name()),mesh.get_path_name()]
 unreal.log('SURVEY_MESH '+str(report[name]))
report['planting']=vegetation.apply(actors)
ground=vegetation.ground_sampler(PROJECT/'GeoSource/Flight27','11')
spruce=LIB.load_asset('/Game/Nikolskoe/Flight27/Historic015/SM_SparseSpruce_LOD0')
bb=spruce.get_bounding_box()
hi=bb.get_editor_property('max');lo=bb.get_editor_property('min')
for i,(x,y,h,w) in enumerate([(195.42,137.85,3.45,2.14),(198.82,136.06,3.92,2.18),(204.39,138.19,4.87,2.66)]):
 sx=w*100/(hi.x-lo.x);sz=h*100/(hi.z-lo.z)
 a=spawn(unreal.StaticMeshActor,'Survey29_2769_Spruce'+str(i),unreal.Vector(100*x,-100*y,100*ground(x,y)-sz*lo.z-7),unreal.Rotator(yaw=17+97*i))
 c=a.get_component_by_class(unreal.StaticMeshComponent)
 c.set_mobility(unreal.ComponentMobility.STATIC)
 assert c.set_static_mesh(spruce)
 c.set_collision_profile_name('NoCollision')
 a.set_actor_scale3d(unreal.Vector(sx,sx,sz))
# Preserve the existing photo sky and texture assets, use a separate brighter sky material.
tex=LIB.load_asset('/Game/Nikolskoe/Flight27/RealSky/T_Kloppenheim03_PureSky')
root=MESHROOT
offset=.323675
sky=(here.parent/'Flight27/install_real_sky.py').read_text(encoding='utf-8-sig')
import textwrap
graph=sky[sky.index(' ed=unreal.MaterialEditingLibrary'):sky.index(' # Engine sphere asset')]
graph=graph.replace('return SkyTex.SampleGrad(SkyTexSampler,SkyUV,gx,gy).rgb;',"""float3 photo = SkyTex.SampleGrad(SkyTexSampler,SkyUV,gx,gy).rgb;
 float air = smoothstep(.29,.50,SkyUV.y);
 return photo*float3(1.04,1.0,.95) + float3(.072,.079,.084)*air;""")
exec(textwrap.dedent(graph).replace("const_b',1.40","const_b',7.9"))
by['Flight27_RealPhotoSky'].get_component_by_class(unreal.StaticMeshComponent).set_material(0,mat)
for a in actors:
 if a.get_actor_label() in ('Sun','Flight27_Sun'):
  a.set_actor_rotation(unreal.Rotator(pitch=-36.3,yaw=-80.4,roll=0),False)
  a.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property('intensity',10.6)
 if a.get_actor_label() in ('Fill_Ambient' ,'Flight27_Fill_Ambient'):
  light=a.get_component_by_class(unreal.DirectionalLightComponent)
  light.set_editor_property('intensity',1.1)
assert unreal.EditorLoadingAndSavingUtils.save_map(world,level)
assert LIB.does_asset_exist(level)
(here/'installed.json').write_text(json.dumps(report,indent=2))
unreal.log('SURVEY_SAVED '+level)
