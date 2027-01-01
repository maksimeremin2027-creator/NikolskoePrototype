"""Historical #015 sparse spruce import and existing birch reuse; candidate-only."""
import unreal,json,hashlib,re
from pathlib import Path

def install_house015(DATA,MESHROOT,spawn):
 DATA=Path(DATA);version=DATA.name;project=DATA.parents[1];assert re.fullmatch(r'Flight(?:1[6-9]|[2-9]\d+)',version) and MESHROOT=='/Game/Nikolskoe/'+version
 pack=project/'Review13/house015_trees';p=json.loads((DATA/'historic_house015_trees_placement.json').read_text(encoding='utf8'));g=json.loads((DATA/'geometry_manifest.json').read_text(encoding='utf8'));assert p['version']==version and p['count']==2==g['historic_house015_trees_v1']['count'];assert p['source_sha256']==hashlib.sha256((pack/'spruce_manifest.json').read_bytes()).hexdigest();assert p['birch_manifest_sha256']==hashlib.sha256((project/'Review11/real_trees_assets/tree_manifest.json').read_bytes()).hexdigest();spec=json.loads((pack/'spruce_manifest.json').read_text())
 LIB=unreal.EditorAssetLibrary;AT=unreal.AssetToolsHelpers.get_asset_tools();ML=unreal.MaterialEditingLibrary;root=MESHROOT+'/Historic015';LIB.make_directory(root)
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
 def material(kind):
  leaf=kind=='Leaves';name='M_SparseSpruce_'+kind;m=get(name) or AT.create_asset(name,root,unreal.Material,unreal.MaterialFactoryNew());assert m;m.set_editor_property('two_sided',leaf);m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED if leaf else unreal.BlendMode.BLEND_OPAQUE);m.set_editor_property('used_with_instanced_static_meshes',True)
  if leaf:m.set_editor_property('opacity_mask_clip_value',.4);m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
  try:m.set_editor_property('dithered_lod_transition',True)
  except Exception:pass
  ML.delete_all_material_expressions(m)
  def node(c,x,y):return ML.create_material_expression(m,c,x,y)
  def c(value,x,y):a=node(unreal.MaterialExpressionConstant,x,y);a.set_editor_property('r',value);return a
  def dest(a,out,prop):assert ML.connect_material_property(a,out,prop)
  def conn(a,out,b,inp):assert ML.connect_material_expressions(a,out,b,inp)
  def sample(suffix,normal,x,y):
   t=imp(kind+'_'+suffix+'.png','T_Spruce_'+kind+'_'+suffix);t.set_editor_property('srgb',not normal);t.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP if normal else unreal.TextureCompressionSettings.TC_DEFAULT);t.set_editor_property('never_stream',False)
   if not normal:t.set_editor_property('compression_no_alpha',False)
   assert LIB.save_loaded_asset(t,False);a=node(unreal.MaterialExpressionTextureSample,x,y);a.set_editor_property('texture',t);a.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR);return a
  col=sample('Color',False,-720,0);vert=node(unreal.MaterialExpressionVertexColor,-720,180);tone=node(unreal.MaterialExpressionMultiply,-420,0);conn(col,'RGB',tone,'A');conn(vert,'RGB',tone,'B');dest(tone,'',unreal.MaterialProperty.MP_BASE_COLOR);norm=sample('NormalDX',True,-720,500);dest(norm,'RGB',unreal.MaterialProperty.MP_NORMAL);dest(c(.8,-320,550),'',unreal.MaterialProperty.MP_ROUGHNESS);dest(c(.24,-320,650),'',unreal.MaterialProperty.MP_SPECULAR)
  if leaf:
   fade=node(unreal.MaterialExpressionPerInstanceFadeAmount,-720,260);mul=node(unreal.MaterialExpressionMultiply,-360,260);conn(col,'A',mul,'A');conn(fade,'',mul,'B');dest(mul,'',unreal.MaterialProperty.MP_OPACITY_MASK);trans=node(unreal.MaterialExpressionMultiply,-340,380);trans.set_editor_property('const_b',.58);conn(tone,'',trans,'A');dest(trans,'',unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
  assert LIB.save_loaded_asset(m,False);return m
 mats={k:material(k) for k in ('Bark','Leaves')}
 def import_mesh(rec):
  o=unreal.FbxImportUI()
  for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH,original_import_type=unreal.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():o.set_editor_property(k,v)
  d=o.get_editor_property('static_mesh_import_data')
  for k,v in dict(combine_meshes=False,transform_vertex_to_absolute=True,bake_pivot_in_vertex=False,convert_scene=True,convert_scene_unit=True,force_front_x_axis=False,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=False,remove_degenerates=True,vertex_color_import_option=unreal.VertexColorImportOption.REPLACE).items():d.set_editor_property(k,v)
  x=imp(rec['file'],'SM_'+Path(rec['file']).stem,o);assert isinstance(x,unreal.StaticMesh);slots=x.get_editor_property('static_materials');assert len(slots)==2;seen=set()
  for i,s in enumerate(slots):
   label=str(s.get_editor_property('material_slot_name')).lower();kind=next((k for k in mats if k.lower() in label),None);assert kind,label;seen.add(kind);x.set_material(i,mats[kind])
  assert seen=={'Bark','Leaves'};box=x.get_bounding_box();lo=box.get_editor_property('min');hi=box.get_editor_property('max');actual=[hi.x-lo.x,hi.y-lo.y,hi.z-lo.z];want=[100*(b-a) for a,b in zip(*rec['bounds_m'])];assert all(abs(a-b)<max(.5,b*.09) for a,b in zip(sorted(actual[:2]),sorted(want[:2]))) and abs(actual[2]-want[2])<max(.5,want[2]*.09),(actual,want);assert sub.get_num_uv_channels(x,0)>=1;assert LIB.save_loaded_asset(x,False);return x
 spruce=import_mesh(spec[0]);assert sub.set_lod_from_static_mesh(spruce,1,import_mesh(spec[1]),0,True)==1;assert sub.get_lod_count(spruce)==2 and sub.set_lod_screen_sizes(spruce,[1,.16]);assert LIB.save_loaded_asset(spruce,False)
 for i in range(2):assert sub.get_num_uv_channels(spruce,i)>=1 and sorted([sub.get_lod_material_slot(spruce,i,j) for j in (0,1)])==[0,1]
 birch=LIB.load_asset(MESHROOT+'/RealTrees/SM_RT_birch');assert birch and sub.get_lod_count(birch)==3
 cls=unreal.load_class(None,MESHROOT+'/RealTrees/BP_RealTreesHISM.BP_RealTreesHISM_C');assert cls;reports=[]
 for name,mesh in [('spruce',spruce),('birch',birch)]:
  rr=p['rows'][name];assert len(rr)==1;actor=spawn(cls,version+'_Historic015_'+name);assert actor
  def comp():
   c=actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);assert c;return c
  c=comp();c.set_mobility(unreal.ComponentMobility.STATIC);c=comp();c.set_cast_shadow(True) if hasattr(c,'set_cast_shadow') else c.set_editor_property('cast_shadow',True);c=comp();c.set_cull_distances(125000,150000);c=comp();c.modify();c.set_static_mesh(mesh);c.set_collision_profile_name('NoCollision');assert c.get_instance_count()==0
  x,y,z,yaw,sx,sy,sz=rr[0];tr=unreal.Transform(location=[x*100,-y*100,z*100],rotation=unreal.Rotator(yaw=float(yaw)),scale=[sx,sy,sz]);c.add_instances([tr],False,True,False);after=c.get_instance_count();c=comp();assert after==c.get_instance_count()==1;t=c.get_instance_transform(0,True);loc=t.translation;sc=t.scale3d;rot=t.rotation.rotator();assert max(abs(loc.x-x*100),abs(loc.y+y*100),abs(loc.z-z*100))<.035 and abs((rot.yaw-yaw+180)%360-180)<.01 and max(abs(sc.x-sx),abs(sc.y-sy),abs(sc.z-sz))<.0002
  reports.append(dict(species=name,before=0,after=1,live=c.get_instance_count(),lod_count=sub.get_lod_count(mesh),root_world_cm=[loc.x,loc.y,loc.z]))
 result=dict(success=True,version=version,count=2,records=reports,lod0_triangles=p['lod0_triangles'],note='Historical trees confirmed, exact metric location not surveyed. Actual visual check required.')
 (project/'Saved'/('QA_Historic015Trees_'+version+'_Import.json')).write_text(json.dumps(result,indent=2));unreal.log(str(result));return result