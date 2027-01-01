"""Flight13+ add-on: public village stop in Nikolskoe.
Only a small exterior roadside sign. No assumed shelter or uncertain store/school geometry.
Reference: Yandex stop marker 4087081319; June 2024 photo shows standard blue bus sign.
The exact pole placement/orientation is not measured; map marker is an approximate anchor.
Call village_bus_stop() once inside Street mesh generation immediately before finish()."""
def village_bus_stop():
 from shapely.ops import nearest_points
 x,y=map(float,xy((37.172880,54.050284)))
 p=Point(x,y)
 # Fail closed rather than place a sign in a building or road.
 if blocks.distance(p)<.40 or any(h.s.distance(p)<1.25 for h in homes):
  raise ValueError('Bus stop map anchor conflicts with road/building; recheck source data')
 road,w,props=min(roads,key=lambda r:r[0].distance(p))
 t=road.project(p)
 b=road.interpolate(max(0,t-1.0));e=road.interpolate(min(road.length,t+1.0))
 tangent=math.atan2(e.y-b.y,e.x-b.x)
 theta=tangent+math.pi/2
 g=pt_height((x,y));basis(x,y,g,theta)
 # Simple galvanized pole with a blue square bus stop plate (approximate standard pictogram).
 drum(0,0,[(-.16,.045),(2.93,.045)],'Pewter',10)
 block(0,0,2.26,.62,.045,.67,'Blue')
 for side in (-1,1):
  yy=side*.028
  # double-sided white field on the blue rectangle.
  def rect(x0,x1,z0,z1,mat,offset=0):
   yq=yy+side*offset
   v=[vertex(x0,yq,z0),vertex(x1,yq,z0),vertex(x1,yq,z1),vertex(x0,yq,z1)]
   face(v if side==-1 else v[::-1],mat)
  rect(-.228,.228,2.350,2.846,'Whitewash')
  # stylized public-transport pictogram – simple bus outline, windshield and wheels.
  rect(-.165,.165,2.48,2.728,'Onyx',.006)
  rect(-.138,.138,2.634,2.697,'Whitewash',.012)
  rect(-.122,-.082,2.445,2.482,'Onyx',.017)
  rect(.082,.122,2.445,2.482,'Onyx',.017)
  rect(-.126,-.08,2.51,2.553,'Whitewash',.012)
  rect(.08,.126,2.51,2.553,'Whitewash',.012)

