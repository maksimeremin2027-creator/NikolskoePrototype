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



# Additional estimated lane segments in metres east/north for the overview.
from shapely import affinity
for path in [[(-226,234),(-204,120),(-131,139),(12,176),(-2,224),(25,272),(28,300)],[(-129,139),(-98,40)],[(70,91),(50,141),(12,176)],[(12,176),(21,166),(62,178),(90,224)],[(113,-44),(127,-110),(137,-177)],[(112,15),(160,5),(210,-45),(258,-70),(303,-76)],[(221,-112),(264,-145)],[(27,-284),(56,-285),(93,-284),(141,-293)], [(-91,391),(-106,444)]]:
 roads.append((LineString(path),3.7,{'highway':'lane'}))
# Visual estimates for clear omissions in the vector layers. Keep separate IDs.
estimates=[
 (-148,460,12,8,14,'Slate'),(-104,469,14,9,15,'Zinc'),(-90,449,12,8,12,'Pewter'),
 (79,264,16,8,15,'Slate'),(-194,180,11,7,15,'Pewter'),(-158,184,9,6,16,'Slate'),
 (-200,35,12,6,15,'Zinc'),(41,210,14,6,15,'Zinc'),(247,153,13,9,105,'Zinc'),
 (295,183,16,9,105,'Pewter'),(265,172,13,8,105,'Oxide'),
 (261,106,11,6,73,'Slate'),(263,103,12,7,73,'Tile'),(265,88,10,7,75,'Oxide'),
 (224,61,13,7,76,'Slate'),(208,33,12,7,83,'Pewter'),(235,24,17,7,72,'Pewter'),
 (180,18,11,7,71,'Zinc'),(194,-99,17,8,8,'Oxide'),(257,-91,14,10,75,'Zinc'),
 (235,-68,12,7,90,'Pewter'),(239,-48,11,6,84,'Timber'),(228,6,12,8,75,'Pewter'),
 (145,-134,14,11,4,'Stucco'),(159,-133,12,11,4,'Slate'),(173,-132,14,10,4,'Pewter'),
 (111,-134,12,6,0,'Slate'),(48,-129,19,10,25,'Slate'),(-38,-94,15,8,108,'Oxide'),
 (-63,-86,14,9,109,'Zinc'),(-30,-176,15,8,111,'Pewter'),(6,-173,13,9,114,'Oxide'),
 (137,-193,28,8,105,'Pewter'),(148,-206,14,7,14,'Pewter'),(185,-183,13,6,120,'Slate'),
 (242,-145,19,9,-14,'Pewter'),(289,-161,22,10,-16,'Pewter'),(70,-282,16,9,29,'Slate'),
 (107,-297,13,10,7,'Oxide'),(80,-313,10,7,88,'Pewter'),(178,-345,14,11,3,'Fir'),
 (31,-339,12,7,17,'Tile'),(12,-324,10,7,16,'Fir'),(48,-424,13,9,20,'Slate'),
 (-87,442,10,7,15,'Zinc'),(-12,418,13,7,4,'Pewter')]
for k,(x,y,a,d,angle,mat) in enumerate(estimates):
 s=affinity.rotate(box(x-a/2,y-d/2,x+a/2,y+d/2),angle)
 if any(s.distance(p)<.95 for _,p,_ in buildings) or any(s.distance(q)<w/2+.5 for q,w,_ in roads) or any(s.intersects(q) for q in water):continue
 buildings.append(('E'+str(k),s,dict(source='visual_estimate',metal=mat,placeholder_wall_height_m=3.0)))
# Approximate roof colours by block, keyed to existing OSM footprints. Split roofs mark connected homes.
palette={
 2732:'Tile Zinc',2733:'Pewter Zinc',2734:'Stone',2735:'Stone',2736:'Blue Stone',2737:'Slate Zinc',
 2738:'Stone',2739:'Blue Pewter',2740:'Slate',2741:'Stone',2742:'Tile Stone',
 2743:'Blue',2744:'Tile',2745:'Oxide',2746:'Blue Stone',2747:'Oxide Slate',2748:'Stone',2749:'Stone',
 2750:'Stone',2751:'Oxide Pewter',2752:'Oxide Stone',2753:'Blue Zinc',2754:'Slate',2755:'Slate',
 2756:'Oxide',2757:'Fir Blue',2758:'Blue Fir',2759:'Stone Oxide',2760:'Zinc',2765:'Slate Tile',
 2715:'Blue',2716:'Pewter',2717:'Slate',2718:'Pewter',2719:'Stone',2720:'Oxide Blue',2721:'Slate Oxide',
 2722:'Tile',2723:'Timber',2724:'Oxide',2725:'Oxide',2726:'Pewter',2727:'Blue',2728:'Pewter',2729:'Stone',
 2730:'Stone',2731:'Zinc',2766:'Slate',2767:'Stone',2768:'Slate',2769:'Pewter',2770:'Zinc',
 2771:'Tile',2772:'Zinc',2773:'Oxide',2774:'Slate',2775:'Pewter',2777:'Tile',2778:'Oxide',2779:'Stone'}



# Keep estimated corridors for siting buildings, but respect the actual pond banks on the ground.
visible_roads=[]
banks=unary_union([geom.buffer(6) for geom in water])
for q,w,p in roads:
 line=q.difference(banks) if p.get("highway")=="lane" else q
 for segment in getattr(line,"geoms",[line]):
  if segment.length>1:visible_roads.append((segment,w,p))
