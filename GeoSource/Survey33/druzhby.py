'''Druzhby street-facing relief added to the Survey31 baseline.
Sources in ReviewVisual23/reference, DR004_009, DR008_014, DR013_2759 and
HISTORIC_006_007_012_015. Approximate thicknesses, wave height and spacing.
Existing roof perimeter, opening pattern, picket silhouettes and gate locations
are retained. IDs below are Survey31 face indices, not postal numbers.
'''
import math

WINDOWS = {2: [11733, 11783, 11802, 11816, 11830, 11844],
           3: [],
           4: [12134, 12169, 12183, 12197, 12211],
           5: [15225, 15275, 15294, 15308, 15322, 15336, 15350, 15364, 15378, 15392],
           6: [12501, 12551, 12570, 12584, 12598, 12612, 12626, 12640, 12654, 12668],
           7: [15694, 15744, 15763, 15777, 15791, 15805],
           8: [12961, 13011, 13030, 13045, 13060, 13075],
           9: [16100, 16150, 16169, 16183, 16197, 16211],
           10: [16734, 16748, 16762, 16776, 16790, 16804, 16818, 16832, 16846],
           11: [14550, 14564, 14578, 14592, 14606, 14620, 14634, 14648],
           12: [13431, 13481, 13500, 13514, 13528, 13542, 13556, 13570, 13584, 13598],
           13: [16972, 17037, 17051],
           14: [13888, 13929, 13943, 13957, 13971, 13985, 13999, 14013, 14027],
           15: [17369, 17419, 17438, 17452, 17466, 17480, 17494, 17508, 17522]}
PICKETS = [(38798, 38813), (38824, 38839), (38855, 38876), (38887, 38908), (38919, 38940), (38951, 38972), (38983, 39004), (39020, 39036), (39047, 39063), (39164, 39175), (39181, 39192), (39208, 39219), (39225, 39236), (62670, 62692), (62708, 62730), (62741, 62763), (62774, 62796), (62807, 62829), (62840, 62862), (62878, 62891), (63459, 63470), (63476, 63487), (63503, 63514), (63520, 63531)]


def add(m,mat,vertices,faces):
    start=len(m['v'])
    m['v'].extend([[round(c,6) for c in p] for p in vertices])
    m['f'].extend([[start+i for i in face] for face in faces])
    m['m'].extend([mat]*len(faces))


def thickness(m,i,front,back):
    # Shell built around the exact old polygon. Positive offset is outward.
    q=[m['v'][j] for j in m['f'][i]]
    n=len(q)
    dx,dy=[b-a for a,b in zip(q[0][:2],q[1][:2])]
    length=math.hypot(dx,dy)
    assert length>.032 and q[2][2]>q[0][2]
    faces=[range(n),reversed(range(n,2*n))]
    for j in range(n):
        k=(j+1)%n
        faces.append((j,j+n,k+n,k))
    add(m,m['m'][i],[(x+dy*t/length,y-dx*t/length,z) for t in (front,back) for x,y,z in q],faces)
    m.setdefault('remove',[]).append(i)


def waves(m,i,pitch):
    # Rebuild the street slope as continuous profiled sheets. The original
    # low line of the roofing touches the existing eave. No overlay plane.
    a,b,c,d=[m['v'][j] for j in m['f'][i]]
    assert d[2]-a[2]>2 and abs(b[2]-a[2])<.001
    n=round(math.dist(a,b)/pitch)
    v=[]
    for j in range(n*6+1):
        t=j/(n*6)
        height=.032*(1-math.cos(j*math.pi/3))/2
        for p,q in [(a,b),(d,c)]:
            x,y,z=[u+t*(w-u) for u,w in zip(p,q)]
            v.append((x,y,z+height))
    add(m,m['m'][i],v,[(j,j+2,j+3,j+1) for j in range(0,len(v)-2,2)])
    m.setdefault('remove',[]).append(i)


def apply(name,m):
    if name=='Homes10':
        for ids in WINDOWS.values():
            for i in ids:
                assert m['m'][i:i+4]==['Glass','SkyGlass','Bone','Trim']
                thickness(m,i+2,.025,-.013)
                thickness(m,i+3,.018,-.012)
        for i in (15014,15015,15016,17537,17538):
            assert m['m'][i]=='Trim'
            thickness(m,i,.023 if i!=15016 else .017,-.008)
        for i,pitch in [(12079,.154),(12446,.175),(12906,.148),(13376,.17),(16917,.16),(13833,.163)]:
            waves(m,i,pitch)
    if name=='Fences10':
        for start,end in PICKETS:
            for i in range(start,end):
                assert m['m'][i] in ('DR4PicketBlue','DR5PicketBlue')
                thickness(m,i,.012,-.012)
