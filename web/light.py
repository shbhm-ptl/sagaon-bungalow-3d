import numpy as np,ctypes as C,json,math
from PIL import Image
import os,subprocess;D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';_so=D+'out/bake.so'
if not os.path.exists(_so) or os.path.getmtime(_so)<os.path.getmtime(D+'web/bake.c'):subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC',D+'web/bake.c','-o',_so,'-lembree4','-lm'],check=True)
L=C.CDLL(_so)
class Mat(C.Structure):_fields_=[('c',C.c_float*3),('rough',C.c_float),('metal',C.c_float),('a',C.c_float),('emit',C.c_float),('tw',C.c_float),('th',C.c_float),('tex',C.c_int),('kind',C.c_int),('ds',C.c_int),('avg',C.c_float*3)]
class Lt(C.Structure):_fields_=[('p',C.c_float*3),('r',C.c_float),('c',C.c_float*3),('g',C.c_int),('s',C.c_int)]
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
hexl=lambda h:lin(np.array([int(h[i:i+2],16) for i in(1,3,5)])/255.)
P=lambda a,t=C.c_float:a.ctypes.data_as(C.POINTER(t))
F=lambda a:np.ascontiguousarray(a,dtype=np.float32)
texfile=lambda t:D+(f'assets/web/{t[2:]}.png' if t.startswith('a_') else f'assets/tex/{t}_color.jpg')
def small(i,n=1024):
    if i.mode=='RGBA':b=Image.new('RGB',i.size,tuple(int(v) for v in np.asarray(i)[np.asarray(i)[...,3]>128][:,:3].mean(0)));b.paste(i,mask=i.split()[3]);i=b
    i=i.convert('RGB');k=n/max(i.size);return i.resize((round(i.width*k),round(i.height*k)),Image.LANCZOS) if k<1 else i
class Scene:
    def __init__(s):
        s.j=j=json.load(open(D+'out/scene.json'));s.V=np.fromfile(D+'out/v.bin',np.float32);s.I=np.fromfile(D+'out/i.bin',np.uint32);s.TM=np.fromfile(D+'out/tm.bin',np.uint8);s.TG=np.fromfile(D+'out/tg.bin',np.uint8)
        s.V=np.concatenate([s.V,np.zeros(8,np.float32)]);s.tex=[np.array(small(Image.open(texfile(t)))) for t in j['tex']];avg=[lin(t/255.).mean((0,1)) for t in s.tex]
        s.M=(Mat*len(j['mats']))()
        for k,m in enumerate(j['mats']):
            q=s.M[k];c=hexl(m['c']);q.c[:]=c;q.rough=m.get('rough',.8);q.metal=m.get('metal',0);q.a=m.get('a',0);q.emit=m.get('emit',0);t=m.get('tile',[1,1]);q.tw=m.get('lod',t[0])*.0254;q.th=t[1]*.0254;q.tex=j['tex'].index(m['tex']) if 'tex' in m else -1;q.kind={'glass':1,'ribbed':2,'mirror':3,'cap':4}.get(m.get('kind'),0);q.ds=1 if m['n'].startswith('a_') else m.get('ds',0);a=c*(avg[q.tex] if q.tex>=0 else 1);a=a*.35+a.mean()*.65 if m['n'] in('grass','hedge','leaf','wood') else a;q.avg[:]=a
        s.LT=(Lt*len(j['lights']))()
        for k,l in enumerate(j['lights']):q=s.LT[k];q.p[:]=l['p'];q.r=l['r'];q.c[:]=l['c'];q.g=l['g'];q.s=l['s']
        s.g=j['groups'];AW,AH=j['atlas'];L.init(P(s.V),j['nv'],P(s.I,C.c_uint),j['nt'],P(s.TM,C.c_ubyte),P(s.TG,C.c_ubyte),len(s.g),s.M,AW,AH,s.LT,len(j['lights']))
        for t in s.tex:L.add_tex(P(t,C.c_ubyte),t.shape[1],t.shape[0])
        L.light_atlas.restype=C.POINTER(C.c_float);L.light_verts.restype=C.POINTER(C.c_float);L.probe.restype=C.c_float
        L.set_fmin.argtypes=[C.c_float];L.set_jit.argtypes=[C.c_float];L.adf.restype=C.c_float;L.set_env.argtypes=[C.c_float]*5;L.set_env(.50,.62,.72,4.4,2.7);L.set_bg.argtypes=[C.c_float]   # sun: south-west, about 35 degrees up
        s.state(0)
    def rotxf(s,k,ang):
        p=s.j['pivots'][k]['p'];a=math.radians(ang);c,n=math.cos(a),math.sin(a);return [c,0,n,p[0],0,1,0,p[1],-n,0,c,p[2]]   # turn about the vertical axis
    def state(s,b,door=1.,ff=None,roof=None):   # b=0 finished house, b=1 floors side by side with the roof off
        X=[];on=[]
        for g in s.g:
            t=[0,0,0];v=1
            if g in('ff','hang') and ff is not None:t=ff
            elif g=='ff' and b:t=APART
            if g=='roof':v=0 if b or roof is None and b else 1;t=roof if roof is not None else t;v=1 if roof is not None else (0 if b else 1)
            if g=='hang' and b:v=0
            X.append(s.rotxf(g,s.j['pivots'][g]['closed']+(s.j['pivots'][g]['open']-s.j['pivots'][g]['closed'])*door) if g.startswith('door') else [1,0,0,t[0],0,1,0,t[1],0,0,1,t[2]]);on.append(v)
        s.X=F(X);s.on=np.array(on,np.int32);L.set_xf(P(s.X),P(s.on,C.c_int))
    def bake(s,b,rays,nsun=20):
        s.state(b);R=[];Q=[]
        for c in s.j['charts']:Q.append(c['o']+c['u']+c['v']+c['n']+[c['res'],c['rot'],c['ax'],c['ay'],c['aw'],c['ah'],c['g'],len(R),len(c['rects'])]);R+=c['rects']
        q=F(Q);r=F(R);n=np.array(rays,np.int32);L.bake(b,P(q),len(Q),P(r),len(rays),P(n,C.c_int),nsun)
        AW,AH=s.j['atlas'];np.save(D+f'out/lm{b}.npy',np.ctypeslib.as_array(L.light_atlas(b),(AH*AW*3,)).astype(np.float32));np.save(D+f'out/lv{b}.npy',np.ctypeslib.as_array(L.light_verts(b),(s.j['nv']*3,)).astype(np.float32))
    def load(s):
        AW,AH=s.j['atlas']
        for b in(0,1):
            try:np.ctypeslib.as_array(L.light_atlas(b),(AH*AW*3,))[:]=np.load(D+f'out/lm{b}.npy');np.ctypeslib.as_array(L.light_verts(b),(s.j['nv']*3,))[:]=np.load(D+f'out/lv{b}.npy')
            except (FileNotFoundError,ValueError):print('no bake',b)
    def shot(s,eye,tgt,fov,w,h,spp=4,ex=1.,mix=0.,dim=.42,cap=.4,inside=1,haze=1.,up=(0,1,0),mask=None,mb=None,seed=0):
        c=F([*eye,*tgt,*up,fov]);o=np.zeros((h,w,3),np.uint8);m=F(mask) if mask is not None else None;b=F(mb) if mb is not None else None
        L.render(P(c),w,h,spp,C.c_float(ex),C.c_float(mix),C.c_float(dim),C.c_float(cap),inside,C.c_float(haze),seed,P(o,C.c_ubyte),P(m) if m is not None else None,m.shape[1] if m is not None else 0,m.shape[0] if m is not None else 0,P(b) if b is not None else None);return o
APART=json.load(open(D+'out/scene.json')).get('apart') or [600*.0254,-130*.0254,0.]
pt=lambda x,y,z:(x*.0254,z*.0254,-y*.0254)   # plan inches -> metres
