"""Estimated from NWFmreJ2MMjM0mpwHU3SwQ and 0vY6qcadrgESmCl2cZ2yVg.
See ReviewSurvey32/materials/central_north_HOLD. Local frame x east, front -y."""
import math,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'Tools/Survey29'))
from vegetation import ground_sampler
def apply(name,m):
 if name!='Homes10':return
 i=m['m'].index('VLMStela2024')
 assert m['m'][i-15:i]==['Whitewash']*10+['Pewter']*5
 assert m['m'][i+31:i+262]==(['Stone']+['Whitewash']*20)*11
 m.setdefault('remove',[]).extend(range(i-15,i+262))
 g=ground_sampler(root/'GeoSource/Flight27','11')
 c,s=math.cos(math.radians(16)),math.sin(math.radians(16))
 def xy(x,y):return (100.3+c*x-s*y,118.71+s*x+c*y)
 base=g(*xy(0,0))+.18
 def v(x,y,z):
  m['v'].append([*xy(x,y),z+base])
  return len(m['v'])-1
 def f(mat,*vs):m['f'].append(list(vs));m['m'].append(mat)
 def block(a,b,w,d,mat,x=0,y=0,t=1):
  p=[v(x+u*w*.5*k,y+j*d*.5*k,z) for z,k in [(a,1),(b,t)] for u,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  f(mat,*p[:4][::-1]);f(mat,*p[4:])
  for i in range(4):
   j=(i+1)%4;f(mat,p[i],p[j],p[j+4],p[i+4])
 block(-.52,0,4.35,3.54,'Bone',y=-.39)
 for i in [-1,1]:block(-.02,.09,.13,3.56,'Whitewash',x=2.14*i,y=-.39)
 block(-.01,.105,1.82,1.38,'Whitewash')
 block(.105,.18,1.48,1.14,'Bone')
 block(.18,1.31,1.20,.94,'Whitewash')
 block(1.31,1.39,1.28,1,'Trim')
 block(1.39,3.26,.89,.73,'VLMStela2024',t=.29)
 block(1.44,1.51,.91,.76,'Bone')
 block(.54,1.08,.82,.04,'Gilt',y=-.478)
 block(.56,1.06,.78,.018,'Onyx',y=-.50)
 block(3.26,3.37,.039,.037,'Rust')
 ring=[]
 for i in range(10):
  a=math.pi/2+i*math.pi/5;r=.158 if i%2==0 else .069
  ring.append([v(r*math.cos(a),y,3.448+r*math.sin(a)) for y in [-.022,.022]])
 front,back=v(0,-.045,3.448),v(0,.045,3.448)
 for i,(l,r) in enumerate(ring):
  a,b=ring[(i+1)%10]
  f('Wine',front,l,a);f('Wine',back,b,r);f('Rust',l,r,b,a)
 prev=None
 for i in range(42):
  y=-2.11-.32*i
  row=[]
  for x in [-.58,0,.58]:
   px=x*(1+.06*math.sin(i*1.17+x))+.17*math.sin(i*.155)
   row.append(v(px,y,g(*xy(px,y))-base+(.036 if x==0 else .023)))
  if prev:
   for j in [0,1]:
    f('Stone',prev[j],row[j],row[j+1]);f('Stone',prev[j],row[j+1],prev[j+1])
  prev=row

