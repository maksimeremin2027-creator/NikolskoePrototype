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
world=next(w for w in u.ObjectIterator(u.World) if 'Lvl_Nikolskoe_Flight10' in w.get_path_name() and G.get_player_pawn(w,0))
pc=G.get_player_controller(world,0)
pawn=G.get_player_pawn(world,0)
move=pawn.get_component_by_class(u.FloatingPawnMovement)
assert move
def xyz(x,y,z):return V(x*100,-y*100,z*100)
def fly_to(index):
 x,y,z,yaw,pitch=views[index]
 move.stop_movement_immediately()
 pawn.set_actor_location(xyz(x,y,z),False,True)
 pc.set_control_rotation(u.Rotator(pitch=pitch,yaw=yaw,roll=0))
 state['expanded']=False
 state['refresh']=True
views=[(60,-332,355,-90,-51),(43,-133,34,-55,-29),(721,46,74,-143,-30),(-184,10,35,-17,-15),(25,-325,99,-70,-33),(-202.64,238.55,-4.43,-157,-4),(-154,131.55,-5.45,-44,-4),(-149,101,25,-52,-32)]
# Street-level tour. Compass heading clockwise from north is UE yaw + 90.
tour=[views[5],(-202.64,238.55,-4.43,-105,-3),(-162.46,249.01,-5.7,-3,-4),(-74.33,272.5,-8.25,33,-4),(-74.33,272.5,-8.25,-49,-4),views[6],(-54.32,158.73,-7.75,-13,-4),(169.65,118.13,-9.98,-116,-3),(85.47,92.78,-8.95,95,-3),(85.47,92.78,-8.95,170,-4)]
views.extend(tour)
def district(x,y):
 if -240<x<55 and abs(y-291-.259*x)<36:return 'УЛ. ДРУЖБЫ'
 if -225<x<40 and abs(y-173-.259*x)<36:return 'УЛ. МОЛОДЁЖНАЯ'
 if -237<x<378 and abs(y-68-.30*x)<33:return 'ЦЕНТРАЛЬНАЯ УЛ.'
 if math.hypot(x-83,y+76)<72:return 'У ЦЕРКВИ'
 if math.hypot(x-577,y-158)<78:return 'МОСТ ЧЕРЕЗ УПУ'
 if math.hypot(x-76,y+195)<75:return 'У ПРУДА'
 return 'НИКОЛЬСКОЕ'
places=[(68,-79,20,'2   Церковь'),(577,158,-23,'3   Мост через Упу'),(-65,50,-2,'4   Центральная ул.'),(76,-195,-10,'5   Пруд')]
state=dict(stop=-1,expanded=False,visible=True,refresh=True,t=0,stage=0,viewport=None,speed=0)
keys={}
for name in 'One Two Three Four Five Six Seven Eight R M H LeftShift RightShift LeftAlt Escape'.split():
 k=u.Key();k.import_text(name);assert k.export_text()==name;keys[name]=k
def speed(fast,slow=False):
 v=6500 if fast else 300 if slow else 1950
 if state['speed']!=v:
  move.set_editor_property('max_speed',float(v))
  move.set_editor_property('acceleration',float(v*3.5))
  move.set_editor_property('deceleration',float(v*5))
  state['speed']=v
speed(False);fly_to(0)
fog=G.get_actor_of_class(world,u.ExponentialHeightFog).get_component_by_class(u.ExponentialHeightFogComponent)
fog.set_fog_height_falloff(.012)
fog.set_start_distance(69000)
fog.set_fog_density(.018)
SL.execute_console_command(world,'r.MotionBlurQuality 0',pc)
SL.execute_console_command(world,'r.DefaultFeature.AutoExposure.Bias 0',pc)
SL.execute_console_command(world,'t.MaxFPS 90',pc)
u.WidgetLibrary.set_input_mode_game_only(pc)
u.WidgetLibrary.set_focus_to_game_viewport()
ROOT='/Game/Nikolskoe/Flight10/'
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
 global S,W,H,markers,status,mini,pointer,chart,area,street
 canvas.clear_children()
 width,height=viewport();S=min(width/1280,height/720);W=width/S;H=height/S
 state['viewport']=(width,height);markers=[]
 big=state['expanded']
 if big:
  rect(0,0,W,H,rgba(.002,.011,.018,.76))
  x=W/2-478;y=H/2-294
  rect(x-6,y-6,967,600,ink)
  chart=(x,y,588)
  txt(x+620,y+36,340,50,'Никольское',31)
  txt(x+620,y+84,335,28,'СТРЕЛКА ПОКАЗЫВАЕТ, ГДЕ ВЫ',14,aqua)
  for j,name in enumerate(['Общий вид','Церковь Николая Чудотворца','Мост через Упу','Центральная улица','Пруд у церкви','Дружбы, начало улицы','Молодёжная, у поворота','Дворы с высоты']):
   yy=y+119+j*42
   rect(x+620,yy,31,31,amber);txt(x+620,yy+4,31,27,str(j+1),17,ink,True)
   txt(x+664,yy+4,292,35,name,16)
  txt(x+620,y+496,320,30,'R    10 ракурсов с улицы',16,cream)
  txt(x+620,y+530,278,28,'M    Закрыть карту',18,amber)
  status=txt(x+620,y+462,320,34,'',16,aqua)
 else:
  rect(24,22,288,64,ink);rect(24,22,4,64,amber)
  street=txt(40,27,262,32,'НИКОЛЬСКОЕ',21)
  status=txt(40,57,270,24,'',15,aqua)
  rect(24,H-236,212,212,ink);chart=(29,H-231,202)
  rect(24,H-265,212,29,ink);txt(34,H-261,186,25,'M    Карта              Сев. ↑',15,cream)
  rect(254,H-64,772,40,ink)
  txt(265,H-55,752,32,'WASD   Полёт       Мышь   Обзор       E / Q   Вверх / вниз       Shift   Быстрее       H   Скрыть',16,cream,True)
  rect(W-237,22,213,93,ink);txt(W-235,81,209,26,'R   Следующий ракурс',14,aqua,True);txt(W-235,28,209,27,'1   Общий вид',17,amber,True)
  txt(W-235,56,209,26,'6   Дружбы   /   7   Молодёжная',13,cream,True)
  for a,b,c,title in places:
   width=round(len(title)*8.6+28)
   markers.append((rect(0,0,width,31,ink),txt(0,0,width,30,'',16,amber,True),rect(0,0,3,13,amber),width))
 x,y,size=chart
 mini=new(u.Image,x,y,size,size)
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
 far=abs(x-100)>700 or abs(y)>700
 if area!=far:mini.set_brush_from_texture(tex[int(far)],False);area=far
 cx,span=(0,3000) if far else (100,1440)
 left,top,side=chart
 r=17 if state['expanded'] else 12
 place(pointer,left+(.5+(x-cx)/span)*side-r,top+(.5-y/span)*side-r,2*r,2*r)
 pointer.set_render_transform_angle(azimuth)
 occupied=[]
 for (back,label,stem,width),(a,b,c,title) in zip(markers,places):
  loc=WL.project_world_location_to_widget_position(pc,xyz(a,b,c),False)
  ok=False
  if loc and (z>14 or math.hypot(a-x,b-y)<110):
   px,py=loc.x/S,loc.y/S
   ok=width/2+8<px<W-width/2-8 and 65<py<H-76 and not (px<248+width/2 and py>H-275) and not (px<315+width/2 and py<133) and not (px>W-205-width/2 and py<110)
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
  for name,k in keys.items():
   if 'Shift' not in name and name!='LeftAlt' and pc.was_input_key_just_pressed(k):action(name)
  speed(pc.is_input_key_down(keys['LeftShift']) or pc.is_input_key_down(keys['RightShift']),pc.is_input_key_down(keys['LeftAlt']))
  pos=pawn.get_actor_location()
  if max(abs(pos.x),abs(pos.y))>149300 or pos.z>97000 or pos.z < -4400:
   pawn.set_actor_location(V(max(-149300,min(149300,pos.x)),max(-149300,min(149300,pos.y)),max(-4400,min(97000,pos.z))),False,True)
  if state['visible']:draw()
  if QA:qa_step(min(dt,.06))
 except Exception:
  u.log_error(traceback.format_exc());finish()
if QA:exec((Path(__file__).parent/'test_flight.py').read_text(encoding='utf-8-sig'))
u.log('FLIGHT10_READY '+pawn.get_class().get_name())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)







