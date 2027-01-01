"""Pure gallery diagnostics, independent of Unreal; not a visual fidelity claim."""
import math,struct

def angle_delta(a,b):return abs((a-b+180)%360-180)
def inside(p,poly):
    x,y=p;inside=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:inside=not inside
    return inside

def distance_segment(p,a,b):
    v=[b[i]-a[i] for i in range(2)]; d=sum(x*x for x in v)
    t=max(0,min(1,sum((p[i]-a[i])*v[i] for i in range(2))/d)) if d else 0
    return math.hypot(*(p[i]-a[i]-t*v[i] for i in range(2)))

def target_geometry(row,pos,yaw,pitch):
    # Local positions x east / y north, yaw Unreal world x east/y south.
    poly=row['outline'];p=pos[:2];c=row['center'];dx=c[0]-p[0];dy=c[1]-p[1]
    nearest=min(distance_segment(p,a,b) for a,b in zip(poly,poly[1:]+poly[:1]))
    heading=math.degrees(math.atan2(-dy,dx));delta=angle_delta(yaw,heading)
    vertex_errors=[angle_delta(yaw,math.degrees(math.atan2(-(v[1]-p[1]),v[0]-p[0]))) for v in poly]
    return dict(inside_footprint=inside(p,poly),edge_distance_m=round(nearest,3),target_yaw_error_deg=round(delta,3),maximum_vertex_yaw_error_deg=round(max(vertex_errors),3),center_distance_m=round(math.hypot(dx,dy),3),pitch_deg=pitch)

def png_dimensions(path):
    with path.open('rb') as f:header=f.read(24);f.seek(-12,2);tail=f.read(12)
    if len(header)!=24 or header[:8]!=b'\x89PNG\r\n\x1a\n' or header[12:16]!=b'IHDR' or tail[4:8]!=b'IEND':raise ValueError('incomplete PNG')
    w,h=struct.unpack('>II',header[16:24]);assert 240<=w<=8192 and 180<=h<=8192
    return [w,h]
