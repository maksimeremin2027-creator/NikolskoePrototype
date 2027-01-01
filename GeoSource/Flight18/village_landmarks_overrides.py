"""Reference-informed Nikolskoe village landmarks. No third-party image pixels.
Two verified building IDs; one verified monument separately generated in Homes mesh."""
_VLM_POST='810456766'
_VLM_DK='1415972729'
_VLM_TARGETS={_VLM_POST,_VLM_DK}
_VLM_ORIG_HOUSE=house
_VLM_ORIG_FENCE=fence
_VLM_ORIG_EXTRAS=extras

def _vlm_replace(h,old,new=None):
 if h.id not in _VLM_TARGETS:return old(h)
 # Preserve original downstream random stream. Replacement never modifies other houses.
 lens=(len(vert),len(faces),len(slots));state0=random.getstate();c0=counts.copy()
 old(h);state1=random.getstate()
 del vert[lens[0]:];del faces[lens[1]:];del slots[lens[2]:]
 counts.clear();counts.update(c0);random.setstate(state0)
 try:
  if new:return new(h)
 finally:random.setstate(state1)

def _vlm_rect(x0,x1,y0,y1,z0,z1,mat):
 block((x0+x1)/2,(y0+y1)/2,z0,x1-x0,y1-y0,z1-z0,mat)

def _vlm_roof_piece(x0,x1,depth,z,ridge,mat,wall,capleft,capright):
 a=depth*.5
 v1,v2,v3,v4=[vertex(x,y,z) for x,y in [(x0,-a),(x1,-a),(x1,a),(x0,a)]]
 r0,r1=vertex(x0,0,z+ridge),vertex(x1,0,z+ridge)
 face([v1,v2,r1,r0],mat);face([r0,r1,v3,v4],mat)
 if capleft:face([v1,r0,v4],wall)
 if capright:face([v2,v3,r1],wall)

def _vlm_post(h):
 # West-facing facade. Building OSM 810456766, photo 2024 from southwest.
 # Approximate heights from door/window proportions; exact 26.42 x 13.84m plan preserved.
 theta=h.angle+math.pi;basis(h.x,h.y,h.floor,theta)
 A=h.a*.5;D=h.d*.5;zt=3.12
 block(0,0,-1.8,h.a,h.d,zt+1.8,'Whitewash')
 block(0,0,-.8,h.a+.08,h.d+.08,1.08,'RedMasonry')
 _vlm_roof_piece(-A-.19,0,h.d+.5,zt,2.52,'Tin','OldWood',True,False)
 _vlm_roof_piece(0,A+.19,h.d+.5,zt,2.52,'Slate','OldWood',False,True)
 block(0,0,zt+2.49,h.a+.45,.15,.11,'Pewter')
 for s in [-1,1]:block(0,s*(D+.14),zt-.12,h.a+.38,.12,.17,'OldWood')
 # White left and right plaster walls, with weathered exposed-brick entry strip.
 panel(-A*.33,-D-.018,.32,A*.78,0,2.42,'Plaster')
 panel(-A*.33,-D-.029,.31,A*.78,0,.37,'RedMasonry')
 # Left set of doors under shallow dark roof, right of them three tall frames.
 for s in [-.67,-.32]:
  x=A*s;block(x,-D-.055,.22,1.22,.13,2.14,'OldWood' if s<-.5 else 'Pale')
 block(-A*.48,-D-.63,2.64,A*.64,1.32,.11,'Slate')
 # Four visible window positions on the central/right front, varying width.
 for x,w in [(-A*.05,1.61),(A*.22,1.22),(A*.49,1.18),(A*.75,1.19)]:
  window(x,-D,.89,w,1.41)
 # Two green utility-door panels seen near right-centre.
 block(A*.55,-D-.045,.24,1.13,.14,1.64,'Sage')
 block(A*.55+.01,-D-.126,.29,.038,.06,1.54,'Panel')
 # Side windows: only one was directly visible in 2024.
 basis(h.x,h.y,h.floor,theta+math.pi/2);window(-D*.1,-A,.92,1.16,1.42)
 basis(h.x,h.y,h.floor,theta)
 # Distinct low red-brown open garden railing on facade side.
 # Rail kept only where source road buffer and building footprints allow.
 def localpt(x,y):return h.x+x*math.cos(theta)-y*math.sin(theta),h.y+x*math.sin(theta)+y*math.cos(theta)
 for x in np.linspace(-A+1,A-1,12):
  x=float(x);y=-D-2.45
  wx,wy=localpt(x,y)
  if blocks.distance(Point(wx,wy))<.8:continue
  basis(wx,wy,pt_height((wx,wy)),theta);block(0,0,-.14,.095,.095,.83,'Rust')
  if x < A-1.1:
   L=(2*A-2)/11;px,py=localpt(x+L,y)
   if blocks.distance(Point(px,py))<.8:continue
   dz=pt_height((px,py))-pt_height((wx,wy))
   for z in [.28,.65]:
    face([vertex(0,-.032,z),vertex(L,-.032,z+dz),vertex(L,-.032,z+dz+.065),vertex(0,-.032,z+.065)],'Rust')
    face([vertex(L,.032,z+dz),vertex(0,.032,z),vertex(0,.032,z+.065),vertex(L,.032,z+dz+.065)],'Rust')
   # June 2024: nested rectangular motifs in the open red-brown railing.
   # Use the same anchor, length and slope as existing safe rail section.
   for r0,r1 in [(.29,.71),(.40,.60)]:
    z0=.38 if r0<.3 else .43;z1=.59 if r0<.3 else .54
    for frac in [r0,r1]:
     block(L*frac,0,z0+dz*frac,.032,.041,z1-z0,'Rust')
    for zz in [z0,z1]:
     x0=L*r0;x1=L*r1
     for yy,sw in [(-.022,False),(.022,True)]:
      vv=[vertex(x0,yy,zz+dz*r0),vertex(x1,yy,zz+dz*r1),vertex(x1,yy,zz+dz*r1+.029),vertex(x0,yy,zz+dz*r0+.029)]
      face(vv[::-1] if sw else vv,'Rust')


def _vlm_dk(h):
 # OSM contour 1415972729, Yandex address point inside, photo 2024 post-renovation.
 theta=h.angle+math.pi
 basis(h.x,h.y,h.floor,theta)
 A=h.a*.5;D=h.d*.5
 # Ochre-painted plain single-story wall. Parapet screens shallow sloping roof.
 ht=3.68
 block(0,0,-1.6,h.a,h.d,ht+1.6,'Ochre')
 block(0,0,ht-.08,h.a+.17,h.d+.17,.115,'Charcoal')
 # Side wall triangles rise mildly at the back; no residential gable.
 for side in (-1,1):
  x=side*A
  vv=[vertex(x,-D,ht),vertex(x,D,ht),vertex(x,D,ht+.65)]
  face(vv if side>0 else vv[::-1],'Ochre')
 r=[vertex(x,y,z) for x,y,z in [(-A,-D,ht),(A,-D,ht),(A,D,ht+.63),(-A,D,ht+.63)]]
 face(r,'Charcoal')
 for x in (-A,A):block(x,D*.49,ht-.02,.13,D+.08,.09,'Charcoal')
 # The 2024 street-facing image: recessed entrance center-left, 3 tall narrow windows and right service door.
 # Use near-surface interior shadows to mimic recessed geometry without a real interior.
 y=-D-.075
 block(-A*.10,y,.15,1.53,.13,2.6,'Plaster')
 block(-A*.10,y-.083,.28,.96,.08,1.98,'Tin')
 panel(-A*.10,y-.14,1.38,.29,0,.41,'Glass')
 # Preserve the three-window rhythm and an unglazed mostly blank western half.
 for ratio in [.17,.39,.61]:
  x=A*ratio;w=.82;z=.72;wh=2.06
  block(x,y,z,w+.14,.12,wh+.1,'Whitewash')
  panel(x,y-.073,z+.055,w,0,wh,'Glass')
  panel(x,y-.084,z+.055,.057,0,wh,'Whitewash')
  panel(x,y-.084,z+.68,w,0,.070,'Whitewash')
  panel(x,y-.084,z+.18,w,0,.055,'Whitewash')
 block(A*.88,y,.18,.76,.14,1.89,'Tin')
 panel(A*.88,y-.085,1.10,.23,0,.39,'Glass')
 panel(A*.89,y-.086,2.85,.40,0,.25,'Onyx')
 block(-A*.1+.83,y-.068,1.62,.35,.035,.23,'Wine')
 for ratio in [-.61,.12,.42,.71,.90]:
  block(A*ratio,y-.075,3.04,.10,.10,.085,'Charcoal')
 # Small roof vents (2024); no roof tower.
 block(-A*.32,.24,ht,.42,.51,.73,'Tin')
 block(-A*.32,.24,ht+.7,.53,.62,.10,'Pewter')
 block(-A*.48,.30,ht,.31,.32,.49,'Ochre')
 # Thin visible dark corner downspout, June 2024.
 block(A-.115,-D-.12,.13,.074,.09,ht-.22,'Charcoal')
 # Accessible paved ramp and landing to the main entrance.
 # Terrain-following outdoor apron stays in public building approach; no synthetic fence/vegetable beds.
 def world(x,y):return h.x+x*math.cos(theta)-y*math.sin(theta),h.y+x*math.sin(theta)+y*math.cos(theta)
 def ramp_z(x,y):
  return pt_height(world(x,y)) - h.floor

 # Public grey paved forecourt visible across front. Its exact dimensions
 # are unknown; conservative narrow strip, terrain-following and road/house clipped.
 from shapely.geometry import Polygon
 from shapely.ops import triangulate
 obstacle=[k.s for k in homes if k.id!=h.id and k.s.distance(h.s)<5.0]
 # Dimensions 2.45m are a visual estimate, not mapped contour.
 nx=max(1,int(math.ceil(2*A/.8)))
 for i in range(nx):
  x0=-A+2*A*i/nx;x1=-A+2*A*(i+1)/nx
  for y0,y1 in [(-D-2.45,-D-1.6),(-D-1.6,-D-.85),(-D-.85,-D-.18)]:
   # Retain raised ramp/landing. A thin ground overlay must not z-fight it.
   if x0 < -A*.05+.65 and x1 > -A*.92-.25 and y0 < -D-.27 and y1 > -D-1.36:continue
   pp=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
   poly=Polygon([world(x,y) for x,y in pp])
   if blocks.intersects(poly) or any(sh.intersects(poly) for sh in obstacle):continue
   face([vertex(x,y,ramp_z(x,y)+.029) for x,y in pp],'VLMPaving2024')
 # gently sloped platform height relative to existing terrain
 xs=np.linspace(-A*.92,-A*.05,9)
 ya=-D-1.36;yb=-D-.27
 ground=[ramp_z(float(x),ya) for x in xs]
 heights=np.linspace(ground[0]+.09,max(.18,ground[-1]+.18),len(xs))
 for i in range(len(xs)-1):
  x0,x1=float(xs[i]),float(xs[i+1]);z0,z1=float(heights[i]),float(heights[i+1])
  face([vertex(x0,ya,z0),vertex(x1,ya,z1),vertex(x1,yb,z1),vertex(x0,yb,z0)],'Stone')
  face([vertex(x0,ya,z0-.13),vertex(x1,ya,z1-.13),vertex(x1,ya,z1),vertex(x0,ya,z0)],'Charcoal')
  for yy in (ya,yb):
   for j in [0,.48,.86]:
    if j==0:
     block(x0,yy,z0,.046,.046,.86,'Onyx')
    else:
     face([vertex(x0,yy-.026,z0+j),vertex(x1,yy-.026,z1+j),vertex(x1,yy-.026,z1+j+.055),vertex(x0,yy-.026,z0+j+.055)],'Onyx')
     face([vertex(x1,yy+.026,z1+j),vertex(x0,yy+.026,z0+j),vertex(x0,yy+.026,z0+j+.055),vertex(x1,yy+.026,z1+j+.055)],'Onyx')
 block(-A*.07,(ya+yb)*.5,.03,1.22,yb-ya,.15,'Stone')

def _vlm_new_house(h):
 if h.id==_VLM_POST:return _vlm_post(h)
 if h.id==_VLM_DK:return _vlm_dk(h)

def house(h):return _vlm_replace(h,_VLM_ORIG_HOUSE,_vlm_new_house)
def fence(h):
 # DK's residential fence not consistent with public open apron.
 if h.id==_VLM_DK:return _vlm_replace(h,_VLM_ORIG_FENCE)
 return _VLM_ORIG_FENCE(h)
def extras(h):
 # Preserve all other garden geometry; remove fictitious DK domestic plots/sheds.
 if h.id==_VLM_DK:return _vlm_replace(h,_VLM_ORIG_EXTRAS)
 return _VLM_ORIG_EXTRAS(h)

def village_memorial():
 """Standalone additive landmark. Yandex memorial 180594832222; Street View 2013 confirms the obelisk."""
 cx,cy=xy((37.172987,54.050312))
 p=Point(cx,cy)
 q,w,props=min(roads,key=lambda r:r[0].distance(p))
 from shapely.ops import nearest_points
 roadpt=nearest_points(p,q)[1]
 dx,dy=roadpt.x-cx,roadpt.y-cy
 theta=math.atan2(dx,-dy)
 g=pt_height((cx,cy))
 basis(cx,cy,g,theta)
 # simple white cuboid, pyramidal obelisk, grey cornice and red metal star.
 block(0,0,-.04,1.56,1.56,.14,'Whitewash')
 block(0,0,.10,1.06,1.06,1.15,'Whitewash')
 block(0,0,1.19,1.14,1.14,.17,'Pewter')
 b=[vertex(x,y,1.36) for x,y in [(-.55,-.55),(.55,-.55),(.55,.55),(-.55,.55)]]
 apex=vertex(0,0,2.95)
 for j in range(4):face([b[j],b[(j+1)%4],apex],'VLMStela2024')
 block(0,0,2.93,.035,.035,.18,'Rust')
 # five-point star, thickness 5cm, red enamel.
 rings=[]
 for yy in [-.04,.04]:
  rings.append([vertex((.25 if i%2==0 else .104)*math.cos(math.pi/2+math.pi*i/5),yy,3.24+(.25 if i%2==0 else .104)*math.sin(math.pi/2+math.pi*i/5)) for i in range(10)])
 face(rings[0],'Wine');face(rings[1][::-1],'Wine');connect(rings[0],rings[1],'Wine')
 # Red plaque with subtle gilt frame; illegible letters deliberately omitted.
 block(0,-.548,.72,.54,.038,.27,'Gilt')
 block(0,-.572,.744,.48,.01,.222,'Wine')
 # Short terrain-following route from the obelisk to road shoulder; exact width estimate.
 def world(x,y):return cx+x*math.cos(theta)-y*math.sin(theta),cy+x*math.sin(theta)+y*math.cos(theta)
 L=min(9.4,max(3.0,math.hypot(dx,dy)-w/2-2.5))
 ys=np.linspace(-.75,-L,12)
 for y0,y1 in zip(ys,ys[1:]):
  y0=float(y0);y1=float(y1)
  pp=[(x,y) for x,y in [(-.8,y1),(.8,y1),(.8,y0),(-.8,y0)]]
  # Skip a segment if the actual road clearance mask is violated.
  if any(blocks.covers(Point(world(x,y))) for x,y in pp):continue
  face([vertex(x,y,pt_height(world(x,y))-g+.044) for x,y in pp],'Stone')
  for x in [-.91,.91]:
   for yy in [y0,y1]:
    # White edging set directly on local terrain.
    wz=pt_height(world(x,yy))-g
    block(x,yy,wz-.035,.13,abs(y1-y0)*.52,.11,'Whitewash')

