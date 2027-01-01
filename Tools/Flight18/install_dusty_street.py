"""Local visual-only road material graph refinement, candidate hook after mats are generated.
No road mesh, materials slot, collision, source map or geometry changes."""
def install_dusty_street():
 import unreal,json
 version=DATA.name
 assert version in ('Flight18','Flight19','Flight20') and MESHROOT==f'/Game/Nikolskoe/{version}'
 ed=unreal.MaterialEditingLibrary
 profiles={
  'OldPavement':(-202.899095,239.544504,.96769816,.25211162,2.51,20.,45.,1.35,False)}
 report={}
 for k,(cx,cy,dx,dy,half,start,stop,grain_scale,muddy) in profiles.items():
  assert k in mats,k
  mat=mats[k];assert isinstance(mat,unreal.Material)
  assert k in finish_map['Asphalt'].split()
  assert 'Asphalt_NormalDX' in pbr_cache and 'Asphalt_Roughness' in pbr_cache
  asphalt=texmaps['Asphalt'];gravel=texmaps['Gravel'];normal_texture=pbr_cache['Asphalt_NormalDX'];rough_texture=pbr_cache['Asphalt_Roughness']
  assert all(isinstance(t,unreal.Texture2D) for t in (asphalt,gravel,normal_texture,rough_texture))
  # Reconstruct the old graph's same tint and same texture inputs. Outside local weight all new outputs exactly original arithmetic.
  ed.delete_all_material_expressions(mat);mat.set_editor_property('two_sided',True)
  def node(kind,pos,**kw):
   e=ed.create_material_expression(mat,getattr(unreal,'MaterialExpression'+kind),*pos);assert e is not None,kind
   for name,value in kw.items():e.set_editor_property(name,value)
   return e
  def join(a,b,name,output=''):assert ed.connect_material_expressions(a,output,b,name),(k,name,output)
  def prop(a,key,output=''):assert ed.connect_material_property(a,output,getattr(unreal.MaterialProperty,'MP_'+key))
  def custom(code,typ,inputs,pos,desc):
   e=node('Custom',pos);e.set_editor_property('output_type',getattr(unreal.CustomMaterialOutputType,'CMOT_FLOAT'+str(typ)));ins=[]
   for name,_,_ in inputs:
    x=unreal.CustomInput();x.set_editor_property('input_name',name);ins.append(x)
   e.set_editor_property('inputs',ins);e.set_editor_property('code',code);e.set_editor_property('desc',desc)
   for name,src,out in inputs:join(src,e,name,out)
   return e
  wp=node('WorldPosition',(-1600,0));co=custom(f'''float2 p=float2(WP.x,-WP.y)*0.01-float2({cx:.6f},{cy:.6f});
 return float2(dot(p,float2({dx:.8f},{dy:.8f})),dot(p,float2({-dy:.8f},{dx:.8f})));''',2,[('WP',wp,'')],(-1300,0),'World metres, confirmed local road axis, no geometry change')
  if muddy:
   local_weight=custom(f'''return (1-smoothstep({start:.2f},{stop:.2f},abs(P.x)))*(1-smoothstep({half+.06:.3f},{half+.40:.3f},abs(P.y)));''',1,[('P',co,'')],(-1040,0),'Fade only along historically reviewed pavement, outside exact original')
  else:
   # Druzhby bends just west of R01. Follow measured game centreline segments,
   # not an infinite straight line that would tint the neighbouring lane at the end.
   local_weight=custom('''float2 A=float2(-23.099,2.967),B=float2(-5.707,0),C=float2(45,0);
 float2 U=B-A,V=C-B;
 float d=min(length(P-(A+U*saturate(dot(P-A,U)/dot(U,U)))),length(P-(B+V*saturate(dot(P-B,V)/dot(V,V)))));
 return smoothstep(-24.0,-21.0,P.x)*(1-smoothstep(20.0,45.0,P.x))*(1-smoothstep(2.57,2.91,d));''',1,[('P',co,'')],(-1040,0),'Druzhby actual bend and cutoff; no neighbour lane tint')
  a=node('TextureSample',(-1280,380),texture=asphalt,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
  uv=custom(f'return float2(P.x*0.91-P.y*0.414,P.x*0.414+P.y*0.91)/{grain_scale:.3f};',2,[('P',co,'')],(-1300,620),'Fine photo-gravel grain, metre-scale visual estimate')
  fine=node('TextureSample',(-1040,620),texture=gravel,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR);join(uv,fine,'UVs')
  tint=node('Constant3Vector',(-1280,850));tint.set_editor_property('constant',unreal.LinearColor(*[min(1.0,a*1.29) for a in info['materials'][k]],1))
  n=node('TextureSample',(-1280,1080),texture=normal_texture,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
  r=node('TextureSample',(-1280,1320),texture=rough_texture,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
  if muddy:
   # Historical R06 panorama: dark earth amongst fragmented pale asphalt, softer rutted longitudinal variation.
   # Do not fake exact puddles/crack geometry, wetness is only matte/colour shading.
   mud=custom('''float rut=1-smoothstep(0.13,0.54,abs(abs(P.y)-0.78+0.12*sin(P.x*0.34)));
 float g=dot(A,float3(0.2126,0.7152,0.0722));
 float grain=dot(G,float3(0.2126,0.7152,0.0722));float u=0.49+0.15*sin(P.x*0.42+P.y*1.35+0.35*sin(P.x*0.19))+0.11*sin(P.x*1.12-P.y*2.15)+0.085*sin(P.x*0.19+P.y*3.1)+0.13*rut+0.34*(0.65-g)+0.20*(0.65-grain);
 return smoothstep(0.37,0.64,u);''',1,[('P',co,''),('A',a,'RGB'),('G',fine,'RGB')],(-810,340),'Muted irregular historic dirt on pale worn asphalt')
   base=custom('''float q=dot(A,float3(0.2126,0.7152,0.0722));float g=dot(G,float3(0.2126,0.7152,0.0722));
 float3 dry=Tint*(0.49+0.26*q+0.18*(g-0.65));float3 earth=float3(0.092,0.071,0.049)*(0.77+0.36*g);
 return lerp(A*Tint,lerp(dry,earth,Mud),W);''',3,[('A',a,'RGB'),('G',fine,'RGB'),('Tint',tint,''),('Mud',mud,''),('W',local_weight,'')],(-560,620),'Muted old asphalt plus subtly brown earth, retaining existing wear overlays')
   rn=custom('return lerp(R,lerp(0.92,0.75,Mud),W);',1,[('R',r,'R'),('Mud',mud,''),('W',local_weight,'')],(-560,1320),'Slightly damp, never artificial glossy puddles')
  else:
   base=custom('''float q=dot(A,float3(0.2126,0.7152,0.0722));float g=dot(G,float3(0.2126,0.7152,0.0722));
 float broad=0.027*sin(P.x*0.31+P.y*0.63)+0.019*sin(P.x*0.12-P.y*1.25);
 float3 dusty=Tint*(0.39+0.42*q+0.25*(g-0.65)+broad);
 return lerp(A*Tint,dusty,W);''',3,[('A',a,'RGB'),('G',fine,'RGB'),('Tint',tint,''),('P',co,''),('W',local_weight,'')],(-560,620),'Pale fine dusty road, reduced repeated coarse stain contrast')
   rn=custom('return lerp(R,0.94,W);',1,[('R',r,'R'),('W',local_weight,'')],(-560,1320),'Dry dusty matte road')
  # Original tangent space normal returned exactly outside; less exaggerated coarse normal locally.
  nn=custom('return lerp(N,normalize(lerp(N,float3(0,0,1),0.42)),W);',3,[('N',n,'RGB'),('W',local_weight,'')],(-560,1080),'Reduce overlarge repeating surface relief without displacement')
  prop(base,'BASE_COLOR');prop(rn,'ROUGHNESS');prop(nn,'NORMAL');assert LIB.save_loaded_asset(mat,False)
  report[k]=dict(centre_east_north_m=[cx,cy],full_range_m=start,fade_out_range_m=stop,half_width_m=half,grain_detail_tile_m=grain_scale,shader_samples=4,base_original_outside=True,normal_original_outside=True,rough_original_outside=True,style='damp earth/pale residual asphalt' if muddy else 'pale dusty worn road')
 path=PROJECT/'Saved'/f'QA_DustyStreet_{version}_Import.json';path.write_text(json.dumps(dict(version=version,targets=report,new_geometry=0,new_textures=0,collision_changes=0,shader_compile_runtime_pending=True),indent=2),encoding='utf8');unreal.log('DUSTY_STREET_INSTALLED '+version+' '+str(path))
install_dusty_street()


