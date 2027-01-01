"""Reuse already-imported CC0 GrassA/B assets at the shore only; separate no-collision ISMs."""
def install_shore_grass():
 import json,unreal
 version=DATA.name
 assert version in ('Flight14','Flight23') and MESHROOT==f'/Game/Nikolskoe/{version}'
 q=json.loads((DATA/'shore_grass_instances.json').read_text())
 assert q['version']==version and q['all_on_dry_shore'] and q['triangles']<=130000
 cls=unreal.load_class(None,'/Game/Nikolskoe/Flight10/BP_Canopy10.BP_Canopy10_C')
 assert cls
 records=[]
 for name,rows in q['instances'].items():
  assert name in ('GrassA','GrassB')
  if not rows:continue
  mesh=LIB.load_asset(MESHROOT+'/RealPlants/SM_RP_'+name)
  assert isinstance(mesh,unreal.StaticMesh),name
  label=version+'_ShoreGrass_'+name
  actor=spawn(cls,label)
  comp=actor.get_component_by_class(unreal.InstancedStaticMeshComponent)
  if hasattr(comp,'set_cast_shadow'):comp.set_cast_shadow(False)
  else:comp.set_editor_property('cast_shadow',False)
  comp=actor.get_component_by_class(unreal.InstancedStaticMeshComponent)
  comp.set_cull_distances(8500,19000)
  comp=actor.get_component_by_class(unreal.InstancedStaticMeshComponent)
  comp.modify();assert comp.set_static_mesh(mesh);comp.set_collision_profile_name('NoCollision')
  ts=[unreal.Transform(location=[x*100,-y*100,z*100],rotation=unreal.Rotator(yaw=float(yaw)),scale=[s,s,s]) for x,y,z,yaw,s in rows]
  assert comp.get_instance_count()==0
  comp.add_instances(ts,False,True,False)
  comp=actor.get_component_by_class(unreal.InstancedStaticMeshComponent)
  assert comp.get_instance_count()==len(rows) and comp.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION
  records.append(dict(name=name,count=len(rows),label=label,cull_cm=[8500,19000],collision='NoCollision'))
 out=PROJECT/'Saved'/f'QA_ShoreGrass_{version}_Import.json'
 out.write_text(json.dumps(dict(version=version,triangles=q['triangles'],records=records,source=q['source']),indent=2),encoding='utf8')
 unreal.log('SHORE_GRASS_INSTALLED '+version+' '+str(out))
install_shore_grass()
