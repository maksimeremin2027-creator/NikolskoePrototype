"""Called by release candidate's UE Python import before save. No live edits."""
import unreal,json,hashlib,math,re
from pathlib import Path

def install_far_foliage(DATA,MESHROOT,spawn_actor=None):
 DATA=Path(DATA);version=DATA.name
 assert re.fullmatch(r'Flight(?:1[5-9]|[2-9]\d+)',version),version
 project=DATA.parents[1];pack=project/'Review13/far_foliage';p=json.loads((DATA/'far_foliage_placement.json').read_text(encoding='utf8'));g=json.loads((DATA/'geometry_manifest.json').read_text(encoding='utf8'));mark=g['far_foliage_v1'];assert p['version']==version and mark['tier']==p['tier']
 def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
 assert sha(pack/'far_cards_manifest.json')==p['source_manifest_sha256'];assert sha(project/'Review11/real_trees_assets/tree_manifest.json')==p['source_3d_manifest_sha256']
 for name,h in json.loads((pack/'FILES_SHA256.json').read_text()).items():assert sha(pack/name)==h,name
 LIB=unreal.EditorAssetLibrary;AT=unreal.AssetToolsHelpers.get_asset_tools();ML=unreal.MaterialEditingLibrary
 sub=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
 if sub is None:sub=unreal.get_default_object(unreal.StaticMeshEditorSubsystem)
 assert sub is not None and unreal.get_editor_subsystem(unreal.AssetEditorSubsystem) is not None
 root=MESHROOT+'/FarFoliage';LIB.make_directory(root)
 def load(path):
  a=LIB.load_asset(path);assert a is not None,path;return a
 def import_file(path,name,opt=None):
  if LIB.does_asset_exist(root+'/'+name):return load(root+'/'+name)
  t=unreal.AssetImportTask();t.set_editor_property('filename',str(path));t.set_editor_property('destination_path',root);t.set_editor_property('destination_name',name);t.set_editor_property('automated',True);t.set_editor_property('save',True);t.set_editor_property('replace_existing',False)
  if opt is not None:t.set_editor_property('factory',unreal.FbxFactory());t.set_editor_property('options',opt);t.set_editor_property('replace_existing_settings',True)
  AT.import_asset_tasks([t]);return load(root+'/'+name)
 def mat_card(sp):
  tex=import_file(pack/(sp+'_Atlas.png'),'T_FF_'+sp+'_Atlas');tex.set_editor_property('srgb',True);tex.set_editor_property('compression_no_alpha',False);tex.set_editor_property('never_stream',False);LIB.save_loaded_asset(tex)
  name='M_FF_'+sp+'_Atlas';m=load(root+'/'+name) if LIB.does_asset_exist(root+'/'+name) else AT.create_asset(name,root,unreal.Material,unreal.MaterialFactoryNew());assert m
  ML.delete_all_material_expressions(m);m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED);m.set_editor_property('two_sided',True);m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE);m.set_editor_property('opacity_mask_clip_value',.40);m.set_editor_property('used_with_instanced_static_meshes',True)
  try:m.set_editor_property('dithered_lod_transition',True)
  except Exception:pass
  def n(cls,x,y):return ML.create_material_expression(m,cls,x,y)
  def c(value,x,y):a=n(unreal.MaterialExpressionConstant,x,y);a.set_editor_property('r',value);return a
  def dest(a,out,prop):assert ML.connect_material_property(a,out,prop)
  def conn(a,out,b,inp):assert ML.connect_material_expressions(a,out,b,inp)
  t=n(unreal.MaterialExpressionTextureSample,-900,0);t.set_editor_property('texture',tex);t.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
  dest(t,'RGB',unreal.MaterialProperty.MP_BASE_COLOR);mul=n(unreal.MaterialExpressionMultiply,-600,100);conn(t,'RGB',mul,'A');conn(c(.58,-900,180),'',mul,'B');dest(mul,'',unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
  a=n(unreal.MaterialExpressionMultiply,-600,280);fade=n(unreal.MaterialExpressionPerInstanceFadeAmount,-900,380);conn(t,'A',a,'A');conn(fade,'',a,'B');dest(a,'',unreal.MaterialProperty.MP_OPACITY_MASK)
  dest(c(.24,-400,520),'',unreal.MaterialProperty.MP_SPECULAR);dest(c(.8,-400,620),'',unreal.MaterialProperty.MP_ROUGHNESS);assert LIB.save_loaded_asset(m);return m
 def import_card(sp):
  o=unreal.FbxImportUI();o.set_editor_property('import_mesh',True);o.set_editor_property('import_as_skeletal',False);o.set_editor_property('import_materials',False);o.set_editor_property('import_textures',False);o.set_editor_property('automated_import_should_detect_type',False);o.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH);o.set_editor_property('original_import_type',unreal.FBXImportType.FBXIT_STATIC_MESH)
  d=o.get_editor_property('static_mesh_import_data');d.set_editor_property('combine_meshes',False);d.set_editor_property('convert_scene_unit',True);d.set_editor_property('auto_generate_collision',False);d.set_editor_property('generate_lightmap_u_vs',False);d.set_editor_property('build_nanite',False)
  sm=import_file(pack/(sp+'_FarCard.fbx'),'SM_FF_'+sp+'_Card',o);assert sub.get_lod_count(sm)==1 and sub.get_num_uv_channels(sm,0)>=1
  assert len(sm.get_editor_property('static_materials'))==1;mat=mat_card(sp);sm.set_material(0,mat);LIB.save_loaded_asset(sm);return sm,mat
 def path_mat(sm,i):return sm.get_editor_property('static_materials')[i].get_editor_property('material_interface').get_path_name()
 def lod_slots(sm,i):
  # Native static mesh section/material mappings must be checked, not assumed.
  return [sub.get_lod_material_slot(sm,i,j) for j in range(sm.get_num_sections(i))]
 actor_sys=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);assert actor_sys is not None or callable(spawn_actor)
 cls=unreal.load_class(None,MESHROOT+'/RealTrees/BP_RealTreesHISM.BP_RealTreesHISM_C');assert cls
 reports=[];total=0
 for sp in ('birch','oak'):
  if not any(p['rows'][stage][sp] for stage in ('shore','far')):continue
  card,mat=import_card(sp)
  for stage in ('shore','far'):
   rows=p['rows'][stage][sp]
   if not rows:continue
   suffix='' if stage=='shore' else '_SourceLOD2';src=MESHROOT+'/RealTrees/SM_RT_'+sp+suffix;source=load(src);basecount=3 if stage=='shore' else 1;assert sub.get_lod_count(source)==basecount
   dest=root+'/SM_FF_'+stage+'_'+sp
   if not LIB.does_asset_exist(dest):assert LIB.duplicate_asset(src,dest)
   sm=load(dest);n=sub.get_lod_count(sm);assert n in (basecount,basecount+1)
   if n==basecount:assert sub.set_lod_from_static_mesh(sm,basecount,card,0,True)==basecount
   assert sub.get_lod_count(sm)==basecount+1
   screens=[1,.22,.075,.035] if stage=='shore' else [1,.045];assert sub.set_lod_screen_sizes(sm,screens);actual=list(sub.get_lod_screen_sizes(sm));assert len(actual)==len(screens) and all(abs(x-y)<1e-4 for x,y in zip(actual,screens)),actual
   for li in range(basecount):assert [path_mat(source,s) for s in lod_slots(source,li)]==[path_mat(sm,s) for s in lod_slots(sm,li)],(stage,sp,li)
   slots=lod_slots(sm,basecount);assert len(slots)==1 and path_mat(sm,slots[0])==mat.get_path_name(),(stage,sp,slots)
   verts=[sub.get_number_verts(sm,i) for i in range(basecount+1)];assert all(v>0 for v in verts);LIB.save_loaded_asset(sm)
   label=version+'_FarFoliage_'+stage+'_'+sp
   if callable(spawn_actor):actor=spawn_actor(cls,label)
   else:
    old=[a for a in actor_sys.get_all_level_actors() if a.get_actor_label()==label]
    for a in old:assert actor_sys.destroy_actor(a)
    actor=actor_sys.spawn_actor_from_class(cls,unreal.Vector(),unreal.Rotator());assert actor;actor.set_actor_label(label)
   def comp():
    co=actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);assert co;return co
   co=comp();co.set_mobility(unreal.ComponentMobility.STATIC);co=comp();co.set_cast_shadow(True) if hasattr(co,'set_cast_shadow') else co.set_editor_property('cast_shadow',True);co=comp();co.set_cull_distances(200000,240000);co=comp();co.modify();co.set_static_mesh(sm);co.set_collision_profile_name('NoCollision');assert co.get_instance_count()==0
   ts=[unreal.Transform(location=[x*100,-y*100,z*100],rotation=unreal.Rotator(yaw=float(yaw)),scale=[sx,sy,sz]) for x,y,z,yaw,sx,sy,sz in rows]
   co.add_instances(ts,False,True,False);after=co.get_instance_count();co=comp();assert after==len(rows)==co.get_instance_count()
   for i,expected in enumerate(rows):
    tr=co.get_instance_transform(i,True);assert tr is not None;loc=tr.translation;sc=tr.scale3d;rot=tr.rotation.rotator();x,y,z,yaw,sx,sy,sz=expected
    assert max(abs(loc.x-x*100),abs(loc.y+y*100),abs(loc.z-z*100))<.035 and abs((rot.yaw-yaw+180)%360-180)<.01 and max(abs(sc.x-sx),abs(sc.y-sy),abs(sc.z-sz))<.0002,(label,i)
   reports.append(dict(stage=stage,species=sp,source=src,actual_count=after,pre_count=0,live_count=co.get_instance_count(),screens=actual,vertices=verts,billboard_material=mat.get_path_name(),cull_cm=[200000,240000]));total+=after
 assert total==mark['count'];report=dict(status='PASS',version=version,tier=p['tier'],count=total,groups=reports,notes='UE actual LOD/material slots/transforms; runtime performance not asserted')
 (project/'Saved'/('QA_FarFoliage_'+version+'_Import.json')).write_text(json.dumps(report,indent=2));unreal.log(str(report));return report
