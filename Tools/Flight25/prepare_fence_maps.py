"""Photo-surface staging, independent of generator and tree placement.
Only candidate Flight11/12; exact CC0 package source checks. Existing RGB
material tints preserved via normalized luminance, not red/wood RGB multiply.
"""
from pathlib import Path
import argparse,hashlib,json
from PIL import Image,ImageOps
from statistics import median
PROJECT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def stage(data,assets,dry=False):
 data=Path(data).resolve();assets=Path(assets).resolve();allowed=[(PROJECT/'GeoSource'/v).resolve() for v in ('Flight11','Flight25')];assert dry or data in allowed
 files=json.loads((assets/'FILES_SHA256.json').read_text());maps={
 'RedFence':{'Color':'fence_red/CorrugatedSteel002_1K-JPG_Color.jpg','NormalDX':'fence_red/CorrugatedSteel002_1K-JPG_NormalDX.jpg','Roughness':'fence_red/CorrugatedSteel002_1K-JPG_Roughness.jpg'},
 'BoardFence':{'Color':'fence_wood/Diffuse.jpg','NormalDX':'fence_wood/nor_dx.jpg','Roughness':'fence_wood/Rough.jpg'}}
 report={}
 for group,channels in maps.items():
  report[group]={}
  for key,rel in channels.items():
   p=assets/rel;assert p.is_file() and sha(p)==files[rel],rel;im=Image.open(p).convert('RGB');assert im.size==(1024,1024),rel
   if key=='Color':
    g=ImageOps.grayscale(im);h=g.histogram();half=sum(h)//2;tot=0;mid=0
    for i,n in enumerate(h):
     tot+=n
     if tot>=half:mid=i;break
    # Keep typical base intensity close to existing flat detail (sRGB 226)
    # rather than making bright red panels almost black via albedo * tint.
    lut=[max(112,min(255,round(226*(v/max(mid,1))**.8))) for v in range(256)];im=g.point(lut).convert('RGB');dest='T_'+group+'.png'
   else:dest='T_PBR_'+group+'_'+key+'.png'
   report[group][key]=dict(source=rel,dest=dest,source_sha256=files[rel],dimensions=list(im.size))
   if not dry:im.save(data/dest)
  report[group]['tint_note']='neutral luminance color detail multiplied by existing material tint; preserve original hue; same world UV basis; PBR maps exact original channels'
 print(json.dumps(report,indent=2));return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--assets',default=str(PROJECT/'Review11/real_trees_assets'));p.add_argument('--dry-run',action='store_true');a=p.parse_args();stage(a.data,a.assets,a.dry_run)
