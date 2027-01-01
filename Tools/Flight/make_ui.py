import unreal as u
ui=u.get_editor_subsystem(u.WidgetBlueprintEditorSubsystem)
folder='/Game/Nikolskoe/Flight'
lib=u.EditorAssetLibrary
lib.make_directory(folder)
bp=lib.load_asset(folder+'/WBP_Overview') if lib.does_asset_exist(folder+'/WBP_Overview') else ui.create_widget_blueprint(folder,'WBP_Overview',u.UserWidget)
if not ui.get_widgets(bp).widgets:
 ui.create_and_add_widget(bp,u.CanvasPanel,'FlightCanvas')
u.log('OVERVIEW '+str(ui.get_widgets(bp)))
ui.compile_widget_blueprint(bp)
assert lib.save_loaded_asset(bp,False)

