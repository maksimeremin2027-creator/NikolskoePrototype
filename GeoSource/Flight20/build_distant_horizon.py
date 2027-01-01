"""Stage prepared distant horizon geometry into current candidate manifest after relief."""
from pathlib import Path
import json,hashlib
O=Path(__file__).parent
manifest=json.loads((O/'horizon_manifest.json').read_text())
assert manifest['all_terrain_outside_playable'] and manifest['corners_exact'] and manifest['triangles']<60000
H=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert H(O.parent/'source'/'heightmap_505.png')==manifest['core_heightmap_sha256']
assert H(O/'T_DistantHorizon.png')==manifest['texture_sha256']
p=O/'geometry_manifest.json';m=json.loads(p.read_text(encoding='utf-8-sig'))
names=[]
for file,sha in manifest['files'].items():
    assert H(O/file)==sha,(file,'hash mismatch')
    names.append(file.removesuffix('.mesh.json'))
m['meshes']=[x for x in m['meshes'] if x['name'] not in names]
for name in names:m['meshes'].append(dict(name=name,category='background'))
m['materials']['DistantHorizon13']=[.055,.084,.033]
p.write_text(json.dumps(m,separators=(',',':')))
print('DISTANT_HORIZON_STAGED',len(names),manifest['triangles'],manifest['inner_game_seam_error_m'])

