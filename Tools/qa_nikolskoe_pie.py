"""PIE QA using Unreal internal action injection; no OS key presses or synthetic teleport."""
import json, os, math, time, traceback, unreal
from pathlib import Path
PROJECT=Path(unreal.Paths.project_dir()).resolve(); REPORT=PROJECT/'Saved'/'QA_nikolskoe_pie.json'
LEVEL='/Game/Nikolskoe/Maps/Lvl_Nikolskoe'
R={'success':False,'mode':'PIE DX11 offscreen','errors':[],'samples':[],'input_mode':None}
E=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
L=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
KEEP=unreal.EditorPythonScripting.set_keep_python_script_alive
started=time.monotonic();state={'initial':None,'t0':None,'maxspeed':0.,'last_sample':-1,'finishing':False,'finished_at':0,'throttle_peak':0.,'yaw_at_steer':None,'yaw_final_steer':None,'at_brake_speed':None,'landed':False,'shot_requested':False}
handle=None

def xyz(v):return [float(v.x),float(v.y),float(v.z)]
def yaw_diff(a,b):return abs((float(a)-float(b)+180)%360-180)
def save():REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text(json.dumps(R,indent=2,ensure_ascii=False),encoding='utf-8')
def fail(msg):raise RuntimeError(msg)

def end(success,error=None):
    if error:R['errors'].append(error)
    R['success']=bool(success);save();unreal.log('NIKOLSKOE_PIE_QA '+json.dumps(R));state['finishing']=True;state['finished_at']=time.monotonic()
    state.pop('subsystem',None)
    if L.is_in_play_in_editor():L.editor_request_end_play()

def verify_bridge(world,pawn):
    manifest=json.loads((PROJECT/'GeoSource'/'geometry_manifest.json').read_text(encoding='utf-8-sig'))
    bridges=manifest['bridge'];bridge=bridges[0] if isinstance(bridges,list) else bridges; p0,p1=bridge['ends_north_xy_m'];R['bridge_collision']=[]
    for t in (0.10,0.25,0.40,0.55,0.70,0.85,0.95):
        x=100*(p0[0]*(1-t)+p1[0]*t);y=-100*(p0[1]*(1-t)+p1[1]*t)
        for complex_trace in (False,True):
            h=unreal.SystemLibrary.line_trace_single(world,unreal.Vector(x,y,20000),unreal.Vector(x,y,-20000),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,complex_trace,[pawn],unreal.DrawDebugTrace.NONE,False)
            if isinstance(h,unreal.HitResult):
                f=h.to_dict();R['bridge_collision'].append({'t':t,'complex':complex_trace,'actor':f['hit_actor'].get_actor_label() if f['hit_actor'] else None,'z_cm':float(f['impact_point'].z),'blocking':bool(f['blocking_hit'])})
            else:R['bridge_collision'].append({'t':t,'complex':complex_trace,'blocking':False,'actor':None})
    R['bridge_all_hits']=all(x['blocking'] and 'Bridge_Deck' in (x['actor'] or '') for x in R['bridge_collision'])
    save()
def tick(dt):
    try:
        now=time.monotonic()
        if state['finishing']:
            if not L.is_in_play_in_editor() or now-state['finished_at']>8:
                unreal.unregister_slate_post_tick_callback(handle);KEEP(False)
            return
        if now-started>100:fail('PIE timeout before completion')
        world=E.get_game_world()
        if not world:return
        pawn=unreal.GameplayStatics.get_player_pawn(world,0)
        controller=unreal.GameplayStatics.get_player_controller(world,0)
        if not pawn or not controller:return
        if 'BP_VehicleAdvOffroadCar' not in pawn.get_class().get_name():fail('Expected Offroad pawn; actual '+pawn.get_class().get_name())
        mover=pawn.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
        if not mover:fail('No ChaosWheeledVehicleMovementComponent')
        if state['t0'] is None:
            state['t0']=float(unreal.GameplayStatics.get_time_seconds(world));R['map']=world.get_path_name();R['pawn']=pawn.get_class().get_name();R['controller']=controller.get_class().get_name()
            # Action injection follows the real Enhanced Input callbacks. If this API is unavailable,
            # direct Chaos inputs still exercise the physics only; note fallback explicitly.
            try:
                candidates=[]
                for local in unreal.ObjectIterator(unreal.LocalPlayer):
                    candidate=unreal.get_local_player_subsystem(local,unreal.EnhancedInputLocalPlayerSubsystem)
                    if candidate is not None:candidates.append(candidate)
                if len(candidates)!=1:raise RuntimeError('Expected exactly one local input subsystem, found '+str(len(candidates)))
                subsystem=candidates[0]
                if subsystem is None:raise RuntimeError('No EnhancedInputLocalPlayerSubsystem')
                subsystem.inject_input_vector_for_action(unreal.load_asset('/Game/VehicleTemplate/Input/Actions/IA_Throttle'),unreal.Vector(),[],[])
                state['subsystem']=subsystem
                R['input_mode']='enhanced_action_injection'
            except Exception as exc:R['input_mode']='direct_chaos_controls';R['input_fallback_reason']=str(exc)
        elapsed=float(unreal.GameplayStatics.get_time_seconds(world))-state['t0']; pos=pawn.get_actor_location();rot=pawn.get_actor_rotation();speed=float(mover.get_forward_speed());state['maxspeed']=max(state['maxspeed'],abs(speed))
        if not all(math.isfinite(x) for x in xyz(pos)+[speed]):fail('Nonfinite physics result')
        if elapsed<2:
            throttle,steer,brake=0,0,0
        else:
            if state['initial'] is None:
                state['initial']=xyz(pos);R['settled_position']=state['initial'];R['settled_yaw']=float(rot.yaw)
                wheels=int(mover.get_num_wheels());R['wheel_count']=wheels
                if wheels<4:fail('Expected four wheels')
                contacts=[]
                for i in range(wheels):
                    st=mover.get_wheel_state(i)
                    try:contacts.append(bool(st.to_tuple()[0]))
                    except Exception:contacts.append(str(st))
                R['settled_contacts']=contacts
                verify_bridge(world,pawn)
            if elapsed<5.5:
                throttle,steer,brake=.85,0,0
            elif elapsed<7:
                if state['yaw_at_steer'] is None:state['yaw_at_steer']=float(rot.yaw)
                throttle,steer,brake=.60,.33,0
            elif elapsed<9.5:
                if state['at_brake_speed'] is None:
                    state['at_brake_speed']=abs(speed);state['yaw_final_steer']=float(rot.yaw);R['steer_position']=xyz(pos)
                throttle,steer,brake=0,0,1.0
            else:
                mover.set_throttle_input(0.0);mover.set_brake_input(1.0)
                final=xyz(pos);p0=state['initial'];d=math.hypot(final[0]-p0[0],final[1]-p0[1]);dyaw=yaw_diff(state['yaw_at_steer'],state['yaw_final_steer'])
                R.update({'displacement_cm':d,'final_position':final,'peak_speed_kmh':state['maxspeed']*.036,'steering_delta_deg':dyaw,'before_brake_kmh':state['at_brake_speed']*.036,'final_speed_kmh':abs(speed)*.036,'duration_sim_s':elapsed,'duration_wall_s':now-started})
                # Must be physically displaced, attained realistic nonzero speed, yaw changed under steering, braking slows.
                movement_ok=d>800 and state['maxspeed']>300 and dyaw>2 and abs(speed)<max(100,state['at_brake_speed']*.65) and abs(final[2]-p0[2])<1800
                R['movement_ok']=movement_ok
                ok=movement_ok and R.get('bridge_all_hits',False)
                end(ok,None if ok else ('Bridge collision failed' if movement_ok else 'Movement/braking/steering/vertical thresholds failed'));return
        if os.environ.get('NIKOLSKOE_CAPTURE')=='1' and not state['shot_requested'] and 4.0 < elapsed < 5.2:
            unreal.SystemLibrary.execute_console_command(world,'HighResShot 1280x720',controller)
            state['shot_requested']=True
            R['screenshot_requested_sim_s']=elapsed
        if R['input_mode']=='enhanced_action_injection':
            sub=state['subsystem']
            for act,val in [('Throttle',throttle),('Steering',steer),('Brake',brake)]:sub.inject_input_vector_for_action(unreal.load_asset('/Game/VehicleTemplate/Input/Actions/IA_'+act),unreal.Vector(val,0,0),[],[])
        else:
            mover.set_throttle_input(float(throttle));mover.set_steering_input(float(steer));mover.set_brake_input(float(brake))
        if elapsed-state['last_sample']>.25:
            state['last_sample']=elapsed; R['samples'].append({'t':round(elapsed,3),'pos':xyz(pos),'speed_cm_s':speed,'yaw':float(rot.yaw),'throttle':throttle,'steer':steer,'brake':brake});save()
    except Exception:
        end(False,traceback.format_exc())

try:
    KEEP(True)
    if not L.load_level(LEVEL):fail('Cannot open geography map')
    # asset context maps verify actual keyboard bindings from UE5.9 DefaultKeyMappings.
    m=unreal.load_asset('/Game/VehicleTemplate/Input/IMC_Vehicle_Default');R['keys']=[]
    for entry in m.get_editor_property('default_key_mappings').get_editor_property('mappings'):
        try:key=str(unreal.KismetInputLibrary.key_get_display_name(entry.get_editor_property('key'),True))
        except Exception:key=str(entry.get_editor_property('key').export_text())
        R['keys'].append({'action':entry.get_editor_property('action').get_name(),'key':key})
    L.editor_request_begin_play();handle=unreal.register_slate_post_tick_callback(tick)
except Exception:
    R['errors'].append(traceback.format_exc());save();KEEP(False);raise