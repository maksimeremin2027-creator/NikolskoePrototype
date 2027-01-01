"""House navigation helpers, loaded independently from the existing fly.py.
Only routes from explicitly supplied house_index.json, never display IDs or addresses.
"""
import json, math
from pathlib import Path

def load_route(path):
    """Strictly validated route preserving index order, not street-address inference."""
    rows=json.loads(Path(path).read_text(encoding='utf-8-sig'))
    if not isinstance(rows,list) or not 1<=len(rows)<=10000:raise ValueError('invalid route length')
    totals={}; ids=set(); result=[]
    allowed={'Дружбы','Молодёжная','Центральная'}
    for r in rows:
        street=r['street']; key=r['id']; c=r['camera']
        if street not in allowed or not isinstance(key,str) or key in ids:raise ValueError('invalid street or duplicate route ID')
        if not isinstance(c,list) or len(c)!=5 or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in c):raise ValueError('invalid camera')
        x,y,z,yaw,pitch=map(float,c)
        if not (-1493<=x<=1493 and -1493<=y<=1493 and -44<=z<=970 and -360<=yaw<=360 and -89<=pitch<=89):raise ValueError('camera outside safe flight bounds')
        ids.add(key);totals[street]=totals.get(street,0)+1
        result.append(dict(street=street,n=totals[street],camera=(x,y,z,yaw,pitch)))
    for r in result:r['count']=totals[r['street']]
    return result

def next_index(current,delta,count):
    if count<1 or delta not in (-1,1):raise ValueError('invalid navigation request')
    return (0 if delta>0 else count-1) if current<0 else (current+delta)%count

def route_label(row,index,count,blocked=False):
    return f"{row['street']} · {row['n']}/{row['count']} ({index+1}/{count})"+(' · нет доступа' if blocked else '')

def destination_z(requested,floor,margin):
    """All cm. Refuse when camera is over obstruction or outside level surface."""
    if floor is None or not all(math.isfinite(v) for v in (requested,floor,margin)):return None
    if not -4400<=floor<=97000 or margin<55 or margin>500:return None
    # Camera intended for street, not roof / a structure. Refuse meaningful mismatch.
    if requested-floor>800 or floor-requested>150:return None
    return max(requested,floor+max(margin+15.,160.))
