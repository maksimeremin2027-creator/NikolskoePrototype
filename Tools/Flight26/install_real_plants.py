"""UE 5.9 Flight26-only importer, executed after canopy loop in make_level.

Expected existing globals: PROJECT, DATA, MESHROOT, LIB, TOOLS, ACT, spawn,
info, check, xyz. NullRHI commandlet does not compile material shaders.
"""
import hashlib, json, math
from pathlib import Path

def rp_require(ok,why):
 if not ok:raise RuntimeError('REAL_PLANTS20 '+why)
def rp_hash(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def rp_import():
 rp_require(MESHROOT=='/Game/Nikolskoe/Flight26' and DATA.name=='Flight26','wrong candidate level or root')
 folder=PROJECT/'Review11/real_assets'
 # Root may extract prepared archive here or use assets/ready
 if not (folder/'plant_manifest.json').is_file():folder=folder/'ready'
 rp_require((folder/'plant_manifest.json').is_file(),'downloaded assets manifest not here')
 placement=json.loads((DATA/'real_plants_placement.json').read_text(encoding='utf-8-sig'))
 rp_require(info.get('real_plants_v1') is not None,'source-stage has not run')
 rp_require(rp_hash(folder/'plant_manifest.json')==placement['source_manifest_sha256'],'source manifest changed')
 defs=placement['assets'];instances=placement['instances']
 rp_require(sum(defs[k]['triangles']*len(v) for k,v in instances.items())<=placement['instance_triangle_budget'],'geometry budget exceeded')
 rp_require(sum(len(v) for v in instances.values())<=650,'instance count budget exceeded')
 root=MESHROOT+'/RealPlants';LIB.make_directory(root)
 records=[]
 def asset(name):return LIB.load_asset(root+'/'+name) if LIB.does_asset_exist(root+'/'+name) else None
 def path(rel):
  q=(folder/rel).resolve();rp_require(q.is_relative_to(folder.resolve()) and q.is_file(),'file missing/outside package '+str(q));return q
 def texture_named(name,source,kind):
  tx=asset(name)
  if tx is None:
   task=unreal.AssetImportTask()
   for k,v in dict(filename=str(source),destination_path=root,destination_name=name,automated=True,replace_existing=True,save=False).items():task.set_editor_property(k,v)
   TOOLS.import_asset_tasks([task]);tx=asset(name)
  rp_require(isinstance(tx,unreal.Texture2D),'texture failed '+name)
  if kind=='color':
   tx.set_editor_property('srgb',True)
   tx.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_DEFAULT)
   # Albedo RGB + original atlas Alpha. Never discard alpha.
   tx.set_editor_property('compression_no_alpha',False)
  elif kind=='normal':
   tx.set_editor_property('srgb',False);tx.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
  else:
   tx.set_editor_property('srgb',False);tx.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS)
  # Permit mip/texture streaming rather than permanent large residency.
  tx.set_editor_property('never_stream',False)
  rp_require(LIB.save_loaded_asset(tx,False),'texture save '+name)
  return tx
 def material_for(slug,exemplar):
  rel=Path(exemplar['file']).parent
  texs={
   'color':texture_named('T_RP_'+slug+'_AlbedoAlpha',path(rel/'AlbedoAlpha.png'),'color'),
   'normal':texture_named('T_RP_'+slug+'_NormalDX',path(rel/'NormalDX.png'),'normal'),
   'rough':texture_named('T_RP_'+slug+'_Roughness',path(rel/'Roughness.png'),'rough')
  }
  name='M_RP_'+slug;m=asset(name) or TOOLS.create_asset(name,root,unreal.Material,unreal.MaterialFactoryNew())
  rp_require(m is not None,'create material '+name)
  m.set_editor_property('two_sided',True)
  m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED)
  m.set_editor_property('opacity_mask_clip_value',.30)
  m.set_editor_property('used_with_instanced_static_meshes',True)
  ed=unreal.MaterialEditingLibrary;ed.delete_all_material_expressions(m)
  def node(kind,x,y):return ed.create_material_expression(m,kind,x,y)
  def texnode(key,x,y,sampler):
   q=node(unreal.MaterialExpressionTextureSample,x,y);q.set_editor_property('texture',texs[key])
   q.set_editor_property('sampler_type',sampler)
   return q
  color=texnode('color',-720,-180,unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
  normal=texnode('normal',-720,210,unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
  rough=texnode('rough',-720,390,unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
  fade=node(unreal.MaterialExpressionPerInstanceFadeAmount,-720,20)
  op=node(unreal.MaterialExpressionMultiply,-340,5)
  rp_require(ed.connect_material_expressions(color,'A',op,'A'),'opacity alpha connect')
  rp_require(ed.connect_material_expressions(fade,'',op,'B'),'instance fade connect')
  for source,out,prop in ((color,'RGB',unreal.MaterialProperty.MP_BASE_COLOR),(normal,'RGB',unreal.MaterialProperty.MP_NORMAL),(rough,'R',unreal.MaterialProperty.MP_ROUGHNESS),(op,'',unreal.MaterialProperty.MP_OPACITY_MASK)):
   rp_require(ed.connect_material_property(source,out,prop),'material expression connect '+str(prop))
  rp_require(LIB.save_loaded_asset(m,False),'material save '+name)
  return m
 mats={}
 for name,spec in defs.items():
  slug=spec['source']
  if slug not in mats:mats[slug]=material_for(slug,spec)
 def import_mesh(name,spec):
  q=path(spec['file']);dst='SM_RP_'+name
  mesh=asset(dst)
  if mesh is None:
   opts=unreal.FbxImportUI()
   for k,v in {'automated_import_should_detect_type':False,'mesh_type_to_import':unreal.FBXImportType.FBXIT_STATIC_MESH,'original_import_type':unreal.FBXImportType.FBXIT_STATIC_MESH,'import_mesh':True,'import_as_skeletal':False,'import_materials':False,'import_textures':False}.items():opts.set_editor_property(k,v)
   d=opts.get_editor_property('static_mesh_import_data')
   for k,v in {'combine_meshes':False,'transform_vertex_to_absolute':True,'bake_pivot_in_vertex':False,'convert_scene':True,'convert_scene_unit':True,'force_front_x_axis':False,'auto_generate_collision':False,'generate_lightmap_u_vs':False,'build_nanite':False,'remove_degenerates':True}.items():d.set_editor_property(k,v)
   t=unreal.AssetImportTask()
   for k,v in dict(filename=str(q),destination_path=root,destination_name=dst,automated=True,replace_existing=True,replace_existing_settings=True,save=False).items():t.set_editor_property(k,v)
   t.set_editor_property('factory',unreal.FbxFactory());t.set_editor_property('options',opts)
   TOOLS.import_asset_tasks([t])
   meshes=[LIB.load_asset(q) for q in t.get_editor_property('imported_object_paths')]
   meshes=[x for x in meshes if isinstance(x,unreal.StaticMesh)]
   rp_require(len(meshes)==1,'FBX multiple/missing static meshes '+name)
   mesh=meshes[0]
  rp_require(isinstance(mesh,unreal.StaticMesh),'mesh type '+name)
  slot_count=len(mesh.get_editor_property('static_materials'))
  rp_require(slot_count==1,'one required UV material slot '+name)
  box=mesh.get_bounding_box();lo=xyz(box.get_editor_property('min'));hi=xyz(box.get_editor_property('max'))
  dim=[b-a for a,b in zip(lo,hi)];expected=[v*100 for v in spec['dimensions_m']]
  # The exact x/y may be swapped by FBX orientation conversion; size and
  # bottom pivot remain required, as verified in Blender.
  rp_require(all(abs(a-b)<=max(.5,b*.09) for a,b in zip(sorted(dim[:2]),sorted(expected[:2]))) and abs(dim[2]-expected[2])<=max(.5,expected[2]*.09),('FBX scale '+name+str(dim)+str(expected)))
  rp_require(abs(lo[2])<max(.6,dim[2]*.08),'root is not at ground '+name+str(lo))
  mesh.set_material(0,mats[spec['source']]);rp_require(LIB.save_loaded_asset(mesh,False),'mesh save '+name)
  return mesh,dim
 cls=unreal.load_class(None,'/Game/Nikolskoe/Flight10/BP_Canopy10.BP_Canopy10_C')
 # If candidate duplicates the canopy blueprint independently, its existing
 # 'cls' works too; fallback only to already verified read-only base class.
 rp_require(cls is not None,'existing ISM blueprint missing')
 for name,rows in instances.items():
  if not rows:continue
  spec=defs[name];mesh,dim=import_mesh(name,spec)
  actor=spawn(cls,'Flight26_RealPlants_'+name)
  comp=actor.get_component_by_class(unreal.InstancedStaticMeshComponent)
  rp_require(comp is not None,'missing InstancedStaticMeshComponent '+name)
  # Editor-property writes on Blueprint-owned components may cause Unreal to
  # rerun the construction script. Configure all flags first and reacquire
  # the live component before following the proven canopy insertion sequence.
  cull=(7500,18000) if name.startswith('Shrub') else (2200,5000) if name.startswith('Weed') else (3500,7500)
  shadow=name.startswith('Shrub')
  if hasattr(comp,'set_cast_shadow'):comp.set_cast_shadow(shadow)
  else:comp.set_editor_property('cast_shadow',shadow)
  comp=actor.get_component_by_class(unreal.InstancedStaticMeshComponent)
  rp_require(comp is not None,'ISM lost after shadow setting '+name)
  comp.set_cull_distances(*cull)
  comp=actor.get_component_by_class(unreal.InstancedStaticMeshComponent)
  rp_require(comp is not None,'ISM lost after cull setting '+name)
  comp.modify();comp.set_static_mesh(mesh);comp.set_collision_profile_name('NoCollision')
  transforms=[unreal.Transform(location=[x*100,-y*100,z*100],rotation=unreal.Rotator(yaw=float(yaw)),scale=[s,s,s]) for x,y,z,yaw,s in rows]
  before=comp.get_instance_count()
  rp_require(before==0,'unexpected existing instances '+name+str(before))
  comp.add_instances(transforms,False,True,False)
  after=comp.get_instance_count()
  actual=actor.get_component_by_class(unreal.InstancedStaticMeshComponent)
  live=actual.get_instance_count() if actual is not None else -1
  unreal.log('REAL_PLANTS20_INSTANCE_PROBE '+str(dict(name=name,expected=len(rows),before=before,after=after,live=live,component=comp.get_path_name(),active=actual.get_path_name() if actual else None)))
  rp_require(after==len(rows) and live==len(rows),'instance count '+name+f' expected={len(rows)} before={before} after={after} live={live}')
  records.append(dict(name=name,count=len(rows),triangles_lod0=spec['triangles']*len(rows),bounds_cm=dim,cull_cm=cull,collision='NoCollision',material=mats[spec['source']].get_path_name(),shadow=name.startswith('Shrub')))
  unreal.log('REAL_PLANTS20 '+str(records[-1]))
 out=PROJECT/'Saved'/'QA_RealPlants20_Import.json'
 report=dict(success=True,source_manifest_sha256=placement['source_manifest_sha256'],objects=records,triangles_lod0=sum(r['triangles_lod0'] for r in records),runtime_visual='not verified by NullRHI; DX11 QA required',removed_verge_stems=placement['removed_verge_stems'])
 out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 unreal.log('REAL_PLANTS20_IMPORTED '+str(report['triangles_lod0']))
rp_import()
