import os,unreal
root=os.path.join(unreal.Paths.project_dir(),'Tools')
for n in ('smoke_vehicle.py','create_offroad_gamemode.py'):
    path=os.path.join(root,n)
    exec(compile(open(path,encoding='utf-8').read(),path,'exec'),{})
