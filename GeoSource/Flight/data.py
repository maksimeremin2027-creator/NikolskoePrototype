from pathlib import Path
import math,json,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
O=Path(__file__).parent
S=O.parent/'source'
manifest=json.loads((O.parent/'geometry_manifest.json').read_text(encoding='utf-8-sig'))
def read(file):return json.loads((S/file).read_text(encoding='utf-8-sig'))['features']
fs=read('nikolskoe.geojson')
ms=read('ms_buildings.geojson')
lat0,lon0=54.0493,37.1716
phi=math.radians(lat0); a=6378137; e2=.00669437999014
mlat=math.pi/180*a*(1-e2)/(1-e2*math.sin(phi)**2)**1.5
mlon=math.pi/180*a*math.cos(phi)/(1-e2*math.sin(phi)**2)**.5
def xy(v):return np.array([(v[0]-lon0)*mlon,(v[1]-lat0)*mlat],float)
raw=(np.asarray(Image.open(S/'heightmap_505.png')).astype(float)-32768)/128
h=raw[::2,::2];N=h.shape[0]; D=3000/(N-1)
def height(x,y):
 # mesh vertices y north, samples top-down; exact piecewise triangle interpolation
 u=np.clip((x+1500)/D,0,N-1-1.e-9);v=np.clip((1500-y)/D,0,N-1-1.e-9)
 j=np.floor(u).astype(int); i=np.floor(v).astype(int); f=u-j;g=v-i
 a,b,c,d=h[i,j],h[i,j+1],h[i+1,j],h[i+1,j+1]
 return np.where(g<=f, a+(b-a)*f+(d-b)*g, a+(d-c)*f+(c-a)*g)
def pt_height(p):return float(height(*p))

def shape(f):
 g=f['geometry'];c=g['coordinates']
 if g['type']=='Polygon':return Polygon([xy(p) for p in c[0]]).buffer(0)
 return LineString([xy(p) for p in c])
osm={f['properties']['osm_id']:f for f in fs}
buildings=[]
for b in manifest['building_metadata']:
 src=b['source'];i=b['id'];f=osm[i] if src=='osm' else ms[int(i)]
 poly=shape(f).intersection(box(-1500,-1500,1500,1500))
 buildings.append((i,poly,b))
roads=[];water=[];forest=[];fields=[];settlements=[]
for f in fs:
 p=f['properties'];k=p['kind'];s=shape(f)
 if k=='road':
  how=p['highway'];width={'secondary':6.2,'tertiary':5.8,'residential':4.9,'unclassified':4.8,'service':3.8,'track':3.1,'path':1.2,'steps':1.2}.get(how,3.8)
  roads.append((s,width,p))
 if k=='water':
  if s.geom_type=='Polygon':water.append(s)
  elif p.get('waterway')=='river':water.append(s.buffer(16))
 if k=='forest' and s.geom_type=='Polygon':forest.append(s)
 if k=='field' and s.geom_type=='Polygon':fields.append(s)
 if k=='settlement' and s.geom_type=='Polygon':settlements.append(s)
if __name__=='__main__':
 for s in water:print('water',np.round(s.bounds))
 for s,d,p in roads:
  if s.intersects(box(-400,-350,700,390)):print(p['highway'],p.get('surface'),np.round(s.bounds))
 print('church',[(i,p.bounds,b) for i,p,b in buildings if i=='291375673'])
 print('count',len(buildings),len(forest),len(settlements))


# Approximate side lanes for overview only. Not a cadastral plan.
for path in [[(-222,235),(-200,119),(12,171),(2,222)],[(-125,137),(-98,44)],[(51,83),(30,155),(-94,114)],[(95,-43),(114,-128),(130,-208)]]:
 roads.append((LineString(path),3.7,{'highway':'lane'}))
