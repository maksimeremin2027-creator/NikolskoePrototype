from pathlib import Path
import bpy, json, math, sys
from mathutils import Vector
O=Path(__file__).resolve().parent
manifest=json.loads((O/'geometry_manifest.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.0;scene.unit_settings.length_unit='METERS'
materials={}
for n,col in manifest['materials'].items():
 m=bpy.data.materials.new(name=n);m.diffuse_color=(*col,1.0);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1.0)
 p.inputs['Roughness'].default_value=.30 if n=='Water' else .82 if n.startswith('Roof') else .90
 materials[n]=m
F=O/'fbx'; F.mkdir(exist_ok=True)
report=[]
for spec in manifest['meshes']:
 if '--' in sys.argv and spec['name'] not in sys.argv[sys.argv.index('--')+1:]:continue
 name=spec['name']; data=json.loads((O/(name+'.mesh.json')).read_text())
 mesh=bpy.data.meshes.new(name); mesh.from_pydata(data['v'],[],data['f']); mesh.update(calc_edges=True)
 changed=mesh.validate(verbose=False)
 if changed:raise RuntimeError('invalid mesh '+name)
 ob=bpy.data.objects.new(name,mesh);scene.collection.objects.link(ob)
 mats=list(dict.fromkeys(data['m']))
 for mat in mats:mesh.materials.append(materials[mat])
 for poly,mat in zip(mesh.polygons,data['m']):
  poly.material_index=mats.index(mat);poly.use_smooth=spec['category'] in ('terrain','road','water','bridge','canopy','background') or (name in ('RoadShoulderSkirt23','RoadShoulderSkirtFullMap25') and mat=='RoadShoulderGround25') or (name=='Homes10' and mat=='ChurchMainRoofSmooth' and len(poly.vertices)==4)
 uv=mesh.uv_layers.new(name='WorldUV')
 for poly in mesh.polygons:
  # Source coordinates are global meters; preserve world continuity on terrain/road.
  vertical=abs(poly.normal.z)<.68
  oblique=spec['category'] in ('buildings','detail') and .68<abs(poly.normal.z)<.999
  if oblique:
   tangent=Vector((-poly.normal.y,poly.normal.x,0)).normalized()
   bitangent=poly.normal.cross(tangent)
  if mats[poly.material_index].startswith('RFRRoof_') and len(poly.vertices)==4:
   delta=mesh.vertices[poly.vertices[3]].co-mesh.vertices[poly.vertices[0]].co
   if delta.z>2.0 and (mesh.vertices[poly.vertices[1]].co-mesh.vertices[poly.vertices[0]].co).length<.2:
    tangent=Vector((delta.y,-delta.x,0)).normalized()
    bitangent=delta.normalized()
    oblique=True
  pole_style=mats[poly.material_index]
  special_pole=pole_style in ('DruzhbyPoleWood','CentralPoleWood')
  if special_pole:
   if pole_style=='DruzhbyPoleWood':angles=[math.atan2(mesh.vertices[mesh.loops[li].vertex_index].co.y-242.043637118408,mesh.vertices[mesh.loops[li].vertex_index].co.x+209.448972081092)/math.tau for li in poly.loop_indices]
   else:angles=[math.atan2(mesh.vertices[mesh.loops[li].vertex_index].co.y-126.35818188402294,mesh.vertices[mesh.loops[li].vertex_index].co.x-169.63184427533255)/math.tau for li in poly.loop_indices]
   crossed=max(angles)-min(angles)>.5
  for pole_i,li in enumerate(poly.loop_indices):
   co=mesh.vertices[mesh.loops[li].vertex_index].co
   if special_pole:
    angle=angles[pole_i]+(1.0 if crossed and angles[pole_i]<0 else 0.0)
    # Original circumference ~0.88 m at base, actual rough_wood texture width 0.5 m.
    if pole_style=='DruzhbyPoleWood':uv.data[li].uv=(angle*1.8,(co.z+7.243663513982114)/.5)
    else:uv.data[li].uv=(angle*1.4,(co.z+12.896113752454912)/.5)
   elif name=='RoadShoulderSkirt23' and pole_style=='RoadShoulderGround25':
    # Candidate-only ground-matched visual shoulder, never road collision or geometric edits.
    uv.data[li].uv=(co.x/4.,co.y/4.)
   elif mats[poly.material_index] in ('CentralVerandaWood2768','PostVisibleRightGable','PostVisibleWornEntry'):
    # Source widths in metres: actual horizontal painted board, aged vertical boarding, plaster.
    assert vertical
    horizontal=Vector((-poly.normal.y,poly.normal.x,0)).normalized()
    repeat={'CentralVerandaWood2768':1.0,'PostVisibleRightGable':2.0,'PostVisibleWornEntry':1.8}[mats[poly.material_index]]
    uv.data[li].uv=(co.dot(horizontal)/repeat,co.z/repeat)
   elif mats[poly.material_index] in ('PostVisibleSilverRoof','PostVisibleDarkRoof'):
    assert oblique
    # Fine modern sheet left, aged gray-brown corrugation right. Old broad Ribs UV excluded.
    repeat=1.1 if mats[poly.material_index]=='PostVisibleSilverRoof' else 2.2
    uv.data[li].uv=(co.dot(tangent)/repeat,co.dot(bitangent)/repeat)
   elif mats[poly.material_index]=='ChurchArchBrickRed':
    # Four corner local UV for each individually modeled source radial wedge;
    # native graph samples only verified interior crop, plus subtle perimeter mortar.
    assert len(poly.loop_indices)==4
    uv.data[li].uv=((0.,0.),(1.,0.),(1.,1.),(0.,1.))[pole_i]
   elif mats[poly.material_index] in ('ChurchFrameWarm','ChurchDoorPale','ChurchArchRevealRed','ChurchApseCapSheet'):
    # Match existing licensed photo scale. Reveals can be vertical, oblique or horizontal.
    repeat=2.0 if mats[poly.material_index]=='ChurchArchRevealRed' else 2.2
    if vertical:
     horizontal=Vector((-poly.normal.y,poly.normal.x,0)).normalized()
     uv.data[li].uv=(co.dot(horizontal)/repeat,co.z/repeat)
    elif oblique:uv.data[li].uv=(co.dot(tangent)/repeat,co.dot(bitangent)/repeat)
    else:uv.data[li].uv=(co.x/repeat,co.y/repeat)
   elif mats[poly.material_index]=='ChurchMainRoofSmooth':
    # Moderate shell only: angular sectors from same reviewed superellipse generation.
    # Each longitudinal standing seam at a sector edge; top cap has negative-V marker, no seam.
    ct=math.cos(.226958);st=math.sin(.226958)
    def mainroof_xy(p):
     dx=p.x-83.465145;dy=p.y+75.631780
     return dx*ct+dy*st-4.785,-dx*st+dy*ct
    x,y=mainroof_xy(co)
    if len(poly.loop_indices)==32:
     assert abs(co.z-2.554)<.002
     uv.data[li].uv=(x/2.2,-1-y/2.2)
    else:
     assert len(poly.loop_indices)==4 and -.897<=co.z<=2.555
     coords=[mainroof_xy(mesh.vertices[mesh.loops[q].vertex_index].co) for q in poly.loop_indices]
     ang=[(math.atan2(vy/7.3,vx/6.525)%math.tau)*32/math.tau for vx,vy in coords]
     crossed=max(ang)-min(ang)>16.
     u=ang[pole_i]+(32. if crossed and ang[pole_i]<16. else 0.)
     t=max(0.,min(1.,(co.z+.896)/3.45))
     uv.data[li].uv=(u,t)
   elif mats[poly.material_index]=='D2VisibleRedBrick2753':
    # Licensed 1.4m tile width, 20 actual rows. Existing D2 cream diamonds
    # have a .098m vertical row pitch, retain geometry and harmonize courses.
    # Vertical 1.96m is an approximation to this existing geometry, NOT measured.
    assert vertical
    horizontal=Vector((-poly.normal.y,poly.normal.x,0)).normalized()
    uv.data[li].uv=(co.dot(horizontal)/1.4,(co.z+5.238)/1.96+.974)
   elif mats[poly.material_index]=='ChurchFootingStone':
    # 2.0 m physical CC0 stone tile, preserve tangent direction and vertical scale.
    assert vertical
    ct=math.cos(.226958);st=math.sin(.226958)
    def church_xy(p):
     dx=p.x-83.465145;dy=p.y+75.631780
     return dx*ct+dy*st,-dx*st+dy*ct
    local=[church_xy(mesh.vertices[mesh.loops[q].vertex_index].co) for q in poly.loop_indices]
    # The curved apse is centered (15.90,.15) with axes 4.10/4.49m.
    # Closure and straight rectangular footing faces are not curve-mapped.
    curve=max(x for x,y in local)>15.95 and all(abs(((x-15.90)/4.10)**2+((y-.15)/4.49)**2-1.)<.012 for x,y in local)
    if curve:
     x,y=church_xy(co)
     angle=math.atan2((y-.15)/4.49,(x-15.90)/4.10)
     delta=max(0.,min(math.pi,angle+math.pi/2));ds=delta/32.
     # Simpson integration of ellipse arc length in metres, continuous across segments.
     arc=ds/3.*sum((1 if j in (0,32) else 4 if j%2 else 2)*math.hypot(4.10*math.sin(-math.pi/2+j*ds),4.49*math.cos(-math.pi/2+j*ds)) for j in range(33))
     uv.data[li].uv=(arc/2.,co.z/2.)
    else:
     horizontal=Vector((-poly.normal.y,poly.normal.x,0)).normalized()
     uv.data[li].uv=(co.dot(horizontal)/2.,co.z/2.)
   elif mats[poly.material_index].startswith(('MVBrick_','MVPlaster_')):
    # Facade-specific physical source sizes; tangent projection removes the
    # dominant-axis shrinkage on a rotated street or end wall.
    horizontal=Vector((-poly.normal.y,poly.normal.x,0)).normalized()
    if mats[poly.material_index].startswith('MVBrick_'):
     uv.data[li].uv=(co.dot(horizontal)/2.,co.z/2.)
    else:
     uv.data[li].uv=(co.dot(horizontal)/2.7,co.z/.675)
   elif mats[poly.material_index].startswith('RFRRoof_') and oblique:
    # Exact asset scale for fine newer metal; broader aged sheet profile is
    # a conservative approximation, not a measured asbestos/pitch survey.
    assert oblique
    repeat=1.1 if mats[poly.material_index].startswith('RFRRoof_Modern') else 2.2
    uv.data[li].uv=(co.dot(tangent)/repeat,co.dot(bitangent)/repeat)
   elif mats[poly.material_index]=='DR5GreenFence' and vertical:
    # Period of this shallow normal (~69/1024*2.45m=.165m) follows the
    # existing 16.5cm folded metal geometry. Preserve matte albedo.
    horizontal=Vector((-poly.normal.y,poly.normal.x,0)).normalized()
    uv.data[li].uv=(co.dot(horizontal)/2.45,co.z/2.45)
   elif name=='Homes10' and mats[poly.material_index]=='OBBoard_Gable2742' and not vertical:
    # Single source-backed closed shutter cap; all existing OBBoard faces retain exact vertical UV.
    assert len(poly.loop_indices)==4 and poly.normal.z>.999
    uv.data[li].uv=(co.x/2.,co.y/2.)
   elif name=='Fences10' and mats[poly.material_index]=='DR2756GatePaving':
    a=(-125.1762,266.7858); b=(-112.6013,270.4100); ll=math.dist(a,b); tx,ty=(b[0]-a[0])/ll,(b[1]-a[1])/ll; dx,dy=co.x-a[0],co.y-a[1]; x,y=dx*tx+dy*ty,-dx*ty+dy*tx; cc=math.sqrt(.5); uv.data[li].uv=((x+y)*cc/1.4,(-x+y)*cc/1.4)
   elif mats[poly.material_index].startswith('OBBoard_'):
    assert vertical
    horizontal=Vector((-poly.normal.y,poly.normal.x,0)).normalized()
    uv.data[li].uv=(co.dot(horizontal)/2.,co.z/2.)
   elif mats[poly.material_index].startswith('OBRoof_'):
    assert oblique
    uv.data[li].uv=(co.dot(tangent)/2.2,co.dot(bitangent)/2.2)
   elif spec['category']=='canopy':
    uv.data[li].uv=((co.x+.62*co.y)*5,co.z*5)
   elif oblique:uv.data[li].uv=(co.dot(tangent)/3.,co.dot(bitangent)/3.)
   elif vertical:
    hcoord=co.x if abs(poly.normal.y)>abs(poly.normal.x) else co.y
    uv.data[li].uv=(hcoord/3.,co.z/3.)
   else:uv.data[li].uv=(co.x/4.,co.y/4.)
 mesh.calc_loop_triangles()
 report.append({'name':name,'vertices':len(mesh.vertices),'triangles':len(mesh.loop_triangles),'dimensions_m':list(ob.dimensions),'bounds_m':[list(x) for x in ob.bound_box]})
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
 bpy.ops.export_scene.fbx(filepath=str(F/(name+'.fbx')),use_selection=True,object_types={'MESH'},
  apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',
  mesh_smooth_type='FACE',add_leaf_bones=False,use_mesh_modifiers=True,
  bake_anim=False, use_tspace=False,path_mode='AUTO', use_triangles=True)
 print('export',name,len(mesh.vertices),len(mesh.loop_triangles))
# Save source blend for later editing; separate FBX per asset for robust UE automated import.
if '--' not in sys.argv:bpy.ops.wm.save_as_mainfile(filepath=str(O/'Village11.blend'),compress=True)
(O/'blender_export_report.json').write_text(json.dumps(report,indent=2))


