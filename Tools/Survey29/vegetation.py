"""Local instance corrections for the west approach to Druzhby.
The sightlines and major shrub masses follow the September 2013 reference.
Individual meadow stems and all unobserved depths are estimates, in metres.
"""
from pathlib import Path
from bisect import bisect_right
from collections import defaultdict
import math, json, random

TRACK = [(-276,232),(-260,233),(-250,231.6),(-243,229),(-238,228.8),(-230,229),(-226,229)]
ASPHALT = [(-225,219),(-230,226),(-230,230),(-228,233),(-215,240),(-215,235),(-220,230),(-221,224)]
MEADOW='Tevy_meadow_grass_patch_mid_7'
GRASS='Tevy_grass_clump_mid_2'
NETTLE='Tevy_nettle_clump_mid_2'
FLOWER='Tevy_wildflower_patch_mid_0'
CLOVER='Tevy_clover_patch_mid_3'
BUSH='LargeShrubs_bush_leafy_a'
HAZEL='LargeShrubs_hazel'

def track(x):
    for (a,b),(c,d) in zip(TRACK,TRACK[1:]):
        if a<=x<=c:return b+(x-a)*(d-b)/(c-a)
    return 232 if x<-276 else 229

def on_road(x,y):
    inside=False
    for (a,b),(c,d) in zip(ASPHALT,ASPHALT[1:]+ASPHALT[:1]):
        if (b>y)!=(d>y) and x<a+(c-a)*(y-b)/(d-b):inside=not inside
    return inside

def suppress(label,x,y):
    # Keep the new gate forecourt clear, including the join to the road.
    a,b=x+125.1762,y-266.7858
    if -.97<.9609*a+.277*b<13.64 and -4.10<-.277*a+.9609*b<1.17:return True
    if -32<x<-14.3 and 291<y<303.9 and not label.startswith('Tevy_'):return True
    if 191<x<205 and 131<y<140 and not label.startswith('Tree10_'):return True
    # Thin the procedural tall trees on the visible distant meadow edge.
    if label.startswith(('Foliage_oak','Foliage_birch','Foliage_apple')) and -407<x<-244 and 279<y<431:
        dx=x+224.21;dy=y-223.23;d=dy*.944-dx*.329
        if d>58 and -.87<(dx*.944+dy*.329)/d<-.05:return True
    if not (-316<x<-212 and 216<y<276):return False
    if label.startswith(('Foliage_', 'Tree10_', 'LargeShrubs_', 'RealPlants_Shrub')):
        return x< -237.6 or (-231<x<-217 and 239<y<244) or on_road(x,y)
    if label.startswith(('Tevy_', 'RealPlants_', 'SnapFix_', 'VergeResidual_')):
        return (-276<x<-226 and abs(y-track(x))<1.8) or on_road(x,y)
    return False

def ground_sampler(base,zone='01'):
    # F27 relief is a regular-index, variable-step grid, north-west to south-east diagonal.
    v=json.loads((base/('Relief10_'+zone+'.mesh.json')).read_text(encoding='utf8'))['v']
    nx=next(i for i,p in enumerate(v) if p[1]!=v[0][1])
    xs=[p[0] for p in v[:nx]]
    ys=[-p[1] for p in v[::nx]]
    def z(x,y):
        i=bisect_right(xs,x)-1;j=bisect_right(ys,-y)-1
        a=(x-xs[i])/(xs[i+1]-xs[i]);b=(-y-ys[j])/(ys[j+1]-ys[j])
        k=nx*j+i
        return (1-max(a,b))*v[k][2]+min(a,b)*v[k+nx+1][2]+abs(b-a)*v[k+(nx if b>a else 1)][2]
    return z

def placements(base):
    z=ground_sampler(base)
    rows=defaultdict(list)
    rng=random.Random(2753304)
    U=rng.uniform
    def add(name,x,y,width,height):
        if on_road(x,y) or (x<-226 and abs(y-track(x))<1.8):return
        sink=.035 if name in (HAZEL,BUSH) else .015
        rows[name].append((x,y,z(x,y)-sink,U(0,360),width,width*U(.88,1.10),height))
    # Nonuniform grassy masses framing the open line of sight toward the detached house.
    for _ in range(2550):
        x=U(-266,-227.5); y=U(224,253); edge=abs(y-track(x))
        if edge<1.88 or (x>-237 and y>246) or (x<-264 and y>236):continue
        vigor=.56+.23*math.sin(.53*x+.32*y)+.16*math.cos(.81*y-.22*x)+.12*math.sin(1.37*x)
        if y<track(x): vigor*=.40
        if x<-253:vigor*=.62
        if rng.random()>vigor:continue
        h=U(.48,1.05)*max(.23,min(1.1,vigor+.22,(edge-1.6)*.57))
        if x>-236 and y<234:h*=.54
        name=rng.choices([MEADOW,GRASS,NETTLE,FLOWER,CLOVER],[35,43,12,4,6])[0]
        w=U(.63,1.20)
        if name==MEADOW:w*=min(1.,.51*(edge-1.18))
        add(name,x,y,w,h)
    # Low, uneven foxtails on both sides of the dirt approach.
    for _ in range(235):
        x=U(-262,-229.5);y=track(x)+rng.choice([-1,1])*U(1.83,2.95)
        add(rng.choice([CLOVER,GRASS,GRASS]),x,y,U(.32,.68),U(.16,.42))
    # Ground beneath the wire fence and occasional short stems in front of the red panels.
    for _ in range(196):
        x=U(-239,-213); y=240.65+.14*(x+224)+U(-.10,3.8)
        if x>-223 and rng.random()<.57:continue
        if abs(x+225)<.63:continue
        name=rng.choice([MEADOW,GRASS,CLOVER,NETTLE])
        add(name,x,y,U(.36,.83),U(.25,.78) if x<-223 else U(.13,.34))
    # The tall central tree is offset right from the satellite dishes so its crown
    # falls between the centre and right-hand windows. Retain the gap by the porch.
    add(HAZEL,-221.47,246.31,.45,.83)
    add(BUSH,-220.43,246.90,1.05,1.70)
    add(BUSH,-217.68,248.39,1.07,2.16)
    add(BUSH,-237.75,248.36,1.29,1.84)
    add(BUSH,-238.56,248.04,.93,1.1)
    # Irregular taller weeds framing the field and the lower wire, beyond the wheel paths.
    for _ in range(430):
        x=U(-253,-229.4); y=U(232.7,244.6)
        if x>-236 and y>243.0 or x<-248 and y>239:continue
        h=U(.56,1.43)*(.76+.22*math.sin(1.81*x+y))
        add(rng.choice([MEADOW,GRASS,MEADOW,NETTLE]),x,y,U(.71,1.35),h*1.52)
    for _ in range(95):
        x=U(-259,-232.5); y=U(234.5,243.2)
        if x>-237 and y>242:continue
        add(BUSH,x,y,U(.27,.65),U(.21,.70))
    for _ in range(65):
        x=U(-234,-223.5); y=U(240.95,243.1)
        if x<-231.3 or x> -229.0:add(MEADOW,x,y,U(.37,.95),U(.65,1.37))
    for x,y,w,h in [(-18.43,301.73,1.35,1.04),(-73.32,164.54,1.53,1.78),(-74.63,163.33,1.69,1.65),(-75.82,163.89,.94,1.55),(-176.53,134.31,1.04,1.26),(-178.15,133.78,1.07,1.09)]:
        add(BUSH,x,y,w,h)
    # Silver grass along the photographed worn field turn.
    for _ in range(186):
        x=U(-245,-232)
        y=U(229.30,233.5)
        if x>-232.7 and y<231:continue
        if y<track(x)+1.2:continue
        add(GRASS,x,y,U(.34,.85),U(.31,.9))
    return rows

def apply(actors):
    import unreal as u
    base=Path(u.Paths.project_dir()).resolve()/'GeoSource/Flight27'
    plan=placements(base)
    removed=added=0
    for actor in actors:
        label=actor.get_actor_label().removeprefix('Flight27_')
        if not label.startswith(('Foliage_', 'Tree10_', 'LargeShrubs_', 'Tevy_', 'RealPlants_', 'SnapFix_', 'VergeResidual_')):continue
        comp=actor.get_component_by_class(u.InstancedStaticMeshComponent)
        if not comp:continue
        n=comp.get_instance_count()
        remove=[]
        for i in range(n):
            pos=comp.get_instance_transform(i,True).translation
            if suppress(label,pos.x*.01,-pos.y*.01):remove.append(i)
        rows=plan.pop(label,[])
        if not rows and not remove:continue
        if label in [MEADOW,GRASS,NETTLE]:comp.set_cull_distances(3300,4900)
        actor.modify();comp.modify()
        if remove:
            assert comp.remove_instances(remove),label
            removed+=len(remove)
        if rows:
            transforms=[u.Transform(location=[x*100,-y*100,h*100],rotation=u.Rotator(yaw=a),scale=[sx,sy,sz]) for x,y,h,a,sx,sy,sz in rows]
            comp.add_instances(transforms,False,True,False)
            added+=len(rows)
        assert comp.get_instance_count()==n-len(remove)+len(rows),label
    assert not plan, list(plan)
    u.log('SURVEY29_FIELD removed=%d added=%d'%(removed,added))
    return dict(removed=removed,added=added)
