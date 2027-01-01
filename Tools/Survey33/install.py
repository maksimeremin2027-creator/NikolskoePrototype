"""UE Python commandlet. Recreate Survey33 from Survey31 without saving into the original package."""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import planting33 as vegetation
src=(here.parent/'import_nikolskoe.py').read_text(encoding='utf-8-sig').split('try:\n    manifest=')[0]
exec(src.replace('if existing is not None:',"if existing is not None and (DATA/'fbx'/(name+'.fbx')).stat().st_mtime < (PROJECT/'Content/Nikolskoe/Survey33'/(name+'.uasset')).stat().st_mtime:"))
DATA=PROJECT/'GeoSource/Survey33'
MESHROOT='/Game/Nikolskoe/Survey33'
base='/Game/Nikolskoe/Maps/Lvl_Nikolskoe_Survey31'
level='/Game/Nikolskoe/Maps/Lvl_Nikolskoe_Survey33'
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
ground=vegetation.ground_sampler(PROJECT/'GeoSource/Flight27','01')
spruce=LIB.load_asset('/Game/Nikolskoe/Flight27/Historic015/SM_SparseSpruce_LOD0')
bb=spruce.get_bounding_box()
hi=bb.get_editor_property('max');lo=bb.get_editor_property('min')
for i,(x,y,h,w) in enumerate([(-13.1,74.9,9.65,5.25),(-8.8,76.4,8.2,4.95),(-3.1,78.6,9.15,3.1)]):
 sx=w*100/(hi.x-lo.x);sz=h*100/(hi.z-lo.z)
 a=spawn(unreal.StaticMeshActor,'Survey33_North_Spruce'+str(i),unreal.Vector(100*x,-100*y,100*ground(x,y)-sz*lo.z-7),unreal.Rotator(yaw=17+97*i))
 c=a.get_component_by_class(unreal.StaticMeshComponent)
 c.set_mobility(unreal.ComponentMobility.STATIC)
 assert c.set_static_mesh(spruce)
 c.set_collision_profile_name('NoCollision')
 a.set_actor_scale3d(unreal.Vector(sx,sx,sz))
assert unreal.EditorLoadingAndSavingUtils.save_map(world,level)
assert LIB.does_asset_exist(level)
(here/'installed.json').write_text(json.dumps(report,indent=2))
unreal.log('SURVEY_SAVED '+level)
