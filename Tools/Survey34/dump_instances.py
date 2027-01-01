"""UE Python commandlet: dump every instanced plant in the Survey33 map.

Trees, bushes and grass clumps live only as instanced-static-mesh instances
inside Lvl_Nikolskoe_Survey33.umap, so they cannot be registered, measured or
checked against panoramas from the repository alone. Run this once on the PC
with Unreal Engine 5.9 to write the instance table; Tools/Survey34/registry.py
then adds one row per instance to the verification register.

    UnrealEditor-Cmd.exe NikolskoePrototype.uproject -run=pythonscript ^
        "-script=<repo>/Tools/Survey34/dump_instances.py" -NullRHI -NoSplash ^
        -Unattended -NoSound -NoP4 -NoCrashDialog -log=DumpInstances33.log

The map is opened read-only and is never saved, so the shipped level cannot be
changed by this script.

Output: GeoSource/Survey34/instances33.json
"""
import json
import unreal
from pathlib import Path

PROJECT = Path(unreal.Paths.project_dir()).resolve()
LEVEL = '/Game/Nikolskoe/Maps/Lvl_Nikolskoe_Survey33'
OUT = PROJECT / 'GeoSource' / 'Survey34' / 'instances33.json'

ACT = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LEV = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ED = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

assert LEV.load_level(LEVEL), 'cannot open ' + LEVEL
world = ED.get_editor_world()
assert world.get_path_name().startswith(LEVEL + '.')

rows = []
actors = ACT.get_all_level_actors()
for actor in actors:
    label = str(actor.get_actor_label())
    for comp in actor.get_components_by_class(unreal.InstancedStaticMeshComponent):
        mesh = comp.get_editor_property('static_mesh')
        if mesh is None:
            continue
        bb = mesh.get_bounding_box()
        lo = bb.get_editor_property('min')
        hi = bb.get_editor_property('max')
        size_x = max(1.0, float(hi.x - lo.x))
        size_z = max(1.0, float(hi.z - lo.z))
        count = comp.get_instance_count()
        for i in range(count):
            t = comp.get_instance_transform(i, True)
            p = t.translation
            s = t.scale3d
            # Unreal centimetres -> survey metres (X east, Y north, Z up)
            x = float(p.x) * 0.01
            y = -float(p.y) * 0.01
            z = float(p.z) * 0.01
            rows.append(dict(
                id=f'{label}/{i}',
                label=label,
                mesh=str(mesh.get_name()),
                component=str(comp.get_name()),
                x=round(x, 3),
                y=round(y, 3),
                z=round(z, 3),
                yaw=round(float(t.rotation.yaw), 2),
                width_m=round(float(s.x) * 0.01 * size_x * 0.01, 3),
                height_m=round(float(s.z) * 0.01 * size_z * 0.01, 3),
            ))
    if isinstance(actor, unreal.StaticMeshActor):
        # a few hand-placed plants are plain static mesh actors
        comp = actor.get_component_by_class(unreal.StaticMeshComponent)
        mesh = comp.get_static_mesh() if comp else None
        if mesh is None:
            continue
        name = str(mesh.get_name())
        if not any(k in name for k in ('SM_', 'bush', 'tree', 'Tree', 'Spruce', 'Birch')):
            continue
        loc = actor.get_actor_location()
        scale = actor.get_actor_scale3d()
        rows.append(dict(
            id=label, label=label, mesh=name, component='StaticMeshComponent',
            x=round(float(loc.x) * 0.01, 3),
            y=round(-float(loc.y) * 0.01, 3),
            z=round(float(loc.z) * 0.01, 3),
            yaw=round(float(actor.get_actor_rotation().yaw), 2),
            width_m=None, height_m=None,
        ))

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(dict(
    level=LEVEL,
    actors=len(actors),
    instances=len(rows),
    note='карта только читалась; координаты в метрах от центра листа (X восток, Y север)',
    rows=rows,
), ensure_ascii=False), encoding='utf-8')
unreal.log(f'SURVEY34_INSTANCES {len(rows)} from {len(actors)} actors -> {OUT}')
print(f'SURVEY34_INSTANCES {len(rows)} written to {OUT}')
