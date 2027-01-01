"""Import validated source-based flowers into candidate only; native HISM LODs."""
import unreal,json,hashlib,re
from pathlib import Path

def install_flowers(DATA,MESHROOT,spawn):
 DATA=Path(DATA);version=DATA.name;project=DATA.parents[1];assert re.fullmatch(r'Flight(?:1[6-9]|[2-9]\d+)',version) and MESHROOT=='/Game/Nikolskoe/'+version
 pack=project/'Review13/real_flowers';p=json.loads((DATA/'real_flower_beds_placement.json').read_text(encoding='utf8'));g=json.loads((DATA/'geometry_manifest.json').read_text(encoding='utf8'));assert p['version']==version and p['count']==167==g['real_flower_beds_v1']['count'];assert p['source_sha256']==hashlib.sha256((DATA/'flower_scene_roots.json').read_bytes()).hexdigest();assert p['manifest_sha256']==hashlib.sha256((pack/'flower_manifest.json').read_bytes()).hexdigest();spec=json.loads((pack/'flower_manifest.json').read_text())
 LIB=unreal.EditorAssetLibrary;AT=unreal.AssetToolsHelpers.get_asset_tools();ML=unreal.MaterialEditingLibrary;root=MESHROOT+'/RealFlowers';LIB.make_directory(root)
 sub=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
 if sub is None:sub=unreal.get_default_object(unreal.StaticMeshEditorSubsystem)
 assert sub and unreal.get_editor_subsystem(unreal.AssetEditorSubsystem) and callable(spawn)
 def get(n):return LIB.load_asset(root+'/'+n) if LIB.does_asset_exist(root+'/'+n) else None
 def imp(f,n,opt=None):
  x=get(n)
  if x is None:
   t=unreal.AssetImportTask()
   for k,v in dict(filename=str(pack/f),destination_path=root,destination_name=n,automated=True,replace_existing=True,save=False).items():t.set_editor_property(k,v)
   if opt is not None:t.set_editor_property('factory',unreal.FbxFactory());t.set_editor_property('options',opt);t.set_editor_property('replace_existing_settings',True)
   AT.import_asset_tasks([t]);x=get(n)
  assert x,n;return x
 def material(sp,slug):
  t=imp(slug+'/AlbedoAlpha.png','T_Flower_'+sp);t.set_editor_property('srgb',True);t.set_editor_property('compression_no_alpha',False);t.set_editor_property('never_stream',False);assert LIB.save_loaded_asset(t,False)
  n='M_Flower_'+sp;m=get(n) or AT.create_asset(n,root,unreal.Material,unreal.MaterialFactoryNew());assert m;m.set_editor_property('two_sided',True);m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED);m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE);m.set_editor_property('opacity_mask_clip_value',.35);m.set_editor_property('used_with_instanced_static_meshes',True)
  try:m.set_editor_property('dithered_lod_transition',True)
  except Exception:pass
  ML.delete_all_material_expressions(m)
  def node(c,x,y):return ML.create_material_expression(m,c,x,y)
  def constant(q,x,y):a=node(unreal.MaterialExpressionConstant,x,y);a.set_editor_property('r',q);return a
  def dest(a,out,prop):assert ML.connect_material_property(a,out,prop)
  def conn(a,out,b,inp):assert ML.connect_material_expressions(a,out,b,inp)
  col=node(unreal.MaterialExpressionTextureSample,-720,0);col.set_editor_property('texture',t);col.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_COLOR);dest(col,'RGB',unreal.MaterialProperty.MP_BASE_COLOR)
  fade=node(unreal.MaterialExpressionPerInstanceFadeAmount,-720,200);mul=node(unreal.MaterialExpressionMultiply,-360,30);conn(col,'A',mul,'A');conn(fade,'',mul,'B');dest(mul,'',unreal.MaterialProperty.MP_OPACITY_MASK)
  trans=node(unreal.MaterialExpressionMultiply,-340,180);trans.set_editor_property('const_b',.58);conn(col,'RGB',trans,'A');dest(trans,'',unreal.MaterialProperty.MP_SUBSURFACE_COLOR);dest(constant(.8,-320,400),'',unreal.MaterialProperty.MP_ROUGHNESS);dest(constant(.24,-320,500),'',unreal.MaterialProperty.MP_SPECULAR);assert LIB.save_loaded_asset(m,False);return m
 def import_mesh(rec,mat):
  o=unreal.FbxImportUI()
  for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH,original_import_type=unreal.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():o.set_editor_property(k,v)
  d=o.get_editor_property('static_mesh_import_data')
  for k,v in dict(combine_meshes=False,transform_vertex_to_absolute=True,bake_pivot_in_vertex=False,convert_scene=True,convert_scene_unit=True,force_front_x_axis=False,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=False,remove_degenerates=True).items():d.set_editor_property(k,v)
  n='SM_Flower_'+Path(rec['file']).stem;x=imp(rec['file'],n,o);assert isinstance(x,unreal.StaticMesh) and len(x.get_editor_property('static_materials'))==1;x.set_material(0,mat);assert sub.get_num_uv_channels(x,0)>=1
  box=x.get_bounding_box();lo=box.get_editor_property('min');hi=box.get_editor_property('max');actual=[hi.x-lo.x,hi.y-lo.y,hi.z-lo.z];want=[100*(b-a) for a,b in zip(*rec['bounds_m'])];assert all(abs(a-b)<max(.5,b*.09) for a,b in zip(sorted(actual[:2]),sorted(want[:2]))) and abs(actual[2]-want[2])<max(.5,want[2]*.09),(actual,want);assert LIB.save_loaded_asset(x,False);return x
 rose_exclude=set()
 if 'tall_roses_v1' in g:
  rose=json.loads((DATA/g['tall_roses_v1']['placement_file']).read_text(encoding='utf8'));assert rose['prior_sha256']==hashlib.sha256((DATA/'real_flower_beds_placement.json').read_bytes()).hexdigest();rose_exclude=set(rose['exclude_periwinkle_indices']);assert len(rose_exclude)==rose['count']==g['tall_roses_v1']['count'];assert all(0<=i<len(p['rows']['Periwinkle']) for i in rose_exclude)
 cls=unreal.load_class(None,MESHROOT+'/RealTrees/BP_RealTreesHISM.BP_RealTreesHISM_C');assert cls;reports=[];total=0
 for sp,rr in p['rows'].items():
  if sp=='Periwinkle':rr=[row for i,row in enumerate(rr) if i not in rose_exclude]
  if not rr:continue
  records=sorted([m for m in spec if m['name']==sp],key=lambda m:m['level']);mat=material(sp,records[0]['slug']);sm=import_mesh(records[0],mat)
  for rec in records[1:]:assert sub.set_lod_from_static_mesh(sm,rec['level'],import_mesh(rec,mat),0,True)==rec['level']
  assert sub.get_lod_count(sm)==len(records)
  for i in range(len(records)):assert sub.get_num_uv_channels(sm,i)>=1 and sub.get_number_verts(sm,i)>0 and sub.get_lod_material_slot(sm,i,0)==0
  screens=[1,.23,.09] if len(records)==3 else [1,.17];assert sub.set_lod_screen_sizes(sm,screens);assert LIB.save_loaded_asset(sm,False)
  actor=spawn(cls,version+'_RealFlowers_'+sp);assert actor
  def comp():
   c=actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);assert c;return c
  c=comp();c.set_mobility(unreal.ComponentMobility.STATIC);c=comp();c.set_cast_shadow(True) if hasattr(c,'set_cast_shadow') else c.set_editor_property('cast_shadow',True);c=comp();c.set_cull_distances(8000,14000);c=comp();c.modify();c.set_static_mesh(sm);c.set_collision_profile_name('NoCollision');assert c.get_instance_count()==0
  ts=[unreal.Transform(location=[x*100,-y*100,z*100],rotation=unreal.Rotator(yaw=float(yaw)),scale=[sx,sy,sz]) for x,y,z,yaw,sx,sy,sz in rr];c.add_instances(ts,False,True,False);after=c.get_instance_count();c=comp();assert after==len(rr)==c.get_instance_count()
  for i,row in enumerate(rr):
   t=c.get_instance_transform(i,True);x,y,z,yaw,sx,sy,sz=row;loc=t.translation;sc=t.scale3d;rot=t.rotation.rotator();assert max(abs(loc.x-x*100),abs(loc.y+y*100),abs(loc.z-z*100))<.035 and abs((rot.yaw-yaw+180)%360-180)<.01 and max(abs(sc.x-sx),abs(sc.y-sy),abs(sc.z-sz))<.0002,(sp,i)
  reports.append(dict(species=sp,before=0,after=after,live=c.get_instance_count(),lod_count=sub.get_lod_count(sm),screen_sizes=list(sub.get_lod_screen_sizes(sm))));total+=after
 assert total==167-len(rose_exclude);result=dict(success=True,version=version,count=total,records=reports,lod0_triangles=p['lod0_triangles']-len(rose_exclude)*1231,note='Runtime shader and matched camera visual QA required.')
 (project/'Saved'/('QA_RealFlowers_'+version+'_Import.json')).write_text(json.dumps(result,indent=2));unreal.log(str(result));return result
