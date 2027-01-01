from pathlib import Path
import json
root=Path(__file__).resolve().parents[2]
def read(q):return json.loads(next(root.glob(q)).read_text(encoding='utf-8-sig'))
def save(f,d):(root/f).write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8')
houses=read('GeoSource/Survey31/house_index.json')
for q in ['Molo17','Druzhby02','source_batch8']:
 d=read('ReviewVisual27/source_pair_queue/'+q+'*json')
 for a in d.get('poses',d.get('rows')):
  k=a['label']
  if not k.startswith('Snap') or k.endswith('_B'):continue
  r=houses[int(k[4:7])-1]
  assert r['id']==a.get('house_id',r['id'])
  xy=a.get('exact_project_XY_m',a.get('game_xy_m'))
  z=a.get('expected_camera_z_m') or a['expected_top_collision_floor_m']+2.6
  angles=a.get('game_yaw_pitch_deg') or [a['game_yaw_deg'],0]
  r.update(camera=[*xy,z,*angles],pano=a.get('pano') or a['direct_pano'])
  r['link']=f"https://www.google.com/maps/@?api=1&map_action=pano&pano={r['pano']}&heading={(angles[0]+90)%360}&pitch={angles[1]}&fov=90"
for a in read('Review13/camera_source_alignment_all/camera_poses_all.json')['records']:
 r=houses[a['seq']-1]
 if 'pano' not in r:
  r.update(camera=a['qa_camera'],pano=a['pano_id'])
  r['camera'][2]={1:-4.526,7:-6.9464,10:-7.9836,11:-7.9392,12:-8.2314,13:-8.677,15:-9.0642,26:-8.6431}[a['seq']]
  if a['seq']==1:r['camera']=[-202.639,238.551,-4.526,-135.3,0]
  r['link']=f"https://www.google.com/maps/@?api=1&map_action=pano&pano={r['pano']}&heading={(r['camera'][3]+90)%360}&pitch={r['camera'][4]}&fov=90"
extra=[]
for q in ['north*queue','western*queue','eastern*queue','matched*queue','central_west_east_upa*']:
 d=read('ReviewSurvey30/'+q+'*.json' if not q.endswith('*') else 'ReviewSurvey30/'+q+'.json')
 rows=d['scopes']['Central5'] if q.startswith('matched') else d.get('rows') or sum(d['scopes'].values(),[])
 for r in rows:
  x,y=r.get('xy_m') or r['xy']
  yaw,pitch=r.get('ue_yaw_pitch') or [r['yaw'],r['pitch']]
  z=r.get('expected_eye_m') or r['expected_floor_m']+2.6
  link=f"https://www.google.com/maps/@?api=1&map_action=pano&pano={r['pano']}&heading={(yaw+90)%360}&pitch={pitch}&fov=90"
  extra.append(dict(street='Центральная',id=r['label'],camera=[x,y,z,yaw,pitch],pano=r['pano'],link=link))
houses+=sorted(extra,key=lambda r:r['camera'][0])
save('GeoSource/Survey33/house_index.json',houses)
original=read("GeoSource/Survey31/house_index.json")
shots={'D1':[-224.21,223.23,-4.55,-109.18,0]}
for i,r in enumerate(houses):
 if i<26 and i+1 not in (2,4,6,7,8,11,14,16,17,19,20,21,22,23,24,25,26):continue
 shots['H%02d'%(i+1) if i<26 else r['id']]=original[i]['camera'] if i+1 in (7,11,26) else r['camera']
save('Tools/Survey33/checks.json',list(shots.values()))
save('ReviewSurvey33/poses.json',shots)
print(len(houses),list(enumerate(shots)))
