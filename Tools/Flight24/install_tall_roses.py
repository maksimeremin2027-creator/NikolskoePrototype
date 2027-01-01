"""One actual source rose bush 3 LODs, red/pink material instances, selected R01 roots."""
import unreal,json,hashlib,re
from pathlib import Path

def install_tall_roses(DATA,MESHROOT,spawn):
 DATA=Path(DATA);version=DATA.name;project=DATA.parents[1];assert re.fullmatch(r'Flight(?:2[0-9]|[3-9]\d+|[1-9]\d{2,})',version) and MESHROOT=='/Game/Nikolskoe/'+version
 pack=project/'Review13/tall_roses';p=json.loads((DATA/'tall_roses_placement.json').read_text(encoding='utf8'));g=json.loads((DATA/'geometry_manifest.json').read_text(encoding='utf8'));assert p['version']==version and p['count']==14==g['tall_roses_v1']['count'] and g['rose_density_v1']['count']==6 and p['base_count']==153 and p['combined_count']==167;assert p['prior_sha256']==hashlib.sha256((DATA/'real_flower_beds_placement.json').read_bytes()).hexdigest();assert p['source_sha256']==hashlib.sha256((pack/'rose_manifest.json').read_bytes()).hexdigest();spec=json.loads((pack/'rose_manifest.json').read_text())
 # Base hook must have run with exclusions; refuse duplicate roots even if the
 # caller omitted patched importer. An actual prior count receipt is mandatory.
 base_report=json.loads((project/'Saved'/('QA_RealFlowers_'+version+'_Import.json')).read_text());assert base_report['success'] and base_report['count']==p['base_count'],base_report
 LIB=unreal.EditorAssetLibrary;AT=unreal.AssetToolsHelpers.get_asset_tools();ML=unreal.MaterialEditingLibrary;root=MESHROOT+'/TallRoses';LIB.make_directory(root);sub=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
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
 def material(variant):
  name='M_Rose_'+variant;m=get(name) or AT.create_asset(name,root,unreal.Material,unreal.MaterialFactoryNew());assert m;m.set_editor_property('two_sided',True);m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED);m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE);m.set_editor_property('opacity_mask_clip_value',.35);m.set_editor_property('used_with_instanced_static_meshes',True)
  try:m.set_editor_property('dithered_lod_transition',True)
  except Exception:pass
  ML.delete_all_material_expressions(m)
  def node(c,x,y):return ML.create_material_expression(m,c,x,y)
  def c(value,x,y):a=node(unreal.MaterialExpressionConstant,x,y);a.set_editor_property('r',value);return a
  def dest(a,out,prop):assert ML.connect_material_property(a,out,prop)
  def conn(a,out,b,inp):assert ML.connect_material_expressions(a,out,b,inp)
  def sample(suffix,normal,x,y):
   t=imp('Rose_'+suffix+'.png','T_Rose_'+suffix);t.set_editor_property('srgb',not normal);t.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP if normal else unreal.TextureCompressionSettings.TC_DEFAULT);t.set_editor_property('never_stream',False)
   if not normal:t.set_editor_property('compression_no_alpha',False)
   assert LIB.save_loaded_asset(t,False);a=node(unreal.MaterialExpressionTextureSample,x,y);a.set_editor_property('texture',t);a.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR);return a
  col=sample(variant,False,-720,0);vert=node(unreal.MaterialExpressionVertexColor,-720,180);tone=node(unreal.MaterialExpressionMultiply,-420,0);conn(col,'RGB',tone,'A');conn(vert,'RGB',tone,'B');dest(tone,'',unreal.MaterialProperty.MP_BASE_COLOR);norm=sample('NormalDX',True,-720,500);dest(norm,'RGB',unreal.MaterialProperty.MP_NORMAL);dest(c(.8,-320,550),'',unreal.MaterialProperty.MP_ROUGHNESS);dest(c(.24,-320,650),'',unreal.MaterialProperty.MP_SPECULAR)
  fade=node(unreal.MaterialExpressionPerInstanceFadeAmount,-720,260);mul=node(unreal.MaterialExpressionMultiply,-360,260);conn(col,'A',mul,'A');conn(fade,'',mul,'B');dest(mul,'',unreal.MaterialProperty.MP_OPACITY_MASK);trans=node(unreal.MaterialExpressionMultiply,-340,380);trans.set_editor_property('const_b',.58);conn(tone,'',trans,'A');dest(trans,'',unreal.MaterialProperty.MP_SUBSURFACE_COLOR);assert LIB.save_loaded_asset(m,False);return m
 mats={k:material(k) for k in ('Red','Pink')}
 def import_mesh(rec):
  o=unreal.FbxImportUI()
  for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH,original_import_type=unreal.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():o.set_editor_property(k,v)
  d=o.get_editor_property('static_mesh_import_data')
  for k,v in dict(combine_meshes=False,transform_vertex_to_absolute=True,bake_pivot_in_vertex=False,convert_scene=True,convert_scene_unit=True,force_front_x_axis=False,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=False,remove_degenerates=True,vertex_color_import_option=unreal.VertexColorImportOption.REPLACE).items():d.set_editor_property(k,v)
  x=imp(rec['file'],'SM_'+Path(rec['file']).stem,o);assert isinstance(x,unreal.StaticMesh) and len(x.get_editor_property('static_materials'))==1;x.set_material(0,mats['Red']);box=x.get_bounding_box();lo=box.get_editor_property('min');hi=box.get_editor_property('max');actual=[hi.x-lo.x,hi.y-lo.y,hi.z-lo.z];want=[100*(b-a) for a,b in zip(*rec['bounds_m'])];assert all(abs(a-b)<max(.5,b*.09) for a,b in zip(sorted(actual[:2]),sorted(want[:2]))) and abs(actual[2]-want[2])<max(.5,want[2]*.09),(actual,want);assert sub.get_num_uv_channels(x,0)>=1;assert LIB.save_loaded_asset(x,False);return x
 mesh=import_mesh(spec[0]);
 for i in (1,2):assert sub.set_lod_from_static_mesh(mesh,i,import_mesh(spec[i]),0,True)==i
 assert sub.get_lod_count(mesh)==3 and sub.set_lod_screen_sizes(mesh,[1,.25,.085]);assert LIB.save_loaded_asset(mesh,False)
 for i in range(3):assert sub.get_num_uv_channels(mesh,i)>=1 and sub.get_lod_material_slot(mesh,i,0)==0
 cls=unreal.load_class(None,MESHROOT+'/RealTrees/BP_RealTreesHISM.BP_RealTreesHISM_C');assert cls;reports=[];total=0
 for variant,rr in p['rows'].items():
  if not rr:continue
  actor=spawn(cls,version+'_TallRoses_'+variant);assert actor
  def comp():
   c=actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);assert c;return c
  c=comp();c.set_mobility(unreal.ComponentMobility.STATIC);c=comp();c.set_cast_shadow(True) if hasattr(c,'set_cast_shadow') else c.set_editor_property('cast_shadow',True);c=comp();c.set_cull_distances(8000,14000);c=comp();c.modify();c.set_static_mesh(mesh);c.set_material(0,mats[variant]);c.set_collision_profile_name('NoCollision');assert c.get_instance_count()==0
  ts=[unreal.Transform(location=[x*100,-y*100,z*100],rotation=unreal.Rotator(yaw=float(yaw)),scale=[sx,sy,sz]) for x,y,z,yaw,sx,sy,sz in rr];c.add_instances(ts,False,True,False);after=c.get_instance_count();c=comp();assert after==len(rr)==c.get_instance_count();assert c.get_material(0).get_path_name()==mats[variant].get_path_name()
  for i,row in enumerate(rr):
   t=c.get_instance_transform(i,True);x,y,z,yaw,sx,sy,sz=row;loc=t.translation;sc=t.scale3d;rot=t.rotation.rotator();assert max(abs(loc.x-x*100),abs(loc.y+y*100),abs(loc.z-z*100))<.035 and abs((rot.yaw-yaw+180)%360-180)<.01 and max(abs(sc.x-sx),abs(sc.y-sy),abs(sc.z-sz))<.0002,(variant,i)
  reports.append(dict(variant=variant,before=0,after=after,live=c.get_instance_count(),lod_count=sub.get_lod_count(mesh),material=c.get_material(0).get_path_name()));total+=after
 assert total==p['count'] and total+base_report['count']==167;result=dict(success=True,version=version,count=total,base_count=base_report['count'],combined_count=167,records=reports,lod_triangles=p['lod_triangles'],note='Historical tall pink/red bed approximated with actual flower source, exact original roots; current species unknown.')
 (project/'Saved'/('QA_TallRoses_'+version+'_Import.json')).write_text(json.dumps(result,indent=2));unreal.log(str(result));return result
