"""Makes every surface texture of the house: colour, normal and roughness, in assets/tex.
Scanned surfaces come from polyhaven.com (CC0) and are toned to the colours of the moodboard. Patterns (chevron floor, rug, tiles, art) are drawn here."""
import numpy as np,os,sys,json
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as G,map_coordinates
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools');import polyhaven
O=R+'/assets/tex/';os.makedirs(O,exist_ok=True);Image.MAX_IMAGE_PIXELS=None
hexc=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)
def noise(h,w,sy,sx,seed=0):r=np.random.default_rng(seed).standard_normal((h,w)).astype(np.float32);r=G(r,(sy,sx),mode='wrap');return (r-r.mean())/r.std()
SMALL=('weave','boucle','velvet','towel','herring','grass','asphalt','foliage','bark')   # fine repeating surfaces need fewer pixels
def jpg(n,a,q=90):
    a=np.clip(a,0,255).astype(np.uint8);k=1024 if n.split('_')[0] in SMALL or n.endswith('rough') or n=='rug_normal' else 0
    if k and a.shape[0]>k:a=np.asarray(Image.fromarray(a).resize((k,round(a.shape[0]*k/a.shape[1])),Image.LANCZOS))
    if n.endswith('rough'):a=a[...,0]
    Image.fromarray(a).save(O+n+'.jpg',quality=min(q,82 if 'normal' in n else 88),subsampling=2)
def normal(h,k):   # height in pixels -> OpenGL normal map, wraps
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*k;n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);return (n*.5+.5)*255
def mixn(a,b):   # add two normal maps
    a=a/127.5-1;b=b/127.5-1;n=np.stack([a[...,0]+b[...,0],a[...,1]+b[...,1],a[...,2]*b[...,2]],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);return (n*.5+.5)*255
def ph(i,res='2k'):f=polyhaven.texture(i,res);return {k:np.asarray(Image.open(v).convert('RGB'),np.float32) for k,v in f.items()}
def save(n,c,h=None,k=1,nor=None,rough=None,q=90):
    jpg(n+'_color',c if c.ndim==3 else np.repeat(c[...,None],3,2),q)
    if h is not None:nor=normal(h,k) if nor is None else mixn(normal(h,k),nor)
    if nor is not None:jpg(n+'_normal',nor,q)
    if rough is not None:jpg(n+'_rough',np.repeat(np.clip(rough,0,1)[...,None]*255,3,2),q)
def tone(c,target,sat=.5,con=1.):   # move a scan to a target colour, keep its detail
    m=c.mean((0,1));l=c.mean(2,keepdims=True)/m.mean();d=c/m;d=l*(1-sat)+d*sat;d=1+(d-1)*con;return d*hexc(target)
def neutral(c,con=1.):l=c.mean(2);l=l/l.mean();return np.clip(1+(l-1)*con,.2,1.35)*236   # white cloth that takes the material colour
rz=lambda a,w,h:np.asarray(Image.fromarray(np.clip(a,0,255).astype(np.uint8)).resize((w,h),Image.LANCZOS),np.float32)
# ---- wood
w=ph('walnut_veneer');wc=tone(np.rot90(w['diff']),'#7E6249',.7,1.25);wn=np.rot90(w['nor']).copy();wn=wn[...,[1,0,2]];wn[...,0]=255-wn[...,0];wr=np.rot90(w['rough'])[...,0]/255
save('walnut',rz(wc,2048,1024),nor=rz(wn,2048,1024),rough=.36+.2*(rz(np.repeat(wr[...,None],3,2),2048,1024)[...,0]/255 if wr.max()>2 else np.asarray(Image.fromarray((wr*255).astype(np.uint8)).resize((2048,1024)),np.float32)/255))
W,H=3072,3264;cw=W//4;pitch=H/12;y,x=np.mgrid[0:H,0:W].astype(np.float32);col=(x//cw).astype(int);lx=x-col*cw;u=np.where(col%2==0,lx,cw-lx);yy=(y+u)%H;row=(yy//pitch).astype(int)%12;ac=(yy%pitch)/np.sqrt(2);al=u*np.sqrt(2)
rng=np.random.default_rng(9);t=rng.normal(0,1,(12,4))[row,col];q=rng.normal(0,1,(12,4))[row,col];ox=(rng.integers(0,2048,(12,4)))[row,col];oy=(rng.integers(0,2048,(12,4)))[row,col];sc=1.55
cr=[((ac*sc+oy)),((al*sc+ox))];out=np.stack([map_coordinates(wc[...,c],cr,order=1,mode='wrap') for c in range(3)],-1);rr=map_coordinates(wr,cr,order=1,mode='wrap')
out*=(1+.10*t)[...,None];out[...,0]*=1+.014*q;out[...,2]*=1-.022*q;pw=pitch/np.sqrt(2);e=np.minimum.reduce([ac,pw-ac,(lx+0)*1.0,(cw-lx)*1.0]);g=np.clip(e/3.2,0,1);out*=(.45+.55*g)[...,None];hh=np.clip(e/5,0,1)*2.2+.35*map_coordinates(wc.mean(2)/60,cr,order=1,mode='wrap')+.25*t
save('chevron',out,G(hh,.7),1.1,rough=.30+.10*rr+.25*(1-g)+.03*q*0+.02*noise(H,W,30,30,2))
# ---- stone and marble
def tiles(n,px,nx,ny,base,var,seed,gap,gc,rough,stack=True):
    h=w=px;y,x=np.mgrid[0:h,0:w];r=(y*ny//h);sh=0 if stack else (r%2)*(w//nx//2);k=((x+sh)*nx//w)%nx;t=np.random.default_rng(seed).normal(0,1,(ny,nx))[r,k];pl=ph('painted_plaster_wall')['diff'].mean(2);pl=pl/pl.mean();pl=np.roll(pl,seed*37,0)[:h,:w] if h<=2048 else pl
    a=noise(h,w,70,70,seed);b=noise(h,w,20,24,seed+1);c=noise(h,w,6,7,seed+2);v=np.exp(-(np.abs(np.sin(noise(h,w,90,60,seed+5)*2.1+b*.25))/.05)**2);im=hexc(base)*(1+var*t+.016*a+.012*b+.006*c+.5*(pl-1)-.035*v)[...,None];im[...,2]*=1+.008*a
    ex=np.minimum((x+sh)%(w//nx),w//nx-1-(x+sh)%(w//nx));ey=np.minimum(y%(h//ny),h//ny-1-y%(h//ny));e=np.minimum(ex,ey).astype(np.float32);m=np.clip((e-gap+1)/2,0,1);im=im*(gc+(1-gc)*m)[...,None];save(n,im,G(np.clip(e/(gap+2),0,1)*3+.12*t,.8),.9,rough=rough+.05*a*.5+.35*(1-m))
tiles('stone',2048,2,2,'#D9D2C8',.020,31,4,.70,.24);tiles('wallstone',2048,2,4,'#E9E3DA',.012,41,3,.76,.20)
n=2048;a=noise(n,n,120,120,61);b=noise(n,n,34,34,62);c=noise(n,n,11,11,63);d=noise(n,n,3,3,64);y,x=np.mgrid[0:n,0:n];f=np.abs(np.sin((x+y)/n*2*np.pi+a*.75+b*.17+c*.045));g=np.abs(np.sin((2*x-y)/n*2*np.pi+a*.8+b*.22+c*.05+3));fade=np.clip(.55+.55*noise(n,n,80,80,65),0,1.4)
v=(np.exp(-(f/.03)**2)*.62+np.exp(-(f/.17)**2)*.22)*fade+np.exp(-(g/.018)**2)*.3*np.clip(.4+.6*noise(n,n,70,70,66),0,1)+.05*np.clip(b,0,3)*.4;save('marble',hexc('#F2EFEA')*(1-v[...,None])+hexc('#96897C')*v[...,None]+(a*1.5+d*.5)[...,None],rough=.09+.03*b*.3)
# ---- cloth
for nm,i,cn,k in(('weave','rough_linen',1.5,1),('boucle','curly_teddy_natural',1.25,1),('velvet','velour_velvet',1.2,1),('towel','terry_cloth',1.3,1),('herring','poly_wool_herringbone',.8,1)):
    p=ph(i);save(nm,neutral(p['diff'],cn),nor=p['nor'],rough=np.clip(p['rough'][...,0]/255,.75,1),q=88)
n=2048;y,x=np.mgrid[0:n,0:n];k=8;ed=noise(n,n,2,2,90)*.004;a=np.abs((((x+y)/n*k)+ed)%1-.5);c=np.abs((((x-y)/n*k)-ed)%1-.5);l=np.exp(-((.5-a)/.02)**2)+np.exp(-((.5-c)/.02)**2);l=np.clip(l,0,1)*np.clip(.78+.25*noise(n,n,4,4,91),0,1);pl=noise(n,n,1.5,1.5,92);pb=noise(n,n,5,5,93)
im=hexc('#E3DACE')*(1-.62*l[...,None])+hexc('#8E8076')*.62*l[...,None];save('rug',im*(1+.05*pl+.045*pb+.02*noise(n,n,30,30,94))[...,None],pl*.9+pb*1.6+l*1.5,.8)
# ---- outside
p=ph('stone_tile_wall');save('ashlar',tone(p['diff'],'#77736C',.25,1.9),nor=p['nor'],rough=np.clip(p['rough'][...,0]/255*.9+.1,.4,1))
p=ph('white_sandstone_blocks_02');save('rubble',tone(p['diff'],'#A89C8A',.6,1.05),nor=p['nor'],rough=p['rough'][...,0]/255)
p=ph('marble_01');save('paving',tone(p['diff'],'#C4BAAD',.45,1.15),nor=p['nor'],rough=np.clip(p['rough'][...,0]/255*.5+.42,0,1))
p=ph('clean_asphalt');save('asphalt',tone(p['diff'],'#5F6062',.3,1.4),nor=p['nor'],rough=p['rough'][...,0]/255)
p=ph('leafy_grass');gc=tone(p['diff'],'#6C7B47',.45,.95);save('grass',gc,nor=p['nor'],rough=np.full(gc.shape[:2],.95))
p=ph('bark_brown_02');save('bark',tone(p['diff'],'#7A6A5A',.35,.9),nor=p['nor'],rough=p['rough'][...,0]/255,q=85)
st=ph('white_stucco');n=2048;sn=st['nor'][:n,:n];y=np.arange(n,dtype=np.float32)[:,None]*np.ones((1,n),np.float32);c=n/6;d=np.minimum(y%c,c-y%c);s=np.clip((d-5)/7,0,1);im=hexc('#E9E0D1')*(1+.012*noise(n,n,60,60,5)+.008*noise(n,n,4,4,6))[...,None]*(.62+.38*s)[...,None];save('groove',im,G(s*9,1.2),1,nor=sn,rough=np.full((n,n),.85))
save('plaster',np.full((1024,1024,3),255.)*(1+.006*noise(1024,1024,40,40,7)-.012)[...,None],nor=rz(st['nor'],1024,1024),rough=np.full((1024,1024),.8))
n=2048;y,x=np.mgrid[0:n,0:n].astype(np.float32);cw=n/8;ch=n/6;row=(y//ch).astype(int);col=(x//cw).astype(int);u=(x%cw)/cw;v=(y%ch)/ch;t=np.random.default_rng(8).normal(0,1,(6,8))[row,col];roll=np.sin(np.pi*np.clip(u/.62,0,1))*(u<.62)-(u>=.62)*.3*np.sin(np.pi*(u-.62)/.38);lip=np.clip(v/.05,0,1)
save('rooftile',hexc('#7A5C4C')*((.80+.18*roll)*(.55+.45*lip)*(1+.13*t+.05*noise(n,n,4,4,9)+.05*noise(n,n,40,40,10)))[...,None],G(roll*46+(1-v)*22+lip*0,1.5),.55,rough=np.full((n,n),.8))
n=1024;a=np.tanh(noise(n,n,13,13,301)*1.3);b=noise(n,n,4,4,302);c=noise(n,n,60,60,303);save('foliage',np.clip(.72+.17*a+.12*b+.05*c,.25,1)*255,a*4+b*2,1,rough=np.full((n,n),.8))
# ---- four abstract pictures in the moodboard colours
SS=2;aw,ah=512*SS,660*SS;sheet=Image.new('RGB',(aw*4,ah));C=dict(b='#E4D4C7',w='#ECE8E3',c='#DFD9C6',n='#82694F',t='#988A81',d='#4a3930',o='#A8784f')
def pic(k):
    im=Image.new('RGB',(aw,ah),C['w']);d=ImageDraw.Draw(im);U=lambda *a:[v*SS for v in a]
    if k==0:d.pieslice(U(96,150,416,470),180,360,fill=C['b']);d.rectangle(U(96,310,416,560),fill=C['b']);d.pieslice(U(156,250,356,450),180,360,fill=C['n']);d.rectangle(U(156,350,356,560),fill=C['n']);d.ellipse(U(330,70,430,170),fill=C['t'])
    if k==1:
        for i,c in enumerate('tbnc'):d.pieslice(U(60+i*44,110+i*70,452-i*44,502-i*0),180,360,fill=C[c])
        d.line(U(40,500,472,500),fill=C['d'],width=4*SS)
    if k==2:d.ellipse(U(110,120,360,370),fill=C['c']);d.ellipse(U(210,260,430,480),fill=C['b']);d.arc(U(80,200,330,540),200,60,fill=C['d'],width=5*SS);d.ellipse(U(150,430,230,510),fill=C['n'])
    if k==3:d.rectangle(U(0,400,512,660),fill=C['c']);d.polygon(U(0,430,170,300,330,410,512,330,512,520,0,540),fill=C['t']);d.polygon(U(0,520,220,430,512,500,512,660,0,660),fill=C['n']);d.ellipse(U(300,120,410,230),fill=C['b'])
    a=np.asarray(im).astype(np.float32);return Image.fromarray(np.clip(a*(1+.02*noise(ah,aw,1.2,1.2,k+300)+.018*noise(ah,aw,5,5,k+200)+.02*noise(ah,aw,60,60,k+100))[...,None],0,255).astype(np.uint8))
for k in range(4):sheet.paste(pic(k),(k*aw,0))
save('art',np.asarray(sheet,np.float32),q=92)
