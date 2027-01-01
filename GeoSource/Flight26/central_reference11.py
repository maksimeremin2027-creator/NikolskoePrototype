"""Flight11 visual adjustments specific to two checked Centralnaya panoramas and the field exit.
Source geometries and DEM remain unchanged. Dimensions are estimates, not survey.
"""
import math
import numpy as np
from shapely.geometry import LineString, box, Point
CENTRAL_DRIVEWAY = LineString([(158,120.5),(158,131),(157,141),(156,150)])
CENTRAL_GRAVEL_APRON = LineString([(89,97),(93,102),(98,108)])
FIELD_CUTOFF_X = -226.0
DRUZHBY_OSM_ID = '380706772'
CENTRAL_OSM_ID = '1415972714'
def segments(g):
    if g.is_empty:
        return
    if g.geom_type == 'LineString':
        if g.length > .1:
            yield g
    elif hasattr(g,'geoms'):
        for part in g.geoms:
            yield from segments(part)
def field_west(q):
    return segments(q.intersection(box(-1600,-1600,FIELD_CUTOFF_X,1600)))
def field_east(q):
    return segments(q.intersection(box(FIELD_CUTOFF_X,-1600,1600,1600)))
def clipped_fence_lines(h,line):
    if h.id not in ('1415972767','1415972768'):
        yield line
        return
    yield from segments(h.local(h.world(line).difference(CENTRAL_DRIVEWAY.buffer(1.55))))
def central_plant(x,y,size,kind):
    # The 2013 frame has a smaller, spreading roadside tree, not two towering white trunks.
    if CENTRAL_DRIVEWAY.distance(Point(x,y)) < 1.3 or CENTRAL_GRAVEL_APRON.distance(Point(x,y)) < 2.2:
        return None
    if 140 < x < 198 and 116 < y < 138 and kind < 6:
        size=min(size,6.0)
        if kind in (0,1):
            kind=4
    if 53 < x < 117 and 77 < y < 96 and kind >= 6:
        size=min(3.35,max(1.10,size*1.35))
    return size,kind

# Original base-road implementation replicated for the other source Dirt_road_Roads.
# No source assets are edited. The replacement is placed only on Flight11.
def lineclip(a,b):
    d=b-a;t0,t1=0.,1.
    for axis in (0,1):
        if abs(d[axis])<1e-10:
            if not -1500<=a[axis]<=1500:return None
        else:
            x=(-1500-a[axis])/d[axis];y=(1500-a[axis])/d[axis]
            t0=max(t0,min(x,y));t1=min(t1,max(x,y))
    if t1-t0<=1e-7:return None
    return a+t0*d,a+t1*d
def clipped_runs(p):
    run=[]
    for a,b in zip(p,p[1:]):
        q=lineclip(a,b)
        if q is None:
            if len(run)>1:yield np.array(run)
            run=[];continue
        a,b=q
        if not run or np.linalg.norm(run[-1]-a)>0.01:
            if len(run)>1:yield np.array(run)
            run=[a]
        if len(run)<2 or np.linalg.norm(run[-1]-b)>.01:run.append(b)
        if len(run)>1 and np.linalg.norm(run[-1]-b)<1e-9:pass
    if len(run)>1:yield np.array(run)
# Match the original clipped_runs endpoint handling precisely for unchanged sources.
def legacy_runs(p):
    run=[]
    for a,b in zip(p,p[1:]):
        q=lineclip(a,b)
        if q is None:
            if len(run)>1:yield np.array(run)
            run=[];continue
        a,b=q
        if not run or np.linalg.norm(run[-1]-a)>0.01:
            if len(run)>1:yield np.array(run)
            run=[a]
        if len(run)<1 or np.linalg.norm(run[-1]-b)>.01:run.append(b)
    if len(run)>1:yield np.array(run)
def road_resample(p,step):
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    if dist[-1]<.05:return p,np.array([0,dist[-1]])
    t=np.unique(np.r_[dist,np.arange(0,dist[-1],step),dist[-1]])
    return np.c_[np.interp(t,dist,p[:,0]),np.interp(t,dist,p[:,1])], t
def tangent(p):
    seg=np.diff(p,axis=0);seg/=np.linalg.norm(seg,axis=1)[:,None]
    out=np.vstack((seg[0],seg[:-1]+seg[1:],seg[-1]))
    out/=np.maximum(np.linalg.norm(out,axis=1)[:,None],1e-5)
    return out
def build_dirt_replacement(roads,height,relief):
    v=[];f=[];m=[];original_faces=0;kept_faces=0;new_faces=0;target_seen=0
    def add(run,width,material,offset=None):
        p,t=road_resample(run,2.0)
        n=tangent(p);n=np.c_[-n[:,1],n[:,0]]
        if offset is None:
            edge=p[:,None,:]+n[:,None,:]*np.array([-width/2,0,width/2])[None,:,None]
            z=height(edge[:,:,0],edge[:,:,1])+np.array([.12,.17,.12])
        else:
            # Narrow wheel runs preserve the mapped route; vegetated middle remains landscape.
            delta=offset+.05*np.sin(t*.37)+.08*np.sin(t*.081)
            lateral=delta[:,None]+width/2*(1+.11*np.sin(t*.63))[:,None]*np.array([-1,0,1])[None,:]
            edge=p[:,None,:]+n[:,None,:]*lateral[:,:,None]
            z=np.maximum(height(edge[:,:,0],edge[:,:,1]),relief(edge[:,:,0],edge[:,:,1]))+np.array([.017,.037,.017])
        start=len(v);v.extend(np.dstack((edge,z)).reshape(-1,3).tolist())
        for i in range(len(p)-1):
            for j in range(2):
                a=start+i*3+j;b=a+1;c=a+3;d=c+1
                f.extend([[a,c,b],[b,c,d]]);m.extend([material,material])
        return (len(p)-1)*4
    for q,w,p in roads:
        k=p.get('highway','');surface=p.get('surface','')
        if not p.get('osm_id') or p.get('bridge')=='yes' or surface=='asphalt' or k in ('secondary','tertiary') or (k in ('path','steps','track') and surface!='ground'):
            continue
        for run in legacy_runs(np.asarray(q.coords)):
            old=(len(road_resample(run,2.0)[0])-1)*4
            original_faces+=old
            if p['osm_id']!=DRUZHBY_OSM_ID:
                kept_faces+=add(run,w,'BaseDirt11')
                continue
            target_seen+=1
            r=LineString(run)
            for east in field_east(r):
                new_faces+=add(np.asarray(east.coords),w,'BaseDirt11')
            for west in field_west(r):
                for off in (-1.0,1.0):
                    new_faces+=add(np.asarray(west.coords),.76,'WheelTrack11',off)
    assert target_seen==1, target_seen
    # Compare against original project's Dirt_road_Roads source mesh triangle count.
    assert original_faces==17176, original_faces
    assert 0<kept_faces<original_faces
    assert len(f)==len(m)==kept_faces+new_faces
    print('CENTRAL11_DIRT', original_faces, kept_faces, new_faces, len(f))
    return np.round(v,5).tolist(),f,m
