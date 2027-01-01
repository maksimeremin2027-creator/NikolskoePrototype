"""Nikolskoe UE 5.9 standalone flight. Native default pawn handles mouse and WASD."""
import unreal as u
import traceback,math
from pathlib import Path
V=u.Vector
P=u.Vector2D
G=u.GameplayStatics
WL=u.WidgetLayoutLibrary
SL=u.SystemLibrary
QA='-FlightQA' in SL.get_command_line()
GALLERY='-HouseGallery' in SL.get_command_line()
assert not (QA and GALLERY),'Choose either FlightQA or HouseGallery'
world=next(w for w in u.ObjectIterator(u.World) if 'Lvl_Nikolskoe_Survey33' in w.get_path_name() and G.get_player_pawn(w,0))
pc=G.get_player_controller(world,0)
pawn=G.get_player_pawn(world,0)
move=pawn.get_component_by_class(u.FloatingPawnMovement)
assert move
def xyz(x,y,z):return V(x*100,-y*100,z*100)
def fly_to(index):
 x,y,z,yaw,pitch=views[index]
 dst=xyz(x,y,z)
 if not safe_camera_destination(dst):u.log_warning('SURVEY_PRESET_BLOCKED '+str(index+1));return False
 move.stop_movement_immediately();previous=pawn.get_actor_location();pawn.set_actor_location(dst,False,True)
 actual=pawn.get_actor_location()
 if math.sqrt((actual.x-dst.x)**2+(actual.y-dst.y)**2+(actual.z-dst.z)**2)>5.:
  pawn.set_actor_location(previous,False,True);u.log_warning('SURVEY_PRESET_BLOCKED '+str(index+1)+' move rejected');return False
 state['reference_active']=None;ref_lens(False)
 state['ground_z']=None
 state['ground_xy']=None
 state['ground_age']=1.
 state['speed']=0.
 state['house_index']=-1
 state['house_blocked']=False
 state['route_mode']='street'
 state['overhead_index']=-1
 state['overhead_blocked']=False
 pc.set_control_rotation(u.Rotator(pitch=pitch,yaw=yaw,roll=0))
 state['expanded']=False
 state['refresh']=True
 return True
views=[(60,-332,355,-90,-51),(43,-133,34,-55,-29),(721,46,74,-143,-30),(-184,10,35,-17,-15),(25,-325,99,-70,-33),(-202.64,238.55,-4.43,-157,-4),(-154,131.55,-5.45,-44,-4),(-149,101,25,-52,-32)]
# Street-level tour. Compass heading clockwise from north is UE yaw + 90.
tour=[views[5],(-202.64,238.55,-4.43,-105,-3),(-162.46,249.01,-5.7,-3,-4),(-74.33,272.5,-8.25,33,-4),(-74.33,272.5,-8.25,-49,-4),views[6],(-54.32,158.73,-7.75,-13,-4),(169.65,118.13,-9.98,-116,-3),(85.47,92.78,-8.95,95,-3),(85.47,92.78,-8.95,170,-4)]
ref_pose=(-224.21,223.23,-4.55,-109.18,0)
views[5]=ref_pose
tour[0]=ref_pose
tour.extend([(-124.89,259.85,-7.11,-104.6,0),(-19.466,288.015,-8.677,-104.8,0),(202.062,128.403,-12.4,-106.3,0),(-202.64,238.55,-4.43,-157,-4)])
views.extend(tour)
def reference_nominal_fov(focal,width,height):
 # Empirical game projection scale, not a calibrated physical lens.
 if focal is None or focal is False:return 90.
 if not (.30<=focal<=.42 and width>0 and height>0):return 90.
 return math.degrees(2*math.atan((2/3)*height/(focal*width)))
def ref_lens(focal):
 dim=WL.get_viewport_size(world)
 SL.execute_console_command(world,'fov '+str(round(reference_nominal_fov(focal,dim.x,dim.y),3)),pc)
def district(x,y):
 if -240<x<55 and abs(y-291-.259*x)<36:return 'УЛ. ДРУЖБЫ'
 if -225<x<40 and abs(y-173-.259*x)<36:return 'УЛ. МОЛОДЁЖНАЯ'
 if -245<x<378 and abs(y-68-.30*x)<33:return 'ЦЕНТРАЛЬНАЯ УЛ.'
 if math.hypot(x-83,y+76)<72:return 'У ЦЕРКВИ'
 if math.hypot(x-577,y-158)<78:return 'МОСТ ЧЕРЕЗ УПУ'
 if math.hypot(x-76,y+195)<75:return 'У ПРУДА'
 return 'НИКОЛЬСКОЕ'
places=[(68,-79,20,'2   Церковь'),(577,158,-23,'3   Мост через Упу'),(-65,50,-2,'4   Центральная ул.'),(76,-195,-10,'5   Пруд')]
state=dict(stop=-1,expanded=False,visible=True,refresh=True,t=0,stage=0,viewport=None,speed=0.,
 ground_z=None,ground_xy=None,ground_age=1.,mode='ПОЛЁТ',agl=None,qa_motion=None)
# DefaultPawn already binds its native movement; these keys select the speed
# profile only (never add a second input). Navigation keys stay separate.
keys={}
NAV_KEYS='One Two Three Four Five Six Seven Eight Nine R M H N P B J K Escape'.split()
MOVE_KEYS='LeftShift RightShift LeftAlt Q E SpaceBar LeftControl RightControl MouseScrollUp MouseScrollDown'.split()
for name in NAV_KEYS+MOVE_KEYS:
 k=u.Key();k.import_text(name);assert k.export_text()==name;keys[name]=k

# All distances/speeds below use Unreal centimetres. The trace returns real
# collision surfaces (road, roof, bridge or terrain) rather than the DEM.
GROUND_MARGIN=55.0
sphere=pawn.get_component_by_class(u.SphereComponent)
if sphere:
 try:GROUND_MARGIN=max(GROUND_MARGIN,float(sphere.get_scaled_sphere_radius())+10.)
 except Exception:pass

def speed_target(agl,fast=False,slow=False,up=False,down=False):
 """Adaptive target in cm/s; Alt always wins, even with Shift held."""
 if slow:
  return 340.
 if down:
  if agl is None:return 1400.  # conservative when the trace misses
  limit=27000. if fast else 21000.
  # Braking curve, with the reserved camera clearance removed. The actual
  # mover deceleration below exceeds this modeled deceleration.
  distance=max(0.,agl-GROUND_MARGIN)
  safe=math.sqrt(2.*9500.*distance)
  return max(260.,min(limit,safe))
 if up:return 24000. if fast else 17500.
 ground=0. if agl is None else max(0.,agl)
 return min(18500. if fast else 10500.,(4200. if fast else 1500.)+ground*.27)

def smooth_speed(current,target,dt,down=False):
 """Limit speed changes without allowing descent's ceiling to lag."""
 if current<=0:return target
 amount=(36000. if target>current else 42000.)*max(0.,min(.1,dt))
 v=current+max(-amount,min(amount,target-current))
 # The ceiling is an anti-tunneling guard, not an interpolation target.
 return min(v,target) if down else v

def surface_z(pos,dt=0.,force=False):
 state['ground_age']+=max(0.,dt)
 last=state['ground_xy']
 # Cache only stationary rays; flying at altitude does not need a new ray
 # for every tiny position change. Always refresh while descending near ground.
 if not force and last is not None and state['ground_age']<.10 and math.hypot(pos.x-last[0],pos.y-last[1])<120.:
  return state['ground_z']
 state['ground_xy']=(pos.x,pos.y);state['ground_age']=0.
 trace=SL.line_trace_single(world,V(pos.x,pos.y,max(12000.,pos.z+600.)),V(pos.x,pos.y,-10000.),
  u.TraceTypeQuery.ECC_VISIBILITY,True,[pawn],u.DrawDebugTrace.NONE,False)
 hit=trace if isinstance(trace,u.HitResult) else next((i for i in trace if isinstance(i,u.HitResult)),None) if isinstance(trace,(tuple,list)) else None
 if hit is None:state['ground_z']=None
 else:
  fields=hit.to_dict()
  state['ground_z']=float(fields['impact_point'].z) if fields['blocking_hit'] else None
 return state['ground_z']

def wheel_distance(agl,fast=False,slow=False):
 """One notch, cm: precise nearby, fast in the sky. Alt wins over Shift."""
 if slow:return 120.
 ground=0. if agl is None else max(0.,agl)
 return min(8000. if fast else 5000.,(400. if fast else 180.)+ground*(.22 if fast else .14))

def wheel_dolly(direction,fast=False,slow=False):
 """Move physically along the current camera axis; do not modify FOV or heading.
 Use a swept pawn relocation only for the wheel action, never another continuous mover.
 Unknown trace data fails closed. Native WASD/Q/E remains authoritative otherwise.
 """
 if not direction:return 0.
 pos=pawn.get_actor_location()
 floor=surface_z(pos,force=True)
 if floor is None:return 0.
 agl=max(0.,pos.z-floor)
 d=wheel_distance(agl,fast,slow)
 rot=pc.get_control_rotation()
 yaw,pitch=math.radians(rot.yaw),math.radians(rot.pitch)
 sign=1. if direction>0 else -1.
 fx,fy,fz=math.cos(pitch)*math.cos(yaw)*sign,math.cos(pitch)*math.sin(yaw)*sign,math.sin(pitch)*sign
 # Keep the direction straight rather than bending it against map bounds.
 for a,f,lo,hi in ((pos.x,fx,-149300.,149300.),(pos.y,fy,-149300.,149300.),(pos.z,fz,-4400.,97000.)):
  if f>1e-8:d=min(d,(hi-a)/f)
  elif f<-1e-8:d=min(d,(lo-a)/f)
 if fz<-1e-8:d=min(d,max(0.,agl-GROUND_MARGIN)/(-fz))
 if d<5.:return 0.
 dst=V(pos.x+fx*d,pos.y+fy*d,pos.z+fz*d)
 # A full-path sphere sweep catches walls/roofs even at the largest wheel step.
 trace=SL.sphere_trace_single(world,pos,dst,GROUND_MARGIN,
  u.TraceTypeQuery.ECC_VISIBILITY,True,[pawn],u.DrawDebugTrace.NONE,False)
 hit=trace if isinstance(trace,u.HitResult) else next((i for i in trace if isinstance(i,u.HitResult)),None) if isinstance(trace,(tuple,list)) else None
 clear=(trace is None or trace is False or (hit is not None and not hit.to_dict()['blocking_hit']) or (isinstance(trace,(tuple,list)) and hit is None and False in trace))
 if not clear:
  if hit is None:return 0.
  fields=hit.to_dict()
  if fields.get('start_penetrating',False):return 0.
  center=fields.get('location')
  if center is None:return 0.
  d=min(d,(center.x-pos.x)*fx+(center.y-pos.y)*fy+(center.z-pos.z)*fz-10.)
  if d<5.:return 0.
  dst=V(pos.x+fx*d,pos.y+fy*d,pos.z+fz*d)
 target_floor=surface_z(dst,force=True)
 # Never jump up over a roof or down through a hill to satisfy this guard.
 if target_floor is None or dst.z-target_floor<GROUND_MARGIN-.5:
  state['ground_xy']=None
  return 0.
 move.stop_movement_immediately()
 pawn.set_actor_location(dst,True,False)
 actual=pawn.get_actor_location()
 actual_floor=surface_z(actual,force=True)
 if actual_floor is None or actual.z-actual_floor<GROUND_MARGIN-1.:
  pawn.set_actor_location(pos,False,True)
  move.stop_movement_immediately();state['ground_xy']=None
  return 0.
 state['speed']=0.;state['agl']=max(0.,actual.z-actual_floor)
 return math.sqrt((actual.x-pos.x)**2+(actual.y-pos.y)**2+(actual.z-pos.z)**2)

# Source-reference inspection separate from ordinary flight and existing R/N/P/J route.
REFERENCE_POSES=(
 ('D1','user-view',-224.21,223.23,-7.133046,-109.18,0.,.3229),
 ('D2_C','zQFXMUupeDpC7eztl9j8bw',-221.81643432512394,225.89536751684804,-7.119177740289862,-120.,0.,.34555598751915273),
 ('D2_A','ArdQGMA4TyoOfjjwHXgovw',-202.638541461749,238.55085078227054,-7.126048746224504,-135.3,0.,.35652),
 ('D2_B','HlpTqeu0qlguGK5Qo0eV5Q',-188.04552735710902,242.6023863217683,-7.33777878875959,-168.,0.,None),
 ('D8_A','a_saFR17IKVE5Ytf6GI8hw',-115.41449799929202,262.4371015188883,-9.810848847607508,-104.7,0.,None),
 ('D8_B','n9kzvxXIdWCOSnBsTcwy6Q',-134.16010229387328,257.33929031706003,-9.253364844244558,-15.,0.,None))
def reference_clear(trace):
 hit=trace if isinstance(trace,u.HitResult) else next((i for i in trace if isinstance(i,u.HitResult)),None) if isinstance(trace,(tuple,list)) else None
 return (trace is None or trace is False or (hit is not None and not hit.to_dict()['blocking_hit']) or (isinstance(trace,(tuple,list)) and hit is None and False in trace))
def safe_camera_destination(dst,known_floor=None):
 if not (-149300.<=dst.x<=149300. and -149300.<=dst.y<=149300. and -4400.<=dst.z<=97000.):return False
 floor=surface_z(dst,force=True) if known_floor is None else known_floor
 state['ground_xy']=None;state['ground_z']=None;state['ground_age']=1.
 if floor is None or dst.z-floor<GROUND_MARGIN:return False
 radius=max(25.,GROUND_MARGIN-5.)
 tr=SL.sphere_trace_single(world,V(dst.x,dst.y,dst.z+.5),V(dst.x,dst.y,dst.z-.5),radius,
  u.TraceTypeQuery.ECC_VISIBILITY,True,[pawn],u.DrawDebugTrace.NONE,False)
 return reference_clear(tr)
def reference_action():
 j=(state.get('reference_index',-1)+1)%len(REFERENCE_POSES)
 label,pano,x,y,expected_floor,yaw,pitch,focal=REFERENCE_POSES[j]
 state['reference_index']=j # permit the next explicit K if a station is blocked
 probe=xyz(x,y,expected_floor+2.6);floor=surface_z(probe,force=True)
 state['ground_xy']=None;state['ground_z']=None;state['ground_age']=1.
 if floor is None or abs(floor/100.-expected_floor)>1.:
  u.log_warning('SURVEY_REFERENCE_BLOCKED '+label+' actual floor mismatch');return False
 dst=V(probe.x,probe.y,floor+260.)
 if not safe_camera_destination(dst,floor):u.log_warning('SURVEY_REFERENCE_BLOCKED '+label+' destination');return False
 move.stop_movement_immediately();previous=pawn.get_actor_location();pawn.set_actor_location(dst,False,True);actual=pawn.get_actor_location()
 if math.sqrt((actual.x-dst.x)**2+(actual.y-dst.y)**2+(actual.z-dst.z)**2)>5.:
  pawn.set_actor_location(previous,False,True);u.log_warning('SURVEY_REFERENCE_BLOCKED '+label+' move rejected');return False
 pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=pitch,roll=0));ref_lens(focal)
 state.update(reference_active=(actual.x,actual.y,actual.z,yaw,pitch),speed=0.,expanded=False,refresh=True)
 state['house_index']=-1;state['overhead_index']=-1;state['route_mode']='street';state['house_blocked']=False;state['overhead_blocked']=False
 u.log('SURVEY_REFERENCE_OK '+str(dict(label=label,pano=pano,pose_m=[actual.x/100.,-actual.y/100.,actual.z/100.,yaw,pitch],floor_m=floor/100.,normalized_focal_estimate=focal)))
 return True
def reference_leave_if_moved():
 p=state.get('reference_active')
 if p is None:return False
 loc=pawn.get_actor_location();rot=pc.get_control_rotation()
 angle=lambda a,b:abs((a-b+180.)%360.-180.)
 if math.sqrt((loc.x-p[0])**2+(loc.y-p[1])**2+(loc.z-p[2])**2)>5. or angle(rot.yaw,p[3])>.15 or angle(rot.pitch,p[4])>.15:
  state['reference_active']=None;ref_lens(False);return True
 return False

def speed(fast,slow=False,up=False,down=False,dt=.016):
 pos=pawn.get_actor_location()
 floor=surface_z(pos,dt,down and (state['agl'] is None or state['agl']<2500.))
 agl=None if floor is None else max(0.,pos.z-floor)
 state['agl']=agl
 target=speed_target(agl,fast,slow,up,down)
 v=smooth_speed(state['speed'],target,dt,down)
 # Changes smaller than 0.12 m/s can accumulate, avoiding needless property writes.
 if state['speed']<=0. or abs(state['speed']-v)>=12.:
  move.set_editor_property('max_speed',float(v))
  move.set_editor_property('acceleration',float(max(2500.,min(42000.,v*4.2))))
  move.set_editor_property('deceleration',float(max(10000.,min(56000.,v*5.))))
  state['speed']=v
 state['mode']='ТОЧНО' if slow else 'СПУСК' if down else 'ПОДЪЁМ' if up else 'ПОЛЁТ'
 if fast and not slow:state['mode']+=' • ТУРБО'
 return floor

def protect_position(floor,down=False):
 pos=pawn.get_actor_location()
 x=max(-149300.,min(149300.,pos.x));y=max(-149300.,min(149300.,pos.y))
 z=max(-4400.,min(97000.,pos.z))
 # A swept DefaultPawn normally stops at its collision sphere. This extra
 # guard catches low-FPS/high-speed descent through the world or road.
 # Read-only views/teleports (1–8/R) are not moved unless actively descending.
 if down and floor is not None:z=max(z,floor+GROUND_MARGIN)
 if (x,y,z)!=(pos.x,pos.y,pos.z):
  pawn.set_actor_location(V(x,y,z),False,True)
  move.stop_movement_immediately()
  # Cached height must correspond to the newly clamped coordinates.
  state['ground_xy']=None
  if floor is not None:state['agl']=max(0.,z-floor)

# Optional route data must exist in this exact candidate. Missing/corrupt does not break flight.
state['house_index']=-1;state['house_blocked']=False
house_route=[]
try:
 import importlib.util
 _root=Path(__file__).resolve().parents[2]
 _nav=Path(__file__).with_name('house_navigation.py')
 _spec=importlib.util.spec_from_file_location('nikolskoe_house_nav',_nav)
 _module=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_module)
 house_route=_module.load_route(_root/'GeoSource'/Path(__file__).parent.name/'house_index.json')
except Exception as exc:u.log_warning('HOUSE_ROUTE_UNAVAILABLE '+str(exc))
def house_action(delta):
 if not house_route:return False
 j=_module.next_index(state['house_index'],delta,len(house_route));row=house_route[j]
 state['house_index']=j;state['house_blocked']=True;state['house_block_reason']='Неизвестная причина'
 x,y,z,yaw,pitch=row['camera'];pos=xyz(x,y,z)
 # Query actual collision surface. Never use DEM height, never teleport below roof/road.
 floor=surface_z(pos,force=True);zz=_module.destination_z(pos.z,floor,GROUND_MARGIN)
 # Invalidate cache because the trace was made at another position.
 state['ground_xy']=None;state['ground_z']=None;state['ground_age']=1.
 if zz is None:
  state['house_block_reason']='Перепад земли / нет поверхности'
  u.log_warning('HOUSE_NAV_BLOCKED '+str(j+1)+' ground mismatch');return False
 dst=V(pos.x,pos.y,zz)
 # Sweep a slightly enlarged sphere across the stationary target, for lateral walls/trees.
 radius=max(25.,GROUND_MARGIN-5.)
 check_trace=SL.sphere_trace_single(world,V(dst.x,dst.y,dst.z+.5),V(dst.x,dst.y,dst.z-.5),radius,
  u.TraceTypeQuery.ECC_VISIBILITY,True,[pawn],u.DrawDebugTrace.NONE,False)
 hit=check_trace if isinstance(check_trace,u.HitResult) else next((i for i in check_trace if isinstance(i,u.HitResult)),None) if isinstance(check_trace,(tuple,list)) else None
 # UE 5.9 returns None when no collision (older bindings may expose tuple/bool).
 clear=(check_trace is None or check_trace is False or (hit is not None and not hit.to_dict()['blocking_hit']) or (isinstance(check_trace,(tuple,list)) and hit is None and False in check_trace))
 if not clear:
  state['house_block_reason']='Препятствие в пределах камеры'
  u.log_warning('HOUSE_NAV_BLOCKED '+str(j+1)+' collision');return False
 move.stop_movement_immediately()
 previous=pawn.get_actor_location()
 pawn.set_actor_location(dst,False,True)
 actual=pawn.get_actor_location()
 if math.sqrt((actual.x-dst.x)**2+(actual.y-dst.y)**2+(actual.z-dst.z)**2)>5.:
  pawn.set_actor_location(previous,False,True)
  state['house_block_reason']='Unreal отклонил позицию'
  u.log_warning('HOUSE_NAV_BLOCKED '+str(j+1)+' move rejected');return False
 pc.set_control_rotation(u.Rotator(pitch=pitch,yaw=yaw,roll=0))
 state['speed']=0.;state['expanded']=False;state['refresh']=True;state['house_blocked']=False;state['house_block_reason']=''
 u.log('HOUSE_NAV_OK '+str(j+1)+' '+str(pawn.get_actor_location()))
 return True
# Second route uses only source-backed satellite views that passed actual gallery QA.
# It is independent of historical street cameras, R, and gallery capture.
overhead_route=[];state['route_mode']='street';state['overhead_index']=-1;state['overhead_blocked']=False
try:
 _nav_o=Path(__file__).with_name('overhead_navigation.py')
 _spec_o=importlib.util.spec_from_file_location('nikolskoe_overhead_nav',_nav_o)
 _module_o=importlib.util.module_from_spec(_spec_o);_spec_o.loader.exec_module(_module_o)
 overhead_route=_module_o.load_overhead(Path(__file__).with_name('overhead_route.json'))
except Exception as exc:u.log_warning('OVERHEAD_ROUTE_UNAVAILABLE '+str(exc))
def overhead_action(delta):
 if not overhead_route:return False
 j=_module_o.next_index(state['overhead_index'],delta,len(overhead_route));row=overhead_route[j]
 state['overhead_index']=j;state['overhead_blocked']=True
 x,y=row['center'];probe=xyz(x,y,100.)
 floor=surface_z(probe,force=True);zz=_module_o.overhead_z(floor,row['clearance_m'],GROUND_MARGIN)
 # Never use the old absolute altitude if terrain changed; actual collision floor is authoritative.
 state['ground_xy']=None;state['ground_z']=None;state['ground_age']=1.
 if zz is None or not (-149300.<=probe.x<=149300. and -149300.<=probe.y<=149300.):
  u.log_warning('OVERHEAD_NAV_BLOCKED '+str(j+1)+' ground / bounds');return False
 dst=V(probe.x,probe.y,zz);radius=max(25.,GROUND_MARGIN-5.)
 check_trace=SL.sphere_trace_single(world,V(dst.x,dst.y,dst.z+.5),V(dst.x,dst.y,dst.z-.5),radius,
  u.TraceTypeQuery.ECC_VISIBILITY,True,[pawn],u.DrawDebugTrace.NONE,False)
 hit=check_trace if isinstance(check_trace,u.HitResult) else next((i for i in check_trace if isinstance(i,u.HitResult)),None) if isinstance(check_trace,(tuple,list)) else None
 clear=(check_trace is None or check_trace is False or (hit is not None and not hit.to_dict()['blocking_hit']) or (isinstance(check_trace,(tuple,list)) and hit is None and False in check_trace))
 if not clear:u.log_warning('OVERHEAD_NAV_BLOCKED '+str(j+1)+' collision');return False
 move.stop_movement_immediately();previous=pawn.get_actor_location();pawn.set_actor_location(dst,False,True);actual=pawn.get_actor_location()
 if math.sqrt((actual.x-dst.x)**2+(actual.y-dst.y)**2+(actual.z-dst.z)**2)>5.:
  pawn.set_actor_location(previous,False,True);u.log_warning('OVERHEAD_NAV_BLOCKED '+str(j+1)+' move rejected');return False
 pc.set_control_rotation(u.Rotator(pitch=-89.,yaw=0.,roll=0.))
 state['speed']=0.;state['expanded']=False;state['refresh']=True;state['overhead_blocked']=False
 u.log('OVERHEAD_NAV_OK '+str(j+1)+' '+str(pawn.get_actor_location()))
 return True
# Nearest view is an explicit J action, not an automatic change to N/P order.
# Camera slots are source coordinates; no new points or guessed addresses.
def route_xy(row,overhead=False):
 p=row['center'] if overhead else row['camera'];return (float(p[0]),float(p[1]))
def nearest_index(rows,x,y,yaw,overhead=False):
 if not rows:return None
 distances=[math.hypot(route_xy(row,overhead)[0]-x,route_xy(row,overhead)[1]-y) for row in rows]
 dmin=min(distances)
 # Same/near-identical street camera coordinates can face opposite directions.
 tied=[i for i,d in enumerate(distances) if d-dmin<=.10]
 return min(tied,key=lambda i:(0. if overhead else abs((float(rows[i]['camera'][3])-yaw+180.)%360.-180.),i))
def current_route():
 overhead=state['route_mode']=='overhead';rows=overhead_route if overhead else house_route
 j=state['overhead_index' if overhead else 'house_index'];blocked=state['overhead_blocked' if overhead else 'house_blocked']
 return overhead,rows,j,blocked
def nearest_action():
 overhead,rows,_,_=current_route()
 if not rows:return False
 pos=pawn.get_actor_location();yaw=pc.get_control_rotation().yaw
 j=nearest_index(rows,pos.x/100.,-pos.y/100.,float(yaw),overhead)
 if j is None:return False
 # Dispatch through the existing safe move; don't bypass ground or sphere collision.
 # Setter prepares the predecessor because existing actions advance by one.
 state['overhead_index' if overhead else 'house_index']=(j-1)%len(rows)
 return overhead_action(1) if overhead else house_action(1)
def route_source_text(overhead,rows,j,blocked,x,y):
 label='Спутник ≈ · фасад не сверён' if overhead else 'Панорама · сентябрь 2013'
 if j>=0 and rows and j<len(rows):
  a,b=route_xy(rows[j],overhead);dist=round(math.hypot(a-x,b-y));return label+(' · пропущено' if blocked else f' · {dist} м')
 return label+(' · J ближ. точка' if rows else ' · нет данных')
def map_point(x,y,cx,span):
 return (.5+(x-cx)/span,.5-y/span)
fly_to(0);speed(False)
fog=G.get_actor_of_class(world,u.ExponentialHeightFog).get_component_by_class(u.ExponentialHeightFogComponent)
fog.set_fog_height_falloff(.012)
fog.set_start_distance(14500)
fog.set_fog_density(.012)
fog.set_fog_max_opacity(.112)
SL.execute_console_command(world,'r.MotionBlurQuality 0',pc)
SL.execute_console_command(world,'r.DefaultFeature.AutoExposure.Bias 0',pc)
SL.execute_console_command(world,'t.MaxFPS 90' if QA or GALLERY else 't.MaxFPS 60',pc)
u.WidgetLibrary.set_input_mode_game_only(pc)
u.WidgetLibrary.set_focus_to_game_viewport()
ROOT='/Game/Nikolskoe/Flight27/'
hud=u.get_default_object(u.WidgetLibrary).call_method('Create',(world,u.load_class(None,'/Game/Nikolskoe/Flight/WBP_Overview.WBP_Overview_C'),pc))
hud.add_to_viewport(10)
canvas=next(a for a in u.ObjectIterator(u.CanvasPanel) if a.get_path_name().startswith(hud.get_path_name()+'.'))
def show(w,on=True):w.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE if on else u.SlateVisibility.COLLAPSED)
def viewport():
 dim=WL.get_viewport_size(world);scale=WL.get_viewport_scale(world)
 return dim.x/scale,dim.y/scale
def rgba(r,g,b,a=1):return u.LinearColor(r,g,b,a)
ink=rgba(.006,.016,.024,.91);cream=rgba(.97,.98,.90);amber=rgba(1,.68,.18);aqua=rgba(.31,.91,.85)
def place(item,x,y,w,h):
 item.slot.set_position(P(x*S,y*S));item.slot.set_size(P(w*S,h*S))
def new(kind,x,y,w,h):
 item=kind(outer=hud);canvas.add_child_to_canvas(item);place(item,x,y,w,h)
 return item
def rect(x,y,w,h,c):
 item=new(u.Image,x,y,w,h);item.set_color_and_opacity(c)
 return item
def txt(x,y,w,h,string,size,color=cream,center=False):
 a=new(u.TextBlock,x,y,w,h)
 a.set_text(string);f=a.get_editor_property('font');f.set_editor_property('size',round(size*S*.76,1))
 a.set_font(f);a.set_color_and_opacity(u.SlateColor(specified_color=color))
 if center:a.set_editor_property('justification',u.TextJustify.CENTER)
 return a
tex=[u.load_asset(ROOT+n) for n in ('T_Centre','T_Area')]
arrow=u.load_asset(ROOT+'T_Pointer')
def build():
 global S,W,H,markers,status,flight_status,house_status,house_source,mini,route_marker,pointer,chart,area,street
 canvas.clear_children()
 width,height=viewport();S=min(width/1280,height/720);W=width/S;H=height/S
 state['viewport']=(width,height);markers=[]
 big=state['expanded']
 if big:
  rect(0,0,W,H,rgba(.002,.011,.018,.76))
  x=W/2-478;y=H/2-294
  rect(x-6,y-6,967,600,ink)
  chart=(x,y,588)
  txt(x+620,y+25,340,44,'Никольское',29)
  txt(x+620,y+73,335,25,'Карта · янтарная метка: ракурс',13,aqua)
  for j,name in enumerate(['Общий вид','Церковь Николая Чудотворца','Мост через Упу','Центральная улица','Пруд у церкви','Дружбы, начало улицы','Молодёжная, у поворота','Дворы с высоты']):
   yy=y+102+j*32
   rect(x+620,yy,28,28,amber);txt(x+620,yy+3,28,25,str(j+1),15,ink,True)
   txt(x+659,yy+4,295,26,name,14)
  status=txt(x+620,y+369,320,23,'',15,aqua)
  flight_status=txt(x+620,y+393,320,24,'',14,cream)
  house_status=txt(x+620,y+418,326,22,'',13,aqua)
  house_source=txt(x+620,y+441,326,21,'',12,cream)
  txt(x+620,y+466,326,22,'N/P Дома · B Улица/сверху',13,amber)
  txt(x+620,y+490,326,22,'J Ближайшая · R Ракурсы · 1–9 Места',13,cream)
  txt(x+620,y+514,326,22,'WASD полёт • E/Q вверх/вниз • мышь взгляд',12,cream)
  txt(x+620,y+538,326,22,'Колесо ближе/дальше • Shift турбо • Alt точно',12,cream)
  txt(x+620,y+562,326,24,'M Карта · H Фото · Esc Выход',14,aqua)
 else:
  rect(24,22,335,140,ink);rect(24,22,4,140,amber)
  street=txt(40,27,305,32,'НИКОЛЬСКОЕ',21)
  status=txt(40,57,305,24,'',15,aqua)
  flight_status=txt(40,82,305,24,'',14,cream)
  house_status=txt(40,107,305,24,'',12,aqua)
  house_source=txt(40,131,305,22,'',12,cream)
  rect(24,H-236,212,212,ink);chart=(29,H-231,202)
  rect(24,H-265,212,29,ink);txt(34,H-261,186,25,'M    Карта              Сев. ↑',15,cream)
  rect(254,H-76,772,52,ink)
  txt(264,H-71,752,25,'WASD полёт • Мышь взгляд • E/Q вверх/вниз • Колесо ближе/дальше',15,cream,True)
  txt(264,H-47,752,21,'Shift Турбо · Alt Точно · H Фото · M Карта · Esc Выход',14,aqua,True)
  rect(W-237,22,213,144,ink);txt(W-235,81,209,26,'R   Следующий ракурс',14,aqua,True);txt(W-235,28,209,27,'1   Общий вид',17,amber,True)
  txt(W-235,56,209,26,'6 Дружбы  7 Молод.  9 Центр',13,cream,True)
  txt(W-235,108,209,24,'N/P · B Улица/сверху',13,aqua,True)
  txt(W-235,132,209,24,'J \u0431\u043b\u0438\u0436\u043d\u0438\u0439 \u00b7 K \u044d\u0442\u0430\u043b\u043e\u043d',13,amber,True)
  for a,b,c,title in places:
   width=round(len(title)*8.6+28)
   markers.append((rect(0,0,width,31,ink),txt(0,0,width,30,'',16,amber,True),rect(0,0,3,13,amber),width))
 x,y,size=chart
 mini=new(u.Image,x,y,size,size)
 route_marker=rect(0,0,17,17,amber);show(route_marker,False)
 area=None
 pointer=new(u.Image,0,0,22,22);pointer.set_brush_from_texture(arrow,False)
 state['refresh']=False
def draw():
 global area
 if min(viewport())<=0:return
 if state['refresh'] or viewport()!=state['viewport']:build()
 pos=pawn.get_actor_location();x,y,z=pos.x/100,-pos.y/100,pos.z/100
 if not state['expanded']:
  label=district(x,y) if z<80 else 'НИКОЛЬСКОЕ'
  if label!=str(street.get_text()):street.set_text(label)
 azimuth=(pc.get_control_rotation().yaw+90)%360
 head=['С','СВ','В','ЮВ','Ю','ЮЗ','З','СЗ'][int((azimuth+22.5)//45)%8]
 dist=math.hypot(x-83,y+76)
 val=f'{head}   {round(azimuth)%360:03d}°     До церкви  {round(dist)} м'
 if val!=str(status.get_text()):status.set_text(val)
 agl=state['agl']
 vel=pawn.get_velocity()
 actual=round(math.sqrt(vel.x**2+vel.y**2+vel.z**2)/100.)
 agl_text='—' if agl is None else str(round(agl/100.))
 val=f'{state["mode"]}   {actual} м/с   •   Высота {agl_text} м'
 if val!=str(flight_status.get_text()):flight_status.set_text(val)
 if state['route_mode']=='overhead':
  j=state['overhead_index'];label=_module_o.overhead_label(overhead_route[j],j,len(overhead_route),state['overhead_blocked']) if j>=0 and overhead_route else ('Сверху ≈ · '+str(len(overhead_route))+' объектов' if overhead_route else 'Сверху · маршрут недоступен')
 else:
  j=state['house_index'];label='Улица · '+(_module.route_label(house_route[j],j,len(house_route),state['house_blocked']) if j>=0 and house_route else (str(len(house_route))+' объектов' if house_route else 'маршрут недоступен'))
 if label!=str(house_status.get_text()):house_status.set_text(label)
 overhead,rows,j,blocked=current_route();source=route_source_text(overhead,rows,j,blocked,x,y)
 if source!=str(house_source.get_text()):house_source.set_text(source)
 far=abs(x-100)>700 or abs(y)>700
 if area!=far:mini.set_brush_from_texture(tex[int(far)],False);area=far
 cx,span=(0,3000) if far else (100,1440)
 left,top,side=chart
 # Only the selected route view gets a marker, never clutter all 49 points.
 target=route_xy(rows[j],overhead) if rows and 0<=j<len(rows) else None
 if target is not None:
  mx,my=map_point(*target,cx,span)
  d=24 if state['expanded'] else 13
  margin=(d/2+2)/side
  valid=margin<=mx<=1-margin and margin<=my<=1-margin
 else:valid=False
 show(route_marker,valid)
 if valid:
  place(route_marker,left+mx*side-d/2,top+my*side-d/2,d,d)
  route_marker.set_color_and_opacity(rgba(.95,.35,.28,.90) if blocked else amber)
 r=17 if state['expanded'] else 12
 place(pointer,left+(.5+(x-cx)/span)*side-r,top+(.5-y/span)*side-r,2*r,2*r)
 pointer.set_render_transform_angle(azimuth)
 occupied=[]
 for (back,label,stem,width),(a,b,c,title) in zip(markers,places):
  loc=WL.project_world_location_to_widget_position(pc,xyz(a,b,c),False)
  ok=False
  if loc and (z>14 or math.hypot(a-x,b-y)<110):
   px,py=loc.x/S,loc.y/S
   ok=width/2+8<px<W-width/2-8 and 65<py<H-76 and not (px<248+width/2 and py>H-275) and not (px<362+width/2 and py<175) and not (px>W-205-width/2 and py<175)
   ok=ok and not any(abs(ox-px)<(width+ow)/2+4 and abs(oy-py)<48 for ox,oy,ow in occupied)
  for e in [back,label,stem]:show(e,ok)
  if ok:
   occupied.append((px,py,width))
   if str(label.get_text())!=title:label.set_text(title)
   place(back,px-width/2,py-45,width,31);place(label,px-width/2,py-40,width,30);place(stem,px-1.5,py-14,3,14)
def action(name):
 if name=='Escape':SL.execute_console_command(world,'quit',pc);return
 if name=='H':state['visible']=not state['visible']
 else:
  state['visible']=True
  if name=='M':state['expanded']=not state['expanded'];state['refresh']=True
  elif name=='B':
   state['route_mode']='overhead' if state['route_mode']=='street' else 'street';state['refresh']=True
  elif name=='Six':
   state['stop']=0;state['reference_index']=-1
   if not reference_action():fly_to(5)
  elif name=='Nine' and house_route:
   state['reference_active']=None;ref_lens(False);state['route_mode']='street'
   state['house_index']=next(i for i,row in enumerate(house_route) if row['street']=='Центральная')-1
   house_action(1)
  elif name=='K':reference_action()
  elif name=='J':state['reference_active']=None;ref_lens(False);nearest_action()
  elif name in ('N','P'):
   state['reference_active']=None;ref_lens(False)
   if state['route_mode']=='overhead':overhead_action(1 if name=='N' else -1)
   else:house_action(1 if name=='N' else -1)
  elif name=='R':
   state['stop']=(state['stop']+1)%len(tour)
   fly_to(8+state['stop'])
  else:
   state['stop']={'Six':0,'Seven':5}.get(name,-1)
   fly_to(['One','Two','Three','Four','Five','Six','Seven','Eight'].index(name))
 show(hud,state['visible'])
def finish():
 u.unregister_slate_post_tick_callback(handle)
 u.EditorPythonScripting.set_keep_python_script_alive(False)
def tick(dt):
 try:
  if not SL.is_valid(pc):finish();return
  for name in NAV_KEYS:
   if pc.was_input_key_just_pressed(keys[name]):action(name)
  fast=pc.is_input_key_down(keys['LeftShift']) or pc.is_input_key_down(keys['RightShift'])
  slow=pc.is_input_key_down(keys['LeftAlt'])
  up=pc.is_input_key_down(keys['E']) or pc.is_input_key_down(keys['SpaceBar'])
  down=pc.is_input_key_down(keys['Q']) or pc.is_input_key_down(keys['LeftControl']) or pc.is_input_key_down(keys['RightControl'])
  # A wheel action is a one-shot swept dolly, only outside the expanded map.
  # Navigation wins on the same frame; hide-HUD photo mode still permits the wheel.
  if not state['expanded'] and not any(pc.was_input_key_just_pressed(keys[n]) for n in NAV_KEYS):
   wheel=int(pc.was_input_key_just_pressed(keys['MouseScrollUp']))-int(pc.was_input_key_just_pressed(keys['MouseScrollDown']))
   if wheel:wheel_dolly(wheel,fast,slow)
  vel=pawn.get_velocity()
  if QA:
   up=up or state.get('qa_motion')=='up'
   down=down or state.get('qa_motion')=='down'
  # Native movement may also descend when flying forward with the camera
  # tilted down. Apply the same braking/height protection in that case.
  descending=down or (vel.z < -50. and not up)
  floor=speed(fast,slow,up and not down,descending,dt)
  protect_position(floor,descending)
  reference_leave_if_moved()
  if state['visible']:draw()
  if QA:
   if state['t']>=7. and dt>0. and dt<3.:state.setdefault('qa_frame_ms',[]).append(dt*1000.)
   qa_step(min(dt,.06))
  elif GALLERY:gallery_step(min(dt,.06))
 except Exception:
  u.log_error(traceback.format_exc());finish()
if QA:exec((Path(__file__).parent/'test_flight.py').read_text(encoding='utf-8-sig'))
if GALLERY:exec((Path(__file__).resolve().parent/'house_gallery_runtime.py').read_text(encoding='utf-8-sig'))
if not QA and not GALLERY and '-SurveyReview' not in SL.get_command_line():
 action('Six')
u.log('SURVEY33_READY '+pawn.get_class().get_name())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)







