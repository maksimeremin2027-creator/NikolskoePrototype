"""Reuse imported CC0 grass/weed assets with short culling; no terrain work."""
import unreal,json,hashlib,re
from pathlib import Path

def install_verge(DATA,MESHROOT,spawn):
 DATA=Path(DATA);version=DATA.name;project=DATA.parents[1];assert re.fullmatch(r'Flight(?:1[8-9]|[2-9]\d+)',version) and MESHROOT=='/Game/Nikolskoe/'+version
 p=json.loads((DATA/'verge_residual_placement.json').read_text(encoding='utf8'));g=json.loads((DATA/'geometry_manifest.json').read_text(encoding='utf8'));assert p['version']==version and 75<=p['count']<=150 and p['count']==g['verge_residual_v1']['count'];assert p['prior_sha256']==hashlib.sha256((DATA/g['real_plants_v1']['placement_file']).read_bytes()).hexdigest();assert p['source_sha256']==hashlib.sha256((project/'Review11/real_assets/plant_manifest.json').read_bytes()).hexdigest()
 LIB=unreal.EditorAssetLibrary;sub=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
 if sub is None:sub=unreal.get_default_object(unreal.StaticMeshEditorSubsystem)
 assert sub and callable(spawn)
 cls=unreal.load_class(None,MESHROOT+'/RealTrees/BP_RealTreesHISM.BP_RealTreesHISM_C');assert cls;reports=[];total=0
 for name,rr in p['rows'].items():
  if not rr:continue
  mesh=LIB.load_asset(MESHROOT+'/RealPlants/SM_RP_'+name);assert mesh and isinstance(mesh,unreal.StaticMesh);lod=sub.get_lod_count(mesh);assert lod>=1 and sub.get_num_uv_channels(mesh,0)>=1
  actor=spawn(cls,version+'_VergeResidual_'+name);assert actor
  def comp():
   c=actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);assert c;return c
  c=comp();c.set_mobility(unreal.ComponentMobility.STATIC);c=comp();c.set_cast_shadow(False) if hasattr(c,'set_cast_shadow') else c.set_editor_property('cast_shadow',False);c=comp();cull=(2200,5000) if name.startswith('Weed') else (3500,7500);c.set_cull_distances(*cull);c=comp();c.modify();c.set_static_mesh(mesh);c.set_collision_profile_name('NoCollision');assert c.get_instance_count()==0
  ts=[unreal.Transform(location=[x*100,-y*100,z*100],rotation=unreal.Rotator(yaw=float(yaw)),scale=[sx,sy,sz]) for x,y,z,yaw,sx,sy,sz in rr];c.add_instances(ts,False,True,False);after=c.get_instance_count();c=comp();assert after==len(rr)==c.get_instance_count()
  for i,row in enumerate(rr):
   t=c.get_instance_transform(i,True);x,y,z,yaw,sx,sy,sz=row;loc=t.translation;sc=t.scale3d;rot=t.rotation.rotator();assert max(abs(loc.x-x*100),abs(loc.y+y*100),abs(loc.z-z*100))<.035 and abs((rot.yaw-yaw+180)%360-180)<.01 and max(abs(sc.x-sx),abs(sc.y-sy),abs(sc.z-sz))<.0002,(name,i)
  reports.append(dict(asset=name,before=0,after=after,live=c.get_instance_count(),mesh=mesh.get_path_name(),actual_lod_count=lod,cull_cm=cull,shadow=False));total+=after
 assert total==p['count'];report=dict(success=True,version=version,count=total,records=reports,triangles_lod0=p['triangles_lod0'],note='Existing native source mesh LOD count reported honestly; short culling, no new mesh asset. Runtime visuals/perf required.')
 (project/'Saved'/('QA_VergeResidual_'+version+'_Import.json')).write_text(json.dumps(report,indent=2));unreal.log(str(report));return report