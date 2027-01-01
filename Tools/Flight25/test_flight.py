# --check launches a standalone scene, dispatches normal navigation actions, then native movement.
def qa_step(dt):
 state['t']+=dt
 t=state['t']
 steps=[(7,'shot'),(7.5,'M'),(8,'shot'),(8.5,'Two'),(9.5,'shot'),(10,'Three'),(10.6,'Four'),(11.6,'shot'),(12,'Five'),(12.7,'Six'),(13.4,'H'),(14,'shot'),(14.55,'Seven'),(14.7,'H'),(15.6,'shot'),(16.1,'Eight'),(16.3,'H'),(17.2,'shot'),(17.8,'One')]+[(18+i*.9+lag,op) for i in range(len(tour)) for lag,op in [(0,'R'),(.48,'shot')]]+[(27.2,'One'),(29.6,'native_done'),(30.0,'One'),(30.2,'descent_start'),(37.8,'descent_done'),(38.0,'ascent_start'),(39.8,'ascent_done'),(40.0,'One'),(41.0,'sky_0'),(41.5,'shot'),(42.0,'sky_90'),(42.5,'shot'),(43.0,'sky_180'),(43.5,'shot'),(44.0,'sky_270'),(44.5,'shot'),(45.0,'sky_up'),(45.5,'shot'),(46.0,'house_cycle'),(47.0,'shot'),(47.5,'P'),(48.0,'shot'),(48.5,'Three'),(49.5,'shot'),(50.,'bridge_close'),(50.7,'shot'),(51.2,'bridge_water'),(52.0,'shot'),(53.,'shot'),(53.5,'Five'),(54.5,'shot'),(55.,'One'),(56.0,'overhead_cycle'),(56.7,'shot'),(57.2,'P'),(57.7,'shot'),(58.2,'B'),(58.7,'N'),(59.3,'shot'),(60.,'One'),(60.5,'nearest_street'),(61.0,'shot'),(61.5,'M'),(62.0,'shot'),(62.4,'M'),(62.8,'B'),(63.3,'nearest_overhead'),(63.9,'shot'),(64.4,'One'),(65.0,'church_nw_full'),(65.8,'shot'),(66.3,'church_north_detail'),(67.1,'shot'),(67.6,'church_east_apse'),(68.4,'shot'),(68.9,'snap_house_001'),(69.7,'shot'),(70.2,'snap_house_013'),(71.0,'shot'),(71.5,'snap_house_026'),(72.3,'shot'),(72.8,'One'),(74.0,'wheel_dolly'),(75.0,'done')]
 if 27.9<t<29.1:pawn.add_movement_input(V(0,-.8,.6),1,False)
 if state.get('qa_motion')=='down':
  pawn.add_movement_input(V(0,0,-1),1,False)
  loc=pawn.get_actor_location();floor=state['ground_z']
  assert floor is not None,'No actual collision surface during descent'
  clearance=loc.z-floor
  state['qa_min_clearance']=min(state.get('qa_min_clearance',1e9),clearance)
  state['qa_peak_down']=max(state.get('qa_peak_down',0.),abs(pawn.get_velocity().z))
  assert clearance>=GROUND_MARGIN-15.,'Descent went below reserved clearance'
 elif state.get('qa_motion')=='up':pawn.add_movement_input(V(0,0,1),1,False)
 i=state['stage']
 if t<steps[i][0]:return
 op=steps[i][1]
 u.log('FLIGHT25_QA '+op+' '+str(pawn.get_actor_location()))
 state['stage']+=1
 if i==0:
  total=sum(c.get_instance_count() for c in u.ObjectIterator(u.InstancedStaticMeshComponent) if c.get_world()==world)
  u.log('FLIGHT25_INSTANCES '+str(total))
  state['instances']=total
 if op=='shot':SL.execute_console_command(world,'Shot showui',pc)
 elif op.startswith('sky_'):
  pitch=77.0 if op=='sky_up' else 2.0
  yaw=0.0 if op=='sky_up' else float(op.split('_')[1])
  pc.set_control_rotation(u.Rotator(pitch=pitch,yaw=yaw,roll=0))
  rot=pc.get_control_rotation()
  assert abs((rot.yaw-yaw+180)%360-180)<.15 and abs((rot.pitch-pitch+180)%360-180)<.15
 elif op=='house_cycle':
  assert len(house_route)==26,('House route length',len(house_route))
  state['house_index']=-1;results=[]
  for _ in range(len(house_route)):
   action('N');j=state['house_index']
   results.append(dict(index=j+1,street=house_route[j]['street'],safe=not state['house_blocked']))
  assert [d['index'] for d in results]==list(range(1,27)),results
  action('N');assert state['house_index']==0,'N wrap'
  action('P');assert state['house_index']==25,'P wrap'
  u.log('FLIGHT25_HOUSE_NAV_QA '+str(results))
  assert any(r['safe'] for r in results),'No safe house navigation destinations'
 elif op in ('bridge_close','bridge_water'):
  # Historical mapped midpoint (not a modern bridge survey). Verify actual shared deck
  # remains the collision floor and camera can be safely placed above it.
  dst=V(57700.,-15783.,0.)
  floor=surface_z(dst,force=True);assert floor is not None,'No bridge collision'
  move.stop_movement_immediately();dst.z=floor+(180. if op=='bridge_close' else 500.)
  pawn.set_actor_location(dst,False,True);state['ground_xy']=None;state['ground_age']=1.
  assert abs(pawn.get_actor_location().z-dst.z)<5.
  pc.set_control_rotation(u.Rotator(yaw=(-156.4 if op=='bridge_close' else -66.4),pitch=(-3. if op=='bridge_close' else -18.),roll=0.))
  u.log('FLIGHT25_BRIDGE_QA '+str(dict(op=op,deck_cm=floor,clearance_cm=dst.z-floor)))
 elif op=='overhead_cycle':
  assert len(overhead_route)==23,('Overhead route length',len(overhead_route))
  assert state['route_mode']=='street';action('B');assert state['route_mode']=='overhead'
  results=[]
  for _ in range(len(overhead_route)):
   action('N');j=state['overhead_index'];results.append(dict(index=j+1,safe=not state['overhead_blocked']))
  assert [d['index'] for d in results]==list(range(1,24)),results
  action('N');assert state['overhead_index']==0,'overhead N wrap'
  action('P');assert state['overhead_index']==22,'overhead P wrap'
  u.log('FLIGHT25_OVERHEAD_NAV_QA '+str(results))
  assert all(r['safe'] for r in results),'Some overhead cameras blocked'
 elif op in ('nearest_street','nearest_overhead'):
  overhead=op=='nearest_overhead';rows=overhead_route if overhead else house_route;assert state['route_mode']==('overhead' if overhead else 'street')
  pos=pawn.get_actor_location();yaw=pc.get_control_rotation().yaw;expected=nearest_index(rows,pos.x/100.,-pos.y/100.,float(yaw),overhead);assert expected is not None
  action('J');idx=state['overhead_index' if overhead else 'house_index'];blocked=state['overhead_blocked' if overhead else 'house_blocked'];assert idx==expected and not blocked
  u.log('FLIGHT25_NEAREST_QA '+str(dict(route=state['route_mode'],index=idx+1,expected=expected+1,safe=not blocked)))
 elif op in ('church_nw_full','church_north_detail','church_east_apse'):
  # Three historical-photo comparison poses; QA-only, not new runtime navigation points.
  church_poses={'church_nw_full': [52.057, -55.175, -8.506, 36.57, 13.247], 'church_north_detail': [73.418, -54.347, -8.979, 45.349, 12.739], 'church_east_apse': [111.796, -64.984, -9.355, 151.051, 14.989]}
  x,y,z,yaw,pitch=church_poses[op];pos=xyz(x,y,z);floor=surface_z(pos,force=True);assert floor is not None
  dst=V(pos.x,pos.y,floor+240.);assert abs(dst.z-pos.z)<100.,'Church pose differs from historical comparison terrain estimate'
  check_trace=SL.sphere_trace_single(world,V(dst.x,dst.y,dst.z+.5),V(dst.x,dst.y,dst.z-.5),max(25.,GROUND_MARGIN-5.),u.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[pawn],u.DrawDebugTrace.NONE,False)
  hit=check_trace if isinstance(check_trace,u.HitResult) else next((i for i in check_trace if isinstance(i,u.HitResult)),None) if isinstance(check_trace,(tuple,list)) else None
  clear=(check_trace is None or check_trace is False or (hit is not None and not hit.to_dict()['blocking_hit']) or (isinstance(check_trace,(tuple,list)) and hit is None and False in check_trace));assert clear,'Church comparison camera collision'
  move.stop_movement_immediately();pawn.set_actor_location(dst,False,True);actual=pawn.get_actor_location();assert math.sqrt((actual.x-dst.x)**2+(actual.y-dst.y)**2+(actual.z-dst.z)**2)<5.
  pc.set_control_rotation(u.Rotator(pitch=pitch,yaw=yaw,roll=0));state['ground_xy']=None;state['ground_age']=1.;state['speed']=0.;state['refresh']=True
  if state['visible']:action('H')
  u.log('FLIGHT25_CHURCH_QA '+str(dict(op=op,pose=[actual.x/100.,-actual.y/100.,actual.z/100.,yaw,pitch],ground_margin_cm=actual.z-floor,visible=state['visible'],safe=True)))
 elif op in ('snap_house_001','snap_house_013','snap_house_026'):
  # Historical panorama snapped coordinates, source heading and level pitch, QA-only.
  # #013 is intentionally partial rather than recentered. No production N/P route edits.
  snapped_poses={'snap_house_001': [-202.639, 238.551, -4.746, -135.3, 0.0], 'snap_house_013': [-19.466, 288.015, -8.9, -104.8, 0.0], 'snap_house_026': [0.17, 173.459, -8.799, -18.6, 0.0]}
  x,y,z,yaw,pitch=snapped_poses[op];pos=xyz(x,y,z);floor=surface_z(pos,force=True);assert floor is not None
  dst=V(pos.x,pos.y,floor+260.);assert abs(dst.z-pos.z)<100.,'Source snap differs from estimated terrain clearance'
  check_trace=SL.sphere_trace_single(world,V(dst.x,dst.y,dst.z+.5),V(dst.x,dst.y,dst.z-.5),max(25.,GROUND_MARGIN-5.),u.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[pawn],u.DrawDebugTrace.NONE,False)
  hit=check_trace if isinstance(check_trace,u.HitResult) else next((i for i in check_trace if isinstance(i,u.HitResult)),None) if isinstance(check_trace,(tuple,list)) else None
  clear=(check_trace is None or check_trace is False or (hit is not None and not hit.to_dict()['blocking_hit']) or (isinstance(check_trace,(tuple,list)) and hit is None and False in check_trace));assert clear,'Source snap camera collision'
  move.stop_movement_immediately();pawn.set_actor_location(dst,False,True);actual=pawn.get_actor_location();assert math.sqrt((actual.x-dst.x)**2+(actual.y-dst.y)**2+(actual.z-dst.z)**2)<5.
  pc.set_control_rotation(u.Rotator(pitch=pitch,yaw=yaw,roll=0));state['ground_xy']=None;state['ground_age']=1.;state['speed']=0.;state['refresh']=True
  if state['visible']:action('H')
  u.log('FLIGHT25_SOURCE_SNAP_QA '+str(dict(op=op,pose=[actual.x/100.,-actual.y/100.,actual.z/100.,yaw,pitch],ground_margin_cm=actual.z-floor,visible=state['visible'],safe=True,framing='partial' if op=='snap_house_013' else 'source heading retained')))
 elif op=='native_done':
  loc=pawn.get_actor_location()
  assert loc.y<32500 and loc.z>36000 and state['visible']
 elif op=='descent_start':
  move.stop_movement_immediately();state['qa_motion']='down'
  state['qa_descent_z']=pawn.get_actor_location().z
  state['qa_min_clearance']=1e9;state['qa_peak_down']=0.
 elif op=='descent_done':
  state['qa_motion']=None;move.stop_movement_immediately()
  loc=pawn.get_actor_location();floor=surface_z(loc,force=True)
  assert floor is not None
  traveled=state['qa_descent_z']-loc.z
  assert traveled>=28000.,'Expected at least 280 m free descent in 7.6 sim seconds'
  assert GROUND_MARGIN-15. <= loc.z-floor <= 450.,'Expected controlled landing near ground'
  assert state['qa_peak_down']>=7000.,'Fast vertical free-flight did not reach 70 m/s'
  u.log('FLIGHT25_DESCENT_QA '+str(dict(traveled_m=traveled/100.,peak_m_s=state['qa_peak_down']/100.,clearance_m=(loc.z-floor)/100.,min_clearance_m=state['qa_min_clearance']/100.)))
 elif op=='ascent_start':
  state['qa_motion']='up';state['qa_ascent_z']=pawn.get_actor_location().z
 elif op=='ascent_done':
  state['qa_motion']=None;move.stop_movement_immediately()
  traveled=pawn.get_actor_location().z-state['qa_ascent_z']
  assert traveled>=6500.,'Expected at least 65 m climb in 1.8 sim seconds'
  u.log('FLIGHT25_ASCENT_QA '+str(dict(traveled_m=traveled/100.)))
 elif op=='wheel_dolly':
  action('One')
  start=pawn.get_actor_location();rotation=pc.get_control_rotation()
  a=wheel_dolly(1,False,False)
  near=pawn.get_actor_location()
  b=wheel_dolly(-1,False,False)
  back=pawn.get_actor_location()
  assert a>1200. and b>1200.,(a,b)
  assert (near.x-start.x)*(back.x-near.x)+(near.y-start.y)*(back.y-near.y)+(near.z-start.z)*(back.z-near.z)<0.,'Wheel reverse direction'
  r=pc.get_control_rotation();assert abs(r.yaw-rotation.yaw)<.01 and abs(r.pitch-rotation.pitch)<.01,'Wheel changed camera angle'
  action('One');pc.set_control_rotation(u.Rotator(yaw=0.,pitch=-89.,roll=0.))
  for _ in range(45):wheel_dolly(1,True,False)
  p=pawn.get_actor_location();floor=surface_z(p,force=True);assert floor is not None
  assert GROUND_MARGIN-1.<=p.z-floor<700.,'Wheel descent floor guard/near ground'
  assert wheel_dolly(-1,False,True)>50.,'Wheel retreat near ground'
  u.log('FLIGHT25_WHEEL_QA '+str(dict(approach_m=a/100.,retreat_m=b/100.,floor_clearance_m=(p.z-floor)/100.,heading_preserved=True)))
  action('One')
 elif op=='done':
  assert state['visible']
  assert state['instances']>=7900
  frames=sorted(state.get('qa_frame_ms',[]))
  assert frames
  u.log('FLIGHT25_OFFSCREEN_FRAME_QA '+str(dict(count=len(frames),mean_fps=1000.*len(frames)/sum(frames),p95_ms=frames[int(.95*(len(frames)-1))],worst_ms=frames[-1],over50ms=sum(t>50 for t in frames))))
  u.log('FLIGHT25_PASSED');finish()
 else:
  action(op)
  if op=='R':
   x,y,z,*_=tour[state['stop']]
   loc=pawn.get_actor_location()
   assert abs(loc.x/100-x)+abs(loc.y/100+y)+abs(loc.z/100-z)<.15


