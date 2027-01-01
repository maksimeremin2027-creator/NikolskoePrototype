"""Visible gate approaches and bare garden beds from 2013 observations, approximate sizes."""
import random
from streets import Batch,Line
from frontage import ground,ground_sampler,Path,drop
def apply(name,m):
 if name=='Verge10':
  def filter_stem(i,f):
   x,y,z=m['v'][min(f)]
   return (190<x<207 and 130<y<141) or (-127<x<-110 and 261<y<271) or (-270<x<-212 and 217<y<248)
  drop(m,filter_stem)
  return
 if name!='Gardens10':return
 z=ground_sampler(Path(__file__).resolve().parents[1]/'Flight27','11')
 batch=Batch(m)
 p=Line(batch,(194.2154,135.9319,0),(217.7789,144.3996,0))
 def surface(line,alt,mat,pts):
  def pt(x,y,h):
   a,b,_=line.at(x,y,0)
   return a,b,alt(a,b)+h
  batch.poly(mat,[pt(*q) for q in pts])
 def slab(line,alt,mat,u,v,w,d,h):
  a,b=u+w,v+d
  corners=[(u,v),(a,v),(a,b),(u,b)]
  surface(line,alt,mat,[(x,y,h) for x,y in corners])
  for (x,y),(X,Y) in zip(corners,corners[1:]+corners[:1]):
   surface(line,alt,'Stone',[(x,y,-.15),(X,Y,-.15),(X,Y,h),(x,y,h)])
 for u,L,cols,n,h in [(0.23,3.05,3,7,.096),(6.06,2.38,8,24,.083)]:
  for j in range(n):
   for i in range(cols):
    span=L/cols;d=6.24/n
    slab(p,z,'Stone',u+i*span,-5.22+j*d,span-.016,d-.013,h)
 # #013 green gate and exposed tilled strip. Narrow walkway runs to the annexe.
 q=Line(batch,(-29.7,289.41,0),(-14.21,293.15,0))
 for j in range(19):
  for i in range(2):
   slab(q,ground,'Stone',13.01+i*.61-.032*j,-.91+j*.508,.602,.496,.061)
 rng=random.Random(2759)
 for row in range(10):
  y=.48+row*.637
  for i in range(16):
   x=1.49+i*.62
   for a,b,h1,h2 in [(0,.18,.018,.104),(.18,.37,.104,.083),(.37,.59,.083,.016)]:
    surface(q,ground,'Earth',[(x,y+a,h1),(x+.62,y+a,h1),(x+.62,y+b,h2),(x,y+b,h2)])
   if rng.random()<.31:
    a,b,_=q.at(x+.19,y+.25,0)
    for k in range(4):
     r,s=rng.uniform(-.135,.135),rng.uniform(-.12,.12)
     zz=ground(a,b)+.075
     batch.poly('Sprout',[(a-.018,b,zz),(a+.018,b,zz),(a+r+.04,b+s,zz+.093),(a+r,b+s,zz+.16)])

