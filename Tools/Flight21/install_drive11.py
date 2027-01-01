"""F21+ optional drive-corridor 11 exact roots, reused native mesh assets only."""
import unreal,json,hashlib,re
from pathlib import Path
def install_drive11(DATA,MESHROOT,spawn):
 DATA=Path(DATA).resolve();project=DATA.parents[1];version=DATA.name;assert re.fullmatch(r'Flight(?:2[1-9]|[3-9]\d+|[1-9]\d{2,})',version) and MESHROOT=='/Game/Nikolskoe/'+version and callable(spawn)
 read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
 g=read(DATA/'geometry_manifest.json');p=read(DATA/g['drive_vegetation11_v1']['placement_file']);assert p['count']==11==g['drive_vegetation11_v1']['count'] and p['version']==version and len(p['rows']['apple'])==1 and len(p['rows']['A'])==10
 assert g['temple_trees_v1']['count']==4 and g['street_garden_four_v1']['count']==4
 assert p['source_manifest_sha256']['apple']==sha(project/'Review13/orchard/orchard_manifest.json') and p['source_manifest_sha256']['A']==sha(project/'Review13/large_shrubs/large_shrub_manifest.json')
 for k,h in p['geometry_sha256'].items():assert sha(DATA/(k+'.mesh.json'))==h
 for k,h in p['prior_reports'].items():assert sha(DATA/g[k]['placement_file'])==h
 roots={tuple(a['source_transform'][:3]) for a in p['audit']};assert len(roots)==11 and all(tuple(r[:3]) not in roots for rr in g['groves'].values() for r in rr)
 assert all(a['source_transform'][:4]==a['new_transform'][:4] and min(a['road_clearance_m'])>=.25 for a in p['audit'])
 LIB=unreal.EditorAssetLibrary;sub=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
 if sub is None:sub=unreal.get_default_object(unreal.StaticMeshEditorSubsystem)
 assert sub and callable(spawn)
 cls=unreal.load_class(None,MESHROOT+'/RealTrees/BP_RealTreesHISM.BP_RealTreesHISM_C');assert cls
 paths={'apple':MESHROOT+'/Orchard/SM_Orchard_Apple','A':MESHROOT+'/LargeShrubs/SM_LS_bush_leafy_a'}
 report=[]
 for kind,rr in p['rows'].items():
  sm=LIB.load_asset(paths[kind]);assert sm and isinstance(sm,unreal.StaticMesh) and sub.get_lod_count(sm)==3
  slots=sm.get_editor_property('static_materials');lods=[]
  for i in range(3):
   mats=[slots[sub.get_lod_material_slot(sm,i,j)].get_editor_property('material_interface').get_path_name() for j in range(sm.get_num_sections(i))]
   assert mats and all(m.startswith(MESHROOT+'/') for m in mats) and sub.get_num_uv_channels(sm,i)>=1 and sub.get_number_verts(sm,i)>0
   lods.append(dict(lod=i,materials=mats,vertices=sub.get_number_verts(sm,i),uv=sub.get_num_uv_channels(sm,i)))
  a=spawn(cls,version+'_DriveVegetation11_'+kind);assert a
  def comp():
   c=a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent);assert c;return c
  c=comp();c.set_mobility(unreal.ComponentMobility.STATIC);c=comp();c.set_cast_shadow(True) if hasattr(c,'set_cast_shadow') else c.set_editor_property('cast_shadow',True);c=comp();c.set_cull_distances(125000,150000);c=comp();c.modify();c.set_static_mesh(sm);c.set_collision_profile_name('NoCollision');assert c.get_instance_count()==0
  ts=[unreal.Transform(location=[x*100,-y*100,z*100],rotation=unreal.Rotator(yaw=float(yaw)),scale=[sx,sy,sz]) for x,y,z,yaw,sx,sy,sz in rr]
  c.add_instances(ts,False,True,False);after=c.get_instance_count();c=comp();assert after==len(rr)==c.get_instance_count()
  for i,r in enumerate(rr):
   tr=c.get_instance_transform(i,True);assert tr is not None;x,y,z,yaw,sx,sy,sz=r;loc=tr.translation;sc=tr.scale3d;rot=tr.rotation.rotator()
   assert max(abs(loc.x-x*100),abs(loc.y+y*100),abs(loc.z-z*100))<.035 and abs((rot.yaw-yaw+180)%360-180)<.01 and max(abs(sc.x-sx),abs(sc.y-sy),abs(sc.z-sz))<.0002,(kind,i)
  report.append(dict(kind=kind,before=0,after=after,live=c.get_instance_count(),mesh=sm.get_path_name(),LOD_count=sub.get_lod_count(sm),screens=list(sub.get_lod_screen_sizes(sm)),lods=lods,shadow=True))
 assert sum(r['live'] for r in report)==11
 result=dict(success=True,version=version,count=11,records=report,source_triangles=p['lod_triangles'],note='Existing native assets only; NoCollision; actual low-chase/fixed head-height comparison required. Hold apple if fence visually clipped.')
 (project/'Saved'/('QA_DriveVegetation11_'+version+'_Import.json')).write_text(json.dumps(result,indent=2));unreal.log(str(result));return result
