"""Exec after canopy/real trees in proper candidate; native LOD and HISM strict QA.
Package install: project/Review13/large_shrubs. Requires source stage first.
"""
import json,hashlib,re
from pathlib import Path

def ls_import():
 version=DATA.name
 def ck(ok,msg):
  if not ok:raise RuntimeError('LARGE_SHRUBS '+str(msg))
 ck(re.fullmatch(r'Flight(?:1[3-9]|[2-9]\d+)',version) and MESHROOT=='/Game/Nikolskoe/'+version,'candidate only')
 assets=PROJECT/'Review13/large_shrubs';placement=json.loads((DATA/'large_shrubs_placement.json').read_text(encoding='utf-8-sig'))
 ck(info.get('large_shrubs_v1') and placement['version']==version and placement['source_manifest_sha256']==hashlib.sha256((assets/'large_shrub_manifest.json').read_bytes()).hexdigest(),'source stage mismatch')
 definitions=placement['assets'];rows=placement['rows'];ck(sum(len(a) for a in rows.values())==placement['n']<=60 and placement['lod_triangles'][0]<=280000,'budget')
 root=MESHROOT+'/LargeShrubs';LIB.make_directory(root);ed=unreal.MaterialEditingLibrary
 sub=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
 if sub is None:sub=unreal.get_default_object(unreal.StaticMeshEditorSubsystem)
 ck(sub is not None and unreal.get_editor_subsystem(unreal.AssetEditorSubsystem) is not None,'native LOD API unavailable in this run')
 def get(n):return LIB.load_asset(root+'/'+n) if LIB.does_asset_exist(root+'/'+n) else None
 def path(n):
  p=(assets/n).resolve();ck(p.is_relative_to(assets.resolve()) and p.exists(),'missing '+n);return p
 def tex(n,f,kind):
  t=get(n)
  if t is None:
   a=unreal.AssetImportTask()
   for k,v in dict(filename=str(path(f)),destination_path=root,destination_name=n,automated=True,replace_existing=True,save=False).items():a.set_editor_property(k,v)
   TOOLS.import_asset_tasks([a]);t=get(n)
  ck(isinstance(t,unreal.Texture2D),'texture '+n);t.set_editor_property('srgb',kind=='color');t.set_editor_property('never_stream',False);t.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP if kind=='normal' else unreal.TextureCompressionSettings.TC_MASKS if kind=='rough' else unreal.TextureCompressionSettings.TC_DEFAULT)
  if kind=='color':t.set_editor_property('compression_no_alpha',False)
  ck(LIB.save_loaded_asset(t,False),'texture save '+n);return t
 def mat(slug,kind):
  leaf=kind=='Leaves';name='M_LS_'+slug+'_'+kind;m=get(name) or TOOLS.create_asset(name,root,unreal.Material,unreal.MaterialFactoryNew());ck(m,name)
  m.set_editor_property('two_sided',leaf);m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED if leaf else unreal.BlendMode.BLEND_OPAQUE);m.set_editor_property('used_with_instanced_static_meshes',True)
  if leaf:
   m.set_editor_property('opacity_mask_clip_value',.5 if slug=='hazel' else .4);shading=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE;m.set_editor_property('shading_model',shading);ck(m.get_editor_property('shading_model')==shading,'foliage shading assignment')
  try:m.set_editor_property('dithered_lod_transition',True)
  except Exception:pass
  ed.delete_all_material_expressions(m)
  def node(k,x,y):return ed.create_material_expression(m,k,x,y)
  def sample(suffix,typ,x,y):
   t=tex('T_LS_'+slug+'_'+kind+'_'+suffix,'tex/'+slug+'_'+kind+'_'+suffix+'.png',typ);q=node(unreal.MaterialExpressionTextureSample,x,y);q.set_editor_property('texture',t);q.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if typ=='normal' else unreal.MaterialSamplerType.SAMPLERTYPE_MASKS if typ=='rough' else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR);return q
  col=sample('Color','color',-720,-160);color=node(unreal.MaterialExpressionMultiply,-360,-120)
  if slug=='hazel':
   tint=node(unreal.MaterialExpressionVertexColor,-720,60);tout='RGB'
  else:
   tint=node(unreal.MaterialExpressionConstant3Vector,-720,60);tint.set_editor_property('constant',unreal.LinearColor(*([.7454042,1.0,.6653873] if leaf else [.6172066,.6038273,.5149177]),1));tout=''
  ck(ed.connect_material_expressions(col,'RGB',color,'A') and ed.connect_material_expressions(tint,tout,color,'B'),'source tint');ck(ed.connect_material_property(color,'',unreal.MaterialProperty.MP_BASE_COLOR),'BaseColor')
  metal=node(unreal.MaterialExpressionConstant,-320,400);metal.set_editor_property('r',0.0);ck(ed.connect_material_property(metal,'',unreal.MaterialProperty.MP_METALLIC),'metalness')
  if slug=='hazel' or not leaf:
   norm=sample('NormalDX','normal',-720,410);ck(ed.connect_material_property(norm,'RGB',unreal.MaterialProperty.MP_NORMAL),'normal')
  if not leaf and slug!='hazel':
   rough=sample('Roughness','rough',-720,570);ck(ed.connect_material_property(rough,'R',unreal.MaterialProperty.MP_ROUGHNESS),'roughness')
  else:
   rough=node(unreal.MaterialExpressionConstant,-320,530);rough.set_editor_property('r',.72 if slug=='hazel' else .8);ck(ed.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS),'roughness')
  if leaf:
   fade=node(unreal.MaterialExpressionPerInstanceFadeAmount,-720,200);mul=node(unreal.MaterialExpressionMultiply,-360,30);ck(ed.connect_material_expressions(col,'A',mul,'A') and ed.connect_material_expressions(fade,'',mul,'B') and ed.connect_material_property(mul,'',unreal.MaterialProperty.MP_OPACITY_MASK),'opacity mask')
   t=node(unreal.MaterialExpressionMultiply,-340,180);t.set_editor_property('const_b',.58);ck(ed.connect_material_expressions(color,'',t,'A') and ed.connect_material_property(t,'',unreal.MaterialProperty.MP_SUBSURFACE_COLOR),'foliage subsurface')
   p=node(unreal.MaterialExpressionConstant,-320,300);p.set_editor_property('r',.24);ck(ed.connect_material_property(p,'',unreal.MaterialProperty.MP_SPECULAR),'leaf spec')
  ck(LIB.save_loaded_asset(m,False),'material save '+name);return m
 def import_mesh(slug,n,rec,mats):
  name='SM_LS_'+n;x=get(name)
  if x is None:
   opts=unreal.FbxImportUI()
   for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH,original_import_type=unreal.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():opts.set_editor_property(k,v)
   d=opts.get_editor_property('static_mesh_import_data')
   for k,v in dict(combine_meshes=False,transform_vertex_to_absolute=True,bake_pivot_in_vertex=False,convert_scene=True,convert_scene_unit=True,force_front_x_axis=False,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=False,remove_degenerates=True).items():d.set_editor_property(k,v)
   if slug=='hazel':d.set_editor_property('vertex_color_import_option',unreal.VertexColorImportOption.REPLACE)
   a=unreal.AssetImportTask()
   for k,v in dict(filename=str(path(rec['file'])),destination_path=root,destination_name=name,automated=True,replace_existing=True,replace_existing_settings=True,save=False).items():a.set_editor_property(k,v)
   a.set_editor_property('factory',unreal.FbxFactory());a.set_editor_property('options',opts);TOOLS.import_asset_tasks([a]);meshes=[LIB.load_asset(q) for q in a.get_editor_property('imported_object_paths')];meshes=[q for q in meshes if isinstance(q,unreal.StaticMesh)];ck(len(meshes)==1,'FBX '+name);x=meshes[0]
  slots=x.get_editor_property('static_materials');ck(len(slots)==2,'material slot count '+name);seen=set()
  for i,s in enumerate(slots):
   label=str(s.get_editor_property('material_slot_name')).lower();kind=next((k for k in mats if k.lower() in label),None);ck(kind is not None,'material slot '+label);seen.add(kind);x.set_material(i,mats[kind])
  ck(seen=={'Bark','Leaves'},'source slots '+str(seen))
  box=x.get_bounding_box();lo=xyz(box.get_editor_property('min'));hi=xyz(box.get_editor_property('max'));dim=[b-a for a,b in zip(lo,hi)];want=[100*(b-a) for a,b in zip(*rec['bounds_m'])];ck(all(abs(a-b)<max(.5,b*.09) for a,b in zip(sorted(dim[:2]),sorted(want[:2]))) and abs(dim[2]-want[2])<max(.5,want[2]*.09) and abs(lo[2])<.08*dim[2],'scale '+name+str(dim));ck(sub.get_num_uv_channels(x,0)>=1,'source UV');ck(LIB.save_loaded_asset(x,False),'mesh save');return x
 bp_root=MESHROOT+'/RealTrees/BP_RealTreesHISM';cls=unreal.load_class(None,bp_root+'.BP_RealTreesHISM_C');ck(cls is not None,'run real tree HISM hook first')
 records=[]
 for slug,rr in rows.items():
  if not rr:continue
  spec=definitions[slug]['lods'];mats={k:mat(slug,k) for k in ('Bark','Leaves')};base=import_mesh(slug,slug,spec[0],mats)
  for i in [1,2]:
   lod=import_mesh(slug,slug+'_SourceLOD'+str(i),spec[i],mats);ck(sub.set_lod_from_static_mesh(base,i,lod,0,True)==i,'actual LOD copy')
  ck(sub.get_lod_count(base)==3,'LOD count');vertices=[]
  for i in range(3):
   ck(sub.get_num_uv_channels(base,i)>=1,'LOD UV');v=sub.get_number_verts(base,i);ck(v>0,'LOD vertices');vertices.append(v);used=[sub.get_lod_material_slot(base,i,j) for j in (0,1)];ck(sorted(used)==[0,1],'LOD material remap '+str(used))
  ck(sub.set_lod_screen_sizes(base,[1,.20,.065]),'LOD screens');ck(LIB.save_loaded_asset(base,False),'LOD save')
  actor=spawn(cls,version+'_LargeShrubs_'+slug);component=lambda:actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);c=component();ck(c,'HISM')
  c.set_mobility(unreal.ComponentMobility.STATIC);c=component();ck(c,'HISM after mobility')
  if hasattr(c,'set_cast_shadow'):c.set_cast_shadow(True)
  else:c.set_editor_property('cast_shadow',True)
  c=component();ck(c,'HISM after shadow');c.set_cull_distances(22000,40000);c=component();ck(c,'HISM after cull');c.modify();c.set_static_mesh(base);c.set_collision_profile_name('NoCollision')
  tr=[unreal.Transform(location=[x*100,-y*100,z*100],rotation=unreal.Rotator(yaw=float(yaw)),scale=[sx,sy,sz]) for x,y,z,yaw,sx,sy,sz in rr];before=c.get_instance_count();ck(before==0,'already populated');c.add_instances(tr,False,True,False);after=c.get_instance_count();live=component();n=live.get_instance_count() if live else -1;ck(after==len(rr)==n,'live count')
  for i,row in enumerate(rr):
   t=live.get_instance_transform(i,True);ck(all(abs(a-b)<.03 for a,b in zip(xyz(t.translation),[row[0]*100,-row[1]*100,row[2]*100])) and all(abs(a-b)<.0002 for a,b in zip(xyz(t.scale3d),row[4:])) and abs((t.rotation.rotator().yaw-row[3]+180)%360-180)<.01,'root transform')
  rep=dict(slug=slug,before=before,after=after,live=n,lod_vertices=vertices,screen_sizes=list(sub.get_lod_screen_sizes(base)));records.append(rep);unreal.log('LARGE_SHRUBS_INSTANCE_PROBE '+str(rep))
 result=dict(success=True,version=version,records=records,lod_triangles=placement['lod_triangles'],cull_cm=[22000,40000],note='DX11 visual/fps QA still required');(PROJECT/'Saved'/('QA_LargeShrubs_'+version+'_Import.json')).write_text(json.dumps(result,indent=2));unreal.log('LARGE_SHRUBS_IMPORTED '+str(result))
ls_import()
