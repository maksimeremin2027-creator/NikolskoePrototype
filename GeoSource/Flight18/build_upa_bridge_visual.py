"""Historical 2013 visual bridge overlay for exact mapped OSM 52292691.
No collision / height / width / centreline / source-asset changes.
Execute after scene and relief and before FBX export."""
from data import *
from collections import Counter
import hashlib

BRIDGE_ID='52292691'
APPROACH_ID='1521280107'
NAME='UpaBridgeVisual12'
def sampled(line,width,bridge=False):
    p=np.asarray(line.coords,float)
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    t=np.unique(np.r_[dist,np.arange(0,dist[-1],2.),dist[-1]])
    p2=np.c_[np.interp(t,dist,p[:,0]),np.interp(t,dist,p[:,1])]
    seg=np.diff(p2,axis=0);seg/=np.linalg.norm(seg,axis=1)[:,None]
    n=np.vstack((seg[0],seg[:-1]+seg[1:],seg[-1]))
    n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-5)
    n=np.c_[-n[:,1],n[:,0]]
    edge=p2[:,None,:]+n[:,None,:]*np.array([-width/2,0,width/2])[None,:,None]
    z=height(edge[:,:,0],edge[:,:,1])+np.array([.12,.17,.12])
    if bridge:
        lin=z[0,1]+(z[-1,1]-z[0,1])*t/t[-1]
        ease=np.sin(np.pi*t/t[-1])**2
        weight=ease>.03
        need=np.max(z,axis=1)-lin+.18
        amp=min(3.,max(.4,float(np.max(need[weight]/ease[weight]))) if weight.any() else .4)
        deck=lin+amp*ease
        zz=np.maximum(z,deck[:,None]+np.array([-.05,0,-.05]))
        zz[0]=z[0];zz[-1]=z[-1];z=zz
    else:amp=0
    return dict(p=p2,n=n,z=z,t=t,width=width,amp=amp)

def bridge_overlay():
    bridge=[(q,w) for q,w,p in roads if p.get('osm_id')==BRIDGE_ID]
    assert len(bridge)==1
    line,width=bridge[0]
    assert abs(width-6.2)<1e-6 and len(line.coords)==2
    data=sampled(line,width,True)
    rec=next(x for x in manifest['bridge'] if x['osm_id']==BRIDGE_ID)
    assert abs(data['t'][-1]-rec['length_m'])<1e-6
    assert abs(data['amp']-rec['deck_raise_m'])<1e-6
    assert np.allclose(data['p'][[0,-1]],rec['ends_north_xy_m'])
    v=[];f=[];m=[]
    rng=random.Random(44173)
    def vertex(x):v.append(np.round(x,6).tolist());return len(v)-1
    def face(ids,mat):f.append(ids);m.append(mat)
    def point(g,s,off,above):
        p=np.array([np.interp(s,g['t'],g['p'][:,k]) for k in (0,1)])
        n=np.array([np.interp(s,g['t'],g['n'][:,k]) for k in (0,1)])
        # Match the exact diagonal of the original shared deck triangles.
        t=g['t']; i=int(np.clip(np.searchsorted(t,s,side='right')-1,0,len(t)-2))
        u=float(np.clip((s-t[i])/(t[i+1]-t[i]),0,1)); ww=g['width']/2
        k=0 if off<0 else 1; q=(off+ww)/ww if k==0 else off/ww
        q=float(np.clip(q,0,1)); z=g['z']
        if u+q<=1:zn=z[i,k]+(z[i+1,k]-z[i,k])*u+(z[i,k+1]-z[i,k])*q
        else:zn=z[i+1,k+1]+(z[i,k+1]-z[i+1,k+1])*(1-u)+(z[i+1,k]-z[i+1,k+1])*(1-q)
        return [*(p+n*off),float(zn+above)]
    def boxseg(g,start,end,offset,w,bottom,top,mat):
        ring=[(offset-w/2,bottom),(offset+w/2,bottom),(offset+w/2,top),(offset-w/2,top)]
        a=[vertex(point(g,start,o,z)) for o,z in ring]
        b=[vertex(point(g,end,o,z)) for o,z in ring]
        for j in range(4):face([a[j],a[(j+1)%4],b[(j+1)%4],b[j]],mat)
        face(a[::-1],mat);face(b,mat)
    def rail_ribbon(g,t,offset,width,bottom,top,mat):
        # Shared rings ensure continuous geometry with no seams at the deck cross sections.
        ring=[(offset-width/2,bottom),(offset+width/2,bottom),(offset+width/2,top),(offset-width/2,top)]
        prev=None
        for s in t:
            ids=[vertex(point(g,s,o,z)) for o,z in ring]
            if prev:
                for j in range(4):face([prev[j],prev[(j+1)%4],ids[(j+1)%4],ids[j]],mat)
            else:face(ids[::-1],mat)
            prev=ids
        face(prev,mat)
    def flat_strip(g,t,off1,off2,lift,mat):
        prev=None
        for s in t:
            ids=[vertex(point(g,s,off1,lift)),vertex(point(g,s,off2,lift))]
            if prev:face([prev[0],ids[0],prev[1]],mat);face([prev[1],ids[0],ids[1]],mat)
            prev=ids
    L=float(data['t'][-1]);T=data['t']
    # Preserve original deck FBX collision. Overlay uses same source crown, +18mm only.
    flat_strip(data,T,-3.1,0.,.018,'BridgeRoadVisual')
    flat_strip(data,T,0.,3.1,.018,'BridgeRoadVisual')
    # Slightly warm worn centreline and roadside grit. Measurements are approximate.
    for a,b in zip(T,T[1:]):
        mat='BridgeCenterFade' if rng.random()>.17 else 'BridgeCenterWorn'
        half=.045+rng.uniform(-.005,.008)
        flat_strip(data,[a,b],-half,half,.029,mat)
        for side in (-1,1):
            inner=2.76+rng.uniform(-.05,.14);outer=3.085
            flat_strip(data,[a,b],min(side*inner,side*outer),max(side*inner,side*outer),.025,'BridgeEdgeGrit')
    bars=0
    for side in (-1,1):
        off=side*3.095
        # Original no-collision opaque side plate replaced by thin lower slab fascia and curb.
        rail_ribbon(data,T,off,.34,-.65,.0,'BridgeConcreteDark')
        # Paint-block pattern, visually matched to 2013, not measured segment dimensions.
        cuts=np.unique(np.r_[T,np.arange(0,L,2.55),L])
        for a,b in zip(cuts,cuts[1:]):
            mat='BridgeConcretePaint' if int((a+.005)/2.55)%2==0 else 'BridgeConcreteWear'
            boxseg(data,float(a),float(b),off,.34,-.015,.405,mat)
        rail_ribbon(data,T,off,.066,.967,1.035,'BridgeRailGreen')
        # Lower thin rail bedding sits immediately atop the concrete lip.
        rail_ribbon(data,T,off,.037,.412,.448,'BridgeRailGreen')
        for s in np.linspace(.075,L-.075,int(L/.19)+1):
            start=max(0,float(s)-.013);end=min(L,float(s)+.013)
            mat='BridgeRailRust' if rng.random()<.14 else 'BridgeRailGreen'
            boxseg(data,start,end,off,.022,.421,.978,mat);bars+=1
        for s in list(np.arange(.075,L-.075,3.8))+[L-.075]:
            boxseg(data,max(0,s-.044),min(L,s+.044),off,.064,.39,1.026,'BridgeRailPost')
    # East approach only: visible white/black metal W-shaped beam on the north/right
    # and low concrete left edge. Keep existing mapped road and no imported collision.
    aq,aw=next((q,w) for q,w,p in roads if p.get('osm_id')==APPROACH_ID)
    assert np.linalg.norm(np.subtract(aq.coords[-1],line.coords[0]))<.01
    assert abs(aw-width)<1e-8
    approach=sampled(aq,aw)
    LA=float(approach['t'][-1])
    start=LA-24.
    # This run follows the exact adjacent OSM line, not arbitrary extending a straight span.
    tt=np.unique(np.r_[start,approach['t'][approach['t']>start],LA])
    # Right side from east-to-west. Formed beam profile, seams and intermittent weathered dark.
    for a,b in zip(tt,tt[1:]):
        mat='BridgeBarrierWhite' if int((a-start)/3.3)%3!=2 else 'BridgeRailPost'
        # Folded metal strip; width across road is 0.18m, height ~0.32m.
        cross=[(-3.23,.59),(-3.38,.67),(-3.23,.746),(-3.40,.825),(-3.25,.91)]
        ids1=[vertex(point(approach,a,o,z)) for o,z in cross]
        ids2=[vertex(point(approach,b,o,z)) for o,z in cross]
        for j in range(len(cross)-1):face([ids1[j],ids1[j+1],ids2[j+1],ids2[j]],mat)
    for s in np.arange(start+.16,LA-.2,2.25):
        boxseg(approach,float(s)-.044,float(s)+.044,-3.39,.085,-.33,.79,'BridgeRailPost')
    for a,b in zip(tt,tt[1:]):
        if a<LA-17:continue
        boxseg(approach,float(a),float(b),3.095,.32,-.05,.40,'BridgeConcreteWear')
    colors={
      'BridgeConcretePaint':[.78,.76,.72],'BridgeConcreteWear':[.48,.46,.41],
      'BridgeConcreteDark':[.32,.30,.26],'BridgeRoadVisual':[.22,.19,.15],
      'BridgeCenterFade':[.34,.33,.28],'BridgeCenterWorn':[.215,.205,.17],
      'BridgeEdgeGrit':[.17,.145,.105],'BridgeRailGreen':[.23,.31,.23],
      'BridgeRailPost':[.20,.24,.21],'BridgeRailRust':[.19,.125,.082],
      'BridgeBarrierWhite':[.53,.54,.50]}
    assert set(m)<=set(colors) and len(f)==len(m)
    V=np.asarray(v)
    assert np.isfinite(V).all()
    degenerate=0
    for ids in f:
        tri=V[ids]
        # All triangles in a Blender fan should be positive area.
        for j in range(1,len(ids)-1):
            degenerate+=int(np.linalg.norm(np.cross(tri[j]-tri[0],tri[j+1]-tri[0]))<1e-9)
    assert degenerate==0,degenerate
    assert V.shape[0]<18000
    report=dict(name=NAME,category='detail',osm_id=BRIDGE_ID,old_bridge_length_m=L,derived_deck_raise_m=data['amp'],
        exact_existing_deck_clearance_min=float(np.min(data['z']-height(*(data['p'][:,None,:]+data['n'][:,None,:]*np.array([-width/2,0,width/2])[None,:,None]).transpose(2,0,1)))),
        span_endpoints=data['p'][[0,-1]].tolist(),approx_visible_bar_count=bars,mesh_faces=len(f),vertices=len(v),triangles=sum(len(ids)-2 for ids in f),
        zero_degenerate_faces=True,collision='NoCollision/detail',materials=dict(Counter(m)),historical_reference='September 2013 / not modern 2026')
    return dict(v=v,f=f,m=m),colors,report

if __name__=='__main__':
    path=O/'geometry_manifest.json';M=json.loads(path.read_text(encoding='utf-8-sig'))
    geom,materials,report=bridge_overlay()
    M['meshes']=[x for x in M['meshes'] if x['name']!=NAME]
    M['meshes'].append(dict(name=NAME,category='detail'));M['materials'].update(materials)
    (O/(NAME+'.mesh.json')).write_text(json.dumps(geom,separators=(',',':')))
    path.write_text(json.dumps(M,separators=(',',':')))
    (O/'upa_bridge_visual_report.json').write_text(json.dumps(report,indent=2))
    print('UPA_BRIDGE_VISUAL',json.dumps(report))
