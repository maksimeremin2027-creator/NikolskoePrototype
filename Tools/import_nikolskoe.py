"""Import the real surveyed geodata geometry into a new map. Does not switch startup map."""
import json, math, os, re, traceback, unreal
from pathlib import Path
PROJECT=Path(unreal.Paths.project_dir()).resolve()
DATA=Path(os.environ.get('NIKOLSKOE_GEODATA',str(PROJECT/'GeoSource'))).resolve()
REPORT=PROJECT/'Saved'/'QA_geo_import.json'
LEVEL='/Game/Nikolskoe/Maps/Lvl_Nikolskoe'
MESHROOT='/Game/Nikolskoe/Geo'
MATROOT='/Game/Nikolskoe/Materials'
MODE='/Game/Nikolskoe/Blueprints/BP_NikolskoeGameMode.BP_NikolskoeGameMode_C'
ACT=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LEV=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ED=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LIB=unreal.EditorAssetLibrary
TOOLS=unreal.AssetToolsHelpers.get_asset_tools()
R={'success':False,'source':str(DATA),'level':LEVEL,'meshes':[],'materials':[],'errors':[]}

def check(value,message):
    if not value:raise RuntimeError(message)

def xyz(v):return [float(v.x),float(v.y),float(v.z)]
def save_report():
    REPORT.parent.mkdir(parents=True,exist_ok=True)
    REPORT.write_text(json.dumps(R,indent=2,ensure_ascii=False),encoding='utf-8')

def get_asset(path):return LIB.load_asset(path) if LIB.does_asset_exist(path) else None

def import_one(name):
    source=DATA/'fbx'/(name+'.fbx')
    check(source.is_file(),f'FBX missing: {source}')
    existing=get_asset(MESHROOT+'/'+name)
    if existing is not None:
        check(isinstance(existing,unreal.StaticMesh),f'Generated asset has unexpected type: {name}')
        box=existing.get_bounding_box()
        lo=xyz(box.get_editor_property('min'));hi=xyz(box.get_editor_property('max'))
        return existing,[(v+w)/2 for v,w in zip(lo,hi)],[(w-v)/2 for v,w in zip(lo,hi)]
    opts=unreal.FbxImportUI()
    opts.set_editor_property('automated_import_should_detect_type',False)
    opts.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH)
    opts.set_editor_property('original_import_type',unreal.FBXImportType.FBXIT_STATIC_MESH)
    opts.set_editor_property('import_mesh',True)
    opts.set_editor_property('import_as_skeletal',False)
    opts.set_editor_property('import_materials',False)
    opts.set_editor_property('import_textures',False)
    d=opts.get_editor_property('static_mesh_import_data')
    for key,val in {'combine_meshes':False,'transform_vertex_to_absolute':True,'bake_pivot_in_vertex':False,'convert_scene':True,'convert_scene_unit':True,'force_front_x_axis':False,'auto_generate_collision':False,'generate_lightmap_u_vs':False,'build_nanite':False,'remove_degenerates':True}.items():
        d.set_editor_property(key,val)
    t=unreal.AssetImportTask()
    t.set_editor_property('filename',str(source))
    t.set_editor_property('destination_path',MESHROOT)
    t.set_editor_property('destination_name',name)
    t.set_editor_property('automated',True)
    t.set_editor_property('replace_existing',True)
    t.set_editor_property('replace_existing_settings',True)
    t.set_editor_property('save',False)
    t.set_editor_property('factory',unreal.FbxFactory())
    t.set_editor_property('options',opts)
    TOOLS.import_asset_tasks([t])
    results=t.get_editor_property('imported_object_paths')
    out=[LIB.load_asset(q) for q in results]
    meshes=[q for q in out if isinstance(q,unreal.StaticMesh)]
    check(len(meshes)==1,f'Expected one mesh for {name}, results={results!s}')
    mesh=meshes[0]
    box=mesh.get_bounding_box()
    lo=xyz(box.get_editor_property('min'));hi=xyz(box.get_editor_property('max'))
    return mesh,[(v+w)/2 for v,w in zip(lo,hi)],[(w-v)/2 for v,w in zip(lo,hi)]

def build_mat(key,rgb):
    path=MATROOT+'/M_'+key
    mat=get_asset(path)
    if mat is None:
        mat=TOOLS.create_asset('M_'+key,MATROOT,unreal.Material,unreal.MaterialFactoryNew())
        check(mat is not None,f'Could not create material {key}')
        mat.set_editor_property('two_sided',key in ('Water','Grass_earth','Meadow','Forest_floor','Field_soil','Settlement_ground','Asphalt','Dirt_road','Track','Bridge_deck'))
        editor=unreal.MaterialEditingLibrary
        tint=editor.create_material_expression(mat,unreal.MaterialExpressionConstant3Vector,-450,0)
        tint.set_editor_property('constant',unreal.LinearColor(float(rgb[0]),float(rgb[1]),float(rgb[2]),1.0))
        check(editor.connect_material_property(tint,'',unreal.MaterialProperty.MP_BASE_COLOR),f'Color connect failed {key}')
        rough=editor.create_material_expression(mat,unreal.MaterialExpressionConstant,-450,140)
        rough.set_editor_property('r',0.15 if key=='Water' else (0.65 if key.startswith('Roof') else 0.88))
        check(editor.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS),f'Roughness connect failed {key}')
        # NullRHI commandlet has no renderer, so shader compilation is deferred to DX11 launch.
        R['material_compile_deferred']=True
    check(LIB.save_loaded_asset(mat,False),f'Material save failed: {key}')
    return mat

def spawn(cls,label,loc=unreal.Vector(),rot=unreal.Rotator()):
    a=ACT.spawn_actor_from_class(cls,loc,rot,False)
    check(a is not None,f'Spawn failed: {label}')
    a.set_actor_label(label)
    return a

def assign_collision(mesh,category):
    collision=category in ('terrain','road','bridge','buildings')
    if collision:
        body=mesh.get_editor_property('body_setup')
        check(body is not None,f'Mesh missing BodySetup: {mesh.get_name()}')
        body.modify()
        body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        check(body.get_editor_property('collision_trace_flag')==unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE,f'Collision flag not retained: {mesh.get_name()}')
    return 'BlockAll' if collision else 'NoCollision'

def spawn_lights():
    sky=spawn(unreal.SkyAtmosphere,'Sky_Atmosphere')
    sun=spawn(unreal.DirectionalLight,'Sun',unreal.Vector(0,0,5000),unreal.Rotator(pitch=-42,yaw=-40,roll=0))
    comp=sun.get_component_by_class(unreal.DirectionalLightComponent)
    comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    comp.set_editor_property('intensity',10.0)
    comp.set_editor_property('atmosphere_sun_light',True)
    comp.set_editor_property('light_color',unreal.Color(255,244,227,255))
    sky_light=spawn(unreal.SkyLight,'Sky_Ambient',unreal.Vector(0,0,1500))
    sl=sky_light.get_component_by_class(unreal.SkyLightComponent)
    sl.set_mobility(unreal.ComponentMobility.MOVABLE)
    sl.set_editor_property('intensity',0.8)
    sl.set_editor_property('real_time_capture',False)
    fill=spawn(unreal.DirectionalLight,'Fill_Ambient',unreal.Vector(0,0,3000),unreal.Rotator(pitch=-55,yaw=140,roll=0))
    f=fill.get_component_by_class(unreal.DirectionalLightComponent)
    f.set_mobility(unreal.ComponentMobility.MOVABLE)
    f.set_editor_property('intensity',1.5)
    f.set_editor_property('cast_shadows',False)
    f.set_editor_property('light_color',unreal.Color(209,226,255,255))
    fog=spawn(unreal.ExponentialHeightFog,'Horizon_Fog')
    fog.get_component_by_class(unreal.ExponentialHeightFogComponent).set_editor_property('fog_density',0.004)

try:
    manifest=json.loads((DATA/'geometry_manifest.json').read_text(encoding='utf-8-sig'))
    check(len(manifest['meshes'])>=20,'Geometry manifest unexpectedly small')
    LIB.make_directory('/Game/Nikolskoe/Maps');LIB.make_directory(MESHROOT);LIB.make_directory(MATROOT)
    # Force legacy factory in this process only, so FbxImportUI options are respected.
    unreal.SystemLibrary.execute_console_command(ED.get_editor_world(),'Interchange.FeatureFlags.Import.FBX 0')
    # Axis/units probe, before level creation or any bulk import.
    axis,ori,ext=import_one('Spawn_Axis_Check')
    R['axis_check']={'origin':ori,'extents':ext}
    check(max(abs(v-w) for v,w in zip(ori,(-1839.134,-6415.029,-656.167)))<5.0,f'Axis marker mismatch: {ori}')
    check(max(abs(v-w) for v,w in zip(ext,(50,50,0)))<2.0,f'Axis marker extent mismatch: {ext}')
    check(LIB.save_loaded_asset(axis,False),'Axis marker save failed')
    mats={k:build_mat(k,v) for k,v in manifest['materials'].items()}
    R['materials']=list(mats)
    imports=[]
    for entry in manifest['meshes']:
        name=entry['name'];cat=entry['category']
        if cat=='debug' or name=='Spawn_Axis_Check':continue
        mesh,center,extent=import_one(name)
        if cat=='terrain':check(abs(extent[0]-37500)<200 and abs(extent[1]-37500)<200,f'Terrain scale mismatch {name} {extent}')
        slots=mesh.get_editor_property('static_materials')
        assigned=[]
        for idx,slot in enumerate(slots):
            slot_name=str(slot.get_editor_property('material_slot_name'))
            imported_name=str(slot.get_editor_property('imported_material_slot_name'))
            matches=[k for k in mats if k==slot_name or k==imported_name]
            if not matches:
                matches=[k for k in mats if slot_name.endswith(k) or imported_name.endswith(k)]
            check(len(matches)==1,f'Unknown or ambiguous FBX slot {name}/{idx}: {slot_name} / {imported_name}')
            mesh.set_material(idx,mats[matches[0]])
            assigned.append(matches[0])
        check(assigned,'No material slots on '+name)
        profile=assign_collision(mesh,cat)
        check(LIB.save_loaded_asset(mesh,False),f'Mesh save failed {name}')
        imports.append((mesh,name,cat,profile))
        R['meshes'].append({'name':name,'category':cat,'origin':center,'extents':extent,'material_slots':assigned,'collision':profile,'asset':mesh.get_path_name()})
        save_report()
    check(sum(x['category']=='terrain' for x in R['meshes'])==16,'Missing expected 16 terrain chunks')
    # A previous failed run may have created an empty map. Refuse to overwrite existing unrelated map.
    if LIB.does_asset_exist(LEVEL):
        check(LEV.load_level(LEVEL),'Cannot reopen partial generated level')
        generated=[a for a in ACT.get_all_level_actors() if str(a.get_actor_label()).startswith('GeoV1_')]
        if generated:check(ACT.destroy_actors(generated),'Cannot remove only previously generated actors')
    else:check(LEV.new_level(LEVEL,False),'Could not create new level')
    world=ED.get_editor_world()
    check(world and 'Lvl_Nikolskoe' in world.get_path_name(),'Level mismatch')
    gm=unreal.load_class(None,MODE)
    check(gm is not None,'Nikolskoe game mode unavailable')
    cdo=unreal.get_default_object(gm)
    check('BP_VehicleAdvOffroadCar' in str(cdo.get_editor_property('default_pawn_class')),'Saved game mode is not Offroad')
    world.get_world_settings().set_editor_property('default_game_mode',gm)
    for mesh,name,cat,profile in imports:
        a=spawn(unreal.StaticMeshActor,'GeoV1_'+name)
        comp=a.get_editor_property('static_mesh_component')
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        check(comp.set_static_mesh(mesh),'Static mesh assign failed '+name)
        comp.set_collision_profile_name(profile)
        if profile=='NoCollision':comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        else:comp.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
        check(str(comp.get_collision_profile_name())==profile,'Collision profile mismatch '+name)
    spawn_lights()
    # Prefix generated lights for idempotent rerun in this generated-only scene.
    for a in ACT.get_all_level_actors():
        if str(a.get_actor_label()) in ('Sky_Atmosphere','Sun','Sky_Ambient','Fill_Ambient','Horizon_Fog'):
            a.set_actor_label('GeoV1_'+str(a.get_actor_label()))
    sp=manifest['playerstart']
    loc=unreal.Vector(float(sp['ue_x_cm']),float(sp['ue_y_cm']),float(sp['ue_z_cm']))
    desired_ground=float(sp['terrain_z_cm'])
    p=spawn(unreal.PlayerStart,'GeoV1_PlayerStart',loc,unreal.Rotator(pitch=0,yaw=float(sp['ue_yaw_deg']),roll=0))
    # Ray test actual mesh collision, not synthetic heightmap: top road surface should be above/same as terrain.
    down=unreal.SystemLibrary.line_trace_single(world,unreal.Vector(loc.x,loc.y,loc.z+1000),unreal.Vector(loc.x,loc.y,loc.z-3000),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[p],unreal.DrawDebugTrace.NONE,True)
    R['spawn']={'position':xyz(p.get_actor_location()),'yaw':float(p.get_actor_rotation().yaw),'expected_terrain_z':desired_ground,'trace':str(down)}
    hit_result=down if isinstance(down,unreal.HitResult) else None
    if hit_result is None and isinstance(down,tuple):hit_result=next((x for x in down if isinstance(x,unreal.HitResult)),None)
    check(hit_result is not None,'No actual collision hit at PlayerStart')
    hit_dictionary=hit_result.to_dict()
    R['spawn']['hit_fields']={str(k):str(v) for k,v in hit_dictionary.items()}
    hit_fields=hit_result.to_tuple()
    R['spawn']['blocking_hit']=bool(hit_fields[0])
    R['spawn']['hit_actor']=hit_fields[9].get_actor_label() if hit_fields[9] else None
    check(hit_fields[0],'Ray returned no blocking hit')
    hit_z=float(hit_fields[5].z)
    check(abs(hit_z-desired_ground)<300,'Spawn collision height differs from surveyed terrain')
    clearance=float(loc.z-hit_z)
    check(90<clearance<350,f'Unsafe initial spawn clearance {clearance}')
    R['spawn']['hit_z']=hit_z;R['spawn']['clearance_cm']=clearance
    check(LEV.save_current_level(),'Level save failed')
    R['world']=world.get_path_name();R['actor_count']=len(ACT.get_all_level_actors());R['success']=True
except Exception:
    R['errors'].append(traceback.format_exc())
finally:save_report();unreal.log('NIKOLSKOE_GEO_IMPORT '+json.dumps(R,ensure_ascii=False))
if not R['success']:raise RuntimeError('Nikolskoe geodata import failed; see Saved/QA_geo_import.json')