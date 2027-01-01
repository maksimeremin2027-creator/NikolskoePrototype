"""Visual-only approximate eastern dirt connection; OSM endpoints, no copied imagery.
No modification to road/visible_roads, navigation map, collision, trees or traffic.
"""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from shapely.geometry import LineString

ENDS=('380706773','380706772')
def path(roads):
 a,b=[np.array(next(q.coords[-1] for q,w,p in roads if p.get('osm_id')==k),dtype=float) for k in ENDS]
 # Source confirms a soft eastward curve, not exact geometry. The two coarse
 # control offsets are generated to retain existing field vegetation and lots.
 c1=a+np.array((6.,-14.));c2=b+np.array((35.,5.))
 t=np.linspace(0,1,81).reshape((-1,1))
 q=LineString((1-t)**3*a+3*(1-t)**2*t*c1+3*(1-t)*t*t*c2+t**3*b)
 return q
def paint(im,roads,homes,water,span=3000,cx=0,cy=0,return_mask=False):
 q=path(roads)
 buff=q.buffer(2.4)
 assert not any(buff.intersects(h.s) or (h.lot is not None and buff.intersects(h.lot)) for h in homes)
 assert not any(buff.intersects(k) for k in water)
 # Route consists of narrow worn dirt on existing terrain with feathered edge.
 # Neither building setback nor preservation of traversability asserts access rights.
 n=im.width; assert im.size==(n,n) and span==3000 and (cx,cy)==(0,0)
 def pix(p):return (n*(.5+(p[0]-cx)/span),n*(.5-(p[1]-cy)/span))
 coords=[pix(x) for x in q.coords]
 bounds=(int(min(x for x,y in coords))-8,int(min(y for x,y in coords))-8,int(max(x for x,y in coords))+9,int(max(y for x,y in coords))+9)
 x0,y0,x1,y1=bounds;ww=x1-x0;hh=y1-y0
 # Supersample in cropped window to preserve every pixel outside this narrow band.
 scale=5
 mask=Image.new('L',(ww*scale,hh*scale));d=ImageDraw.Draw(mask)
 local=[((x-x0)*scale,(y-y0)*scale) for x,y in coords]
 d.line(local,fill=180,width=max(1,round(3.1*n/span*scale)),joint='curve')
 d.line(local,fill=245,width=max(1,round(2.1*n/span*scale)),joint='curve')
 mask=mask.filter(ImageFilter.GaussianBlur(.35*n/span*scale)).resize((ww,hh),Image.Resampling.LANCZOS)
 # Preserve natural texture grain. Blend warm worn-earth hue with underlying
 # generated ground instead of making a bright, flat road stripe.
 crop=im.crop(bounds).convert('RGB'); a=np.asarray(crop,dtype=np.float32)
 mean=a.mean(axis=2);v=np.clip(mean-np.median(mean),-12,12)
 soil=np.stack([136+v*.80,117+v*.78,83+v*.72],axis=2)
 out=im.copy();out.paste(Image.composite(Image.fromarray(np.uint8(np.clip(soil,0,255))),crop,mask),bounds)
 if return_mask:return out,mask,bounds,q
 return out

def apply_surfaces(src):
 anchor=" return Image.fromarray(np.uint8(np.clip(a,0,255)))"
 if src.count(anchor)!=1:raise ValueError('Surface return anchor changed')
 return src.replace(anchor," out=Image.fromarray(np.uint8(np.clip(a,0,255)))\n if span==3000 and not nav and cx==0 and cy==0:\n  from outskirts_link_visual import paint\n  out=paint(out,roads,homes,water,span,cx,cy)\n return out",1)
