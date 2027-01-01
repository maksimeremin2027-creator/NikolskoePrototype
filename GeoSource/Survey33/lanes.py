"""Northern Central approaches. See ReviewSurvey32/materials/central_north_HOLD.
The projected fence spans are from north.py. Path widths and wear are estimated.
"""
import math
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'Tools/Survey29'))
from vegetation import ground_sampler

def apply(name,m):
    if name!='StreetSurface10':return
    west,east=[ground_sampler(ROOT/'GeoSource/Flight27',q) for q in ['01','11']]
    def add(x,y,t,d,h):
        X=x+.956*t+.292*d
        Y=y+.292*t-.956*d
        m['v'].append([X,Y,(west if X<0 else east)(X,Y)+h])
        return len(m['v'])-1
    def connect(a,b,materials):
        if not a:return
        for j,mat in enumerate(materials):
            m['f'].extend([[a[j],b[j],b[j+1]],[a[j],b[j+1],a[j+1]]])
            m['m'].extend([mat,mat])
    # 2731 open drive. 2745 separate narrow wicket. Rise towards the existing
    # tarmac lip, taper both shoulders into terrain and end just under the road.
    for x,y,width,start,lip,slope,step,curve in [
        (-178.04,18.675,.45,-2.36,2.095,-.17,.19,.15),
        (55.284,91.78,.325,-.19,1.885,.005,.275,-.17)]:
        row=None
        for i in range(25):
            u=i/24
            line=[]
            for j,k in enumerate([-1.66,-1,-.74,0,.74,1,1.66]):
                t=curve*u*u+k*(width+.135*u**5+.028*math.sin(1.678*i+.74*j))
                d=start+(lip+slope*t+.126-start)*u
                s=max(0,min(1,(d-.13)/(lip+slope*t-.13)))
                h=.018+.009*math.cos(1.73*i+.6*j)+s*s*(3-2*s)*(step-.047)
                if j in (0,6):h=-.029
                elif j in (1,5):h*=.81
                line.append(add(x,y,t,d,h))
            connect(row,line,['Bank','Bank','Dust','Dust','Bank','Bank'])
            row=line
    # 2744 interrupted narrow wear marks along the grassy strip.
    for a,b,off,w,mat in [(-12.15,-7.16,1.33,.21,'Bank'),
                           (-6.89,3.8,1.36,.33,'Mud'),
                           (-8.87,2.87,.65,.16,'Bank'),
                           (4.11,5.48,1.19,.15,'Mud')]:
        count=round((b-a)*6)
        row=None
        for i in range(count+1):
            t=b+(a-b)*i/count
            d=off+.072*math.sin(1.3*t)
            radius=w*(.70+.14*math.sin(1.61*i)+.14*math.sin(.6*i))*min(1,.17+min(i,count-i)*.28)
            line=[add(9.1,77.78,t,d+k*radius,h) for k,h in [(-1,-.012),(-.78,.017),(0,.021),(.71,.017),(1,-.012)]]
            connect(row,line,['Bank',mat,mat,'Bank'])
            row=line
