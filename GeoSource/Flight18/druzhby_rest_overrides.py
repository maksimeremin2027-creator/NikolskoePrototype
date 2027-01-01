# Explicit historical observations; order is panorama-facing left to right.
# Walls, roof color(s), window widths relative to building center, ornament, frontage types.
_DREST_4=((-0.73,2.04),(-.24,1.36),(.24,1.36),(.73,2.04))
_DREST={
'1415972746':(('Whitewash',),('Stone','Slate'),_DREST_4,None,(('picket','OldWood',1.14),('mesh','Panel',1.26))),
'1415972747':(('Whitewash',),('Stone',),_DREST_4,None,(('picket','DR5PicketBlue',1.18),)),
'1415972755':(('Whitewash',),('Stone',),None,None,(('mesh','Rust',1.21),)),
'1415972748':(('RedMasonry',),('Slate',),None,'stripes',(('picket','Whitewash',1.1),('picket','Panel',1.1))),
'1415972756':(('Whitewash','LightBrick'),('Stone','Tile'),_DREST_4,None,(('picket','OldWood',1.09),('solid','DR4Wine',1.91))),
'1415972749':(('RedMasonry',),('Stone',),_DREST_4,'diamonds',(('mesh','Panel',1.22),)),
'1415972757':(('Aqua','Ivory'),('Fir',),_DREST_4,None,(('mesh','DR5PicketBlue',1.18),('solid','DR5GreenFence',1.87))),
'1415972758':(('RedMasonry',),('Stone',),None,None,(('mesh','Panel',1.2),)),
'1415972752':(('Whitewash',),('Slate',),None,None,(('solid','DR2GreyTimber',1.16),('picket','DR2GreyTimber',1.10))),
'1415972750':(('Whitewash',),('Stone',),None,None,(('picket','OldWood',1.13),)),
'1415972759':(('Whitewash',),('Stone',),_DREST_4,None,(('mesh','PickBlue',1.42),('mesh','Panel',1.42))),
'1415972751':(('Whitewash',),('Stone',),None,None,(('mesh','PickBlue',1.18),('mesh','Rust',1.18))),
'1415972760':(('RedMasonry',),('Pewter',),None,'stripes',(('picket','DR4PicketBlue',1.23),)),
}

def _drest_house(h):
 # #014 camera is +22.66m local Y instead of the model's negative-Y street
 # face. Correct just architecture, keeping the exact rectangle and all
 # existing lot/fence data unchanged. The original h object is never mutated.
 if code(h)==2751:
  from copy import copy
  h=copy(h);h.angle+=math.pi
 prof=_DREST[h.id]
 if h.id=='291375673':church();return
 base(h)
 A=h.a/2;D=h.d/2
 shed=h.s.area<46 or D<2.1
 level=R(2.22,2.6) if shed else R(3.12,3.54) if h.s.area<310 else 3.92
 wall=C(['Ivory','Ochre','Timber','Sage','Ice','Plaster','Stucco','Brick','Ivory'])
 if h.dual:wall=C(['Stucco','Ivory','Ochre','Plaster'])
 if shed:wall=C(['Wood','Charcoal','Ivory'])
 metals=(h.roof or C(['Zinc','Fir','Slate','Pewter','Oxide','Stone','Pewter','Charcoal'])).split()
 if math.cos(h.angle)<0:metals.reverse()
 if local_row(h):
  wall='RedMasonry' if brickwork(h) else 'Whitewash'
  if code(h)==2733:wall='LightBrick'
  level=3.48
  if code(h) in [2753,2754,2746,2749,2752,2733,2734,2738,2758]:
   metals={2753:['Zinc','Pewter'],2754:['Tin'],2746:['Stone'],2749:['Stone'],2752:['Slate'],2733:['Stone'],2734:['Stone'],2738:['Pewter'],2758:['Stone']}[code(h)]
 if code(h)==2768:wall='Whitewash';metals=['Stone']
 ridge=min(2.55,D*R(.38,.48))
 walls,metals,layout,ornament,fences=prof
 wall=walls[0]
 level=3.0
 if len(walls)==2:
  block(-A*.5,0,-2.0,A,h.d,level+2,walls[0])
  if code(h)==2756:slots[-4]='DR4White'
  if code(h)==2757:slots[-4]='DR5Mint'
  block(A*.5,0,-2.0,A,h.d,level+2,walls[1])
  if code(h)==2756:slots[-4]='DR4BeigeBrick'
  if code(h)==2757:slots[-4]='DR5SidingCream'
 else:
  block(0,0,-2.0,h.a,h.d,level+2,wall)
  if code(h) in (2755,2752):slots[-4]='DR2Plaster'
  if code(h) in (2759,2751,2747):slots[-4]='DR4White'
 block(0,0,-2.16,h.a+.13,h.d+.13,2.49,'Charcoal')
 if code(h) in (2755,2752):slots[-4]='DR2Base'
 if code(h)==2759:slots[-4]='DR4BlueBase'
 # Hip ends on selected individual homes. Joined long houses can have two roofing finishes.
 hip=0 # gabled roof; visible street profile does not justify invented hip ends
 for n,mat in enumerate(metals):
  x0=-A-.36+(h.a+.72)*n/len(metals);x1=x0+(h.a+.72)/len(metals)
  v1,v2,v3,v4=[vertex(x,y,level) for x,y in [(x0,-D-.46),(x1,-D-.46),(x1,D+.46),(x0,D+.46)]]
  u1=vertex(x0+hip,0,level+ridge);u2=vertex(x1-hip,0,level+ridge)
  face([v1,v2,u2,u1],mat);face([u1,u2,v3,v4],mat)
  if n==0:face([v1,u1,v4],mat if hip else wall)
  if n==len(metals)-1:face([v2,v3,u2],mat if hip else walls[-1])
 if not h.core:return
 block(0,0,level+ridge-.035,h.a+.78-hip*2,.21,.115,'Charcoal')
 for side in (-1,1):
  block(0,(D+.39)*side,level-.14,h.a+.72,.14,.18,'Onyx')
  if code(h)==2756 and side==-1:
   # White gutter on the red-roof half only, confirmed by September 2013.
   block(A*.5+.09,-D-.51,level-.105,A+.36,.10,.075,'Trim')
 if shed:
  door(0,-D,.06,'Wood');return
 for j in ([-1,1] if h.dual else [1]):
  ax=A*(.57 if h.dual else .48)*j
  base(h)
  material=C(['Panel','Wood','Rust','Aqua','Fir','Pewter'])
  if code(h)==2756:
   # Tall weathered beige stack directly by roof seam, short capped
   # brick stack roughly a quarter of the right half toward east.
   xx=-.035*A if j==-1 else .27*A
   if j==-1:
    block(xx,.22,level+ridge-.24,.51,.50,.92,'DR4BeigeBrick')
    block(xx,.22,level+ridge+.67,.42,.43,.09,'DR4BeigeBrick')
   else:
    block(xx,.22,level+ridge-.17,.35,.37,.45,'Brick')
    block(xx,.22,level+ridge+.27,.45,.46,.085,'Charcoal')
  elif code(h)==2759:
   # One squat weathered yellowish chimney at central ridge; the small
   # dark protrusion just right of center is treated as a narrow vent.
   if j==-1:
    block(-.025*A,.15,level+ridge-.25,.53,.51,.83,'DR4BeigeBrick')
    block(-.025*A,.15,level+ridge+.57,.43,.42,.07,'DR4BeigeBrick')
   else:
    block(.35*A,.16,level+ridge-.14,.13,.15,.26,'Pewter')
    block(.35*A,.16,level+ridge+.11,.23,.22,.055,'Charcoal')
  else:
   block(ax,.54,level+ridge-.97,.51,.55,1.69,'Brick')
   block(ax,.54,level+ridge+.7,.69,.73,.11,'Charcoal')
  if local_row(h) or code(h)==2768:
   ax=j*(A+1.18) if local_row(h) else -1.68
   y0=-D+1.72 if local_row(h) else -D-1.24
   porch={2753:'RedMasonry',2754:'Aqua',2746:'OldWood',2738:'Sage',2768:'Sage',2733:'OldWood'}.get(code(h),C(['OldWood','Whitewash','Panel','Sage']))
   if code(h)==2759 and j==1:
    # Yellow enclosed verandah with broad glazing and red shallow gable.
    ax=A+1.40
    block(ax,y0,-1.5,2.82,2.8,3.93,'DR4AnnexGold')
    roof(ax,y0,2.43,3.11,3.13,.53,'Tile','DR4AnnexGold')
    w=1.79;hh=1.21;z=.93
    block(ax,y0-1.40,z,w+.14,.105,hh+.14,'Trim')
    panel(ax,y0-1.456,z+.071,w,0,hh,'Glass')
    for f in (-1,1):panel(ax+f*w/6,y0-1.464,z+.073,.043,0,hh,'Trim')
    block(ax,y0-1.45,z-.025,w+.22,.15,.062,'Bone')
    continue
   if code(h)==2751 and j==1:
    # Low white extension has one broad gray-blue opening; not an invented
    # standard house entrance. Width/depth estimated from visible front.
    ax=A+1.78;y0=-D+1.48
    block(ax,y0,-1.6,3.60,2.97,3.91,'DR4White')
    pts=[vertex(ax+x,y0+y,z) for x,y,z in [(-1.91,-1.60,2.30),(1.91,-1.60,2.30),(1.91,1.58,2.49),(-1.91,1.58,2.49)]]
    face(pts,'Stone')
    block(ax,y0-1.50,.24,2.77,.075,1.67,'DR4AnnexBlue')
    panel(ax,y0-1.55,.29,.035,0,1.57,'Trim')
    continue
   if code(h)==2747 and j==1:
    ax=A+1.55;y0=-D+1.48
    block(ax,y0,-1.58,3.16,2.97,3.68,'OldWood')
    pts=[vertex(ax+x,y0+y,z) for x,y,z in [(-1.72,-1.60,2.08),(1.72,-1.60,2.08),(1.72,1.56,2.36),(-1.72,1.56,2.36)]]
    face(pts,'Stone')
    # No front opening is confirmed in the low weathered timber annex.
    continue
   block(ax,y0,-1.7,2.52,2.8,4.36,porch)
   if code(h)==2749 and j==-1:slots[-4]='DR4White'
   roof(ax,y0,2.66,2.95,3.31,.57,'Pewter',porch)
   door(ax-.49,y0-1.41,.25,material);window(ax+.62,y0-1.41,.97,.76,1.14)
   block(ax-.49,y0-1.79,-.67,1.45,.76,.93,'Stone')
   continue
  door(ax,-D,.28,material)
  block(ax,-D-.55,-1,2.05,1.12,1.3,'Stone')
  block(ax,-D-1.30,-1,2.14,.42,1.16,'Stone')
  for vx in [-.84,.84]:block(ax+vx,-D-.96,.25,.095,.095,2.31,'Trim')
  roof(ax,-D-.6,2.56,2.36,1.52,.38,material,'Trim')
  block(ax,-D-.65,2.49,2.39,1.47,.10,'Wood')
 for side in [-1,1]:
  basis(h.x,h.y,h.floor,h.angle+(math.pi if side==1 else 0))
  sections=max(2,round(h.a/2.75))
  if side==-1 and layout:
   sections=len(layout)
   for xx,w in layout:
    ww=min(w,h.a*.138)
    window(A*xx,-D,.89,ww,1.31)
    if code(h)==2749:
     panel(A*xx,-D-.09,2.41,ww+.35,0,.15,'DR5PaleLintel')
  else:
   for k in range(sections):
    x=-A+(k+.5)*h.a/sections
    if not local_row(h) and side==-1 and (abs((abs(x) if h.dual else x)-A*(.57 if h.dual else .48))<1.89):continue
    if code(h)==2758 and side==-1 and x>0:continue
    if code(h)==2760 and side==-1 and x<-.5*A:continue
    window(x,-D,.97,1.23 if sections>2 else 1.07,1.38)
   if code(h)==2760 and side==-1:
    # Only the clearly visible west window: three narrow tall lights.
    xx=-.73*A;w=1.85;zz=.95;hh=1.35
    block(xx,-D,zz,w+.14,.105,hh+.14,'Trim')
    panel(xx,-D-.056,zz+.071,w,0,hh,'Glass')
    for f in (-1,1):panel(xx+f*w/6,-D-.065,zz+.073,.043,0,hh,'Trim')
    block(xx,-D-.043,zz-.025,w+.22,.15,.062,'Bone')
    panel(xx,-D-.075,zz+hh+.158,w+.22,0,.085,'DR4PicketBlue')
   if code(h)==2758 and side==-1:
    # Two right-hand wide three-leaf windows read clearly in September 2013.
    # Preserve the hidden left segment; dimensions are visual estimates.
    for xx in (.24*A,.70*A):
     w=min(1.72,.23*A);zz=.98;hh=1.38
     block(xx,-D,zz,w+.14,.105,hh+.14,'Trim')
     panel(xx,-D-.056,zz+.071,w,0,hh,'Glass')
     for f in (-1,1):panel(xx+f*w/6,-D-.062,zz+.073,.041,0,hh,'Trim')
     block(xx,-D-.043,zz-.025,w+.22,.15,.062,'Bone')
     panel(xx,-D-.075,zz+hh+.158,w+.22,0,.095,'DR2WhiteLintel')
  if side==-1 and ornament in ('diamonds','stripes'):
   for z in ([.65,2.52] if ornament=='diamonds' else [.62,2.39,2.58]):
    panel(0,-D-.022,z,h.a-.16,0,.115,'Ivory')
   if code(h)==2760:
    # The left facade around the visible window has multiple narrow pale courses.
    # Preserve the hidden middle and right decorative assumptions as before.
    for z in (.79,1.14,1.49,1.84,2.19,2.76):
     for xx,width in ((-.91*A,.15*A),(-.42*A,.36*A)):
      panel(xx,-D-.026,z,width,0,.068,'DR4PaleBrick')
  if ornament=='diamonds' and side==-1:
   for j in range(1,sections):
    xx=-A+j*h.a/sections
    for k in range(-4,5):
     for sign in [-1,1]:
      if code(h)==2749 and abs(k)==4 and sign==1:continue
      panel(xx+sign*(4-abs(k))*(.173 if code(h)==2749 else .135),-D-.024,1.57+k*.092,.205 if code(h)==2749 else .193,0,.082,'DR5PaleLintel' if code(h)==2749 else 'Ivory')
    panel(xx,-D-.024,1.57,.14,0,.082,'Trim')
   for j in range(0,sections*3):
    panel(-A+.43+(j*h.a/(sections*3)),-D-.018,level-.32,.225,0,.095,'Ivory')
  for xx in [-A+.2,A-.2]:block(xx,-D-.09,.21,.094,.1,level-.3,'Pewter')
  basis(h.x,h.y,h.floor,h.angle+side*math.pi/2)
  if D>3.1:
   for x in [-D*.41,D*.41]:window(x,-A,.94,1.24,1.38)
  else:window(0,-A,.98,1.07,1.3)
  if not hip and ridge>1.3:window(0,-A-.377,level+.25,.61,.65)

def _drest_fence(h):
 prof=_DREST[h.id]
 base(h)
 tint=C(['Panel','Wood','Rust','Aqua','Pewter','Larch','Fir','Charcoal','Rust'])
 tint={2753:'Wine',2754:'PickBlue',2746:'PickBlue',2749:'OldWood',2750:'OldWood',2752:'OldWood',2757:'Wine',2758:'Panel',2760:'PickBlue',2733:'OldWood',2734:'OldWood',2735:'OldWood',2738:'Larch',2739:'Wood',2768:'Sage'}.get(code(h),tint)
 rear=C(['Wood','Panel','Larch','Pewter','Wood'])
 tall=1.99 if code(h)==2753 else (1.14 if local_row(h) or code(h)==2768 else R(1.26,1.68))
 def post(x,y,ht,sz):
  z=pt_height((x,y));basis(x,y,z,h.angle)
  block(0,0,-.17,sz,sz,ht+.28,'Onyx')
 def strip(a,b,ht,mat,gate=False,style=None):
  dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
  if l<.24:return
  theta=math.atan2(dy,dx)
  picket=(local_row(h) or code(h)==2768) and mat==tint and mat not in ('Wine','Rust') and not gate and ht!=1.19
  if style is not None:picket=(style=='picket')
  count=2 if gate else max(1,math.ceil(l/3.8))
  coords=[(a[0]+dx*i/count,a[1]+dy*i/count) for i in range(count+1)]
  zs=height(*np.array(coords).T)
  for i,(x,y) in enumerate(coords):
   if not gate or i!=1:post(x,y,ht,.16 if gate else .115)
   if i==count:break
   length=l/count
   basis(x,y,zs[i],theta)
   delta=zs[i+1]-zs[i]
   w=.055 if gate else .039
   def band(z,d,color):
    s=[vertex(x,y,z+q) for x,y,q in [(0,-w,0),(length,-w,delta),(length,w,delta),(0,w,0)]]
    e=[vertex(x,y,z+d+q) for x,y,q in [(0,-w,0),(length,-w,delta),(length,w,delta),(0,w,0)]]
    face([s[0],s[1],e[1],e[0]],color);face([s[2],s[3],e[3],e[2]],color);face(e,'Onyx')
   if style=='mesh':
    # Approximate open metal grid using thin two-sided strips; not an opaque panel.
    fine=code(h)==2755
    band(.12,.025 if fine else .04,mat);band(ht-.07,.025 if fine else .045,mat)
    pitch=.125 if fine else .18;thick=.010 if fine else .023
    for k in range(1,max(2,round(length/pitch))):
     n=max(2,round(length/pitch));xx=length*k/n;zz=delta*k/n
     panel(xx,-.059,zz+.14,thick,0,ht-.24,mat)
     half=.005 if fine else .012
     face([vertex(xx+dx,.059,zz+dz) for dx,dz in [(half,.14),(-half,.14),(-half,ht-.1),(half,ht-.1)]],mat)
    zlist=[ht*j/4 for j in range(1,4)] if fine else [ht*j/6 for j in range(1,6)]
    for z in zlist:
     th=.009 if fine else .021
     face([vertex(x,-.06,z+q) for x,q in [(0,0),(length,delta),(length,delta+th),(0,th)]],mat)
     face([vertex(x,.06,z+q) for x,q in [(length,delta),(0,0),(0,th),(length,delta+th)]],mat)
    continue
   if picket:
    band(.26,.09,'Wood');band(min(.81,ht-.17),.09,'Wood')
    boards=max(1,round(length/.165))
    for j in range(boards):
     xx=(j+.5)*length/boards
     zz=delta*xx/length
     hh=ht+R(-.055,.065)
     if (code(h)==2760 and mat=='DR4PicketBlue') or (code(h)==2747 and mat=='DR5PicketBlue'):
      face([vertex(xx+dx,-.051,zz+dz) for dx,dz in [(-.049,.06),(.049,.06),(.049,hh-.075),(0,hh),(-.049,hh-.075)]],mat)
     else:face([vertex(xx+dx,-.051,zz+dz) for dx,dz in [(-.059,.06),(.059,.06),(.059,hh),(-.059,hh)]],mat)
    continue
   band(.065 if gate else -.08,ht-.08 if gate else ht+.08,mat)
   if (code(h)==2756 and mat=='DR4Wine') or (code(h)==2757 and mat=='DR5GreenFence'):
    nsl=max(1,round(length/.165))
    for j in range(nsl):
     xx=(j+.5)*length/nsl
     block(xx,-w-.004,.07+delta*xx/length,.025,.014,ht-.13,mat)
    if gate:
     for xx in (.035,length-.035):
      block(xx,-w-.015,.07+delta*xx/length,.06,.035,ht-.12,'Onyx')
     band(ht-.085,.065,'Onyx')
   if gate:
    for z in [.17,ht-.21]:
     face([vertex(x,-.067,z+q) for x,q in [(0,0),(length,delta),(length,delta+.065),(0,.065)]],'Charcoal')
    if i==1:block(.02,0,.07,.07,.135,ht-.07,'Charcoal')
  counts['fence_m']+=l
 def frontspec(x):
  choices=prof[4];return choices[0 if x>0 else -1] if h.id=='1415972751' else choices[-1] if x>0 else choices[0]
 for line in h.lines:
  for a,b in zip(line.coords,list(line.coords)[1:]):
   front=min(a[1],b[1])>h.d*.5+1.6 if h.id=='1415972751' else min(a[1],b[1])<-h.d*.5-1.6
   if not front:strip(h.point(*a),h.point(*b),1.19,rear);continue
   parts=[(a,b)]
   if len(prof[4])==2 and a[0]*b[0]<0:
    t=-a[0]/(b[0]-a[0]);mid=(0,a[1]+(b[1]-a[1])*t);parts=[(a,mid),(mid,b)]
   for aa,bb in parts:
    style,mat,ht=frontspec((aa[0]+bb[0])*.5)
    strip(h.point(*aa),h.point(*bb),ht,mat,style=style)
 for x,y in h.gates:
  style,mat,ht=(prof[4][-1] if x>0 else prof[4][0]) if h.id=='1415972751' else frontspec(x)
  strip(h.point(x-1.81,y),h.point(x+1.81,y),ht+.04,mat,True,style);counts['gates']+=1

# Preserve baseline random stream and geometry counts for all other IDs.
_DREST_ORIGINAL_HOUSE=house
_DREST_ORIGINAL_FENCE=fence
def _drest_target(h,old,new):
 if h.id not in _DREST:return old(h)
 # Evaluate baseline only in temporary appended geometry, then replace it.
 lens=(len(vert),len(faces),len(slots));state0=random.getstate();c0=counts.copy()
 old(h);state1=random.getstate()
 del vert[lens[0]:];del faces[lens[1]:];del slots[lens[2]:]
 counts.clear();counts.update(c0)
 random.setstate(state0)
 try:return new(h)
 finally:random.setstate(state1)
def house(h):return _drest_target(h,_DREST_ORIGINAL_HOUSE,_drest_house)
def fence(h):return _drest_target(h,_DREST_ORIGINAL_FENCE,_drest_fence)
