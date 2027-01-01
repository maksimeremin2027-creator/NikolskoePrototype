from data import *
from parcels import homes
from regional_landscape11 import regionalize
from central_reference11 import CENTRAL_DRIVEWAY,CENTRAL_GRAVEL_APRON,DRUZHBY_OSM_ID,field_west,field_east
from shapely import contains_xy
from PIL import ImageFont
rng=np.random.default_rng(42)
random.seed(42)
# Rasterize original vector layers in local metres. No imagery in game files.
def drawmap(size,span,cx,cy,nav):
 def pix(pt):return (round(size*(.5+(pt[0]-cx)/span)),round(size*(.5-(pt[1]-cy)/span)))
 def verts(seq):return [pix(p) for p in seq]
 def fill(s,col):
  if s.is_empty:return
  if s.geom_type=='Polygon':d.polygon(verts(s.exterior.coords),fill=col)
  elif hasattr(s,'geoms'):
   for geom in s.geoms:fill(geom,col)
 def stroke(s,col,width):d.line(verts(s.coords),fill=col,width=max(1,round(width*size/span)),joint='curve')
 im=Image.new('RGB',(size,size),(39,64,61) if nav else (86,104,53));d=ImageDraw.Draw(im)
 for s in fields:fill(s,(65,80,68) if nav else random.choice([(126,108,66),(130,120,67),(116,115,53),(142,113,72)]))
 for s in settlements:fill(s,(66,91,79) if nav else (79,101,56))
 for s in forest:fill(s,(25,52,48) if nav else (42,68,35))
 if not nav:
  for h in homes:
   if not h.lot:continue
   fill(h.lot,random.choice([(62,83,42),(79,99,51),(72,88,45),(93,102,52),(74,95,46),(62,86,42),(64,87,52)]))
   stroke(h.lot.exterior,(44,64,33),1.1)
   fill(h.s.buffer(1.42),(109,103,71))
   for path,w in h.paths:stroke(path,(153,132,95),w+.42)
   for x,y,a,b in ([] if h.id=='304' else h.beds):
    fill(h.world(box(x-a/2-.42,y-b/2-.42,x+a/2+.42,y+b/2+.42)),(82,59,38))
   for x,y,a,b in ([] if h.id=='304' else h.sheds):
    fill(h.world(box(x-a/2-.73,y-b/2-.73,x+a/2+.73,y+b/2+.73)),(93,78,59))
   for xy in h.trees:fill(Point(xy).buffer(1.89),(44,67,33))
  for i,s,b in buildings:
   if -290<s.centroid.x<380 and -525<s.centroid.y<510:continue
   if s.area>650 or i=='291375673':continue
   rect=list(s.minimum_rotated_rectangle.exterior.coords)
   a,b=np.array(rect[0]),np.array(rect[1]);v=(b-a)/np.linalg.norm(b-a);n=np.array([-v[1],v[0]])
   mid=np.array(s.centroid.coords[0]);l=random.uniform(10,18);r=random.uniform(10,18)
   def yard(x0,x1,y0,y1,color):d.polygon(verts([mid+v*x+n*y for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]),fill=color)
   yard(-l,l,-r,r,random.choice([(73,94,46),(90,109,57),(75,96,60),(97,111,58),(72,88,43)]))
   yard(-l,-l+1,-r,r,(50,68,34))
   for j in range(3):yard(-l+2,-l+7,-r+2+j*2,-r+3.4+j*2,random.choice([(85,71,41),(104,97,53),(61,85,34)]))
 for s in water:
  if not nav:fill(s.buffer(5),(50,77,44))
  fill(s,(55,152,188) if nav else (30,65,66))
 for s,width,p in visible_roads:
  if p.get('bridge')=='yes' and not nav:continue
  if nav:
   if width>=3:stroke(s,(255,214,124) if width>=5 else (163,186,165),max(width,span*.002))
  else:
   if p.get('osm_id')==DRUZHBY_OSM_ID:
    for west in field_west(s):
     # Keep underlying vegetation, paint only two thin worn tracks.
     for off in (-1.,1.):
      from central_reference11 import segments
      for side in segments(west.offset_curve(off)):
       stroke(side,(114,101,70),.83)
    for east in field_east(s):stroke(east,(113,107,84),width)
    continue
   if width>=5:stroke(s,(90,104,59) if p.get('osm_id')=='1415972714' else (134,121,90),width+4.0)
   elif width>=3:stroke(s,(136,118,82),width+.8)
   stroke(s,(72,73,71) if width>=5 else (152,128,92),width)
 if not nav:
  stroke(CENTRAL_DRIVEWAY,(104,95,67),2.6)
  stroke(CENTRAL_GRAVEL_APRON,(137,126,101),4.4)
 if nav:
  for _,s,_ in buildings:fill(s,(219,220,203))
  font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',round(size*.027))
  for x,y,t in [(84,-75,'2'),(575,158,'3'),(-65,50,'4'),(76,-195,'5'),(-204,238,'6'),(-151,133,'7')]:
   a,b=pix((x,y));r=size*.021
   d.ellipse((a-r,b-r,a+r,b+r),fill=(255,209,111),outline=(15,35,38),width=4)
   d.text((a,b),t,font=font,anchor='mm',fill=(13,34,36))
  return im
 im=regionalize(im,span,cx,cy,fields,forest,water,settlements,visible_roads,buildings)
 # Colour variation from low-frequency patches down to individual texels.
 a=np.asarray(im.filter(ImageFilter.GaussianBlur(.50))).astype(np.float32)
 grain=np.zeros((size,size),dtype=np.float32)
 for res,amp in [(22,6),(90,5),(370,4),(1600,4),(size,5)]:
  grain+=np.asarray(Image.fromarray(rng.normal(0,amp,(res,res)).astype('f')).resize((size,size),Image.Resampling.BICUBIC))
 a+=grain[:,:,None]*np.array([.92,1,.65],dtype='f')
 out=Image.fromarray(np.uint8(np.clip(a,0,255)))
 if span==3000 and not nav and cx==0 and cy==0:
  from outskirts_link_visual import paint
  out=paint(out,roads,homes,water,span,cx,cy)
 return out
if __name__=='__main__':
 drawmap(1024,1440,100,0,True).save(O/'T_Centre.png')
 drawmap(1024,3000,0,0,True).save(O/'T_Area.png')
 drawmap(4096,3000,0,0,False).save(O/'T_Ground.png')

def pointer():
 im=Image.new('RGBA',(128,128))
 d=ImageDraw.Draw(im)
 d.polygon([(64,1),(122,122),(64,100),(6,122)],fill='#071c26')
 d.polygon([(64,17),(108,109),(64,91),(20,109)],fill='#f3ffff')
 d.polygon([(64,32),(95,97),(64,84),(33,97)],fill='#14e6d6')
 im.save(O/'T_Pointer.png')
if __name__=='__main__':pointer()


