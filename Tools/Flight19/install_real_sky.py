"""Separate Flight11/12 sky-only hook, executed after spawn_lights/labeling and before save.
CC0 Poly Haven photograph. No old asset edits, vehicle/roads/flight untouched.
"""
def install_real_sky():
 import hashlib,json,math,unreal
 version=DATA.name
 assert version.startswith('Flight') and version[6:].isdigit() and int(version[6:])>=13 and MESHROOT==f'/Game/Nikolskoe/{version}', (version,MESHROOT)
 assert DATA.resolve()==(PROJECT/'GeoSource'/version).resolve()
 source=PROJECT/'Review11/real_sky'; manifest=json.loads((source/'sky_manifest.json').read_text(encoding='utf-8-sig'))
 assert manifest['license']=='CC0 1.0' and manifest['size']==[2048,1024]
 png=source/'Kloppenheim03_PureSky_Display.png'
 assert hashlib.sha256(png.read_bytes()).hexdigest()==manifest['display_sha256']=='10d6e4c421c8bd1fa966a9bc62b121beb7eaab64155937b6d42d1dccb5448988'
 root=MESHROOT+'/RealSky'; LIB.make_directory(root)
 name='T_Kloppenheim03_PureSky'; task=unreal.AssetImportTask()
 for k,v in dict(filename=str(png),destination_path=root,destination_name=name,automated=True,replace_existing=True,save=False).items():task.set_editor_property(k,v)
 TOOLS.import_asset_tasks([task]); tex=LIB.load_asset(root+'/'+name)
 assert isinstance(tex,unreal.Texture2D)
 tex.set_editor_property('srgb',True);tex.set_editor_property('never_stream',True)
 tex.set_editor_property('address_x',unreal.TextureAddress.TA_WRAP)
 tex.set_editor_property('address_y',unreal.TextureAddress.TA_CLAMP)
 assert LIB.save_loaded_asset(tex,False)
 # Keep all existing light intensities, color, fog and exposure. Align source sun azimuth to existing directional light.
 suns=[a for a in ACT.get_all_level_actors() if a.get_actor_label() in ('Sun',version+'_Sun')]
 assert len(suns)==1, [a.get_actor_label() for a in suns]
 sun=suns[0]; oldrot=sun.get_actor_rotation(); sun_yaw=(float(oldrot.yaw)+180)%360
 offset=manifest['sun_uv'][0]-sun_yaw/360
 # Align actual directional light with photographed sun elevation, preserving
 # yaw, intensity, color, all ambient settings and exposure. No claim about
 # exact date or geographic position of the sky photo.
 photo_elev=float(manifest['sun_elevation_deg'])
 assert 15<photo_elev<80
 assert sun.set_actor_rotation(unreal.Rotator(pitch=-photo_elev,yaw=float(oldrot.yaw),roll=float(oldrot.roll)),False)
 newrot=sun.get_actor_rotation();assert abs(float(newrot.pitch)+photo_elev)<.05
 ed=unreal.MaterialEditingLibrary; mat=LIB.load_asset(root+'/M_RealSky') if LIB.does_asset_exist(root+'/M_RealSky') else TOOLS.create_asset('M_RealSky',root,unreal.Material,unreal.MaterialFactoryNew())
 assert isinstance(mat,unreal.Material)
 ed.delete_all_material_expressions(mat)
 mat.set_editor_property('blend_mode',unreal.BlendMode.BLEND_OPAQUE)
 mat.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
 mat.set_editor_property('two_sided',True);mat.set_editor_property('is_sky',True)
 cam=ed.create_material_expression(mat,unreal.MaterialExpressionCameraVectorWS,-850,0)
 uv=ed.create_material_expression(mat,unreal.MaterialExpressionCustom,-600,0)
 uv.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT2)
 inp=unreal.CustomInput();inp.set_editor_property('input_name','ToCamera')
 uv.set_editor_property('inputs',[inp]);uv.set_editor_property('desc','Pure sky equirectangular view ray, aligned to Sun')
 # Exact unwarped source projection. CameraVectorWS points from pixel to eye.
 uv.set_editor_property('code',f'''float3 d=normalize(-ToCamera);
 float a=atan2(d.y,d.x); float e=asin(clamp(d.z,-1.0,1.0));
 return float2(a*0.15915494309+{offset:.9f},saturate(0.5-e*0.31830988618));''')
 assert ed.connect_material_expressions(cam,'',uv,'ToCamera')
 # The atan2 seam jumps exactly one U repeat. Default hardware derivatives
 # mistakenly pick the coarsest mip on those pixels, drawing a narrow streak.
 # Wrap only derivatives, not the original projection; use one explicit sample.
 obj=ed.create_material_expression(mat,unreal.MaterialExpressionTextureObject,-450,220);obj.set_editor_property('texture',tex)
 sample=ed.create_material_expression(mat,unreal.MaterialExpressionCustom,-250,0)
 sample.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3)
 ui=unreal.CustomInput();ui.set_editor_property('input_name','SkyUV')
 ti=unreal.CustomInput();ti.set_editor_property('input_name','SkyTex')
 sample.set_editor_property('inputs',[ui,ti]);sample.set_editor_property('desc','Wrap longitude derivatives to prevent photo sky seam')
 sample.set_editor_property('code','''float2 gx=ddx(SkyUV); float2 gy=ddy(SkyUV);
 gx.x-=round(gx.x); gy.x-=round(gy.x);
 return SkyTex.SampleGrad(SkyTexSampler,SkyUV,gx,gy).rgb;''')
 assert ed.connect_material_expressions(uv,'',sample,'SkyUV')
 assert ed.connect_material_expressions(obj,'',sample,'SkyTex')
 gain=ed.create_material_expression(mat,unreal.MaterialExpressionMultiply,-80,0);gain.set_editor_property('const_b',1.40)
 assert ed.connect_material_expressions(sample,'',gain,'A')
 assert ed.connect_material_property(gain,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
 assert LIB.save_loaded_asset(mat,False)
 # Engine sphere asset is read-only. Radius ~10km, well beyond survey and flight envelope.
 sphere=LIB.load_asset('/Engine/BasicShapes/Sphere.Sphere');assert isinstance(sphere,unreal.StaticMesh)
 label=version+'_RealPhotoSky'
 assert not any(a.get_actor_label()==label for a in ACT.get_all_level_actors()),'duplicate sky'
 actor=spawn(unreal.StaticMeshActor,label,unreal.Vector(0,0,0))
 component=actor.get_component_by_class(unreal.StaticMeshComponent);assert component is not None
 # Native StaticMeshActor, configure exposed editor properties first then reacquire.
 strict={'generate_overlap_events':False,'cast_shadow':False,'affect_distance_field_lighting':False,'visible_in_ray_tracing':False,'receives_decals':False}
 for key,value in strict.items():
  component.set_editor_property(key,value)
  component=actor.get_component_by_class(unreal.StaticMeshComponent);assert component is not None
  assert component.get_editor_property(key)==value,'sky component property '+key
 assert component.set_static_mesh(sphere)
 component.set_material(0,mat);actor.set_actor_scale3d(unreal.Vector(20000,20000,20000))
 component=actor.get_component_by_class(unreal.StaticMeshComponent);assert component is not None
 component.set_collision_profile_name('NoCollision')
 assert component.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION
 for key,value in strict.items():assert component.get_editor_property(key)==value,'sky component property lost '+key
 # Source photo aligns with candidate Sun pitch; all other existing light properties retained.
 report={'version':version,'source':manifest,'candidate_asset':root,'actor':label,'draws':1,'texture_size':[2048,1024], 'texture_budget_bytes_bc1_mipped_approx':1398102,'sphere_scale':20000,'sun_existing_yaw':sun_yaw,'sun_existing_elev_deg':-float(oldrot.pitch),'sky_source_elev_deg':manifest['sun_elevation_deg'],'sun_aligned_elev_deg':photo_elev,'azimuth_offset':offset,'vertical_projection':'exact source equirectangular','light_changed':'candidate Sun pitch only','collision':'NoCollision','sky_derivative_wrap':True,'shader_compile_runtime_pending':True}
 reportpath=PROJECT/'Saved'/f'QA_RealSky_{version}_Import.json';reportpath.write_text(json.dumps(report,indent=2),encoding='utf-8')
 unreal.log('REAL_PHOTO_SKY_IMPORTED '+version+' '+str(reportpath))
install_real_sky()

