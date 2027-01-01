"""Visible western frontage. Metres east, north, up. Inferred heights and unobserved returns."""
import math,sys
from pathlib import Path
from streets import Batch,Line,_wire
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Tools/Survey29'))
from vegetation import ground_sampler
ground=ground_sampler(Path(__file__).resolve().parents[1]/'Flight27')
def drop(mesh,fn):
 keep=[i for i,f in enumerate(mesh['f']) if not fn(i,f)]
 for k in ('f','m'):mesh[k]=[mesh[k][i] for i in keep]
def fences(m):
 v=m['v']
 assert m['f'][45412][0]==93811 and m['f'][51747][0]==104060
 drop(m,lambda i,f:45412<=i<45921 or 45997<=i<50989 or 51042<=i<51748)
 for p in v[:208893]:
  x,y,z=p
  if -223<x<-203 and 217<y<233:
   s=min(1,(y-217)/10)*min(1,(-203-x)/11)
   p[0]+=1.25*s;p[1]-=3.45*s
   p[2]+=ground(*p[:2])-ground(x,y)
 def pt(x,y):return (x,y,ground(x,y))
 batch=Batch(m)
 def wire(a,b):
  line=Line(batch,a,b);n=math.ceil(line.L/2.65)
  for j in range(n+1):
   u=line.L*j/n
   line.box('Rust',u,0,-.17,.055,.048,1.37)
   if j:_wire(Line(batch,line.at(u-line.L/n,0,0),line.at(u,0,0)),1.12,'Rust')
 wire(pt(-248.67,279.77),pt(-237.28,244.3))
 wire(pt(-237.28,244.3),pt(-230.3,243.15))
 wire(pt(-228.6,242.86),pt(-222.96,241.46))
 for white,end in [(True,(-224.77,249.22)),(False,(-208.649,244.66))]:
  line=Line(batch,pt(-222.96,241.46),pt(*end))
  length=line.L; height=1.84 if white else 2.035
  mat='Pale' if white else 'D2MatteWine'
  count=math.ceil(length/(2.03 if white else 3.03))
  for j in range(count+1):
   line.box('Rust' if white else mat,length*j/count,.02,-.18,.079,.075,height+.205)
  if white:
   for j in range(count):
    line.box(mat,length*(j+.5)/count,.03,.042,length/count-.014,.044,height-.042)
   for h in (.18,1.05,1.76):line.box('Rust',length/2,-.01,h,length,.041,.039)
  else:
   steps=round(length/.147)
   for i in range(steps):
    profile=[(0,-.006),(.48,-.006),(.63,-.034),(.87,-.034),(1,-.006)]
    for (a,b),(c,d) in zip(profile,profile[1:]):
     x=length*(i+a)/steps;y=length*(i+c)/steps
     line.poly(mat,[(x,b,.059),(y,d,.059),(y,d,height),(x,b,height)])
   line.box('Bone',length/2,.016,-.17,length,.079,.24)
   line.box(mat,length/2,-.019,height,length,.049,.023)

def street(m):
 v=m['v']
 drop(m,lambda i,f:14237<=f[0]<14263)
 x,y=-248.50,237.36;z=ground(x,y)
 shift=[x+244.344,y-239.136,z+6.582]
 for i in range(14203,14323):
  v[i]=[a+b for a,b in zip(v[i],shift)]
 for i in range(14515,14755):
  fraction=((i-14515)%80//8+int((i-14515)%8>=4))/10.
  v[i]=[a+b*(1-fraction) for a,b in zip(v[i],shift)]
 line=Line(Batch(m),(x,y,z),(x+1,y,z))
 # Three dark straps above the ground.
 for h in (.64,1.19,1.70):
  line.box('Onyx',.05,0,h,.37,.31,.042)
 for i,j,x,y,z in [(1208,1224,-212.28,243.754,-7.18),(1224,1256,-213.06,242.25,ground(-213.06,242.25)),(1256,1288,-209.36,242.78,ground(-209.36,242.78))]:
  ref=[sum(p[k] for p in v[i:j])/(j-i) for k in (0,1)]+[-7.18]
  scale=[1.25,1.25,1.06] if i==1208 else [1.71,1.71,1.92]
  for t in range(i,j):
   v[t]=[(a-b)*s+c for a,b,s,c in zip(v[t],ref,scale,[x,y,z])]
def apply(name,m):
 if name=='Fences10':fences(m)
 if name=='Street10':street(m)
 if name=='Homes10':
  assert m['m'][15436]=='Whitewash'
  m['m'][15436]='OBBoard_D2Gable2753'

