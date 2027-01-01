"""Candidate-only distant background material. Runs after real sky hook.
Blend to original ground exactly at inner seam; fade outer ring into matching photographic sky."""
def install_distant_horizon():
 import json,math,unreal
 version=DATA.name
 assert version in ('Flight16','Flight17','Flight14','Flight15','Flight13') and MESHROOT==f'/Game/Nikolskoe/{version}'
 manifest=json.loads((DATA/'horizon_manifest.json').read_text())
 assert manifest['all_terrain_outside_playable'] and manifest['inner_m']==1500 and manifest['outer_m']==9500
 sky_report=PROJECT/'Saved'/f'QA_RealSky_{version}_Import.json'
 assert sky_report.is_file()
 sky_info=json.loads(sky_report.read_text(encoding='utf-8-sig'))
 assert sky_info['version']==version
 offset=float(sky_info['azimuth_offset']);assert math.isfinite(offset)
 sky=LIB.load_asset(MESHROOT+'/RealSky/T_Kloppenheim03_PureSky');assert isinstance(sky,unreal.Texture2D)
 original=LIB.load_asset(MESHROOT+'/T_Ground')
 lawn=LIB.load_asset(MESHROOT+'/T_Lawn')
 assert isinstance(original,unreal.Texture2D) and isinstance(lawn,unreal.Texture2D)
 seam=texture('T_DistantSeam')
 seam.set_editor_property('srgb',True)
 seam.set_editor_property('address_x',unreal.TextureAddress.TA_CLAMP)
 seam.set_editor_property('address_y',unreal.TextureAddress.TA_CLAMP)
 seam.set_editor_property('never_stream',False)
 assert LIB.save_loaded_asset(seam,False)
 far=texture('T_DistantHorizon')
 far.set_editor_property('srgb',True)
 far.set_editor_property('address_x',unreal.TextureAddress.TA_CLAMP)
 far.set_editor_property('address_y',unreal.TextureAddress.TA_CLAMP)
 far.set_editor_property('never_stream',False)
 assert LIB.save_loaded_asset(far,False)
 mat=mats['DistantHorizon13'];assert isinstance(mat,unreal.Material)
 ed=unreal.MaterialEditingLibrary;ed.delete_all_material_expressions(mat)
 mat.set_editor_property('blend_mode',unreal.BlendMode.BLEND_OPAQUE)
 mat.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
 mat.set_editor_property('two_sided',True)
 def node(kind,pos,**kw):
  e=ed.create_material_expression(mat,getattr(unreal,'MaterialExpression'+kind),*pos)
  assert e is not None,kind
  for k,v in kw.items():e.set_editor_property(k,v)
  return e
 def join(a,b,name,output=''):assert ed.connect_material_expressions(a,output,b,name),(name,output)
 def prop(a,key,output=''):assert ed.connect_material_property(a,output,getattr(unreal.MaterialProperty,'MP_'+key))
 def custom(code,typ,inputs,pos,desc):
  e=node('Custom',pos)
  e.set_editor_property('output_type',getattr(unreal.CustomMaterialOutputType,'CMOT_FLOAT'+str(typ)))
  ins=[]
  for key,_,_ in inputs:
   x=unreal.CustomInput();x.set_editor_property('input_name',key);ins.append(x)
  e.set_editor_property('inputs',ins);e.set_editor_property('code',code);e.set_editor_property('desc',desc)
  for key,source,out in inputs:join(source,e,key,out)
  return e
 def sample(tex,uv,pos):
  s=node('TextureSample',pos,texture=tex);join(uv,s,'UVs');return s
 pos=node('WorldPosition',(-1600,0))
 near_uv=custom('float2 p=WP.xy/300000.0; float2 q=p-2.0*sign(p)*max(abs(p)-0.5,0.0); return saturate(q+0.5);',2,[('WP',pos,'')],(-1300,0),'Mirror both axes inward; exact colour at 3km boundary')
 far_uv=custom('return WP.xy/1900000.0+0.5;',2,[('WP',pos,'')],(-1300,270),'Distant 19km geographic texture')
 near=sample(original,near_uv,(-1030,0));soft=sample(seam,near_uv,(-1030,135));distant=sample(far,far_uv,(-1030,270))
 detail=node('TextureSample',(-1030,530),texture=lawn)
 # At the shared edge blend=0; same T_Ground * T_Lawn * 1.38 as existing ground_mat.
 base=custom('''float r=max(abs(WP.x),abs(WP.y))*0.01;
 float t=smoothstep(1500.0,1540.0,r);
 float soften=smoothstep(1500.0,1512.0,r);
 float haze=smoothstep(4000.0,9500.0,r);
 return lerp(lerp(Near,Soft,soften),Far,t)*Detail*1.38*(1-haze);''',3,
  [('WP',pos,''),('Near',near,'RGB'),('Soft',soft,'RGB'),('Far',distant,'RGB'),('Detail',detail,'RGB')],(-500,80),'Exact seam then soft mirror into distant colour over 40m')
 prop(base,'BASE_COLOR')
 spec=custom('float r=max(abs(WP.x),abs(WP.y))*0.01; return 0.5*(1-smoothstep(4000.0,9500.0,r));',1,[('WP',pos,'')],(-500,720),'Remove residual specular at full sky fade')
 prop(spec,'SPECULAR')
 pbr_attach(mat,'Lawn')
 # Same unwarped panoramic projection and intensity as the real sky sphere. At full
 # outer fade this emits exactly its sky-view color, masking the finite mesh edge.
 cam=node('CameraVectorWS',(-1100,-400))
 skyuv=custom(f'''float3 d=normalize(-ToCamera);
 float a=atan2(d.y,d.x);float e=asin(clamp(d.z,-1.0,1.0));
 return float2(a*0.15915494309+{offset:.9f},saturate(0.5-e*0.31830988618));''',2,
  [('ToCamera',cam,'')],(-830,-400),'Matching actual candidate sky ray projection')
 skys=sample(sky,skyuv,(-560,-400))
 fade=custom('''float r=max(abs(WP.x),abs(WP.y))*0.01;
 float haze=smoothstep(4000.0,9500.0,r);
 return Sky*1.40*haze;''',3,[('WP',pos,''),('Sky',skys,'RGB')],(-260,-400),'Atmospheric horizon colour fade to exact real sky')
 prop(fade,'EMISSIVE_COLOR')
 assert LIB.save_loaded_asset(mat,False)
 names=[key.removesuffix('.mesh.json') for key in manifest['files']]
 for name in names:
  actors=[a for a in ACT.get_all_level_actors() if a.get_actor_label()==version+'_'+name]
  assert len(actors)==1,(version,name,len(actors))
  c=actors[0].get_component_by_class(unreal.StaticMeshComponent)
  assert c.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION,name
  c.set_editor_property('cast_shadow',False)
  c.set_editor_property('affect_distance_field_lighting',False)
  c.set_editor_property('visible_in_ray_tracing',False)
  c.set_editor_property('generate_overlap_events',False)
  assert c.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION
 out=PROJECT/'Saved'/f'QA_DistantHorizon_{version}_Import.json'
 out.write_text(json.dumps(dict(version=version,collision='NoCollision',actor_labels=[version+'_'+n for n in names],
   triangles=manifest['triangles'],parts=len(names),texture_size=manifest['texture_size'],
   core_match='exact T_Ground, same T_Lawn and PBR near seam, DEM seam exact',
   near_blend_m=[1500,1540],seam_soften_m=[1500,1512],seam_texture_size=512,fade_m=[4000,9500],sky='matching candidate real sky panorama',no_game_bounds_changes=True,
   runtime_visual_check_pending=True),indent=2),encoding='utf8')
 unreal.log('DISTANT_HORIZON_IMPORTED '+version+' '+str(out))
install_distant_horizon()

