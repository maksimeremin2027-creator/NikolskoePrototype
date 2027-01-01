# Opt-in -FlightQA. No desktop input. Exercise native movement and the same actions as the number keys.
def qa_step(dt):
 state['t']+=dt
 t=state['t']
 steps=[(3,'shot'),(3.4,'M'),(4,'shot'),(4.5,'Two'),(5.5,'shot'),(6,'Three'),(7,'shot'),(7.5,'Four'),(8.5,'shot'),(9,'Five'),(10,'shot'),(10.5,'One'),(11,'H'),(11.4,'H'),(13,'done')]
 if 11.6<t<12.5:pawn.add_movement_input(V(0,-.8,.6),1,False)
 i=state['stage']
 if t<steps[i][0]:return
 op=steps[i][1]
 u.log('FLIGHT05_QA '+op+' '+str(pawn.get_actor_location()))
 state['stage']+=1
 if op=='shot':SL.execute_console_command(world,'Shot showui',pc)
 elif op=='done':
  loc=pawn.get_actor_location()
  assert loc.y<35700 and loc.z>36000 and state['visible']
  u.log('FLIGHT05_PASSED');finish()
 else:action(op)

