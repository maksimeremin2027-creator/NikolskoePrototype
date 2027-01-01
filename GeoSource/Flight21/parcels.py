"""Oriented infill parcels. A lane buffer, water or another house always wins over a fence."""
from data import *
from types import SimpleNamespace
import shapely
from shapely.ops import nearest_points
from shapely import affinity
random.seed(1239)
def poly_of(g,pt):
 if g.geom_type=='Polygon':return g if g.covers(pt) else Polygon()
 return next((p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon' and p.covers(pt)),Polygon())
def components(g):
 if not g.is_empty:
  if g.geom_type in ['LineString','Polygon']:yield g
  else:
   for q in getattr(g,'geoms',[]):yield from components(q)
class Home:
 def __init__(self,id,s,b):
  self.id=id; self.s=s;self.b=b
  self.x,self.y=s.centroid.coords[0];self.pt=Point(self.x,self.y)
  self.core=-290<self.x<380 and -525<self.y<510
  self.owned=self.core and 47<s.area<500 and id not in ['291375673','810456766','1577844216']
  rec=s.minimum_rotated_rectangle
  co=np.array(rec.exterior.coords[:4]);edge=max(np.roll(co,-1,axis=0)-co,key=np.linalg.norm)
  self.a=a=np.linalg.norm(edge);self.d=d=rec.area/a
  self.x,self.y=co.mean(axis=0)
  self.floor=float(max(height(*co.T)))+.04
  self.angle=math.atan2(edge[1],edge[0])
  self.dual=bool(20<a<28 and d>8 and self.y>105 and self.core)
  self.roof=b.get('metal') or palette.get(int(id[-4:]) if id.startswith('141597') else 0)
  self.lot=None;self.sheds=[];self.beds=[];self.gates=[];self.paths=[];self.trees=[];self.lines=[]
  if not self.owned:return
  q,w,p=min(roads,key=lambda r:r[0].distance(self.pt))
  if self.dual:
   # The two facing streets are parallel. Prefer their frontages over short cross passages.
   links=[(q,w,p) for q,w,p in roads if q.distance(self.pt)<33 and abs(self.local(nearest_points(self.pt,q)[1]).y)>14]
   if links:q,w,p=min(links,key=lambda r:r[0].distance(self.pt))
  hit=nearest_points(self.pt,q)[1]
  if self.local(hit).y>0:self.angle+=math.pi
  self.street=self.local(hit);self.clear=w/2+2
 def point(self,x,y):
  c=math.cos(self.angle);s=math.sin(self.angle)
  return (self.x+x*c-y*s,self.y+x*s+y*c)
 def world(self,g):return affinity.translate(affinity.rotate(g,self.angle,(0,0),use_radians=True),self.x,self.y)
 def local(self,g):return affinity.rotate(affinity.translate(g,-self.x,-self.y),-self.angle,(0,0),use_radians=True)
homes=[Home(*b) for b in buildings]
active=[h for h in homes if h.owned]
blocks=unary_union([q.buffer(w/2+1.85) for q,w,p in roads]+[p.buffer(2) for p in water])
lotlist=[]
for h in sorted(active,key=lambda o:(not o.dual,-o.s.area)):
 A=h.a/2;D=h.d/2
 depth=25 if h.dual else random.uniform(22,39)
 side=A+random.uniform(5.5,9.5)
 front=max(D+3,min(19,-h.street.y-h.clear))
 shape=h.world(box(-side,-front,side,D+depth))
 # Split the available strip between successive houses. Use parallel edges in long rows.
 for k in active:
  if k is h or h.pt.distance(k.pt)>80:continue
  pt=h.local(k.pt);dx,dy=pt.coords[0]
  if abs(dx)>side*2+10 or not -front*2-15<dy<(D+depth)*2:continue
  if abs(dx)>abs(dy) and abs(dy)<12:
   mid=dx/2+math.copysign((h.a-k.a)/4,dx)
   if abs(mid)>A+1:shape=shape.intersection(h.world(box(-110,-110,mid,110) if dx>0 else box(mid,-110,110,110)))
  elif abs(dx)<side+6 and dy>2*D+5:
   edge=min(dy/2+(h.d-k.d)/4,dy-k.d/2-2.5)
   shape=shape.intersection(h.world(box(-110,-110,110,max(D+1,edge))))
 other=[k.s.minimum_rotated_rectangle.buffer(.95,join_style=2) for k in homes if k is not h and k.pt.distance(h.pt)<68]
 other.extend(t for t in lotlist if t.distance(h.pt)<48)
 shape=poly_of(shape.difference(blocks).difference(unary_union(other)),h.pt)
 if shape.is_empty:continue
 shape=poly_of(shape.buffer(-.85,join_style=2).buffer(.85,join_style=2).simplify(.38),h.pt)
 if shape.is_empty or shape.area<h.s.area+36:continue
 h.lot=shape;lotlist.append(shape)
 b=h.local(shape);avail=b.buffer(-.55)
 for half in ([-1,1] if h.dual else [1]):
  # Entrance and two dirt tracks through the gate.
  gx=half*(A-.9 if h.dual else A-1.6)
  ex=half*(A*.57 if h.dual else A*.48)
  ray=LineString([(gx,-D),(gx,-front-3)])
  g=ray.intersection(b)
  if not g.is_empty and g.bounds[1]<-D-1.7:
   gy=g.bounds[1]
   h.gates.append((gx,gy))
   h.paths.append((h.world(LineString([(gx,gy-3),(gx,gy+.7),(ex,-D-1),(ex,-D)])),1.57))
  # Place utility buildings on the back of each half plot.
  left=0 if h.dual and half==1 else -side
  right=0 if h.dual and half==-1 else side
  for u in range(22):
   sx=random.uniform(left+2.7,right-2.7); sy=random.uniform(D+4,max(D+4,b.bounds[3]-2.6))
   w=random.uniform(3.1,5.2);d=random.uniform(2.6,4.2)
   candidate=box(sx-w/2,sy-d/2,sx+w/2,sy+d/2)
   if avail.contains(candidate.buffer(.39)):
    h.sheds.append((sx,sy,w,d));avail=avail.difference(candidate.buffer(.85));break
  for u in range(36):
   w=random.uniform(3.8,7.3);d=random.uniform(4.5,10.5)
   sx=random.uniform(left+w/2+.5,right-w/2-.5);sy=random.uniform(D+1.9+d/2,max(D+1.9+d/2,b.bounds[3]-d/2-1))
   candidate=box(sx-w/2,sy-d/2,sx+w/2,sy+d/2)
   if avail.contains(candidate):
    h.beds.append((sx,sy,w,d));avail=avail.difference(candidate.buffer(.65));break
  if half==-1:
   h.lines.extend(components(LineString([(0,D+.2),(0,60)]).intersection(b)))
   h.lines.extend(components(LineString([(0,-D-.2),(0,-40)]).intersection(b)))
 # Preserve shared fences only once. Leave gaps on paths and at all buildings.
 lines=h.lot.exterior
 for prior in lotlist[:-1]:
  if lines.distance(prior)<.40:lines=lines.difference(prior.buffer(.45))
 lines=h.local(lines).difference(box(-A-.64,-D-1.25,A+.64,D+.64))
 for x,y in h.gates:lines=lines.difference(box(x-1.82,y-1.8,x+1.82,y+1.8))
 h.lines+=list(components(lines))
 avail=avail.difference(box(-A-1.9,-D-2.55,A+1.9,D+2.1))
 for p,w in h.paths:avail=avail.difference(h.local(p).buffer(w+1))
 for n in range(65):
  p=Point(random.uniform(-side,side),random.uniform(-front,b.bounds[3]))
  if avail.contains(p) and p.distance(b.boundary)>1.1:
   h.trees.append(h.point(p.x,p.y));avail=avail.difference(p.buffer(random.uniform(3,5)))
   if len(h.trees)>=(7 if h.dual else 5):break
if __name__=='__main__':
 print('parcels',len(active),len(lotlist),'sheds',sum(len(h.sheds) for h in homes),'beds',sum(len(h.beds) for h in homes),'fruit',sum(len(h.trees) for h in homes))
 for h in homes:
  if h.dual:print(h.id,round(h.x),round(h.y),round(h.angle*57.2958),round(h.lot.area) if h.lot else None,len(h.gates),len(h.beds))

