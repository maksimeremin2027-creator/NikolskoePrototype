"""Candidate-only low-cost water shader hook, after real sky installation before map save.
Uses existing CC0 sky panorama, two scrolling CC0 normal maps, photo-derived roughness.
No water system, Lumen, refraction, SceneColor, WPO, depth collision or global settings."""
def install_real_water():
 import math,json,unreal
 version=DATA.name
 assert version in ('Flight24','Flight24') and MESHROOT==f'/Game/Nikolskoe/{version}'
 assert DATA.resolve()==(PROJECT/'GeoSource'/version).resolve()
 ed=unreal.MaterialEditingLibrary
 sky_report=PROJECT/'Saved'/f'QA_RealSky_{version}_Import.json'
 assert sky_report.is_file(),'Install the matching candidate CC0 sky first.'
 report=json.loads(sky_report.read_text(encoding='utf-8-sig'))
 assert report['version']==version and 0<=report['sun_source_elev_deg']<=90 if 'sun_source_elev_deg' in report else report['version']==version
 offset=float(report['azimuth_offset'])
 assert math.isfinite(offset)
 sky=LIB.load_asset(MESHROOT+'/RealSky/T_Kloppenheim03_PureSky')
 assert isinstance(sky,unreal.Texture2D)
 def prepare(name,normal=False,edge=False):
  # texture() is the existing candidate-only import helper.
  tx=texture(name)
  assert isinstance(tx,unreal.Texture2D)
  tx.set_editor_property('srgb',False)
  tx.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP if normal else unreal.TextureCompressionSettings.TC_MASKS)
  tx.set_editor_property('address_x',unreal.TextureAddress.TA_CLAMP if edge else unreal.TextureAddress.TA_WRAP)
  tx.set_editor_property('address_y',unreal.TextureAddress.TA_CLAMP if edge else unreal.TextureAddress.TA_WRAP)
  tx.set_editor_property('never_stream',False)
  assert LIB.save_loaded_asset(tx,False)
  return tx
 ripple_a=prepare('T_WaterRippleA_DX',True)
 ripple_b=prepare('T_WaterRippleB_DX',True)
 rough=prepare('T_WaterSurfaceRoughness')
 edge=prepare('T_WaterEdgeMask',False,True)
 graph={}
 for k,deeper,shallower,strength in (
    ('RiverWater13',(.035,.047,.021),(.083,.090,.042),.21),
    ('Pond',(.028,.039,.017),(.069,.080,.037),.15)):
  assert k in mats,k
  mat=mats[k]
  assert isinstance(mat,unreal.Material)
  ed.delete_all_material_expressions(mat)
  mat.set_editor_property('blend_mode',unreal.BlendMode.BLEND_OPAQUE)
  mat.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
  mat.set_editor_property('two_sided',True)
  mat.set_editor_property('tangent_space_normal',False)
  def node(kind,pos,**kw):
   n=ed.create_material_expression(mat,getattr(unreal,'MaterialExpression'+kind),*pos)
   assert n is not None,kind
   for key,val in kw.items():n.set_editor_property(key,val)
   return n
  def join(a,b,name,output=''):
   assert ed.connect_material_expressions(a,output,b,name),(k,name,output)
  def prop(a,key,output=''):
   assert ed.connect_material_property(a,output,getattr(unreal.MaterialProperty,'MP_'+key)),key
  def custom(code,typ,inputs,pos,desc):
   n=node('Custom',pos)
   n.set_editor_property('output_type',getattr(unreal.CustomMaterialOutputType,'CMOT_FLOAT'+str(typ)))
   ins=[]
   for name,_,_ in inputs:
    i=unreal.CustomInput();i.set_editor_property('input_name',name);ins.append(i)
   n.set_editor_property('inputs',ins);n.set_editor_property('desc',desc);n.set_editor_property('code',code)
   for name,source,output in inputs:join(source,n,name,output)
   return n
  def sample(tex,uv,typ,pos):
   n=node('TextureSample',pos,texture=tex,sampler_type=getattr(unreal.MaterialSamplerType,typ))
   join(uv,n,'UVs');return n
  def pan_uv(scale,sx,sy,pos):
   mult=node('Multiply',pos,const_b=1/scale);join(mask,mult,'A')
   pan=node('Panner',(pos[0]+190,pos[1]),speed_x=sx,speed_y=sy)
   join(mult,pan,'Coordinate');return pan
  wpos=node('WorldPosition',(-1600,0))
  mask=node('ComponentMask',(-1400,0),r=True,g=True,b=False,a=False);join(wpos,mask,'')
  a_uv=pan_uv(700.,.019,.011,(-1200,0))
  b_uv=pan_uv(270.,-.033,.024,(-1200,300))
  sa=sample(ripple_a,a_uv,'SAMPLERTYPE_NORMAL',(-800,0))
  sb=sample(ripple_b,b_uv,'SAMPLERTYPE_NORMAL',(-800,300))
  n=custom('return normalize(float3((A.xy+B.xy)*'+str(strength)+',1.0));',3,
     [('A',sa,'RGB'),('B',sb,'RGB')],(-550,0),'World up water normal, two crossed ripple fields')
  prop(n,'NORMAL')
  # Shared map extent: positive UE Y south matches texture top-to-bottom, same as ground material.
  map_uv=node('Multiply',(-1200,650),const_b=1/300000);join(mask,map_uv,'A')
  uv=node('Add',(-980,650),const_b=.5);join(map_uv,uv,'A')
  es=sample(edge,uv,'SAMPLERTYPE_MASKS',(-800,650))
  rs=sample(rough,b_uv,'SAMPLERTYPE_MASKS',(-800,950))
  base=custom('return lerp(float3('+','.join(map(str,shallower))+'),float3('+','.join(map(str,deeper))+'),smoothstep(0.0,1.0,Inland));',
       3,[('Inland',es,'R')],(-500,650),'Muted shallows to dark olive water; exact mask no depth claim')
  prop(base,'BASE_COLOR')
  rn=custom('return clamp(Roughness + (1-saturate(Inland))*0.065,0.13,0.31);',
       1,[('Roughness',rs,'R'),('Inland',es,'R')],(-500,950),'Photo-derived matte variation; slightly rougher shore')
  prop(rn,'ROUGHNESS')
  sp=node('Constant',(-450,1120),r=.25);prop(sp,'SPECULAR')
  metal=node('Constant',(-450,1260),r=0.0);prop(metal,'METALLIC')
  cam=node('CameraVectorWS',(-800,-360))
  refl_uv=custom(f'''float3 d=reflect(-normalize(ToCamera),normalize(N));
 float a=atan2(d.y,d.x); float e=asin(clamp(d.z,0.0,1.0));
 return float2(a*0.15915494309+{offset:.9f},saturate(0.5-e*0.31830988618));''',2,
     [('ToCamera',cam,''),('N',n,'')],(-300,-320),'Reflected direction into actual candidate CC0 sky panorama')
  sr=sample(sky,refl_uv,'SAMPLERTYPE_COLOR',(-50,-320))
  refl=custom('''float c=saturate(dot(normalize(ToCamera),normalize(N)));
 float f=0.045+0.52*pow(1-c,3);
 return Sky* f * lerp(0.55,0.94,saturate(Inland));''',3,
     [('ToCamera',cam,''),('N',n,''),('Sky',sr,'RGB'),('Inland',es,'R')],(220,-320),'Cheap view-dependent sky-only reflection; no screen capture or Lumen')
  prop(refl,'EMISSIVE_COLOR')
  assert LIB.save_loaded_asset(mat,False)
  graph[k]=dict(material_path=mat.get_path_name(),blend='Opaque',shading='DefaultLit',normal_world=True,
    texture_samples=5,displacement=False,reflection='actual existing CC0 sky equirectangular approximate Fresnel',
    normal_tiles_m=[7,2.7],normal_speed_uv_s=[[.019,.011],[-.033,.024]],roughness='0.13-0.31')
 # New candidate mesh NoCollision. Disable shadows for thin water surface if property exposed,
 # avoid modifying actors shared with older versions and all roads.
 for meshname in ('UpaWaterVisual13','Ponds10'):
  actors=[a for a in ACT.get_all_level_actors() if a.get_actor_label()==version+'_'+meshname]
  assert len(actors)==1,(version,meshname,len(actors))
  c=actors[0].get_component_by_class(unreal.StaticMeshComponent)
  assert c.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION,meshname
  c.set_editor_property('cast_shadow',False)
  assert not c.get_editor_property('cast_shadow')
 path=PROJECT/'Saved'/f'QA_RealWater_{version}_Import.json'
 path.write_text(json.dumps(dict(version=version,materials=graph,texture_budget_gpu_mipped_approx_mb=3.4,new_mesh='UpaWaterVisual13',
   collision='NoCollision',old_pond_preserved=True,shader_compile_runtime_pending=True,source_sky_report=str(sky_report)),indent=2),encoding='utf-8')
 unreal.log('REAL_WATER_INSTALLED '+version+' '+str(path))
install_real_water()
