import unreal as u
folder='/Game/Nikolskoe/Flight10'
lib=u.EditorAssetLibrary
lib.make_directory(folder)
dst=folder+'/BP_Canopy10'
if not lib.does_asset_exist(dst):
 factory=u.BlueprintFactory()
 factory.set_editor_property('parent_class',u.Actor)
 bp=u.AssetToolsHelpers.get_asset_tools().create_asset('BP_Canopy10',folder,u.Blueprint,factory)
 sub=u.get_engine_subsystem(u.SubobjectDataSubsystem)
 root=sub.k2_gather_subobject_data_for_blueprint(bp)[0]
 result,err=sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=root,new_class=u.InstancedStaticMeshComponent,blueprint_context=bp))
 u.log('TREES10 '+str((result,err)))
 u.BlueprintEditorLibrary.compile_blueprint(bp)
 assert lib.save_loaded_asset(bp,False)
cls=u.load_class(None,dst+'.BP_Canopy10_C')
a=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(cls,u.Vector())
c=a.get_component_by_class(u.InstancedStaticMeshComponent)
assert c
u.log('TREES10 '+str(c.add_instances.__doc__))
u.log('TREES10 '+str(c.add_instances([u.Transform(location=[10,20,30],rotation=[0,0,45],scale=[2,2,2])],True,True)))

