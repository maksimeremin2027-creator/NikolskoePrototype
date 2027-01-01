"""Preserve original anchors with detailed plant meshes. Named groups are
visual estimates from the northern approach study in ReviewSurvey32."""
import sys,math,random
from pathlib import Path
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'Survey29'))
from vegetation import ground_sampler
def apply(actors):
 import unreal as u
 base=Path(u.Paths.project_dir()).resolve()/'GeoSource/Flight27'
 west,east=[ground_sampler(base,q) for q in ['01','11']]
 def ground(x,y):return (west if x<0 else east)(x,y)
 rng=random.Random(27442745)
 by={a.get_actor_label().removeprefix('Flight27_'):a for a in actors}
 plans=defaultdict(list)
 bush='LargeShrubs_bush_leafy_a';hazel='LargeShrubs_hazel'
 apple='Foliage_apple_near_9';birch='Tevy_silver_birch_high_1'
 def put(key,x,y,w,h,z=None):
  if z is None:z=ground(x,y)
  plans[key].append((x,y,z-.045,rng.uniform(0,360),w,h))
 removed=cleared=0
 for k,a in by.items():
  replace=k.startswith('Tree10_')
  if not replace and not k.startswith(('LargeShrubs_','Foliage_','Tevy_','RealPlants_')):continue
  comp=a.get_component_by_class(u.InstancedStaticMeshComponent)
  if not comp:continue
  remove=[]
  for i in range(comp.get_instance_count()):
   t=comp.get_instance_transform(i,True);p=t.translation
   x,y,z=p.x*.01,-p.y*.01,p.z*.01
   if not (-355<x<458 and -130<y<355):continue
   v=.276*(x-100.3)-.961*(y-118.71)
   h=.961*(x-100.3)+.276*(y-118.71)
   if (-1.6<v<2.6 and abs(h)<2.5) or (1.3<v<16 and abs(h)<1.64) or (99<x<101.4 and 110<y<111.6):
    remove.append(i);cleared+=1;continue
   if not replace:continue
   remove.append(i)
   typ=int(k[-2:]);height=t.scale3d.z
   w=t.scale3d.x*[.46,.46,.59,.65,.82,.87,1.34,1.78][typ]
   if typ<=3:key=birch
   elif typ<=5:key=apple
   elif height>1.91:key=hazel
   else:key=bush
   if y>0:z=ground(x,y)
   put(key,x,y,w*rng.uniform(.91,1.09),height*rng.uniform(.9,1.04),z)
   if typ==7 and height>1.1 and rng.random()<.32:
    put(bush,x+.31*w,y-.2,.59*w,.67*height,z)
  if remove:
   a.modify();comp.modify()
   assert comp.remove_instances(remove),k
   removed+=len(remove)
 for args in [(birch,94.6,117.6,8.8,14.8),(birch,105.5,124.4,8.4,14.1),(birch,106.9,109.7,5.63,12.7),
              (birch,98.2,125.3,9.3,16.9),(hazel,96.9,114.4,5.2,3.8),(hazel,96.8,118.3,3.7,3.2),
              (bush,99.7,111.4,2.7,1.7),(hazel,-188.8,19.5,5.6,3.6),(hazel,-185.7,19.3,3.8,2.6),
              (bush,45.2,87.6,3.2,1.9),(hazel,47.3,88.3,4.2,2.1),(bush,49.2,88.9,2.2,1.4),
              (apple,60.3,94.7,4.2,5.1),(hazel,120.4,114.1,3.25,2.3),(bush,118.2,113.1,2.5,1.68)]:
  put(*args)
 # Clumps along the natural edges of the birch grove and front gardens.
 for cx,cy,r in [(96,115,3.7),(106,118,2.5),(48,88,2.1),(-186,19,3.2),(-13,74,3.7),(-3,78,2.1),(119,113,2.4)]:
  for i in range(31):
   x=cx+rng.uniform(-r,r);y=cy+rng.uniform(-r*.64,r*.64)
   put('Tevy_meadow_grass_patch_mid_7',x,y,rng.uniform(.48,1.05),rng.uniform(.19,.46))
 added=0
 for key,rows in plans.items():
  a=by[key];comp=a.get_component_by_class(u.InstancedStaticMeshComponent)
  bb=comp.get_editor_property('static_mesh').get_bounding_box()
  hi,lo=bb.get_editor_property('max'),bb.get_editor_property('min')
  ts=[]
  for x,y,z,angle,w,h in rows:
   sx=100*w/(hi.x-lo.x);sz=100*h/(hi.z-lo.z)
   ts.append(u.Transform(location=[x*100,-y*100,z*100-max(0,lo.z)*sz],rotation=u.Rotator(yaw=angle),scale=[sx,sx,sz]))
  a.modify();comp.modify()
  n=comp.get_instance_count()
  comp.add_instances(ts,False,True,False)
  assert comp.get_instance_count()==n+len(ts)
  added+=len(ts)
 return dict(replaced=removed-cleared,cleared=cleared,added=added)

