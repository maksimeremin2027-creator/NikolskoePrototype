import json, traceback, os, unreal
report = {'success':False, 'errors':[]}
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    report['load_level'] = bool(editor.load_level('/Game/VehicleTemplate/Maps/Lvl_VehicleBasic'))
    report['world'] = world.get_editor_world().get_path_name()
    paths = {'gamemode':'/Game/VehicleTemplate/Blueprints/BP_VehicleAdvGameMode.BP_VehicleAdvGameMode_C','offroad':'/Game/VehicleTemplate/Blueprints/OffroadCar/BP_VehicleAdvOffroadCar.BP_VehicleAdvOffroadCar_C','sports':'/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar.BP_VehicleAdvSportsCar_C','controller':'/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPlayerController.BP_VehicleAdvPlayerController_C'}
    report['classes']={}
    for key,path in paths.items():
        c=unreal.load_class(None,path)
        report['classes'][key]=c.get_path_name() if c else None
        if key=='gamemode' and c:
            d=unreal.get_default_object(c)
            report['pawn_class']=str(d.get_editor_property('default_pawn_class'))
            report['controller_class']=str(d.get_editor_property('player_controller_class'))
    engineactors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    report['actor_count']=len(engineactors)
    report['player_starts']=[{'label':a.get_actor_label(),'position':str(a.get_actor_location()),'rotation':str(a.get_actor_rotation())} for a in engineactors if isinstance(a,unreal.PlayerStart)]
    report['input_mappings']=[]
    m=unreal.load_asset('/Game/VehicleTemplate/Input/IMC_Vehicle_Default')
    for entry in m.get_editor_property('default_key_mappings').get_editor_property('mappings'):
        report['input_mappings'].append({'action':entry.get_editor_property('action').get_name(), 'key':str(entry.get_editor_property('key'))})
    report['success']=report['load_level'] and all(report['classes'].values()) and len(report['input_mappings'])>0
except Exception:
    report['errors'].append(traceback.format_exc())
reportpath=os.path.join(unreal.Paths.project_saved_dir(),'QA_vehicle_template.json')
os.makedirs(os.path.dirname(reportpath),exist_ok=True)
with open(reportpath,'w',encoding='utf-8') as f:json.dump(report,f,indent=2)
unreal.log('VEHICLE_TEMPLATE_SMOKE '+json.dumps(report))
if not report['success']:raise RuntimeError('Vehicle template smoke failed')