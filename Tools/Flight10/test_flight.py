# --check launches a standalone scene, dispatches normal navigation actions, then native movement.
def qa_step(dt):
 state['t']+=dt
 t=state['t']
 steps=[(7,'shot'),(7.5,'M'),(8,'shot'),(8.5,'Two'),(9.5,'shot'),(10,'Three'),(10.6,'Four'),(11.6,'shot'),(12,'Five'),(12.7,'Six'),(13.4,'H'),(14,'shot'),(14.55,'Seven'),(14.7,'H'),(15.6,'shot'),(16.1,'Eight'),(16.3,'H'),(17.2,'shot'),(17.8,'One')]+[(18+i*.9+lag,op) for i in range(len(tour)) for lag,op in [(0,'R'),(.48,'shot')]]+[(27.2,'One'),(29.6,'done')]
 if 27.9<t<29.1:pawn.add_movement_input(V(0,-.8,.6),1,False)
 i=state['stage']
 if t<steps[i][0]:return
 op=steps[i][1]
 u.log('FLIGHT10_QA '+op+' '+str(pawn.get_actor_location()))
 state['stage']+=1
 if i==0:
  total=sum(c.get_instance_count() for c in u.ObjectIterator(u.InstancedStaticMeshComponent) if c.get_world()==world)
  u.log('FLIGHT10_INSTANCES '+str(total))
  state['instances']=total
 if op=='shot':SL.execute_console_command(world,'Shot showui',pc)
 elif op=='done':
  loc=pawn.get_actor_location()
  assert loc.y<32500 and loc.z>36000 and state['visible']
  assert state['instances']>=7900
  u.log('FLIGHT10_PASSED');finish()
 else:
  action(op)
  if op=='R':
   x,y,z,*_=tour[state['stop']]
   loc=pawn.get_actor_location()
   assert abs(loc.x/100-x)+abs(loc.y/100+y)+abs(loc.z/100-z)<.15


