"""F21+ optional native raised oak, unique asset namespace, reused real oak materials."""
import json,re,hashlib,unreal
from pathlib import Path
def install_raised(DATA,MESHROOT,spawn):
 DATA=Path(DATA).resolve();project=DATA.parents[1];version=DATA.name;assert re.fullmatch(r'Flight(?:2[1-9]|[3-9]\d+|[1-9]\d{2,})',version) and MESHROOT=='/Game/Nikolskoe/'+version
 pack=project/'Review13/temple_raised_oak';read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
 g=read(DATA/'geometry_manifest.json');p=read(DATA/g['raised_temple_t1_v1']['placement_file']);m=read(pack/'ready/manifest.json')
 held=[96.026,-55.189,-11.763,113.3,12.938];row=p['rows'][0]
 assert p['version']==version and p['count']==1 and not p['simulated_hold4'] and row[:4]==held[:4] and p['audit'][0]['source_transform']==held
 assert g['raised_temple_t1_v1']['supersedes_held_t1'] and g['temple_trees_v1']['count']==4 and sum(r[:3]==held[:3] for rr in g['groves'].values() for r in rr)==0
 assert p['source_sha256']==sha(pack/'ready/manifest.json') and p['proof_sha256']==sha(pack/'clearance.json') and min(p['clearance_m'])>=2.5
 for k,h in p['road_sha256'].items():assert sha(DATA/(k+'.mesh.json'))==h
 for k,h in p['prior_reports'].items():assert sha(DATA/g[k]['placement_file'])==h
 LIB=unreal.EditorAssetLibrary;TOOLS=unreal.AssetToolsHelpers.get_asset_tools();sub=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
 if sub is None:sub=unreal.get_default_object(unreal.StaticMeshEditorSubsystem)
 assert sub and unreal.get_editor_subsystem(unreal.AssetEditorSubsystem) and callable(spawn)
 rtroot=MESHROOT+'/RealTrees';root=MESHROOT+'/RaisedTempleOak';LIB.make_directory(root)
 mats={k:LIB.load_asset(rtroot+'/M_RT_oak_'+name) for k,name in [('leaves','Leaves'),('bark','Bark')]};assert all(isinstance(v,unreal.MaterialInterface) for v in mats.values())
 old=LIB.load_asset(rtroot+'/SM_RT_oak');assert old and sub.get_lod_count(old)==3
 def import_one(i):
  f=pack/'ready'/f'RaisedOak_LOD{i}.fbx';assert sha(f)==p['asset_sha256'][i] and m[i]['roundtrip']=='PASS'
  name='SM_RaisedOak' if i==0 else f'SM_RaisedOak_SourceLOD{i}';dest=root+'/'+name
  assert not LIB.does_asset_exist(dest),'Fresh unique asset required'
  opts=unreal.FbxImportUI()
  for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH,original_import_type=unreal.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():opts.set_editor_property(k,v)
  d=opts.get_editor_property('static_mesh_import_data')
  for k,v in dict(combine_meshes=False,transform_vertex_to_absolute=True,bake_pivot_in_vertex=False,convert_scene=True,convert_scene_unit=True,force_front_x_axis=False,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=False,remove_degenerates=True).items():d.set_editor_property(k,v)
  t=unreal.AssetImportTask()
  for k,v in dict(filename=str(f),destination_path=root,destination_name=name,automated=True,replace_existing=False,save=False).items():t.set_editor_property(k,v)
  t.set_editor_property('factory',unreal.FbxFactory());t.set_editor_property('options',opts);TOOLS.import_asset_tasks([t])
  found=[LIB.load_asset(q) for q in t.get_editor_property('imported_object_paths')];found=[a for a in found if isinstance(a,unreal.StaticMesh)];assert len(found)==1
  sm=found[0];slots=sm.get_editor_property('static_materials');assert len(slots)==2;seen=set()
  for j,slot in enumerate(slots):
   n=str(slot.get_editor_property('material_slot_name')).lower();kind='leaves' if 'leaves' in n else 'bark' if 'bark' in n else None;assert kind in mats;sm.set_material(j,mats[kind]);seen.add(kind)
  assert seen==set(mats) and sub.get_lod_count(sm)==1 and sub.get_num_uv_channels(sm,0)>=1
  box=sm.get_bounding_box();lo=box.get_editor_property('min');hi=box.get_editor_property('max');dim=[hi.x-lo.x,hi.y-lo.y,hi.z-lo.z];expected=[100*(b-a) for a,b in zip(*m[i]['bounds'])]
  assert all(abs(a-b)<=max(.5,b*.09) for a,b in zip(sorted(dim[:2]),sorted(expected[:2]))) and abs(dim[2]-expected[2])<=max(.5,expected[2]*.09) and abs(lo.z)<.6
  assert LIB.save_loaded_asset(sm,False);return sm
 main=import_one(0)
 for i in (1,2):
  lower=import_one(i);assert sub.set_lod_from_static_mesh(main,i,lower,0,True)==i
 assert sub.get_lod_count(main)==3 and sub.set_lod_screen_sizes(main,[1,.22,.075]);screens=list(sub.get_lod_screen_sizes(main));assert len(screens)==3 and max(abs(a-b) for a,b in zip(screens,[1,.22,.075]))<1e-4
 records=[]
 for i in range(3):
  slots=main.get_editor_property('static_materials');paths=[slots[sub.get_lod_material_slot(main,i,j)].get_editor_property('material_interface').get_path_name() for j in range(main.get_num_sections(i))]
  assert sorted(paths)==sorted(v.get_path_name() for v in mats.values()) and sub.get_number_verts(main,i)>0 and sub.get_num_uv_channels(main,i)>=1
  records.append(dict(lod=i,vertices=sub.get_number_verts(main,i),materials=paths,uv=sub.get_num_uv_channels(main,i)))
 assert LIB.save_loaded_asset(main,False)
 cls=unreal.load_class(None,rtroot+'/BP_RealTreesHISM.BP_RealTreesHISM_C');assert cls
 actor=spawn(cls,version+'_RaisedTempleOak_T1');assert actor
 def comp():
  c=actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);assert c;return c
 c=comp();c.set_mobility(unreal.ComponentMobility.STATIC);c=comp();c.set_cast_shadow(True) if hasattr(c,'set_cast_shadow') else c.set_editor_property('cast_shadow',True);c=comp();c.set_cull_distances(125000,150000);c=comp();c.modify();c.set_static_mesh(main);c.set_collision_profile_name('NoCollision');assert c.get_instance_count()==0
 x,y,z,yaw,sx,sy,sz=row;c.add_instances([unreal.Transform(location=[x*100,-y*100,z*100],rotation=unreal.Rotator(yaw=float(yaw)),scale=[sx,sy,sz])],False,True,False);assert c.get_instance_count()==1;c=comp();assert c.get_instance_count()==1
 tr=c.get_instance_transform(0,True);assert tr is not None;loc=tr.translation;sc=tr.scale3d;rot=tr.rotation.rotator();assert max(abs(loc.x-x*100),abs(loc.y+y*100),abs(loc.z-z*100))<.035 and abs((rot.yaw-yaw+180)%360-180)<.01 and max(abs(sc.x-sx),abs(sc.y-sy),abs(sc.z-sz))<.0002
 report=dict(success=True,version=version,count=1,live=c.get_instance_count(),screens=screens,records=records,clearance_m=p['clearance_m'],source_triangles=p['lod_triangles'],materials_reused=True,note='UE runtime same-camera and road pass required; species approximate.')
 (project/'Saved'/('QA_RaisedTempleOak_'+version+'_Import.json')).write_text(json.dumps(report,indent=2));unreal.log(str(report));return report
