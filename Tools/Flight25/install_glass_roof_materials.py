"""Optional Flight25+ material-only hook; after candidate sky import, before level save.
Rebuilds existing M_Glass, M_SkyGlass and selected roof material graphs only.
"""
def install_glass_roof_materials():
 import hashlib,json,math,unreal
 version=DATA.name
 assert version.startswith('Flight') and version[6:].isdigit() and int(version[6:])>=14
 assert MESHROOT==MATROOT==f'/Game/Nikolskoe/{version}' and DATA.resolve()==(PROJECT/'GeoSource'/version).resolve()
 source=PROJECT/'Review13/glass_roof_materials';audit=json.loads((source/('roof_audit_'+version+'.json')).read_text(encoding='utf-8-sig'))
 assert audit['version']==version
 for name,expected in [('house_index.json',audit['index_sha256']),('Homes10.mesh.json',audit['homes_sha256']),('geometry_manifest.json',audit['geometry_manifest_sha256'])]:assert hashlib.sha256((DATA/name).read_bytes()).hexdigest()==expected,'Stale roof audit '+name
 eligible=[r for r in audit['observed_targets'] if r['selected'] and not r.get('excluded')]
 assert eligible,'No safely scoped confirmed roofs'
 assert 'Stone' in finish_map['Gravel'].split() and all(k in finish_map['Ribs'].split() for k in ('Zinc','Pewter','Slate','Tin')),'Candidate material layout changed; audit before replacing'
 # Source mesh vertices are project-space metres and original baked actors are at identity.
 for label in ('Homes10','Fences10','Gardens10','Street10'):
  actors=[a for a in ACT.get_all_level_actors() if a.get_actor_label()==version+'_'+label]
  assert len(actors)==1,label
  a=actors[0];loc=a.get_actor_location();rot=a.get_actor_rotation();scale=a.get_actor_scale3d()
  assert max(abs(loc.x),abs(loc.y),abs(loc.z),abs(rot.pitch),abs(rot.yaw),abs(rot.roll),abs(scale.x-1),abs(scale.y-1),abs(scale.z-1))<.01,'Source mesh transform changed '+label
 ed=unreal.MaterialEditingLibrary;records=[]
 P=unreal.MaterialProperty
 def node(m,cls,x,y,**kwargs):
  e=ed.create_material_expression(m,getattr(unreal,'MaterialExpression'+cls),x,y)
  assert e is not None,cls
  for k,v in kwargs.items():e.set_editor_property(k,v)
  return e
 def join(a,b,name,out=''):assert ed.connect_material_expressions(a,out,b,name),(a.get_name(),b.get_name(),name,out)
 def prop(a,key,out=''):assert ed.connect_material_property(a,out,key),(a.get_name(),key)
 def scalar(m,x,y,v):return node(m,'Constant',x,y,r=float(v))
 def color(m,x,y,v):return node(m,'Constant3Vector',x,y,constant=unreal.LinearColor(*v,1.))
 def custom(m,x,y,name,output,inputs,code):
  n=node(m,'Custom',x,y,desc=name,output_type=output);arr=[]
  for field in inputs:
   i=unreal.CustomInput();i.set_editor_property('input_name',field);arr.append(i)
  n.set_editor_property('inputs',arr);n.set_editor_property('code',code);return n
 def start(key):
  assert key in mats and key in info['materials'];m=mats[key];assert m.get_path_name().startswith(MATROOT+'/M_'+key+'.')
  before=m.get_path_name();ed.delete_all_material_expressions(m)
  return m,before
 def save(m,before,key,details):
  assert m.get_path_name()==before and LIB.save_loaded_asset(m,False)
  records.append(dict(material=key,asset=before,details=details))
 # Opaque dielectric window, no fabricated interior; approximate real sky environment reflection.
 sky=LIB.load_asset(MESHROOT+'/RealSky/T_Kloppenheim03_PureSky');assert isinstance(sky,unreal.Texture2D)
 sky_report=json.loads((PROJECT/'Saved'/f'QA_RealSky_{version}_Import.json').read_text(encoding='utf-8-sig'))
 offset=float(sky_report['azimuth_offset'])
 for key,base in [('Glass',[.0050,.0078,.0095]),('SkyGlass',[.0055,.0085,.0103])]:
  m,before=start(key)
  m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_OPAQUE)
  m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
  # Retain frame materials, geometry and two-sided existing setting. Native specular reduced to avoid double sky.
  prop(color(m,-780,-250,base),P.MP_BASE_COLOR);prop(scalar(m,-780,-80,0.),P.MP_METALLIC)
  prop(scalar(m,-780,40,.28),P.MP_SPECULAR);prop(scalar(m,-780,145,.31),P.MP_ROUGHNESS)
  r=node(m,'ReflectionVectorWS',-850,330)
  uv=custom(m,-620,330,'World reflection to existing sky',unreal.CustomMaterialOutputType.CMOT_FLOAT2,['ReflectDir'],f'''float3 d=normalize(ReflectDir);return float2(atan2(d.y,d.x)*0.15915494309+{offset:.9f},saturate(0.5-asin(clamp(d.z,-1.0,1.0))*0.31830988618));''');join(r,uv,'ReflectDir')
  s=node(m,'TextureSample',-390,330,texture=sky,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR);join(uv,s,'UVs')
  fres=node(m,'Fresnel',-620,600,exponent=5.,base_reflect_fraction=.04)
  # Front 0.045 reflected fraction, grazing limited to 0.285, above baseline dark glass.
  mul=node(m,'Multiply',-380,600,const_b=.25);join(fres,mul,'A')
  gain=node(m,'Add',-190,600,const_b=.035);join(mul,gain,'A')
  refl=node(m,'Multiply',40,330);join(s,refl,'A','RGB');join(gain,refl,'B');prop(refl,P.MP_EMISSIVE_COLOR)
  save(m,before,key,{'opaque':True,'texture_samples':1,'base':base,'roughness':.31,'metallic':0,'front_reflection_gain':.045,'max_reflection_gain':.285,'sky_source':'existing candidate photo','no_interior':True})
 # Candidate roof selection: exact source-derived volumes scoped solely to confirmed pitched faces/material IDs.
 def uv_and_mask(m,rows,is_stone):
  worldpos=node(m,'WorldPosition',-1430,-240)
  # Explicit world-to-local graph conversion demotes LWC to mesh-local floats; actor identity verified above.
  pos=node(m,'TransformPosition',-1220,-240,transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL);join(worldpos,pos,'')
  # Transform flat tangent-space normal (0,0,1) to geometric world normal, independent of normal map.
  normal0=color(m,-1430,-60,[0.,0.,1.])
  normal=node(m,'Transform',-1220,-60,transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD);join(normal0,normal,'')
  code=['float3 p=float3(LocalPos.x,-LocalPos.y,LocalPos.z)*0.01;','if(abs(GeometricNormal.z)<=0.68 || abs(GeometricNormal.z)>=0.999) return float4(0,0,0,0);']
  for r in rows:
   lo=','.join(f'{x:.6f}' for x in r['mins_m']);hi=','.join(f'{x:.6f}' for x in r['maxs_m']);t=r['stone_tint'] if is_stone else [0.,0.,0.];assert t is not None
   # 1.29 existing base color calibration is retained for alternate tone.
   rgb=','.join(f'{min(1,x*1.29):.6f}' for x in t)
   code.append(f'if(all(p>=float3({lo})) && all(p<=float3({hi}))) return float4({rgb},1);')
  code.append('return float4(0,0,0,0);')
  sel=custom(m,-1000,-140,'Audited roof volumes; no global stone replacement',unreal.CustomMaterialOutputType.CMOT_FLOAT4,['LocalPos','GeometricNormal'],'\n'.join(code));join(pos,sel,'LocalPos');join(normal,sel,'GeometricNormal')
  mask=node(m,'ComponentMask',-780,-140,r=False,g=False,b=False,a=True);join(sel,mask,'')
  uv=node(m,'TextureCoordinate',-1050,160,coordinate_index=0)
  tiling=node(m,'Multiply',-780,160,const_b=3./1.1);join(uv,tiling,'A')
  return sel,mask,uv,tiling
 def tex(m,surface,channel,uv,x,y):
  if channel=='color':t=texmaps[surface];stype=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR
  else:
   name=surface+'_'+channel;t=pbr_cache[name];assert t is not None,name
   stype=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if channel=='NormalDX' else unreal.MaterialSamplerType.SAMPLERTYPE_MASKS
  n=node(m,'TextureSample',x,y,texture=t,sampler_type=stype);join(uv,n,'UVs');return n
 def lerp(m,a,b,alpha,x,y,outa='',outb=''):
  n=node(m,'LinearInterpolate',x,y);join(a,n,'A',outa);join(b,n,'B',outb);join(alpha,n,'Alpha');return n
 for key in sorted({k for r in eligible for k in r['material_counts']}):
  rows=[r for r in eligible if key in r['material_counts']];stone=key=='Stone';assert key in ('Stone','Zinc','Pewter','Slate','Tin')
  m,before=start(key);selection,mask,uv,tiling=uv_and_mask(m,rows,stone)
  tint=color(m,-760,350,[min(1.,a*1.29) for a in info['materials'][key]])
  if not stone:
   # Already Ribs. Change only tile frequency inside confirmed roof masks; all other roles unchanged.
   mixuv=lerp(m,uv,tiling,mask,-530,180)
   c=tex(m,'Ribs','color',mixuv,-300,70);n=tex(m,'Ribs','NormalDX',mixuv,-300,340);q=tex(m,'Ribs','Roughness',mixuv,-300,550)
   val=node(m,'Multiply',-80,80);join(tint,val,'A');join(c,val,'B','RGB');prop(val,P.MP_BASE_COLOR);prop(n,P.MP_NORMAL,'RGB');prop(q,P.MP_ROUGHNESS,'R')
  else:
   # Stone is also real masonry/steps: branch only exact confirmed corrugated roof volume.
   a=tex(m,'Gravel','color',uv,-650,400);an=tex(m,'Gravel','NormalDX',uv,-650,620);ar=tex(m,'Gravel','Roughness',uv,-650,840)
   b=tex(m,'Ribs','color',tiling,-420,400);bn=tex(m,'Ribs','NormalDX',tiling,-420,620);br=tex(m,'Ribs','Roughness',tiling,-420,840)
   a1=node(m,'Multiply',-210,410);join(tint,a1,'A');join(a,a1,'B','RGB')
   rgb=node(m,'ComponentMask',-650,-300,r=True,g=True,b=True,a=False);join(selection,rgb,'')
   b1=node(m,'Multiply',-210,280);join(rgb,b1,'A');join(b,b1,'B','RGB')
   prop(lerp(m,a1,b1,mask,20,400),P.MP_BASE_COLOR)
   prop(lerp(m,an,bn,mask,20,620,'RGB','RGB'),P.MP_NORMAL)
   prop(lerp(m,ar,br,mask,20,840,'R','R'),P.MP_ROUGHNESS)
  save(m,before,key,{'confirmed_volume_count':len(rows),'source_faces':sum(r['material_counts'][key] for r in rows),'tile_scale':3./1.1,'texture_samples':6 if stone else 3,'unchanged_other_roles':True})
 report={'version':version,'source_audit_sha256':hashlib.sha256((source/('roof_audit_'+version+'.json')).read_bytes()).hexdigest(),'materials':records,'preserves_material_ids':True,'new_assets':0,'new_draws':0,'new_triangles':0,'runtime_shader_compile_pending':True}
 out=PROJECT/'Saved'/f'QA_GlassRoof_{version}_Import.json';out.write_text(json.dumps(report,indent=2),encoding='utf-8');unreal.log('GLASS_ROOF_MATERIALS_IMPORTED '+version+' '+str(out))
install_glass_roof_materials()
