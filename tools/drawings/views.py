"""Straight views of the 3D model for the drawings: hidden lines removed, soft color and 45 degree shadows.
   Everything comes from the same model files the browser page and the Blender file are built from (model/, plans/plan_9.json)."""
import warnings;warnings.filterwarnings('ignore')
import numpy as np,json,os,sys,ctypes,subprocess,cv2,hashlib
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));OUT=ROOT+'/out/drawings/';os.makedirs(OUT,exist_ok=True)
SO=OUT+'hidden.so'
if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(HERE+'/hidden.c'):subprocess.check_call(['cc','-O3','-march=native','-ffast-math','-shared','-fPIC','-o',SO,HERE+'/hidden.c','-lm'])
L=ctypes.CDLL(SO);F=ctypes.c_float;I=ctypes.c_int;N=ctypes.c_long;P=ctypes.c_void_p
L.fill.argtypes=[P,N,P,F,F,F,I,I,F,P,P,P];L.visible.argtypes=[P,N,F,F,F,I,I,F,P,F,P,P,N];L.visible.restype=N;L.shadow.argtypes=[P,N,F,F,F,I,I,F,P,P]
ptr=lambda a:a.ctypes.data_as(P)
SRC=OUT+'model/';J=json.load(open(SRC+'scene.json'));V=np.fromfile(SRC+'v.bin',np.float32).reshape(-1,10);IX=np.fromfile(SRC+'i.bin',np.uint32).reshape(-1,3);TM=np.fromfile(SRC+'tm.bin',np.uint8);TG=np.fromfile(SRC+'tg.bin',np.uint8)
XYZ=np.stack([V[:,0],-V[:,2],V[:,1]],1)/.0254;NRM=np.stack([V[:,3],-V[:,5],V[:,4]],1);UV=V[:,6:8]
for d,g in(('doorL',5),('doorR',6)):pass
MN=[m['n'] for m in J['mats']];MI={n:i for i,n in enumerate(MN)};G=J['groups']
# front door leaves are stored at their hinge: put them in place, closed
part=np.zeros(len(IX),np.int32)
for k,p in enumerate(J['parts']):part[p['i0']//3:(p['i0']+p['ni'])//3]=k
for d in('doorL','doorR'):
    q=J['pivots'][d];a=np.radians(q['closed']);o=np.array([q['p'][0],-q['p'][2],q['p'][1]])/.0254;vs=np.unique(IX[TG==G.index(d)]);c,s=np.cos(a),np.sin(a);R=np.array([[c,-s,0],[s,c,0],[0,0,1]]);XYZ[vs]=XYZ[vs]@R.T+o;NRM[vs]=NRM[vs]@R.T
SOFT={'leaf','olive','palm','agave','hedge','soil','pot','twig','bark','a_fern','a_fern_b','spot','glow','flame','lampwarm','globe','cap','rug','curtain','linen','throw','blushfab','brownfab','taupefab','velvet','boucle','sofa','towel','cloth1','cloth2','cloth3','art','book1','book2','book3','fruit','box','grass','ceramic','shade','plaster'}|{'a_plant_tall_0','a_plant_tall_1','a_plant_leafy_0','a_plant_leafy_1','a_bowl','a_succulent','a_pot_a','a_jug','a_brass_b','a_carton','a_basket','a_basket_lid','a_vase_tall','a_vase_wide','a_bust'}
COL=dict(cast='#F3ECDF',groove='#F1EADC',ashlar='#A8A49D',rubble='#CBC1B1',rooftile='#B0907E',paving='#ECE8E0',solar='#54729B',glass='#C4D3DB',black='#4A4B4D',bronze='#6B5546',step='#CFC5B6',iron='#4A4746',white='#F6F4F0',dark='#3A3532',brass='#C9A96A',steel='#B9BEC2',tank='#F4F4F2',paint='#F2EFEA',ceiling='#F7F5F1',trim='#F5F2ED',blush='#EFE4DA',cream='#EDE9DB',wallstone='#E3DFD8',stone='#DEDAD2',chevron='#C8AE92',walnut='#B08E70',marble='#F0EEEA',cabinet='#E6E1D4',doorwood='#A5846D',oak='#C7AC8B',darkwood='#8B7363',screen='#555',mirror='#D5DEE2',ribbed='#D5DEE2')
hexc=lambda h:np.array([int(h.lstrip('#')[i:i+2] if len(h)==7 else h[1+i//2]*2,16) for i in(0,2,4)],np.float32)
TEXT={n:cv2.imread(ROOT+f'/assets/tex/{n}_color.jpg',0) for n in('groove','ashlar','rubble','rooftile') if os.path.exists(ROOT+f'/assets/tex/{n}_color.jpg')}
VIEWS=dict(front=lambda p:(p[:,0],p[:,2],p[:,1]),back=lambda p:(-p[:,0],p[:,2],-p[:,1]),left=lambda p:(-p[:,1],p[:,2],p[:,0]),right=lambda p:(p[:,1],p[:,2],-p[:,0]),top=lambda p:(p[:,0],p[:,1],-p[:,2]))
def view(name,side,u0,u1,v0,v1,near=-1e8,r=8,keep=None,drop=SOFT,angle=32,shadow=True,groups=('gf','ff','roof','doorL','doorR','hang'),bias=.35):
    """near: cut plane as a distance along the view (for sections). Returns a color picture and visible lines with their material"""
    key=OUT+name;gi=[G.index(g) for g in groups];bad=np.array([m in drop for m in MN]);sel=np.isin(TG,gi)&~bad[TM]
    if keep is not None:sel&=keep(XYZ[IX].mean(1),TM)
    T=IX[sel];M=TM[sel].astype(np.int32);u,v,d=VIEWS[side](XYZ);C=np.stack([u,v,d],1).astype(np.float32)
    if near>-1e7:
        q=C[T][:,:,2].max(1)>near;T=T[q];M=M[q]
    W,H=int((u1-u0)*r),int((v1-v0)*r);tri=np.ascontiguousarray(C[T].reshape(-1,9));Z=np.empty((H,W),np.float32);MB=np.empty((H,W),np.int32);TB=np.empty((H,W),np.int32)
    L.fill(ptr(tri),len(T),ptr(M),u0,v0,r,W,H,near if near>-1e7 else -1e8,ptr(Z),ptr(MB),ptr(TB))
    # ---- color
    lut=np.stack([hexc(COL.get(m['n'],m['c'] if len(m['c'])==7 else '#dddddd')) for m in J['mats']]);hit=MB>=0;img=np.full((H,W,3),255,np.float32);img[hit]=lut[MB[hit]]
    p=C[T];n_=n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;n*=np.where(n[:,2:]>0,-1,1);lam=np.clip(n@np.array([-1,1,-1])/1.732,0,1);lam=.80+.20*lam/ .577;lam=np.clip(lam,.8,1.12)
    img[hit]*=lam[TB[hit]][:,None]
    for k,t in TEXT.items():   # stone joints, plaster grooves and roof tiles, from the model's own textures
        q=np.where(MB==MI[k])
        if not len(q[0]):continue
        t=cv2.resize(t,(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32);t=cv2.GaussianBlur(t,(0,0),1.2)/(cv2.GaussianBlur(t,(0,0),40,borderType=cv2.BORDER_WRAP) if False else cv2.blur(t,(171,171),borderType=cv2.BORDER_REFLECT));ti=TB[q];a,b,c=p[ti,0],p[ti,1],p[ti,2];pu=u0+(q[1]+.5)/r;pv=v0+(q[0]+.5)/r
        A=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]);w0=((b[:,0]-pu)*(c[:,1]-pv)-(c[:,0]-pu)*(b[:,1]-pv))/A;w1=((c[:,0]-pu)*(a[:,1]-pv)-(a[:,0]-pu)*(c[:,1]-pv))/A;uv=UV[T[ti]];s=uv[:,0]*w0[:,None]+uv[:,1]*w1[:,None]+uv[:,2]*(1-w0-w1)[:,None];s=np.nan_to_num(s,nan=0,posinf=0,neginf=0)
        x=(np.mod(s[:,0],1)*1023).astype(int);y=(np.mod(1-s[:,1],1)*1023).astype(int);f=np.clip(1+(t[y,x]-1)*dict(groove=.55,ashlar=.75,rubble=.6,rooftile=.42)[k],.55,1.25);img[q]*=f[:,None]
    if shadow:
        S=np.zeros((H,W),np.uint8);L.shadow(ptr(tri),len(T),u0,v0,r,W,H,near if near>-1e7 else float(Z[hit].min())-5,ptr(Z),ptr(S));s=cv2.GaussianBlur(S,(0,0),1.2).astype(np.float32)[...,None]/255*hit[...,None];img*=1-s*np.array([.21,.185,.145],np.float32)
    # thin edges in the picture itself, also where two parts meet without a shared edge
    nb=np.zeros((H,W,3),np.float32);nb[hit]=n[TB[hit]];zf=np.where(hit,Z,1e4);ed=np.zeros((H,W),bool)
    for ax in(0,1):
        a=[slice(None)]*2;b=[slice(None)]*2;a[ax]=slice(0,-1);b[ax]=slice(1,None);a,b=tuple(a),tuple(b);dn=(nb[a]*nb[b]).sum(-1);g=nb[b][...,ax];sl=np.where(np.abs(nb[b][...,2])>.05,np.abs(g/np.where(np.abs(nb[b][...,2])>.05,nb[b][...,2],1)),20)/r
        q=((dn<.87)|(np.abs(zf[a]-zf[b])>.35+2.2*sl))&(hit[a]|hit[b]);ed[a]|=q
    img=np.where(ed[...,None],img*.52,img)
    img=np.clip(img,0,255).astype(np.uint8)[::-1]
    # ---- lines: welded edges where the surface turns, ends or folds away from the eye
    _,inv=np.unique(np.round(XYZ[T.ravel()]*100).astype(np.int64)@np.array([1,1<<21,1<<42],dtype=np.int64),return_inverse=True);w=inv.reshape(-1,3);uq=np.zeros((inv.max()+1,3),np.float32);uq[inv]=C[T.ravel()]
    ok=(w[:,0]!=w[:,1])&(w[:,1]!=w[:,2])&(w[:,0]!=w[:,2]);w=w[ok];fn=np.cross(uq[w[:,1]]-uq[w[:,0]],uq[w[:,2]]-uq[w[:,0]]);ln=np.linalg.norm(fn,axis=1);ok2=ln>1e-6;w=w[ok2];fn=fn[ok2]/ln[ok2][:,None];fm=M[ok][ok2]
    e=np.concatenate([w[:,[0,1]],w[:,[1,2]],w[:,[2,0]]]);fi=np.tile(np.arange(len(w)),3);e.sort(1);k=e[:,0].astype(np.int64)*(len(uq)+1)+e[:,1];o=np.argsort(k,kind='stable');k=k[o];e=e[o];fi=fi[o];st=np.r_[0,np.flatnonzero(np.diff(k))+1];cnt=np.diff(np.r_[st,len(k)])
    a=fi[st];b=fi[np.minimum(st+1,len(fi)-1)];two=cnt==2;dot=(fn[a]*fn[b]).sum(1);sil=two&(np.sign(fn[a][:,2])!=np.sign(fn[b][:,2]))&(np.abs(fn[a][:,2])>1e-3)&(np.abs(fn[b][:,2])>1e-3);crease=two&(dot<np.cos(np.radians(angle)));lone=cnt==1;par=np.minimum.reduceat(np.abs((fn[fi]*fn[np.repeat(fi[st],cnt)]).sum(1)),st)>.995;pick=sil|crease|lone|((cnt>2)&~par)
    E=e[st][pick];em=fm[a][pick];es=sil[pick];seg=np.concatenate([uq[E[:,0]],uq[E[:,1]]],1).astype(np.float32)
    if near>-1e7:   # cut lines at the plane
        z0,z1=seg[:,2],seg[:,5];q=(z0>=near)|(z1>=near);seg=seg[q];em=em[q];es=es[q];z0,z1=seg[:,2].copy(),seg[:,5].copy();t=np.clip((near-z0)/np.where(np.abs(z1-z0)<1e-6,1,z1-z0),0,1);A0=seg[:,:3].copy();A1=seg[:,3:].copy();s0=(z0<near);s1=(z1<near);seg[s0,:3]=(A0+(A1-A0)*t[:,None])[s0];seg[s1,3:]=(A0+(A1-A0)*t[:,None])[s1]
    seg=np.ascontiguousarray(seg);cap=len(seg)*6+10;out=np.empty((cap,4),np.float32);idx=np.empty(cap,np.int32);nvis=L.visible(ptr(seg),len(seg),u0,v0,r,W,H,near if near>-1e7 else -1e8,ptr(Z),bias,ptr(out),ptr(idx),cap);out=out[:nvis];lm=em[idx[:nvis]];ls=es[idx[:nvis]]
    # drop seams: lines with the same surface on both sides (a wall drawn in several pieces around its windows)
    d=out[:,2:]-out[:,:2];ll=np.hypot(*d.T);nx,ny=-d[:,1]/(ll+1e-9),d[:,0]/(ll+1e-9);same=~ls;jump=np.zeros(len(out),np.float32)
    for t in(.12,.3,.5,.7,.88):
        x=out[:,0]+d[:,0]*t;y=out[:,1]+d[:,1]*t;g=[]
        for sg in(-1,1):
            X=np.clip(((x+nx*sg*.42-u0)*r).astype(int),0,W-1);Y=np.clip(((y+ny*sg*.42-v0)*r).astype(int),0,H-1);g.append((Z[Y,X],TB[Y,X],MB[Y,X]))
        (za,ta,ma),(zb,tb,mb)=g;fl=(ta>=0)&(tb>=0);jump=np.maximum(jump,np.abs(np.where(ta>=0,za,2e3)-np.where(tb>=0,zb,2e3))*(abs(t-.5)<.25));na=n_[ta];nb_=n_[tb];sl=(na[:,0]*nx+na[:,1]*ny)/np.where(np.abs(na[:,2])<.02,.02,na[:,2])*.84;same&=fl&(ma==mb)&((na*nb_).sum(1)>.995)&((np.abs(za-zb-sl)<.12)|(np.abs(za-zb+sl)<.12))
    out=out[~same];lm=lm[~same];wt=np.digitize(jump[~same],[5,900])
    # ---- join pieces that lie on one line, drop copies
    q=out.copy();sw=(q[:,0]>q[:,2]+1e-4)|((np.abs(q[:,0]-q[:,2])<=1e-4)&(q[:,1]>q[:,3]));q[sw]=q[sw][:,[2,3,0,1]];d=q[:,2:]-q[:,:2];ll=np.hypot(*d.T);d/=ll[:,None]+1e-9;off=q[:,0]*-d[:,1]+q[:,1]*d[:,0];ang=np.round(np.arctan2(d[:,1],d[:,0])*400).astype(int);kk=np.stack([lm.astype(np.int64)*4+wt,ang,np.round(off*25).astype(int)],1);t0=(q[:,:2]*d).sum(1);t1=t0+ll
    o=np.lexsort((t0,kk[:,2],kk[:,1],kk[:,0]));res=[];rm=[];cur=None
    for i in o:
        k=tuple(kk[i])
        if cur and cur[0]==k and t0[i]<=cur[2]+.07:
            if t1[i]>cur[2]:cur[2]=t1[i];cur[4]=q[i,2:]
        else:
            if cur:res.append([*cur[3],*cur[4]]);rm.append(k0[0])
            cur=[k,t0[i],t1[i],q[i,:2].copy(),q[i,2:].copy()];k0=k
    if cur:res.append([*cur[3],*cur[4]]);rm.append(k0[0])
    res=np.array(res,np.float32);rm=np.array(rm);wt=rm%4;rm=rm//4;print(name,'px',W,H,'tris',len(T),'edges',len(seg),'pieces',nvis,'lines',len(res),flush=True)
    q=(np.maximum(res[:,0],res[:,2])>u0)&(np.minimum(res[:,0],res[:,2])<u1)&(np.maximum(res[:,1],res[:,3])>v0)&(np.minimum(res[:,1],res[:,3])<v1);res,rm,wt=res[q],rm[q],wt[q]
    cv2.imwrite(key+'.jpg',img[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,90]);np.savez(key+'.npz',seg=res,mat=rm,weight=wt,box=np.array([u0,u1,v0,v1]));return img,res,rm
SECT={'A':('north',256),'B':('east',215),'C':('north',400),'D':('east',370)}   # cut A and C: along x, looking north. B and D: along y, looking east
VIEWS['north']=lambda p:(p[:,1],p[:,2],-p[:,0]);VIEWS['east']=lambda p:(p[:,0],p[:,2],p[:,1])
HI=dict(edge=('north',-400),balc=('north',-400),eave=('north',-400),stair=('east',215))   # close views for the details
for n,(sd,nr) in dict(oD1=('front',-1),oD4=('back',-453.2),oSD1=('front',-7),oSD2=('back',-460.5),oW1=('front',-4),oW2=('left',-4),oW3=('back',-457),oV1=('left',-4),oW4=('left',88)).items():HI[n]=(sd,nr)
BOX=dict(edge=(430,528,228,303),balc=(448,512,98,172),eave=(-98,112,232,372),stair=(88,290,-8,262),oD1=(203,277,-3,117),oD4=(-344,-295,-3,90),oSD1=(46,152,123,232),oSD2=(-112,-26,123,232),oW1=(43,155,28,104),oW2=(-416,-328,28,104),oW3=(-273,-207,28,104),oV1=(-285,-243,58,104),oW4=(-287,-241,274,346),top=(-90,570,-100,520),front=(-90,570,-34,452),back=(-570,90,-34,452),left=(-545,126,-34,452),right=(-126,545,-34,452),A=(-126,545,-34,452),C=(-126,545,-34,452),B=(-90,570,-34,452),D=(-90,570,-34,452))
P10=J['plan'].startswith('Plan 10')
if P10:   # higher rooms, two different staircases, Roof 5
    SECT=dict(A=('north',256),B=('east',218),C=('north',400),D=('east',370));HI=dict(edge=('north',-400),balc=('north',-400),stair=('east',218),top=('north',-256))
    for n,(sd,nr) in dict(oD1=('front',-3),oD4=('back',-453.2),oD5=('back',-300.2),oSD1=('front',-7),oSD2=('back',-460.5),oW1=('front',-4),oW2=('left',-4),oW3=('back',-457),oV1=('left',-4),oW4=('left',54)).items():HI[n]=(sd,nr)
    HI['roomtop']=HI.pop('top');Z0,Z1=-34,460
    BOX=dict(edge=(430,528,270,345),balc=(448,528,116,192),stair=(0,300,-8,302),roomtop=(64,216,366,452),oD1=(203,277,-3,137),oD4=(-344,-295,-3,102),oD5=(-360,-228,291,386),oSD1=(46,152,143,257),oSD2=(-112,-26,143,257),oW1=(43,155,29,110),oW2=(-416,-328,29,110),oW3=(-273,-207,29,110),oV1=(-285,-243,67,110),oW4=(-262,-224,326,371),
        top=(-90,570,-100,520),front=(-90,570,Z0,Z1),back=(-570,90,Z0,Z1),left=(-545,126,Z0,Z1),right=(-126,545,Z0,Z1),A=(-126,545,Z0,Z1),C=(-126,545,Z0,Z1),B=(-90,570,Z0,Z1),D=(-90,570,Z0,Z1))
def make(which):
    for n in which:
        u0,u1,v0,v1=BOX[n]
        if n in SECT:
            side,at=SECT[n];view(n,side,u0,u1,v0,v1,near=(-at if side=='north' else at),shadow=False,groups=('gf','ff','roof','doorL','doorR'))
        elif n=='top':view(n,n,u0,u1,v0,v1,groups=('roof',))
        elif n in HI:side,near=HI[n];view(n,side,u0,u1,v0,v1,near=near,r=26 if (u1-u0)*(v1-v0)<2e4 else 11,shadow=False)
        else:view(n,n,u0,u1,v0,v1)
if __name__=='__main__':make(sys.argv[1:] or list(BOX))
