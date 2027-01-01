from pathlib import Path
import unreal as u, math
base='Flight27' if 'Flight27?' in u.SystemLibrary.get_command_line() else 'Survey29'
here=Path(__file__).parent
__file__=str(here.parent/base/'fly.py')
exec(compile(Path(__file__).read_text(encoding="utf-8-sig"),__file__,'exec'),globals())
def optical(dt):
 try:
  i=state.get('opt',0);state['opt']=i+1
  if i==4:fog.set_fog_max_opacity(.11)
  if i in (155,230,305):SL.execute_console_command(world,'Shot',pc)
  if i==162:fog.set_fog_max_opacity(.43)
  if i==240:fog.set_fog_max_opacity(.0)
  if i>=309:
   u.unregister_slate_post_tick_callback(oh);SL.execute_console_command(world,'quit',pc);finish()
 except Exception:
  u.log_error(traceback.format_exc());SL.execute_console_command(world,'quit',pc)
oh=u.register_slate_post_tick_callback(optical)
