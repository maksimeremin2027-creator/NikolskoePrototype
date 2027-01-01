"""Generate links for manual inspection. Camera targets are estimates, not addresses."""
from parcels import *
import math, json
from pathlib import Path
index=[]
for h in homes:
 if not str(h.id).startswith('14159727'):continue
 k=int(h.id[-4:])
 if 2732<=k<=2742:
  road=LineString([(-204,120),(-131,139),(12,176)])
  street='Молодёжная'
 elif 2746<=k<=2760:
  road=LineString([(-208.4,238.1),(28.4,299.8)])
  street='Дружбы'
 else:continue
 p=road.interpolate(road.project(h.pt))
 face=math.degrees(math.atan2(h.x-p.x,h.y-p.y))%360
 lat=lat0+p.y/mlat;lon=lon0+p.x/mlon
 link=f'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat:.7f},{lon:.7f}&heading={face:.1f}&pitch=0&fov=90'
 index.append(dict(street=street,id=str(h.id),x=round(float(h.x),2),y=round(float(h.y),2),camera=[round(p.x,2),round(p.y,2),round(pt_height((p.x,p.y))+2.6,2),round((face+90)%360-180,1),-3],link=link,outline=[[round(x,2),round(y,2)] for x,y in h.s.exterior.coords]))
index.sort(key=lambda i:(i['street'],i['x']))
assert len(index)==26
(O/'house_index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2),encoding='utf-8')

