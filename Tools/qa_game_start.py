import json, traceback, time, unreal
from pathlib import Path
R={'success':False,'mode':'Standalone -game DX11 offscreen'}
try:
    worlds=[w for w in unreal.ObjectIterator(unreal.World) if 'Lvl_Nikolskoe' in w.get_path_name() and 'UEDPIE' not in w.get_path_name()]
    for w in worlds:
        pawn=unreal.GameplayStatics.get_player_pawn(w,0)
        controller=unreal.GameplayStatics.get_player_controller(w,0)
        if pawn and controller:
            R.update({'world':w.get_path_name(),'pawn':pawn.get_class().get_name(),'controller':controller.get_class().get_name(),'position':str(pawn.get_actor_location())})
            R['success']='BP_VehicleAdvOffroadCar' in R['pawn'];break
    if not R['success']:R['world_candidates']=[w.get_path_name() for w in worlds]
except Exception:R['error']=traceback.format_exc()
(Path(unreal.Paths.project_saved_dir())/'QA_game_start.json').write_text(json.dumps(R,indent=2),encoding='utf-8')
unreal.log('NIKOLSKOE_STANDALONE_QA '+json.dumps(R))
if not R['success']:raise RuntimeError('No valid possessed Offroad pawn in standalone map')