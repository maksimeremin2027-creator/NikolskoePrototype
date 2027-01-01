"""Historically referenced church corrections. Procedural original geometry, no image pixels.
Form is approximate, based on 2024 north facade photos and open OSM outline.
This module is included only into scene.py immediately before home generation."""
def church():
 # Center/orientation from baseline OSM way 291375673 (40.07 m x 14.21 m).
 cx,cy=83.465145,-75.631780
 theta=.226958
 # Existing terrain samples: keep same map placement; stone base buries into real relief.
 basez=pt_height((cx,cy))+.25
 def basec():basis(cx,cy,basez,theta)
 basec()
 # Helpers: solid facade volumes, pale weathered stone footing and red brick courses.
 def rect(x0,x1,y0,y1,z0,z1,mat):
  block((x0+x1)/2,(y0+y1)/2,z0,x1-x0,y1-y0,z1-z0,mat)
 def boxcourse(x0,x1,y0,y1,z,depth,mat='RedMasonry'):
  rect(x0-depth,x1+depth,y0-depth,y1+depth,z,z+.13,mat)
 def extrusion(rings,mat):
  prev=None
  for ring in rings:
   cur=[vertex(*pt) for pt in ring]
   if prev is not None:connect(prev,cur,mat)
   prev=cur
  face(prev,mat)
 def rr(x,y,w,d,z):
  return [(x+sx*w*.5,y+sy*d*.5,z) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 def oval(x,y,rx,ry,z,n=24):
  return [(x+rx*math.cos(2*math.pi*i/n),y+ry*math.sin(2*math.pi*i/n),z) for i in range(n)]
 # Keel-shaped profile: steep eaves and distinctly pointed apex,
 # matching the 2024 photo rather than a smooth semicircular disk.
 def keel(t):return max(0.,1.-abs(math.cos(t)))**.58
 def half_oval(x,y,rx,ry,z,n=18):
  return [(x+rx*math.cos(-math.pi/2+math.pi*i/n),y+ry*math.sin(-math.pi/2+math.pi*i/n),z) for i in range(n+1)]
 # Low refectory, tall main square, west tower base -- exact OSM perimeter held to tolerance.
 ax0,ax1=-18.36,-1.55
 bx0,bx1=-1.55,11.12
 y0,y1=-7.10,7.10
 navez,mainz=6.45,9.30
 for x0,x1,zt in [(ax0,ax1,navez),(bx0,bx1,mainz)]:
  rect(x0,x1,y0,y1,-1.8,.74,'Stone')
  rect(x0,x1,y0,y1,.74,zt,'RedMasonry')
  for bandz in [.73,1.56,zt-.44,zt-.23]:
   boxcourse(x0,x1,y0,y1,bandz,.095 if bandz<2 else .16,'LightBrick' if bandz==1.56 else 'RedMasonry')
 # Weathered limestone foundation and thin dark metal eaves.
 extrusion([rr((ax0+ax1)/2,0,ax1-ax0+.45,14.61,navez-.035),rr((ax0+ax1)/2,0,ax1-ax0-.4,12.85,navez+.55),rr((ax0+ax1)/2,0,ax1-ax0-2.0,.38,navez+1.54)],'Slate')
 # Main low curved four-sided roof (not a fictitious tall steeple or onion dome).
 # Historical 2010/2024 curved main shell; candidate proportion, not survey.
 # Exact rectangular eave held; rounded-superellipse rings above smooth shell.
 _roof_rise,_roof_cap=3.45,0.28
 def _roof_ring(t):
  a,b=(bx1-bx0+.38)/2,14.6/2
  if t==0:f=1.
  else:f=math.sqrt(max(0.,1-(1-_roof_cap*_roof_cap)*t*t))-.07*(1-math.exp(-10*t))*(1-t)
  p=2.+10.*(1-t)**3
  ring=[]
  for i in range(32):
   a0=2*math.pi*i/32;cc,ss=math.cos(a0),math.sin(a0)
   scale=max(abs(cc),abs(ss)) if t==0 else (abs(cc)**p+abs(ss)**p)**(1/p)
   ring.append(((bx0+bx1)/2+a*f*cc/scale,b*f*ss/scale,mainz-.04+_roof_rise*t))
  return ring
 extrusion([_roof_ring(t) for t in (0, 0.06, 0.12, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.88, 0.94, 1.0)],'Slate')
 # East semicircular sanctuary with straight intermediate extension, OSM boundary at x=20.04.
 rect(11.04,15.92,-4.34,4.64,-1.8,.74,'Stone')
 rect(11.04,15.92,-4.34,4.64,.74,5.6,'RedMasonry')
 extrusion([half_oval(15.90,.15,4.10,4.49,-1.8),half_oval(15.90,.15,4.10,4.49,.74)],'Stone')
 extrusion([half_oval(15.90,.15,4.10,4.49,.74),half_oval(15.90,.15,4.10,4.49,5.62)],'RedMasonry')
 for z in [.74,1.56,5.37,5.55]:
  extrusion([half_oval(15.90,.15,4.19,4.57,z),half_oval(15.90,.15,4.19,4.57,z+.105)],'LightBrick' if z==1.56 else 'RedMasonry')
 rect(10.98,15.90,-4.50,4.80,5.62,5.80,'Slate')
 extrusion([half_oval(15.90,.15,4.21,4.64,5.67),half_oval(15.90,.15,3.66,4.04,6.09),half_oval(15.90,.15,2.1,2.32,6.54),half_oval(15.90,.15,.18,.2,6.8)],'Slate')
 # Connect apse roof between sanctuary and rounded end.
 extrusion([rr(13.45,.15,4.99,9.25,5.68),rr(13.45,.15,4.99,8.05,6.09),rr(13.45,.15,4.99,4.64,6.54),rr(13.45,.15,4.99,.40,6.8)],'Slate')
 # Small green apse finial and thin cross clearly silhouetted in June 2024.
 # This is not a new large main-room dome.
 extrusion([oval(15.90,.15,.13,.13,6.77,12),oval(15.90,.15,.13,.13,6.89,12)],'Gilt')
 extrusion([oval(15.90,.15,.13,.13,6.87,16),oval(15.90,.15,.26,.26,6.99,16),oval(15.90,.15,.25,.25,7.12,16),oval(15.90,.15,.12,.12,7.25,16),oval(15.90,.15,.045,.045,7.33,16)],'Fir')
 block(15.90,.15,7.30,.034,.034,.63,'Gilt')
 block(15.90,.15,7.67,.35,.027,.028,'Gilt')
 # Arched openings: recessed-looking dark panels, mullions and an offset brick voussoir ring.
 # All four surface orientations use a local 2-D rectangle mapping.
 def arch(x,y,z,w,ht,side,mat='Glass',trim='RedMasonry',mullion=True,pointed=False):
  start_faces=len(faces)
  dx,dy=math.cos(side),math.sin(side);nx,ny=-dy,dx
  def v(u,zz,off=0):return vertex(x+dx*u+nx*off,y+dy*u+ny*off,z+zz)
  rad=w*.5;s=ht-rad
  # Only source-visible north facade and north-facing apse.
  source_fan=(abs(side)<1.e-7 and abs(y-7.14)<.004 and abs(z-1.83)<.003 and w in (1.15,1.52)) or (abs(side+math.pi/4)<1.e-7 and abs(z-1.8)<.003 and abs(w-1.43)<.003)
  # The pointed portico has a modest tip; regular windows are rounded at the top.
  def archpts(r,extra):
   return [(r*math.cos(math.pi*i/16),s+r*math.sin(math.pi*i/16)*(1.55 if pointed else 1)+extra) for i in range(17)]
  outer=archpts(rad+.22,0);inner=archpts(rad,0)
  pt=[v(-rad,0),v(rad,0),v(rad,s)]+[v(u,zv) for u,zv in inner[1:-1]]+[v(-rad,s)]
  # use reverse orientation when needed, but geometry visible in all camera orientations.
  face(pt,mat)
  for i in range(16):
   u,zv=outer[i];u1,zv1=outer[i+1];a,b=inner[i];a1,b1=inner[i+1]
   face([v(u,zv,.023),v(u1,zv1,.023),v(a1,b1,.025),v(a,b,.025)],trim)
   # individual mortar-like radial cuts, not photo texture
   d=.018
   face([v(u-d,zv,.029),v(u+d,zv,.029),v(a+d,b,.029),v(a-d,b,.029)],'OldWood')
  for sign in (-1,1):
   a=rad*sign;b=(rad+.22)*sign
   face([v(a,0,.023),v(b,0,.023),v(b,s,.023),v(a,s,.023)],trim)
  if mullion:
   for zz in (s*.52,s):
    face([v(-rad,zz-.025,.031),v(rad,zz-.025,.031),v(rad,zz+.025,.031),v(-rad,zz+.025,.031)],'OldWood')
   face([v(-.026,.03,.031),v(.026,.03,.031),v(.026,s+rad*.97,.031),v(-.026,s+rad*.97,.031)],'OldWood')
  # Source fanlights: two diagonal spokes plus existing central one.
  if source_fan:
   for ang in (math.pi/4,3*math.pi/4):
    ax,az=0.,s+.008
    bx=(rad-.022)*math.cos(ang);bz=s+(rad-.022)*math.sin(ang)
    L=math.hypot(bx-ax,bz-az);px=-(bz-az)/L*.021;pz=(bx-ax)/L*.021
    face([v(ax+px,az+pz,.036),v(bx+px,bz+pz,.036),v(bx-px,bz-pz,.036),v(ax-px,az-pz,.036)],'OldWood')
  # masonry sill
  face([v(-rad-.1,-.04,.04),v(rad+.1,-.04,.04),v(rad+.1,.045,.04),v(-rad-.1,.045,.04)],'LightBrick')
  for fi in range(start_faces,len(faces)):faces[fi].reverse() # normal points along outward +N
 # Direct 2024 north photo002 confirms visible pointed layered surround
 # and open pale leaves. Exact north closed leaf shape/hinge pose unknown;
 # 2019 close-up likely SOUTH and not direct north proof. HOLD leaf geometry.
 def north_portal(x,y):
  z=.83;radius=1.075;spring=2.075;rise=radius*1.55
  def v(u,zz,off=0):return vertex(x+u,y+off,z+zz)
  def fq(coords,mat):
   area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(coords,coords[1:]+coords[:1]));assert abs(area)>1.e-10
   ids=[v(*p) for p in coords];face(ids[::-1] if area>0 else ids,mat)
  # Retain exact original dark aperture geometry/slot, no interior or leaf.
  inner=[(radius*math.cos(math.pi*i/16),spring+radius*math.sin(math.pi*i/16)*1.55) for i in range(17)]
  pt=[v(-radius,0),v(radius,0),v(radius,spring)]+[v(u,zv) for u,zv in inner[1:-1]]+[v(-radius,spring)]
  face(pt[::-1],'Slate')
  # Approximate visible north surround proportions, no measured dimensions.
  profiles=((radius,rise,0.),(1.275,1.76,.30),(1.49,1.91,.65),(1.68,2.075,1.))
  offsets=(.025,.095,.154,.211)
  def arc(p,a,off):
   r,h,b=p;return (r*math.cos(a),spring+h*((1-b)*math.sin(a)+b*keel(a)),off)
  # Three modeled brick reveal bands; retain footprint, aperture and sill.
  for layer in range(3):
   inner,outer=profiles[layer],profiles[layer+1];oldoff,off=offsets[layer],offsets[layer+1]
   for i in range(16):
    a,b=math.pi*i/16,math.pi*(i+1)/16
    fq([arc(outer,a,off),arc(outer,b,off),arc(inner,b,off),arc(inner,a,off)],'RedMasonry')
    face([v(*p) for p in [arc(inner,a,oldoff),arc(inner,b,oldoff),arc(inner,b,off),arc(inner,a,off)]],'RedMasonry')
   for sign in (-1,1):
    u0,u1=sign*inner[0],sign*outer[0]
    fq([(u0,0,off),(u1,0,off),(u1,spring,off),(u0,spring,off)],'RedMasonry')
    qq=[(u0,0,oldoff),(u0,spring,oldoff),(u0,spring,off),(u0,0,off)]
    face([v(*p) for p in (qq if sign==1 else qq[::-1])],'RedMasonry')
  for i in range(16):
   a,b=math.pi*i/16,math.pi*(i+1)/16
   face([v(*p) for p in [arc(profiles[-1],a,.211),arc(profiles[-1],b,.211),arc(profiles[-1],b,-.035),arc(profiles[-1],a,-.035)]],'RedMasonry')
  for sign in (-1,1):
   u=sign*profiles[-1][0];coords=[(u,0,-.035),(u,spring,-.035),(u,spring,.211),(u,0,.211)]
   face([v(*p) for p in (coords if sign==-1 else coords[::-1])],'RedMasonry')
  # Original sill, threshold and steps exact; pale open leaves remain HOLD.
  fq([(-1.175,-.04,.04),(1.175,-.04,.04),(1.175,.045,.04),(-1.175,.045,.04)],'LightBrick')
 def pilaster(x,y,z0,z1,w,d):
  block(x,y,z0,w,d,z1-z0,'RedMasonry')
  block(x,y,z1-.07,w+.22,d+.10,.12,'LightBrick')
 # North facade directly visible in 2024 photos. South is matching volume, detailed only where symmetry supported by plan.
 for sign in (-1,1):
  side=0 if sign==1 else math.pi
  direction=sign
  yy=sign*7.14
  for X in [-15.4,-11.6,-7.8,-4.0]:
   arch(X,yy,1.83,1.15,3.45,side)
  # Main face pointed portal centered, two lower window bays, high central tall window.
  mainx=(bx0+bx1)*.5
  for X in [mainx-3.63,mainx+3.63]:
   arch(X,yy,1.83,1.52,4.08,side)
  if sign==1:north_portal(mainx,yy)
  else:arch(mainx,yy,.83,2.15,3.15,side,'Slate','RedMasonry',False,True)
  if sign==1:
   # The tall central north window rises into the front face of the gable.
   # It is on the outside of that raised masonry rather than behind it.
   arch(mainx,sign*7.216,5.16,1.43,5.15,side,'SkyGlass','RedMasonry')
  else:
   arch(mainx,yy,5.75,1.35,2.88,side,'SkyGlass','RedMasonry')
  for X in [bx0+.27,bx0+2.03,bx1-2.03,bx1-.27]:
   pilaster(X,sign*7.13,.77,mainz-.90,.33,.23)
  for X in [ax0+.27,ax1-.32]:
   pilaster(X,sign*7.12,.76,navez-.62,.32,.20)
  # Three brick kokoshniks (rounded gables), center taller, dark metal cap.
  for xx,w,hh in [(mainx-4.95,2.06,1.16),(mainx,3.10,1.78),(mainx+4.95,2.06,1.16)]:
   def capshape(yy,rad,high):
    profile=keel if sign==1 else math.sin
    return [vertex(xx-rad,yy,mainz-.06),vertex(xx+rad,yy,mainz-.06)]+[vertex(xx+rad*math.cos(math.pi*i/18),yy,mainz+high*profile(math.pi*i/18)) for i in range(19)]
   front=capshape(sign*7.18,w*.5,hh);back=capshape(sign*6.79,w*.5,hh)
   face(front[::-1] if sign==1 else front,'RedMasonry');face(back if sign==1 else back[::-1],'RedMasonry');connect(front,back,'Slate')
   # raised, slightly smaller decor arch outlined with contrasting brick
   prev=None
   for i in range(19):
    a=math.pi*i/18
    profile=keel if sign==1 else math.sin
    pair=[vertex(xx+(w*.5-.19)*math.cos(a),sign*7.208,mainz+(hh-.18)*profile(a)),vertex(xx+(w*.5-.30)*math.cos(a),sign*7.212,mainz+(hh-.29)*profile(a))]
    if prev:
     q=[prev[0],pair[0],pair[1],prev[1]];face(q[::-1] if sign==-1 else q,'Brick')
    prev=pair
  # Church approach: a few low stone steps leading into the observed main entry.
  for j in range(3):
   yd=sign*(7.10+.26*j+.20)
   block(mainx,yd,-.85,2.45-j*.04,.40,.96-j*.16,'Stone')
 # Arc-shaped window of eastern apse (east view not fully visible, one window confirmed by 2024 photo).
 for alpha in [math.pi/4, -math.pi/4]:
  x=15.90+4.1*math.cos(alpha);y=.15+4.49*math.sin(alpha)
  arch(x,y,1.8,1.43,3.22,alpha-math.pi/2)
 # Three-tier west bell tower: tall square base, octagonal shoulders, small dark low dome.
 tx=-14.62
 rect(-18.34,-10.90,-3.67,3.67,-1.8,11.0,'RedMasonry')
 # west-side porch projection matches mapped outline; no magical gold roof.
 rect(-19.99,-18.34,-2.14,2.14,-1.8,4.17,'RedMasonry')
 extrusion([rr(-19.18,0,1.76,4.50,4.2),rr(-19.18,0,.62,3.3,4.63)],'Slate')
 for z,w in [(6.72,7.75),(10.58,7.80),(10.82,7.60)]:
  block(tx,0,z,w,7.62,.16,'RedMasonry')
 # second tier chamfered/octagonal brick walls; dark mid-level arched windows.
 def octring(x,y,r,z):
  return [(x+r*math.cos(math.pi/8+math.pi*i/4),y+r*math.sin(math.pi/8+math.pi*i/4),z) for i in range(8)]
 extrusion([octring(tx,0,3.89,10.98),octring(tx,0,3.89,14.74),octring(tx,0,3.76,15.04)],'RedMasonry')
 for z,r in [(10.98,3.98),(14.57,3.98),(14.83,3.91)]:
  extrusion([octring(tx,0,r,z),octring(tx,0,r,z+.14)],'RedMasonry')
 for a in range(4):
  angle=a*math.pi/2;dx=math.cos(angle);dy=math.sin(angle)
  arch(tx+3.78*dx,3.78*dy,7.2,1.32,2.75,angle-math.pi/2)
  arch(tx+3.62*dx,3.62*dy,11.47,1.28,2.6,angle-math.pi/2,'Onyx','RedMasonry',False)
 # Low roof shoulders and narrow third brick drum with dark rounded cupola.
 extrusion([octring(tx,0,3.87,15.03),octring(tx,0,3.23,15.89),octring(tx,0,2.23,16.58)],'Slate')
 # Round upper brick drum as visible beneath the dark cupola.
 extrusion([oval(tx,0,2.28,2.28,16.52),oval(tx,0,2.27,2.27,19.09),oval(tx,0,2.44,2.44,19.24)],'RedMasonry')
 for z in (16.71,18.86):
  extrusion([oval(tx,0,2.34,2.34,z),oval(tx,0,2.34,2.34,z+.09)],'RedMasonry')
 # Two raised keel-shaped brick shoulders on directly visible east and north
 # faces; don't invent unseen south/west ornaments.
 for a in (0,1):
  angle=a*math.pi/2;dx,dy=math.cos(angle),math.sin(angle)
  def shoulder(r):
   p=[(-.88,15.10),(.88,15.10)]+[(.88*math.cos(math.pi*i/18),15.24+1.20*keel(math.pi*i/18)) for i in range(19)]
   return [vertex(tx+r*dx-u*dy,r*dy+u*dx,z) for u,z in p]
  front,back=shoulder(3.55),shoulder(3.18)
  face(front,'RedMasonry');face(back[::-1],'RedMasonry');connect(front,back,'Slate')
 for a in range(4):
  angle=a*math.pi/2;dx=math.cos(angle);dy=math.sin(angle)
  # The tangent opening must remain outside the new round drum.
  arch(tx+2.29*dx,2.29*dy,17.05,.72,1.54,angle-math.pi/2,'Onyx','RedMasonry',False)
 extrusion([oval(tx,0,2.46,2.46,19.22),oval(tx,0,2.35,2.35,19.66),oval(tx,0,1.96,1.96,20.56),oval(tx,0,1.29,1.29,21.32),oval(tx,0,.70,.70,21.76),oval(tx,0,.22,.22,22.0)],'Charcoal')
 # A restrained small gilded cross on tower; no speculative main dome.
 block(tx,0,21.94,.085,.085,1.72,'Gilt')
 block(tx,0,23.02,.92,.07,.07,'Gilt')
 block(tx,0,22.59,.48,.06,.06,'Gilt')
 # Low paved/walked apron and red tubular railing visible to north (2024). 
 # Fit rail only inside church grounds; terrain following with a small footprint.
 def groundrail(xa,xb,y):
  def ptx(x,y):return (cx+x*math.cos(theta)-y*math.sin(theta),cy+x*math.sin(theta)+y*math.cos(theta))
  pos=[xa+(xb-xa)*j/6 for j in range(7)]
  for i,x in enumerate(pos):
   wx,wy=ptx(x,y);zz=pt_height((wx,wy));basis(wx,wy,zz,theta)
   block(0,0,-.12,.075,.075,.84,'Rust')
   if i<6:
    nx,ny=ptx(pos[i+1],y);nz=pt_height((nx,ny));L=pos[i+1]-x
    for z in [.36,.71]:
     for side in (-1,1):
      face([vertex(0,side*.025,z),vertex(L,side*.025,z+nz-zz),vertex(L,side*.025,z+nz-zz+.047),vertex(0,side*.025,z+.047)],'Rust')
  basec()
 groundrail(-8.1,-.8,9.45)
 basec()

