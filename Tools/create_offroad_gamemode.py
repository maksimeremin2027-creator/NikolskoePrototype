import json, unreal, os, traceback
report={'success':False}
try:
    path='/Game/Nikolskoe/Blueprints/BP_NikolskoeGameMode'
    src=unreal.load_asset('/Game/VehicleTemplate/Blueprints/BP_VehicleAdvGameMode')
    existing=unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if existing is None:
        existing=unreal.AssetToolsHelpers.get_asset_tools().duplicate_asset('BP_NikolskoeGameMode','/Game/Nikolskoe/Blueprints',src)
    assert existing is not None, 'duplicate failed'
    offroad=unreal.load_class(None,'/Game/VehicleTemplate/Blueprints/OffroadCar/BP_VehicleAdvOffroadCar.BP_VehicleAdvOffroadCar_C')
    cls=unreal.load_class(None,path+'.BP_NikolskoeGameMode_C')
    cdo=unreal.get_default_object(cls)
    cdo.set_editor_property('default_pawn_class',offroad)
    unreal.BlueprintEditorLibrary.compile_blueprint(existing)
    cls=unreal.load_class(None,path+'.BP_NikolskoeGameMode_C')
    cdo=unreal.get_default_object(cls)
    cdo.set_editor_property('default_pawn_class',offroad)
    ok=unreal.EditorAssetLibrary.save_loaded_asset(existing,False)
    report['save_result']=ok
    report['gamemode']=cls.get_path_name()
    report['default_pawn']=str(cdo.get_editor_property('default_pawn_class'))
    report['success']=bool(ok) and 'BP_VehicleAdvOffroadCar' in report['default_pawn']
except Exception:report['error']=traceback.format_exc()
with open(os.path.join(unreal.Paths.project_saved_dir(),'QA_offroad_gamemode.json'),'w',encoding='utf-8') as f:json.dump(report,f,indent=2)
unreal.log('OFFROAD_GAME_MODE '+json.dumps(report))
if not report['success']:raise RuntimeError('Offroad game mode creation failed')