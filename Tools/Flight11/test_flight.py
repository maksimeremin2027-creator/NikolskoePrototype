# --check launches a standalone scene, dispatches normal navigation actions, then native movement.
def qa_step(dt):
 state['t']+=dt
 t=state['t']
 steps=[(7,'shot'),(7.5,'M'),(8,'shot'),(8.5,'Two'),(9.5,'shot'),(10,'Three'),(10.6,'Four'),(11.6,'shot'),(12,'Five'),(12.7,'Six'),(13.4,'H'),(14,'shot'),(14.55,'Seven'),(14.7,'H'),(15.6,'shot'),(16.1,'Eight'),(16.3,'H'),(17.2,'shot'),(17.8,'One')]+[(18+i*.9+lag,op) for i in range(len(tour)) for lag,op in [(0,'R'),(.48,'shot')]]+[(27.2,'One'),(29.6,'native_done'),(30.0,'One'),(30.2,'descent_start'),(37.8,'descent_done'),(38.0,'ascent_start'),(39.8,'ascent_done'),(40.0,'One'),(41.0,'done')]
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
 u.log('FLIGHT11_QA '+op+' '+str(pawn.get_actor_location()))
 state['stage']+=1
 if i==0:
  total=sum(c.get_instance_count() for c in u.ObjectIterator(u.InstancedStaticMeshComponent) if c.get_world()==world)
  u.log('FLIGHT11_INSTANCES '+str(total))
  state['instances']=total
 if op=='shot':SL.execute_console_command(world,'Shot showui',pc)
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
  u.log('FLIGHT11_DESCENT_QA '+str(dict(traveled_m=traveled/100.,peak_m_s=state['qa_peak_down']/100.,clearance_m=(loc.z-floor)/100.,min_clearance_m=state['qa_min_clearance']/100.)))
 elif op=='ascent_start':
  state['qa_motion']='up';state['qa_ascent_z']=pawn.get_actor_location().z
 elif op=='ascent_done':
  state['qa_motion']=None;move.stop_movement_immediately()
  traveled=pawn.get_actor_location().z-state['qa_ascent_z']
  assert traveled>=6500.,'Expected at least 65 m climb in 1.8 sim seconds'
  u.log('FLIGHT11_ASCENT_QA '+str(dict(traveled_m=traveled/100.)))
 elif op=='done':
  assert state['visible']
  assert state['instances']>=7900
  u.log('FLIGHT11_PASSED');finish()
 else:
  action(op)
  if op=='R':
   x,y,z,*_=tour[state['stop']]
   loc=pawn.get_actor_location()
   assert abs(loc.x/100-x)+abs(loc.y/100+y)+abs(loc.z/100-z)<.15


