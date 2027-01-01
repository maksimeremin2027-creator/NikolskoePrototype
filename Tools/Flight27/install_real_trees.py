"""Candidate-only Unreal 5.9 importer; exec after existing canopy/plant loop.
Existing make_level globals PROJECT,DATA,MESHROOT,LIB,TOOLS,ACT,spawn,info,xyz,unreal.
Do not run standalone or against Flight10. Runtime DX11 verification required.
"""
import json,hashlib,math
from pathlib import Path

def rt_require(ok,msg):
 if not ok:raise RuntimeError('REAL_TREES '+str(msg))
def rt_hash(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rt_import():
 version=DATA.name
 rt_require(version in ('Flight11','Flight27') and MESHROOT=='/Game/Nikolskoe/'+version,'candidate root required')
 assets=PROJECT/'Review11/real_trees_assets';placement=json.loads((DATA/'real_trees_placement.json').read_text(encoding='utf-8-sig'))
 rt_require(placement['version']==version and 'real_trees_v1' in info,'source stage missing')
 rt_require(rt_hash(assets/'tree_manifest.json')==placement['source_manifest_sha256'],'asset manifest changed')
 defs=placement['assets']; instances=placement['instances'];root=MESHROOT+'/RealTrees';LIB.make_directory(root)
 rt_require(sum(len(v) for v in instances.values())<=134 and placement['total_lod_triangles'][0]<=510000,'instance budget')
 subsys=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
 # UE 5.9 commandlet may not register the StaticMeshEditor module's editor
 # subsystem. Its methods operate on passed meshes and are stateless, so
 # use the reflected class default object; verify API and returns strictly.
 # Installed 5.9 C++ source shows SetLodFromStaticMesh dereferences
 # AssetEditorSubsystem unconditionally; require that it is registered
 # before invocation, even if the static mesh subsystem itself is absent.
 subsystem_mode='registered'
 if subsys is None:
  subsystem_mode='class-default-object'
  subsys=unreal.get_default_object(unreal.StaticMeshEditorSubsystem)
 req=('get_num_uv_channels','get_number_verts','get_lod_count','get_lod_material_slot','set_lod_from_static_mesh','set_lod_screen_sizes','get_lod_screen_sizes')
 rt_require(subsys is not None and all(callable(getattr(subsys,m,None)) for m in req),'StaticMeshEditorSubsystem methods unavailable')
 asset_editor=unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
 rt_require(asset_editor is not None,'AssetEditorSubsystem absent; native manual LOD copy cannot safely run in commandlet; build in full editor or preimport true LODGroup FBX')
 unreal.log('REAL_TREES_STATIC_MESH_API '+subsystem_mode+' AssetEditorSubsystem='+str(asset_editor))
 ed=unreal.MaterialEditingLibrary
 def get(name):return LIB.load_asset(root+'/'+name) if LIB.does_asset_exist(root+'/'+name) else None
 def path(rel):
  p=(assets/rel).resolve();rt_require(p.is_relative_to(assets.resolve()) and p.is_file(),'missing source '+str(p));return p
 def tex(name,rel,kind):
  tx=get(name)
  if tx is None:
   t=unreal.AssetImportTask()
   for k,v in dict(filename=str(path(rel)),destination_path=root,destination_name=name,automated=True,replace_existing=True,save=False).items():t.set_editor_property(k,v)
   TOOLS.import_asset_tasks([t]);tx=get(name)
  rt_require(isinstance(tx,unreal.Texture2D),'texture failed '+name)
  tx.set_editor_property('srgb',kind=='color');tx.set_editor_property('never_stream',False)
  tx.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP if kind=='normal' else unreal.TextureCompressionSettings.TC_MASKS if kind=='rough' else unreal.TextureCompressionSettings.TC_DEFAULT)
  if kind=='color':tx.set_editor_property('compression_no_alpha',False)
  rt_require(LIB.save_loaded_asset(tx,False),'texture save '+name)
  return tx
 def material(species,files,leaf):
  name='M_RT_'+species+('_Leaves' if leaf else '_Bark');m=get(name) or TOOLS.create_asset(name,root,unreal.Material,unreal.MaterialFactoryNew());rt_require(m is not None,name)
  m.set_editor_property('two_sided',leaf);m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED if leaf else unreal.BlendMode.BLEND_OPAQUE)
  m.set_editor_property('used_with_instanced_static_meshes',True)
  if leaf:
   m.set_editor_property('opacity_mask_clip_value',.4)
   shading=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE
   m.set_editor_property('shading_model',shading)
   rt_require(m.get_editor_property('shading_model')==shading,'foliage shading assignment '+species)
  try:m.set_editor_property('dithered_lod_transition',True)
  except Exception:pass
  ed.delete_all_material_expressions(m)
  def node(k,x,y):return ed.create_material_expression(m,k,x,y)
  def sample(key,x,y,kind):
   t=tex('T_RT_'+species+'_'+key,files[key],kind);q=node(unreal.MaterialExpressionTextureSample,x,y);q.set_editor_property('texture',t)
   q.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if kind=='normal' else unreal.MaterialSamplerType.SAMPLERTYPE_MASKS if kind=='rough' else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR);return q
  col=sample('leaves' if leaf else 'bark',-720,-160,'color');color=col
  if species=='oak':
   # Match original linear glTF tint; no exaggeration of saturation.
   tint=node(unreal.MaterialExpressionConstant3Vector,-750,180);tint.set_editor_property('constant',unreal.LinearColor(*([.6653873,.6653873,.6104956] if leaf else [1,.8962694,.6375969]),1))
   mul=node(unreal.MaterialExpressionMultiply,-355,-120);rt_require(ed.connect_material_expressions(col,'RGB',mul,'A') and ed.connect_material_expressions(tint,'',mul,'B'),'tint');color=mul
  rt_require(ed.connect_material_property(color,'RGB' if color==col else '',unreal.MaterialProperty.MP_BASE_COLOR),'base color')
  metal=node(unreal.MaterialExpressionConstant,-320,400);metal.set_editor_property('r',0.0);rt_require(ed.connect_material_property(metal,'',unreal.MaterialProperty.MP_METALLIC),'metalness')
  if leaf:
   # Real source albedo drives thin-leaf light transmission. The original
   # default-lit material left the shadow-facing leaves almost pitch black.
   # No emissive trick; preserve source hue, alpha mask, culling and shadows.
   transmission=node(unreal.MaterialExpressionMultiply,-320,230)
   transmission.set_editor_property('const_b',.58)
   rt_require(ed.connect_material_expressions(color,'RGB' if color==col else '',transmission,'A') and ed.connect_material_property(transmission,'',unreal.MaterialProperty.MP_SUBSURFACE_COLOR),'leaf subsurface '+species)
   spec=node(unreal.MaterialExpressionConstant,-320,350);spec.set_editor_property('r',.24)
   rt_require(ed.connect_material_property(spec,'',unreal.MaterialProperty.MP_SPECULAR),'leaf specular '+species)
   rough=node(unreal.MaterialExpressionConstant,-320,530);rough.set_editor_property('r',.8);rt_require(ed.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS),'leaf rough')
   # Conservative long distance fade, maintains skyline around mapped village.
   fade=node(unreal.MaterialExpressionPerInstanceFadeAmount,-720,20);mul=node(unreal.MaterialExpressionMultiply,-350,30)
   rt_require(ed.connect_material_expressions(col,'A',mul,'A') and ed.connect_material_expressions(fade,'',mul,'B') and ed.connect_material_property(mul,'',unreal.MaterialProperty.MP_OPACITY_MASK),'leaf alpha')
  else:
   normal=sample('normal',-720,390,'normal');rough=sample('rough',-720,570,'rough');rt_require(ed.connect_material_property(normal,'RGB',unreal.MaterialProperty.MP_NORMAL) and ed.connect_material_property(rough,'R',unreal.MaterialProperty.MP_ROUGHNESS),'bark PBR')
  rt_require(LIB.save_loaded_asset(m,False),'material save '+name);return m
 def import_fbx(name,record,materials):
  dst='SM_RT_'+name;mesh=get(dst)
  if mesh is None:
   opts=unreal.FbxImportUI()
   for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH,original_import_type=unreal.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():opts.set_editor_property(k,v)
   d=opts.get_editor_property('static_mesh_import_data')
   for k,v in dict(combine_meshes=False,transform_vertex_to_absolute=True,bake_pivot_in_vertex=False,convert_scene=True,convert_scene_unit=True,force_front_x_axis=False,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=False,remove_degenerates=True).items():d.set_editor_property(k,v)
   t=unreal.AssetImportTask()
   for k,v in dict(filename=str(path(record['file'])),destination_path=root,destination_name=dst,automated=True,replace_existing=True,replace_existing_settings=True,save=False).items():t.set_editor_property(k,v)
   t.set_editor_property('factory',unreal.FbxFactory());t.set_editor_property('options',opts);TOOLS.import_asset_tasks([t]);meshes=[LIB.load_asset(q) for q in t.get_editor_property('imported_object_paths')];meshes=[q for q in meshes if isinstance(q,unreal.StaticMesh)];rt_require(len(meshes)==1,'FBX multiple/missing '+name);mesh=meshes[0]
  slots=mesh.get_editor_property('static_materials');rt_require(len(slots)==2,'two slots '+name)
  seen=set()
  for idx,slot in enumerate(slots):
   kind=str(slot.get_editor_property('material_slot_name')).lower();kind='leaves' if 'leaves' in kind else 'bark' if 'bark' in kind else None;rt_require(kind in materials,'unexpected source slot '+str(slot));seen.add(kind);mesh.set_material(idx,materials[kind])
  rt_require(seen=={'leaves','bark'},'material slots '+name)
  box=mesh.get_bounding_box();lo=xyz(box.get_editor_property('min'));hi=xyz(box.get_editor_property('max'));dim=[b-a for a,b in zip(lo,hi)];expected=[100*(b-a) for a,b in zip(*record['bounds_m'])]
  rt_require(all(abs(a-b)<=max(.5,b*.09) for a,b in zip(sorted(dim[:2]),sorted(expected[:2]))) and abs(dim[2]-expected[2])<=max(.5,expected[2]*.09),'FBX scale '+name+str(dim)+str(expected));rt_require(abs(lo[2])<max(.6,dim[2]*.08),'root drift '+name+str(lo));rt_require(subsys.get_num_uv_channels(mesh,0)>=1,'UV missing '+name);rt_require(LIB.save_loaded_asset(mesh,False),'saved '+name)
  return mesh,dim
 # New candidate-local HISM blueprint: same tested SubobjectDataSubsystem
 # sequence as original tree_actor.py, now hierarchical instancing.
 bp_name='BP_RealTreesHISM';bp=get(bp_name)
 if bp is None:
  factory=unreal.BlueprintFactory();factory.set_editor_property('parent_class',unreal.Actor);bp=TOOLS.create_asset(bp_name,root,unreal.Blueprint,factory);rt_require(bp is not None,'HISM Blueprint')
  sub=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);h=sub.k2_gather_subobject_data_for_blueprint(bp)[0]
  new,err=sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=h,new_class=unreal.HierarchicalInstancedStaticMeshComponent,blueprint_context=bp));rt_require(not str(err),'HISM component '+str(err));unreal.BlueprintEditorLibrary.compile_blueprint(bp);rt_require(LIB.save_loaded_asset(bp,False),'HISM Blueprint save')
 cls=unreal.load_class(None,root+'/'+bp_name+'.'+bp_name+'_C');rt_require(cls is not None,'HISM class missing')
 records=[]
 for species,rows in instances.items():
  if not rows:continue
  spec=defs[species];mats={k:material(species,spec['texture_files'],k=='leaves') for k in ('leaves','bark')}
  # Import each explicit source LOD as a separate mesh, assign identical
  # material objects, and copy geometry with reuse_existing_material_slots.
  # Avoid FBX generated reductions and mismatched .001/.002 material names.
  main,dim=import_fbx(species,spec['lods'][0],mats)
  for i in (1,2):
   lod,_=import_fbx(species+'_SourceLOD'+str(i),spec['lods'][i],mats)
   idx=subsys.set_lod_from_static_mesh(main,i,lod,0,True);rt_require(idx==i,'set manual LOD '+species+str(idx))
  rt_require(subsys.get_lod_count(main)==3,'LOD count '+species)
  for i in range(3):
   rt_require(subsys.get_num_uv_channels(main,i)>=1,'LOD UV '+species+str(i))
   rt_require(subsys.get_number_verts(main,i)>0,'LOD geometry '+species+str(i))
   section_slots=[subsys.get_lod_material_slot(main,i,j) for j in (0,1)]
   rt_require(sorted(section_slots)==[0,1],'LOD material section mismatch '+species+str(section_slots))
  rt_require(subsys.set_lod_screen_sizes(main,[1.0,.22,.075]),'LOD screens '+species)
  rt_require(LIB.save_loaded_asset(main,False),'LOD save '+species)
  a=spawn(cls,version+'_RealTrees_'+species);comp=a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);rt_require(comp is not None,'HISM missing '+species)
  # Configure before inserting instances: an editor property write on a
  # Blueprint component may reconstruct it. Reacquire every time.
  comp.set_mobility(unreal.ComponentMobility.STATIC)
  comp=a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);rt_require(comp is not None,'HISM lost after mobility '+species)
  if hasattr(comp,'set_cast_shadow'):comp.set_cast_shadow(True)
  else:comp.set_editor_property('cast_shadow',True)
  comp=a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);rt_require(comp is not None,'HISM lost after shadow '+species)
  comp.set_cull_distances(125000,150000)
  comp=a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);rt_require(comp is not None,'HISM lost after cull '+species)
  comp.modify();comp.set_static_mesh(main);comp.set_collision_profile_name('NoCollision')
  transforms=[unreal.Transform(location=[x*100,-y*100,z*100],rotation=unreal.Rotator(yaw=float(yaw)),scale=[sx,sy,sz]) for x,y,z,yaw,sx,sy,sz in rows]
  before=comp.get_instance_count();rt_require(before==0,'unexpected existing instances '+species)
  comp.add_instances(transforms,False,True,False);after=comp.get_instance_count();active=a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);live=active.get_instance_count() if active is not None else -1
  unreal.log('REAL_TREES_INSTANCE_PROBE '+str(dict(species=species,expected=len(rows),before=before,after=after,live=live,component=comp.get_path_name(),active=active.get_path_name() if active else None)))
  rt_require(after==len(rows) and live==len(rows),'HISM instance count '+species+f' expected={len(rows)} before={before} after={after} live={live}');comp=active
  for i,row in enumerate(rows):
   tr=comp.get_instance_transform(i,True);a0=xyz(tr.translation);scale=xyz(tr.scale3d);rot=tr.rotation.rotator();rt_require(all(abs(a-b)<.03 for a,b in zip(a0,[row[0]*100,-row[1]*100,row[2]*100])) and all(abs(a-b)<.0002 for a,b in zip(scale,row[4:])) and abs((rot.yaw-row[3]+180)%360-180)<.01,'root transform '+species+str(i))
  records.append(dict(species=species,count=len(rows),bounds_cm=dim,source_lod_tris=[q['triangles'] for q in spec['lods']],import_lod_vertices=[subsys.get_number_verts(main,i) for i in range(3)],screen_sizes=list(subsys.get_lod_screen_sizes(main)),hism=True,collision='NoCollision',cull_cm=[125000,150000],shadow=True))
  unreal.log('REAL_TREES '+str(records[-1]))
 out=PROJECT/'Saved'/('QA_RealTrees_'+version+'_Import.json');out.write_text(json.dumps(dict(success=True,version=version,records=records,source_manifest_sha256=placement['source_manifest_sha256'],instance_triangles=placement['total_lod_triangles'],runtime_visual='not verified by NullRHI; DX11 QA required'),ensure_ascii=False,indent=2),encoding='utf-8')
 unreal.log('REAL_TREES_IMPORTED '+version+' '+str(sum(len(v) for v in instances.values())))
rt_import()



