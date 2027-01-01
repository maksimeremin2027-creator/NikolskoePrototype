"""West end of Druzhby. Coordinates in local ENU metres. The photographed
turn and wheel marks are estimated between existing F27 road endpoints.
No source textures, rasters or road networks are altered.
"""
from pathlib import Path
import math, json
from functools import lru_cache

@lru_cache(maxsize=1)
def _land():
    f=Path(__file__).resolve().parents[1]/'Flight27'/'Relief10_01.mesh.json'
    pts=json.loads(f.read_text())['v']
    return {(round(-x*504/750),round(y*504/750)):z for x,y,z in pts if -285<x<-210 and 212<y<246}

def ground(x,y):
    # F27 relief indices run east across each row and south between rows.
    x,y=-x*504/750,y*504/750
    i,j=math.floor(x),math.floor(y)
    a,b=x-i,y-j
    z=_land(); c=z[i,j]*(1-max(a,b))+z[i+1,j+1]*min(a,b)
    return c+z[i+1,j]*max(0,a-b)+z[i,j+1]*max(0,b-a)

def sample(points,t):
    # Cubic interpolant through ordered cross-sections
    i=min(int(t),len(points)-2); f=t-i
    p,q,r,s=points[max(i-1,0)],points[i],points[i+1],points[min(i+2,len(points)-1)]
    return [b+.5*f*((c-a)+f*(2*a-5*b+4*c-d+f*(-a+3*b-3*c+d))) for a,b,c,d in zip(p,q,r,s)]

def _drop(d,intervals):
    keep=[i for i,f in enumerate(d['f']) if not any(a<=min(f)<b for a,b in intervals)]
    for k in ('m','f'): d[k]=[d[k][i] for i in keep]

def _append(d,row,last,slots):
    idx=len(d['v']);d['v'].extend([[round(j,5) for j in p] for p in row])
    if last is not None:
        for i,k in enumerate(slots):
            for a,b,c in [(last+i,last+i+1,idx+i),(idx+i,last+i+1,idx+i+1)]:
                x,y,_=d['v'][a];u,v,_=d['v'][b];r,s,_=d['v'][c]
                cross=(u-x)*(s-y)-(r-x)*(v-y)
                if cross<0:b,c=c,b
                assert abs(cross)>1e-7,(i,a,b,c,cross)
                d['f'].append([a,b,c]);d['m'].append(k)
    return idx

def _turn(d):
    v=d['v']
    assert abs(v[5490][0]+224.96)<.01 and abs(v[758][0]+215.875)<.01
    _drop(d,[(0,30),(726,756),(4131,4173),(5448,5490)])
    # Outside and inside of a single continuous widening and bend.
    left=[v[5490],[-226.1,221,-7.16],[-228.9,223.9,-7.11],
          [-231.69,226.25,-7.05],[-232.12,228.63,-7.01],[-231.1,230.45,-7.0],
          [-228.86,232.14,-6.99],[-226.5,233.37,-6.99],
          [-223.5,234.58,-7.01],[-220.78,235.63,-7.01],[-218.42,237.67,-6.99],v[758]]
    right=[v[5492],[-221.36,221.83,-7.19],[-220.92,224.12,-7.16],
           [-220.51,226.07,-7.13],[-220.06,227.56,-7.12],[-219.71,228.89,-7.11],
           [-219.37,229.9,-7.09],[-219.06,230.8,-7.08],
           [-218.24,231.8,-7.07],[-217.25,232.83,-7.06],[-216.43,233.95,-7.05],v[756]]
    n=99;last=None
    for i in range(n+1):
        a,b,c=sample(left,i/9);x,y,z=sample(right,i/9)
        dist=math.hypot(x-a,y-b);u=(x-a)/dist;w=(y-b)/dist
        fade=min(1.,i/6,(n-i)/6)
        row=[]
        for j in range(-2,11):
            side=-1 if j<4 else 1
            wav=(.034*math.sin(1.7*i+side)+.049*math.sin(.62*i+2*side)+.048*math.sin(.25*i))*fade
            t=max(0,min(1,j/8));shift=wav*(2*abs(.5-t))
            if j<0 or j>8:
                shift+=side*((.26+.057*math.cos(.61*i)) if j in (-1,9) else .59)
            X=a+(x-a)*t+u*shift;Y=b+(y-b)*t+w*shift
            Z=c*(1-t)+z*t+.0185*(1-abs(2*t-1))
            if i in (0,n) and j in (0,4,8):
                Z=v[(5490+j//4) if not i else (758-j//4)][2]
            if j in (-1,9):Z=.64*Z+.36*min(Z-.06,ground(X,Y))
            if j in (-2,10):Z=min(Z-.08,ground(X,Y)-.09)
            row.append([X,Y,Z])
        last=_append(d,row,last,['Bank','Dust']+['OldPavement']*8+['Dust','Bank'])

def _ruts(d):
    v=d['v']
    assert abs(v[4231][0]+273.9)<.02 and abs(v[4432][0]+274.07)<.02
    _drop(d,[(3705,3720),(4230,4308),(4431,4509)])
    # The worn wheel paths veer away from the meadow toward the south spur.
    guide=[[-274,232.45],[-268,232.91],[-263,233.46],[-259.4,233.3],
           [-255.6,232.22],[-251.5,231.36],[-248,230.26],[-244.3,228.35],
           [-241.4,227.25],[-238.84,226.52],[-236.55,226.41],[-234.3,226.77],
           [-232.82,227.14],[-231.52,227.36],[-230.38,227.55]]
    for sign,origin in [(-1,4230),(1,4431)]:
        last=None
        for i in range(225):
            t=i/16;x,y=sample(guide,t)
            xa,ya=sample(guide,max(t-.03,0))
            xb,yb=sample(guide,min(t+.03,14))
            length=math.hypot(xb-xa,yb-ya)
            nx,ny=(ya-yb)/length,(xb-xa)/length
            off=sign*(.884+.036*math.sin(i*.091))+.048*math.sin(i*.163)
            r=.253+.031*math.sin(.27*i)+.025*math.cos(1.55*i+sign)+.17*max(0,(i-193)/31)
            row=[]
            for j in range(-3,4):
                skew=(.011*math.cos(i*1.22+j)*abs(j))
                offset=off+r*j*.44+skew
                X,Y=x+nx*offset,y+ny*offset
                h=ground(X,Y);smooth=.5*h+.25*(ground(X-.42,Y)+ground(X+.42,Y))
                Z=max(h,smooth)+(.032,.026,.018,-.054)[abs(j)]
                if i<5:
                    p=v[origin+1];q=v[origin+(2 if j>=0 else 0)]
                    A=[a+abs(j)*.5*(b-a) for a,b in zip(p,q)]
                    X,Y,Z=[a+(b-a)*i/5 for a,b in zip(A,(X,Y,Z))]
                row.append([X,Y,Z])
            last=_append(d,row,last,['WheelTrack11','WheelTrack11','BaseDirt11','BaseDirt11','WheelTrack11','WheelTrack11'])

def apply(name,mesh):
    if name=='StreetSurface10': _turn(mesh)
    if name=='VillageDirt11': _ruts(mesh)

