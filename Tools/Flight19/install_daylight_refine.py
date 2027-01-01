"""Optional candidate-only daylight contrast balance; no materials/geometry/settings changes.
Run AFTER existing sky, materials, other candidate install hooks and before save.
"""
def install_daylight_refine():
 import os,json,math,unreal
 version=DATA.name
 assert version.startswith('Flight') and version[6:].isdigit() and int(version[6:])>=15
 assert MESHROOT==f'/Game/Nikolskoe/{version}' and DATA.resolve()==(PROJECT/'GeoSource'/version).resolve()
 mode=os.environ.get('NIKOLSKOE_DAYLIGHT_VARIANT','balanced')
 assert mode in ('balanced','balanced_fade')
 worldname=ED.get_editor_world().get_path_name();assert 'Lvl_Nikolskoe_'+version in worldname
 actors=ACT.get_all_level_actors();labels={}
 for name,cls in [('Sun',unreal.DirectionalLightComponent),('Fill_Ambient',unreal.DirectionalLightComponent),('Sky_Ambient',unreal.SkyLightComponent)]:
  matches=[a for a in actors if a.get_actor_label()==version+'_'+name];assert len(matches)==1,name
  a=matches[0];c=a.get_component_by_class(cls);assert c is not None,name
  labels[name]=(a,c)
 assert sum(a.get_component_by_class(unreal.SkyLightComponent) is not None for a in actors)==1,'Refuse double skylight'
 assert sum(a.get_component_by_class(unreal.DirectionalLightComponent) is not None for a in actors)==2,'Refuse unknown other directional light'
 sun_a,sun=labels['Sun'];fill_a,fill=labels['Fill_Ambient'];sky_a,sky=labels['Sky_Ambient']
 source_report=PROJECT/'Saved'/f'QA_RealSky_{version}_Import.json';skyinfo=json.loads(source_report.read_text(encoding='utf-8-sig'))
 assert skyinfo['version']==version and skyinfo['source']['license']=='CC0 1.0'
 assert len([a for a in actors if a.get_actor_label()==version+'_RealPhotoSky'])==1
 # Explicitly keep captured-scene mode, real-time capture off and one already present photo sky.
 assert sky.get_editor_property('source_type')==unreal.SkyLightSourceType.SLS_CAPTURED_SCENE
 assert not sky.get_editor_property('real_time_capture') and not fill.get_editor_property('cast_shadows')
 assert sky.get_editor_property('lower_hemisphere_is_black'), 'Unknown sky lower hemisphere policy; do not overwrite'
 for c,value in [(sun,10.0),(fill,.55),(sky,.8)]:assert abs(float(c.get_editor_property('intensity'))-value)<.002,'Unexpected baseline light intensity'
 assert abs(float(sun.get_editor_property('dynamic_shadow_distance_movable_light'))-57000.)<.1
 assert int(sun.get_editor_property('dynamic_shadow_cascades'))==4
 assert abs(float(sun_a.get_actor_rotation().pitch)+float(skyinfo['sun_aligned_elev_deg']))<.10
 def serial(x):
  if isinstance(x,(float,int,str,bool)) or x is None:return x
  if all(hasattr(x,k) for k in ('r','g','b','a')):return [float(x.r),float(x.g),float(x.b),float(x.a)]
  return str(x)
 omitted={}
 required={'Sun':{'intensity','light_color','cast_shadows','dynamic_shadow_distance_movable_light','dynamic_shadow_cascades'},'Fill_Ambient':{'intensity','light_color','cast_shadows'},'Sky_Ambient':{'intensity','light_color','source_type','real_time_capture','lower_hemisphere_is_black','lower_hemisphere_color'}}
 if mode=='balanced_fade':required['Sun'].update(('cascade_transition_fraction','shadow_distance_fadeout_fraction'))
 def snap(name,c,keys,initial=False):
  out={}
  for k in keys:
   if not initial and k in omitted.get(name,{}):continue
   try:out[k]=serial(c.get_editor_property(k))
   except Exception as exc:
    if k in required[name] or not initial:raise
    omitted.setdefault(name,{})[k]=str(exc)
  return out
 sunkeys=['intensity','light_color','cast_shadows','dynamic_shadow_distance_movable_light','dynamic_shadow_cascades','cascade_distribution_exponent','cascade_transition_fraction','shadow_distance_fadeout_fraction','shadow_filter_sharpen','shadow_bias','shadow_slope_bias','contact_shadow_length','light_source_angle']
 fillkeys=['intensity','light_color','cast_shadows'];skykeys=['intensity','light_color','source_type','real_time_capture','lower_hemisphere_is_black','lower_hemisphere_color','cubemap_resolution','sky_distance_threshold','min_occlusion','occlusion_exponent','occlusion_max_distance']
 before={'Sun':snap('Sun',sun,sunkeys,True),'Fill_Ambient':snap('Fill_Ambient',fill,fillkeys,True),'Sky_Ambient':snap('Sky_Ambient',sky,skykeys,True)}
 rotation_before=[float(sun_a.get_actor_rotation().pitch),float(sun_a.get_actor_rotation().yaw),float(sun_a.get_actor_rotation().roll)]
 # A: contrast ratio, not global exposure. Decrease harsh direct and synthetic blue fill;
 # increase the same sky slightly, preserve source intensity calibration/solar direction.
 # No extra light, no additional skylight, no HDRI gain edit or dynamic capture.
 sun.set_editor_property('intensity',8.8);fill.set_editor_property('intensity',.42);sky.set_editor_property('intensity',1.10)
 # Low neutral ground bounce approximation in existing lower hemisphere, not a second light.
 # Conservative 2.5% linear grey with a small warm bias, not artificially luminous earth.
 sky.set_editor_property('lower_hemisphere_color',unreal.LinearColor(.025,.025,.020,1.))
 if mode=='balanced_fade':
  # B: only cascade/far fade, not true penumbra; no extra cascades, no farther range.
  # Costs overlap work. Keep currently higher defaults instead of narrowing.
  sun.set_editor_property('cascade_transition_fraction',max(.14,float(before['Sun']['cascade_transition_fraction'])))
  sun.set_editor_property('shadow_distance_fadeout_fraction',max(.17,float(before['Sun']['shadow_distance_fadeout_fraction'])))
 # Reacquire to ensure editor writes persisted and no unrelated property changed.
 sun=sun_a.get_component_by_class(unreal.DirectionalLightComponent);fill=fill_a.get_component_by_class(unreal.DirectionalLightComponent);sky=sky_a.get_component_by_class(unreal.SkyLightComponent)
 after={'Sun':snap('Sun',sun,sunkeys),'Fill_Ambient':snap('Fill_Ambient',fill,fillkeys),'Sky_Ambient':snap('Sky_Ambient',sky,skykeys)}
 allowed={'Sun':{'intensity'}|({'cascade_transition_fraction','shadow_distance_fadeout_fraction'} if mode=='balanced_fade' else set()),'Fill_Ambient':{'intensity'},'Sky_Ambient':{'intensity','lower_hemisphere_color'}}
 for name,values in before.items():
  for key,val in values.items():
   if key not in allowed[name]:assert after[name][key]==val,(name,key,val,after[name][key])
 assert abs(after['Sun']['intensity']-8.8)<.002 and abs(after['Fill_Ambient']['intensity']-.42)<.002 and abs(after['Sky_Ambient']['intensity']-1.10)<.002
 assert max(abs(a-b) for a,b in zip(after['Sky_Ambient']['lower_hemisphere_color'],(.025,.025,.020,1.)))<.001
 rot=sun_a.get_actor_rotation();assert [float(rot.pitch),float(rot.yaw),float(rot.roll)]==rotation_before
 assert len(ACT.get_all_level_actors())==len(actors),'No added/deleted actor allowed'
 report={'version':version,'mode':mode,'before':before,'after':after,'unsupported_optional_properties':omitted,'required_properties':{k:sorted(v) for k,v in required.items()},'sun_rotation_unchanged':rotation_before,'source_sky':skyinfo['source']['asset'],'source_photo_and_material_gain_unchanged':True,'existing_sky_light_intensity_changed':True,'new_lights':0,'new_actors':0,'new_draws':0,'new_texture_assets':0,'runtime_visual_pending':True,'note':'No exposure, tone mapper, AO, contact shadow, source angle, GI, VSM, ray tracing or materials change. Current DX11 CSM range/count retained. Balance softens contrast, not geometric penumbra.'}
 out=PROJECT/'Saved'/f'QA_DaylightRefine_{version}_Import.json';out.write_text(json.dumps(report,indent=2),encoding='utf-8');unreal.log('DAYLIGHT_REFINE_IMPORTED '+version+' '+mode+' '+str(out))
install_daylight_refine()
