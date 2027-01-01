"""Load only with -HouseGallery in a candidate Flight25+ fly.py. No standard QA changes."""
import json,hashlib,time,shutil,datetime,importlib.util,traceback
from pathlib import Path
_gproject=Path(__file__).resolve().parents[2];_gversion=Path(__file__).parent.name
_gbase=Path(__file__).resolve().parent;_gsource=_gbase/('manifest_'+_gversion+'.json')
_gmanifest=json.loads(_gsource.read_text(encoding='utf-8-sig'))
assert _gmanifest['version']==_gversion
assert hashlib.sha256((_gproject/'GeoSource'/ _gversion/'house_index.json').read_bytes()).hexdigest()==_gmanifest['source_index_sha256']
assert len(house_route)==_gmanifest['counts']['street']==26
for _gr in _gmanifest['records'][:26]:assert tuple(_gr['camera'])==tuple(house_route[_gr['index']]['camera'])
_gspec=importlib.util.spec_from_file_location('nik_gallery_geom',_gbase/'gallery_geometry.py');_gg=importlib.util.module_from_spec(_gspec);_gspec.loader.exec_module(_gg)
_goutput=_gproject/'Review11'/('gallery'+_gversion[6:]+'_houses')/datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f');_goutput.mkdir(parents=True,exist_ok=False)
_gshots=_gproject/'Saved/Screenshots/WindowsEditor';_greport=dict(version=_gversion,manifest_sha256=hashlib.sha256(_gsource.read_bytes()).hexdigest(),started=datetime.datetime.now().isoformat(),complete=False,records=[],excluded=_gmanifest['excluded'])
_gs=dict(phase='warmup',when=time.monotonic()+3.,i=0,row=None,expected=None,before={},candidate=None,stat=None)

def _gwrite():
 p=_goutput/'report.json';tmp=_goutput/'report.json.tmp';tmp.write_text(json.dumps(_greport,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(p)

def _gfinish():
 _greport['complete']=len(_greport['records'])==len(_gmanifest['records']);_greport['finished']=datetime.datetime.now().isoformat()
 _greport['counts']={k:sum(r['result']==k for r in _greport['records']) for k in ('captured','skipped','failed')};_gwrite()
 u.log('HOUSE_GALLERY_DONE '+str(_greport['counts'])+' '+str(_goutput/'report.json'));finish()

def _gclose(result,reason=''):
 row=_gs['row'];row['result']=result;row['reason']=reason;_greport['records'].append(row);_gwrite()
 u.log('HOUSE_GALLERY_RECORD '+str(row['seq'])+' '+result+' '+reason)
 _gs.update(phase='next',i=_gs['i']+1,row=None,when=time.monotonic()+.2,candidate=None,stat=None)

def _ghit(hit):
 return hit if isinstance(hit,u.HitResult) else next((i for i in hit if isinstance(i,u.HitResult)),None) if isinstance(hit,(tuple,list)) else None

def _gtrace(start,end):
 hit=_ghit(SL.line_trace_single(world,start,end,u.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[pawn],u.DrawDebugTrace.NONE,False))
 if hit is None:return None
 f=hit.to_dict();return f if f['blocking_hit'] else None

def _glabel(hit):
 if not hit:return None
 a=hit.get('hit_actor');return a.get_actor_label() if a and hasattr(a,'get_actor_label') else str(a) if a else None

def _glookcheck(row):
 p=pawn.get_actor_location();rot=pc.get_control_rotation();cx,cy=row['center'];camxyz=[p.x/100.,-p.y/100.,p.z/100.]
 metrics=_gg.target_geometry(row,camxyz,float(rot.yaw),float(rot.pitch));metrics.update(position_m=camxyz,actual_yaw=float(rot.yaw),actual_pitch=float(rot.pitch))
 if row['kind']=='street':
  x,y,z,yaw,pitch=row['camera'];metrics['position_error_xy_m']=math.hypot(p.x/100-x,-p.y/100-y);metrics['yaw_error_deg']=_gg.angle_delta(float(rot.yaw),yaw);metrics['pitch_error_deg']=_gg.angle_delta(float(rot.pitch),pitch)
  floor=surface_z(p,force=True);metrics['ground_margin_m']=None if floor is None else (p.z-floor)/100
  # Pixel/angle checks are advisory. A roof or trees can obscure the target.
  # Trace to centre at approx eye elevation, record the first blocker without pretending it identifies the individual building.
  center_top=_gtrace(V(cx*100,-cy*100,15000),V(cx*100,-cy*100,-10000))
  if center_top:
   top=center_top['impact_point'].z;target=V(cx*100,-cy*100,max(p.z-80.,top-180.));block=_gtrace(p,target)
   if block:
    q=block['impact_point'];inside=_gg.inside((q.x/100,-q.y/100),row['outline']);metrics['target_trace']=dict(actor=_glabel(block),impact_inside_target_outline=inside,impact_distance_to_center_m=math.hypot(q.x/100-cx,-q.y/100-cy))
   else:metrics['target_trace']=dict(actor=None,impact_inside_target_outline=False)
   proj=WL.project_world_location_to_widget_position(pc,target,False);size=viewport()
   metrics['projected_target_normalized']=None if not proj else [float(proj.x)/size[0],float(proj.y)/size[1]]
  hard=(metrics['position_error_xy_m']<=.05 and metrics['yaw_error_deg']<=1. and metrics['pitch_error_deg']<=1. and metrics['ground_margin_m'] is not None and metrics['ground_margin_m']>=GROUND_MARGIN/100-.05 and not metrics['inside_footprint'] and metrics['edge_distance_m']>=GROUND_MARGIN/100.)
  advisory=metrics['target_yaw_error_deg']<=45. and metrics['maximum_vertex_yaw_error_deg']<=55.
  metrics['checks']='geometry_pass' if hard and advisory else 'review_required';metrics['hard_pose_ok']=hard;metrics['contour_angles_ok']=advisory
 else:
  floor=surface_z(p,force=True);metrics['ground_margin_m']=None if floor is None else (p.z-floor)/100
  metrics['checks']='overhead_derived';metrics['hard_pose_ok']=math.hypot(cx-camxyz[0],cy-camxyz[1])<=.05 and abs(float(rot.pitch)+89.)<=1. and floor is not None and metrics['ground_margin_m']>=GROUND_MARGIN/100+.2 and abs(camxyz[2]-row['derived_camera_m'][2])<=.05;metrics['target_trace']=None
 return metrics

def _gfiles():
 return {str(f): (f.stat().st_mtime_ns,f.stat().st_size) for f in _gshots.glob('ScreenShot*.png') if f.is_file()}

def _gstart(row):
 _gs['row']=row;row['render_review']='Снимок ещё не просмотрен человеком';row['frame']=None
 if row['kind']=='street':
  prev=pawn.get_actor_location();ok=house_action(1);j=state['house_index'];assert j==row['index'],(j,row['index'])
  if not ok:
   now=pawn.get_actor_location();row['blocked_position_preserved']=math.hypot(now.x-prev.x,now.y-prev.y)<5 and abs(now.z-prev.z)<5
   _gclose('skipped',state.get('house_block_reason','N/P: проверка земли/препятствия отклонила камеру; см. HOUSE_NAV_BLOCKED в логе'));return
 else:
  cx,cy=row['center'];poly=row['outline'];span=max(math.hypot(v[0]-cx,v[1]-cy) for v in poly)
  top=_gtrace(V(cx*100,-cy*100,15000),V(cx*100,-cy*100,-10000))
  if not top:_gclose('skipped','Спутниковый контур: поверхность не найдена');return
  row['center_surface_actor']=_glabel(top);z=top['impact_point'].z+max(4500.,min(11000.,span*440.));dst=V(cx*100,-cy*100,z)
  if not (-149300<=dst.x<=149300 and -149300<=dst.y<=149300 and -4400<=dst.z<=97000):_gclose('skipped','Спутниковая камера вне безопасной области');return
  coll=_ghit(SL.sphere_trace_single(world,V(dst.x,dst.y,dst.z+.5),V(dst.x,dst.y,dst.z-.5),max(25.,GROUND_MARGIN-5),u.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[pawn],u.DrawDebugTrace.NONE,False))
  if coll and coll.to_dict()['blocking_hit']:_gclose('skipped','Спутниковый ракурс: препятствие');return
  move.stop_movement_immediately();pawn.set_actor_location(dst,False,True);pc.set_control_rotation(u.Rotator(pitch=-89.,yaw=0.,roll=0.));state['ground_xy']=None;state['ground_age']=1.;state['speed']=0.;state['house_index']=-1;state['house_blocked']=False
  row['derived_camera_m']=[cx,cy,z/100.,0.,-89.]
 state['visible']=False;show(hud,False);state['expanded']=False;state['refresh']=True
 _gs.update(phase='settle',when=time.monotonic()+.7)

def gallery_step(dt):
 try:
  now=time.monotonic()
  if now<_gs['when']:return
  phase=_gs['phase']
  if phase in ('warmup','next'):
   if _gs['i']>=len(_gmanifest['records']):_gfinish();return
   if phase=='warmup':state['house_index']=-1
   _gstart(dict(_gmanifest['records'][_gs['i']]))
  elif phase=='settle':
   row=_gs['row'];row['checks']=_glookcheck(row)
   if not row['checks']['hard_pose_ok']:_gclose('skipped','Положение, направление или запас над землёй не прошли проверку');return
   _gs.update(phase='shot',before=_gfiles(),deadline=now+8.,when=now+.2)
   SL.execute_console_command(world,'Shot',pc)
  elif phase=='shot':
   files=_gfiles();changed={k:v for k,v in files.items() if _gs['before'].get(k)!=v}
   # Exact one new frame per request. Never assign a stale or ambiguous screenshot.
   if len(changed)==1:
    name,stat=next(iter(changed.items()))
    if name==_gs['candidate'] and stat==_gs['stat']:
     try:dim=_gg.png_dimensions(Path(name))
     except (AssertionError,ValueError,OSError):pass
     else:
      row=_gs['row'];dest=_goutput/f"house_{row['seq']:03d}.png";shutil.copyfile(name,dest);assert _gg.png_dimensions(dest)==dim
      row.update(frame=dest.name,screenshot_source=Path(name).name,screenshot_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),dimensions=dim);_gclose('captured');return
    _gs['candidate']=name;_gs['stat']=stat
   if now>=_gs['deadline']:_gclose('failed','Снимок не появился, неполный или неоднозначный');return
   _gs['when']=now+.2
 except Exception:
  _greport['runtime_error']=traceback.format_exc();u.log_error(_greport['runtime_error']);_gwrite();finish()
_gwrite();u.log('HOUSE_GALLERY_READY '+str(_goutput))
