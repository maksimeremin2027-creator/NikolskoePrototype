"""Tileable material maps with physical dimensions. All are generated, no photo pixels."""
from data import *
rng=np.random.default_rng(108)
N=512
y,x=np.indices((N,N))
def noise(n):
 return np.array(Image.fromarray(rng.normal(0,1,(n,n)).astype('f')).resize((N,N),Image.Resampling.BICUBIC))
def save(name,v):
 a=np.clip(v,25,255).astype('uint8')
 Image.fromarray(a).convert('RGB').save(O/('T_'+name+'.png'))
p=noise(512);shape=noise(8)*8+noise(43)*4
bricks=rng.normal(0,13,(40,12))
r=y*40/N;s=x*12/N+np.floor(r)%2*.5
save('Brick',np.where((r%1.<.13)|(s%1.<.044),248,201+bricks[(r%40).astype(int),(s%12).astype(int)])+shape+p*7)
m=x%24
save('Ribs',shape+p*4+212+np.interp(x*24/N%1,[0,.09,.16,.29,.35,.45,.91,1],[176,154,239,236,163,208,211,176])-212)
save('Boards',np.where((x%32)<2,97,208)+rng.normal(0,14,16)[x//32]+p*9+shape+np.sin(x*2+noise(7)*6)*9)
save('Siding',np.where(y%26<3,118,190+y%26*1.76)+shape+p*6)
save('Lime',217+shape*1.55+p*11+noise(95)*6)
leaf=noise(23)*24+noise(64)*33+noise(13)*19+p*19
save('Leaves',194+leaf)
save('Lawn',208+noise(10)*10+noise(28)*9+noise(67)*14+p*22)
save('Water',208+np.sin((x+y*5)*.49+noise(14)*3)*12+p*7+noise(9)*12)
a=Image.new('L',(512,512),0);d=ImageDraw.Draw(a);random.seed(613)
for j in range(50):
 x0=random.randrange(512);y0=random.randrange(512);t=random.uniform(0,6.28)
 for k in range(random.randrange(5,22)):
  t+=random.uniform(-.72,.72);a0=x0+math.cos(t)*6;b0=y0+math.sin(t)*6
  d.line((x0,y0,a0,b0),random.randrange(35,119),random.randrange(1,3));x0=a0;y0=b0
save('Asphalt',211+p*17+shape+noise(85)*7-np.asarray(a.filter(ImageFilter.GaussianBlur(.6))))

