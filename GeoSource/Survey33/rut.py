"""Druzhby western turnout. Two exposed tracks across the masked apron."""
from pathlib import Path
import math,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'Tools/Survey29'))
from vegetation import ground_sampler
def apply(name,m):
 if name!='StreetSurface10':return
 g=ground_sampler(ROOT/'GeoSource/Flight27','01')
 for sign in (-1,1):
  old=None
  for i in range(161):
   t=i/160.
   x=-279+48*t
   y=239.9-14.9*t*t-.64*math.cos(3*math.pi*t)+.086*math.sin(23*t)
   y+=sign*(.86+.08*math.sin(16*t)+.21*t**7)
   width=(.285+.045*math.sin(45*t+sign)+.05*math.cos(91*t))*(1+.54*t**5)*min(1,.1+i*.12,.2+(160-i)*.15)
   row=[]
   for dy,dz in [(-1.75,-.024),(-1,.04),(-.66,.062),(0,.047),(.72,.058),(1,.042),(1.72,-.03)]:
    yy=y+dy*width
    row.append(len(m['v']))
    m['v'].append([x,yy,g(x,yy)+dz+.004*math.sin(80*t+dy)])
   if old:
    for j in range(len(row)-1):
     k='Mud' if j in [0,1,4,5] or (i>131 and sign>0) else 'MoloWearDust13'
     m['f'].extend([[old[j],row[j],row[j+1]],[old[j],row[j+1],old[j+1]]]);m['m'].extend([k,k])
   old=row

