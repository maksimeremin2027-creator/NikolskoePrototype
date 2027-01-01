"""Optional existing real birch/oak native LOD HISM before temple visual verification."""
import unreal,json,hashlib,re
from pathlib import Path
def install_temple_four(DATA,MESHROOT,spawn):
 DATA=Path(DATA).resolve();project=DATA.parents[1];version=DATA.name;assert re.fullmatch(r'Flight(?:2[0-9]|[3-9]\d+|[1-9]\d{2,})',version) and MESHROOT=='/Game/Nikolskoe/'+version
 g=json.loads((DATA/'geometry_manifest.json').read_text(encoding='utf8'));p=json.loads((DATA/'temple_trees_placement.json').read_text(encoding='utf8'));assert p['version']==version and p['count']==4==g['temple_trees_v1']['count'];assert p['source_sha256']==hashlib.sha256((project/'Review11/real_trees_assets/tree_manifest.json').read_bytes()).hexdigest()
 held=p['held_root'];assert held['source_key']=='Tree10_03' and held['source_transform']==[96.026,-55.189,-11.763,113.3,12.938] and (sum(r==held['source_transform'] for r in g['groves'][held['source_key']])==0 if g.get('raised_temple_t1_v1',{}).get('supersedes_held_t1') else sum(r==held['source_transform'] for r in g['groves'][held['source_key']])==1) and all(r[:3]!=held['source_transform'][:3] for rr in p['rows'].values() for r in rr)
 for marker,h in p['prior_reports'].items():assert hashlib.sha256((DATA/g[marker]['placement_file']).read_bytes()).hexdigest()==h,marker
 LIB=unreal.EditorAssetLibrary;sub=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
 if sub is None:sub=unreal.get_default_object(unreal.StaticMeshEditorSubsystem)
 assert sub and callable(spawn)
 cls=unreal.load_class(None,MESHROOT+'/RealTrees/BP_RealTreesHISM.BP_RealTreesHISM_C');assert cls
 records=[];total=0
 for sp,rr in p['rows'].items():
  mesh=LIB.load_asset(MESHROOT+'/RealTrees/SM_RT_'+sp);assert mesh and isinstance(mesh,unreal.StaticMesh) and sub.get_lod_count(mesh)==3
  actor=spawn(cls,version+'_TempleTrees_'+sp);assert actor
  def comp():
   c=actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);assert c;return c
  c=comp();c.set_mobility(unreal.ComponentMobility.STATIC);c=comp();c.set_cast_shadow(True) if hasattr(c,'set_cast_shadow') else c.set_editor_property('cast_shadow',True);c=comp();c.set_cull_distances(125000,150000);c=comp();c.modify();c.set_static_mesh(mesh);c.set_collision_profile_name('NoCollision');assert c.get_instance_count()==0
  ts=[unreal.Transform(location=[x*100,-y*100,z*100],rotation=unreal.Rotator(yaw=float(yaw)),scale=[sx,sy,sz]) for x,y,z,yaw,sx,sy,sz in rr];c.add_instances(ts,False,True,False);after=c.get_instance_count();c=comp();assert after==len(rr)==c.get_instance_count()
  for i,row in enumerate(rr):
   t=c.get_instance_transform(i,True);assert t is not None;x,y,z,yaw,sx,sy,sz=row;loc=t.translation;sc=t.scale3d;rot=t.rotation.rotator();assert max(abs(loc.x-x*100),abs(loc.y+y*100),abs(loc.z-z*100))<.035 and abs((rot.yaw-yaw+180)%360-180)<.01 and max(abs(sc.x-sx),abs(sc.y-sy),abs(sc.z-sz))<.0002,(sp,i)
  records.append(dict(species=sp,before=0,after=after,live=c.get_instance_count(),mesh=mesh.get_path_name(),LOD_count=sub.get_lod_count(mesh),screens=list(sub.get_lod_screen_sizes(mesh)),shadow=True));total+=after
 assert total==4;report=dict(success=True,version=version,count=total,held_root=p['held_root'],records=records,lod_triangles=p['lod_triangles'],note='Exact original roots, source-native foliage; no exact species claim, actual same-camera visuals required.')
 (project/'Saved'/('QA_TempleFour_'+version+'_Import.json')).write_text(json.dumps(report,indent=2));unreal.log(str(report));return report
