"""Reuse actual already-imported LargeShrubs meshes; no additional assets."""
import unreal,json,hashlib,re
from pathlib import Path

def install_street(DATA,MESHROOT,spawn):
 DATA=Path(DATA);version=DATA.name;assert re.fullmatch(r'Flight(?:1[6-9]|[2-9]\d+)',version) and MESHROOT=='/Game/Nikolskoe/'+version
 project=DATA.parents[1];p=json.loads((DATA/'street_shrubs_residual_placement.json').read_text(encoding='utf8'));g=json.loads((DATA/'geometry_manifest.json').read_text(encoding='utf8'));assert p['version']==version and p['count']==18==g['street_shrubs_residual_v1']['count'];assert p['source_sha256']==hashlib.sha256((project/'Review13/large_shrubs/large_shrub_manifest.json').read_bytes()).hexdigest()
 for marker,dig in p['prior_reports'].items():assert hashlib.sha256((DATA/g[marker]['placement_file']).read_bytes()).hexdigest()==dig,marker
 LIB=unreal.EditorAssetLibrary;sub=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
 if sub is None:sub=unreal.get_default_object(unreal.StaticMeshEditorSubsystem)
 assert sub and callable(spawn)
 cls=unreal.load_class(None,MESHROOT+'/RealTrees/BP_RealTreesHISM.BP_RealTreesHISM_C');assert cls
 reports=[];total=0
 for sp,rr in p['rows'].items():
  if not rr:continue
  mesh=LIB.load_asset(MESHROOT+'/LargeShrubs/SM_LS_'+sp);assert mesh and sub.get_lod_count(mesh)==3
  actor=spawn(cls,version+'_StreetShrubsResidual_'+sp);assert actor
  def comp():
   c=actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);assert c;return c
  c=comp();c.set_mobility(unreal.ComponentMobility.STATIC);c=comp();c.set_cast_shadow(True) if hasattr(c,'set_cast_shadow') else c.set_editor_property('cast_shadow',True);c=comp();c.set_cull_distances(22000,40000);c=comp();c.modify();c.set_static_mesh(mesh);c.set_collision_profile_name('NoCollision');assert c.get_instance_count()==0
  ts=[unreal.Transform(location=[x*100,-y*100,z*100],rotation=unreal.Rotator(yaw=float(yaw)),scale=[sx,sy,sz]) for x,y,z,yaw,sx,sy,sz in rr];c.add_instances(ts,False,True,False);after=c.get_instance_count();c=comp();assert after==len(rr)==c.get_instance_count()
  for i,row in enumerate(rr):
   t=c.get_instance_transform(i,True);x,y,z,yaw,sx,sy,sz=row;loc=t.translation;sc=t.scale3d;rot=t.rotation.rotator();assert max(abs(loc.x-x*100),abs(loc.y+y*100),abs(loc.z-z*100))<.035 and abs((rot.yaw-yaw+180)%360-180)<.01 and max(abs(sc.x-sx),abs(sc.y-sy),abs(sc.z-sz))<.0002,(sp,i)
  reports.append(dict(species=sp,before=0,after=after,live=c.get_instance_count(),mesh=mesh.get_path_name(),lod_count=sub.get_lod_count(mesh)));total+=after
 assert total==18;report=dict(success=True,version=version,count=total,records=reports,lod_triangles=p['lod_triangles'],note='Visual matched camera evidence still requires actual UE after screenshots.')
 (project/'Saved'/('QA_StreetShrubsResidual_'+version+'_Import.json')).write_text(json.dumps(report,indent=2));unreal.log('STREET_SHRUBS_RESIDUAL_IMPORTED '+str(report));return report