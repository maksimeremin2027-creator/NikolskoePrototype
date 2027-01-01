from pathlib import Path
import unreal as u, math
base='Flight27' if 'Flight27?' in u.SystemLibrary.get_command_line() else 'Survey29'
here=Path(__file__).parent
__file__=str(here.parent/base/'fly.py')
exec(compile(Path(__file__).read_text(encoding="utf-8-sig"),__file__,'exec'),globals())
shots=[(-224.21,223.23,-4.55,-109.18,0),(-202.64,238.55,-4.43,-157,-4),(-226,222,21,-97,-54),(-231,230,-5.1,-110,-3),(-154,131.55,-5.45,-44,-4),(169.65,118.13,-9.98,-116,-3),(-124.89,259.85,-7.11,-104.6,0),(-19.466,288.015,-8.677,-104.8,0),(202.062,128.403,-12.4,-106.3,0),(-183.559,123.449,-5.148,-104.6,0),(-74.386,152.779,-7.208,-104.5,0),(-115.44,262.55,-7.4,-104.6,0)]
def review(dt):
 try:
  state['elapsed']=state.get('elapsed',0)+min(dt,.1)
  if state['elapsed']<.55:return
  state['elapsed']=0
  i=state.get('frame',0);state['frame']=i+1
  if i==0 and state["visible"]:action('H')
  if i==4*len(shots)+8:
   action('One')
   assert len(house_route)==26 and len(overhead_route)==23
   passed=sum(bool(house_action(1)) for _ in range(len(house_route)))
   u.log('SURVEY_ROUTE '+str(passed)+'/'+str(len(house_route)))
   action('B')
   tops=sum(bool(overhead_action(1)) for _ in range(len(overhead_route)))
   u.log('SURVEY_ABOVE '+str(tops)+'/'+str(len(overhead_route)))
   action('Six')
   action('H')
  if i==4*len(shots)+10:
   SL.execute_console_command(world,'Shot',pc)
  if i>=4*len(shots)+12: 
   u.unregister_slate_post_tick_callback(review_handle)
   SL.execute_console_command(world,'quit',pc);finish();return
  j=max(0,i-8)//4
  if i==0 or (i>=12 and i%4==0 and j<len(shots)):
   views.append(shots[j]);fly_to(len(views)-1)
   SL.execute_console_command(world,'fov '+('102.94' if j==0 else '90'),pc)
  if i>=11 and (i-11)%4==0 and j<len(shots):
   cm=G.get_player_camera_manager(world,0)
   u.log('SURVEY_FRAME '+str((j,cm.get_camera_location(),cm.get_camera_rotation(),cm.get_fov_angle())))
   SL.execute_console_command(world,'Shot',pc)
 except Exception:
  u.log_error(traceback.format_exc());SL.execute_console_command(world,'quit',pc)
review_handle=u.register_slate_post_tick_callback(review)
