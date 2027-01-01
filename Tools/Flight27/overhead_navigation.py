"""Verified approximate overhead view helpers. No screenshot production in normal navigation."""
from pathlib import Path
import hashlib,json,math,collections
EXPECTED_SHA='807a46a2fe188597a16c38e477b9240e986b710583a5b1fcae8dfd950195d1c7'
def load_overhead(path):
 raw=Path(path).read_bytes();assert hashlib.sha256(raw).hexdigest()==EXPECTED_SHA,'Overhead index not verified'
 j=json.loads(raw.decode('utf-8-sig'));rows=j['rows'];assert j['camera_count']==len(rows)==23
 counters=collections.Counter();seq=[]
 for r in rows:
  assert r['source_kind']=='satellite_approx' and r['region'] in ('Клуб / река','СЗ окраина')
  x,y=r['center'];c=r['clearance_m'];assert all(math.isfinite(z) for z in (x,y,c)) and -1493<x<1493 and -1493<y<1493 and 44.9<=c<=110.1
  counters[r['region']]+=1;assert r['n']==counters[r['region']];seq.append(r['source_seq'])
 assert seq==list(range(27,50)) and all(r['count']==counters[r['region']] for r in rows)
 return rows

def overhead_z(floor,clearance_m,margin):
 if floor is None or any(not math.isfinite(x) for x in (floor,clearance_m,margin)):return None
 if not -4400<=floor<=97000 or not 44.9<=clearance_m<=110.1 or not 55<=margin<=500:return None
 z=floor+max(margin+15.,clearance_m*100.)
 return z if -4400<=z<=97000 else None

def overhead_label(row,index,count,blocked=False):return f"Сверху ≈ · {row['region']} {row['n']}/{row['count']} ({index+1}/{count})"+(' · пропуск' if blocked else '')

def next_index(current,delta,count):
 if count<1 or delta not in (-1,1):raise ValueError('bad route request')
 return (0 if delta>0 else count-1) if current<0 else (current+delta)%count
