"""Regional landscape visual layer based on OSM vector classes and authored palettes.
No satellite raster, no road or elevation edits. Core house-review area preserved."""
from PIL import Image,ImageDraw,ImageFilter
import math
import numpy as np
import shapely
from shapely.geometry import box,LineString
from shapely.ops import unary_union

CORE=(-390,-555,475,545)
LIMIT=box(-1500,-1500,1500,1500)

def polygons(s):
    if s.is_empty:return
    if s.geom_type=='Polygon':yield s
    elif hasattr(s,'geoms'):
        for g in s.geoms:yield from polygons(g)
def lines(s):
    if s.is_empty:return
    if s.geom_type=='LineString':yield s
    elif hasattr(s,'geoms'):
        for g in s.geoms:yield from lines(g)

def regionalize(im, span,cx,cy,fields,forest,water,settlements,roads,buildings):
    """Composite only ground color, not nav map. Softly transition from reviewed core."""
    size=im.width
    n=min(size,2048)
    mpp=span/n
    def pix(xy):
        return (round(n*(.5+(xy[0]-cx)/span)),round(n*(.5-(xy[1]-cy)/span)))
    def mask(poly):
        a=Image.new('L',(n,n));d=ImageDraw.Draw(a)
        for g in polygons(poly.intersection(LIMIT)):
            d.polygon([pix(p) for p in g.exterior.coords],255)
            for hole in g.interiors:d.polygon([pix(p) for p in hole.coords],0)
        return a
    layer=Image.new('RGB',(n,n),(77,92,51))
    def blend(poly,col,radius):
        nonlocal layer
        a=mask(poly)
        if radius:a=a.filter(ImageFilter.GaussianBlur(radius/mpp))
        layer=Image.composite(Image.new('RGB',(n,n),col),layer,a)
    # Broad field colour differences are visual estimates, not agricultural records.
    for s in fields:
        c=s.centroid
        if c.y>1250:col=(94,99,68)
        elif c.y>550:col=(125,111,89)
        elif c.x<0:col=(80,99,59)
        else:col=(91,91,67)
        blend(s,col,7.0)
    # A varied 8–20 m green transition through real forest edges.
    for s in forest:
        blend(s.buffer(9),(58,79,49),6.0)
        blend(s,(40,59,39),4.0)
    # Floodplain is more muted and less dense than forest; do not make river wide artificially.
    for s in water:
        large=s.area>50000
        blend(s.buffer(15 if large else 8),(86,101,64) if large else (75,94,53),4.0)
        blend(s.buffer(4.5 if large else 3.2),(64,78,50),2.1)
        blend(s,(35,63,61),.38)
    d=ImageDraw.Draw(layer)
    # Ground-only traces under actual road mesh; no changed path, collision or width data.
    # OSM tracks with unspecified surface receive conservative dirt/grass interpretation.
    for s,w,p in roads:
        if p.get('bridge')=='yes':continue
        how,surf=p.get('highway'),p.get('surface')
        if how=='lane':continue
        for line in lines(s.intersection(LIMIT)):
            points=[pix(p0) for p0 in line.coords]
            if surf=='asphalt' or how in ('secondary','tertiary'):
                d.line(points,fill=(109,109,84),width=max(2,round((w+2.7)/mpp)),joint='curve')
                d.line(points,fill=(79,78,73),width=max(2,round(w/mpp)),joint='curve')
            elif how=='track':
                d.line(points,fill=(103,103,71),width=max(1,round((w+.8)/mpp)),joint='curve')
                for side in (-.77,.77):
                    for track in lines(line.offset_curve(side)):
                        d.line([pix(xy) for xy in track.coords],fill=(144,129,91) if surf=='ground' else (129,121,86),width=max(1,round(.7/mpp)))
            elif how=='path' and surf=='grass':
                d.line(points,fill=(100,113,72),width=1)
            else:
                d.line(points,fill=(104,106,77),width=max(1,round((w+.8)/mpp)))
                d.line(points,fill=(136,124,91),width=max(1,round(w/mpp)))
    # Protect all mapped/estimated homes, settlements, and the reviewed core.
    # Preserve the detailed pre-existing lot map in these cells, including R01/R08–10.
    preserve=mask(box(*CORE))
    protected=unary_union([s.buffer(10) for s in settlements]+[s.buffer(16) for _,s,_ in buildings])
    preserve=Image.fromarray(np.maximum(np.asarray(preserve),np.asarray(mask(protected))))
    preserve=preserve.filter(ImageFilter.GaussianBlur(12/mpp))
    outer=Image.fromarray(255-np.asarray(preserve))
    # No re-randomization of the original texture; the inherited fine grain is added afterwards.
    layer4=layer.resize((size,size),Image.Resampling.BICUBIC)
    merged=Image.composite(layer4,im,outer.resize((size,size),Image.Resampling.BICUBIC))
    # Small shore-specific exception to the protected core. No new water extent;
    # only grass/bank colour transitions on already mapped shores outside roads and houses.
    wet=unary_union(water)
    dry=wet.buffer(7.5).difference(wet).intersection(box(*CORE))
    no_touch=unary_union([q.buffer(w/2+3) for q,w,_ in roads]+[s.buffer(10) for _,s,_ in buildings])
    dry=dry.difference(no_touch)
    edge=mask(dry).filter(ImageFilter.GaussianBlur(1.0/mpp))
    keep=mask(no_touch.union(wet))
    edge=Image.fromarray(np.minimum(np.asarray(edge),255-np.asarray(keep)))
    return Image.composite(layer4,merged,edge.resize((size,size),Image.Resampling.BICUBIC))

def regional_trees(groves,forests,waters,fields):
    """Adjust existing outlying instance sizes to improve field/forest edge silhouette.
    Do not add a single point, remove any tree, change RNG or touch core / buildings."""
    woods=unary_union(forests);wet=unary_union(waters);farmland=unary_union(fields)
    outline=woods.boundary
    for g in (woods,wet,farmland):shapely.prepare(g)
    n=0;fringe=0;bank=0
    for name,instances in groves.items():
        if not instances or not name.rsplit('_',1)[-1].isdigit() or int(name.rsplit('_',1)[-1])>=6:continue
        data=np.asarray(instances,dtype=float);xy=data[:,:2]
        x,y=xy.T
        outside=(x<CORE[0])|(x>CORE[2])|(y<CORE[1])|(y>CORE[3])
        if not outside.any():continue
        pts=shapely.points(x,y)
        inwood=shapely.contains_xy(woods,x,y)
        infield=shapely.contains_xy(farmland,x,y)
        waterdist=shapely.distance(wet,pts)
        edgedist=shapely.distance(outline,pts)
        for i in np.flatnonzero(outside):
            old=data[i,4];new=old
            # Outside field stands not confirmed by forest vector are reduced to less intrusive,
            # existing scrub-scale vegetation (position unchanged). Distinct treelines preserved.
            if infield[i] and not inwood[i] and waterdist[i]>35:
                new=min(old,3.8+1.5*(math.sin(x[i]*.026+y[i]*.035)+1)/2);n+=1
            elif inwood[i] and edgedist[i]<13:
                new=old*(.73+.27*min(1,edgedist[i]/13));fringe+=1
            elif not inwood[i] and waterdist[i]<30:
                new=min(old,5+2*(math.sin(x[i]*.045)+1)/2);bank+=1
            if new<old:instances[i][4]=round(float(new),3)
    print('REGIONAL_TREE_SCALE',n,fringe,bank)
    return dict(field_candidates=n,forest_fringe=fringe,bank_candidates=bank)
