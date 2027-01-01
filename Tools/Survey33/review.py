from pathlib import Path
import unreal as u, math
base='Survey31' if 'Survey31?' in u.SystemLibrary.get_command_line() else 'Survey33'
here=Path(__file__).parent
__file__=str(here.parent/base/'fly.py')
exec(compile(Path(__file__).read_text(encoding="utf-8-sig"),__file__,'exec'),globals())
import json
shots=json.loads((Path(__file__).parent.parent/'Survey33/checks.json').read_bytes())
def review(dt):
 try:
  state['elapsed']=state.get('elapsed',0)+min(dt,.1)
  if state['elapsed']<.24:return
  state['elapsed']=0
  i=state.get('frame',0);state['frame']=i+1
  if i==0 and state["visible"]:action('H')
  if i==4*len(shots)+8:
   action('One')
   assert len(house_route)>=26 and len(overhead_route)==23
   passed=sum(bool(house_action(1)) for _ in range(len(house_route)))
   u.log('SURVEY_ROUTE '+str(passed)+'/'+str(len(house_route)))
   action('B')
   tops=sum(bool(overhead_action(1)) for _ in range(len(overhead_route)))
   u.log('SURVEY_ABOVE '+str(tops)+'/'+str(len(overhead_route)))
   if len(house_route)>26:
    action('Nine')
    assert state['house_index']==26 and not state['house_blocked']
    for _ in REFERENCE_POSES:assert reference_action()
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
