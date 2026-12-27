"""The 2-minute camera walk through Plan A. Pure numbers, no Blender needed: walk.frames() gives, for every frame,
the eye, the point looked at (plan inches), the lens angle, the brightness and how far the front doors are open."""
import math
FPS=24;E=62;FF=126;TF=252
def ease(x):x=min(1,max(0,x));return x*x*x*(x*(6*x-15)+10)
def soft(x):x=min(1,max(0,x));return x*x*(3-2*x)
# One shot = seconds, lens angle, brightness, list of (eye x,y,z, look x,y,z) points the camera glides through. Heights are above that floor.
# Every shot starts with a plain cut, except the ones named in CONT, which carry straight on from the shot before.
O=lambda *p:[(a,b,c,d,e,f) for a,b,c,d,e,f in p]
SHOTS=[
 dict(n='Outside, along the front',s=5.5,fov=44,ev=-.1,p=O((1010,-700,70,262,60,135),(760,-740,58,250,40,125),(480,-640,48,242,20,110))),
 dict(n='To the front door',s=7.5,fov=(44,60),ev=(-.1,-.1,1.2),door=(.30,.72),p=O((240,-520,40,240,0,95),(240,-250,34,240,0,78),(240,-108,36,240,40,64),(240,-60,60,240,80,60))),
 dict(n='Living room',s=11.5,fov=(60,70),ev=(1.2,1.65,1.8,1.85),door=1,p=O((240,-60,60,240,80,60),(241,6,62,236,110,58),(246,52,62,190,110,54),(252,104,62,110,96,48),(256,150,62,80,80,46),(252,186,62,60,96,46),(246,190,62,112,190,56))),
 dict(n='Kitchen and dining',s=10,fov=70,ev=1.85,p=O((252,196,62,256,330,54),(256,250,62,262,400,48),(258,300,62,262,420,42),(268,322,62,330,420,42),(300,328,62,420,420,44),(334,330,62,440,400,46),(338,362,62,455,398,46))),
 dict(n='Bedroom 1',s=5,fov=72,ev=1.85,p=O((168,322,62,46,392,38),(160,334,62,44,376,38),(150,344,62,40,352,38))),
 dict(n='Bedroom 2',s=4.5,fov=72,ev=1.75,p=O((318,142,62,440,96,42),(332,128,62,460,76,40),(344,106,62,462,60,42))),
 dict(n='Up the stairs',s=4,fov=74,ev=(1.9,2.05),p=O((272,203,62,150,232,44),(246,214,62,124,234,66),(222,222,66,112,238,92),(186,222,91,108,244,114))),
 dict(n='Second half of the stairs',s=5.5,fov=74,ev=(2.0,1.85),p=O((133,268,126,226,262,158),(152,270,134,240,262,172),(190,270,162,282,258,186),(222,270,187,288,246,184),(250,262,188,272,226,184))),
 dict(n='Upper hall to the new bedroom',s=12.5,fov=(72,72),ev=(1.85,1.7),p=O((250,262,188,272,226,184),(254,232,188,240,170,180),(250,196,188,180,166,178),(226,177,188,110,140,172),(190,172,188,80,110,166),(164,160,188,44,92,164),(140,150,188,40,70,164),(122,150,188,90,16,170))),
 dict(n='Walk-in closet',s=5,fov=74,ev=(1.7,1.35),p=O((156,46,186,240,34,166),(184,40,186,268,24,164),(206,37,186,276,18,162))),
 dict(n='Bath',s=3.5,fov=78,ev=1.1,p=O((44,248,187,94,225,166),(50,247,187,95,226,166),(55,244,187,93,222,167))),
 dict(n='Front right bedroom and closet',s=9,fov=72,ev=(1.7,1.7,1.55),p=O((378,20,187,462,92,162),(364,22,187,440,120,164),(354,28,187,360,150,170),(348,38,187,284,122,170),(344,48,187,270,119,170))),
 dict(n='Back right bedroom',s=7,fov=74,ev=1.75,p=O((444,424,187,370,270,164),(428,410,187,360,290,166),(404,392,187,380,250,164),(384,380,187,440,250,166))),
 dict(n='Master toilet',s=3.5,fov=78,ev=1.1,p=O((303,364,187,214,420,160),(298,370,187,212,408,160))),
 dict(n='Pooja',s=3.5,fov=(66,56),ev=1.3,p=O((159,330,187,159,440,176),(159,352,186,159,440,174))),
 dict(n='Up to the roof',s=6,fov=74,ev=(1.9,1.7,1.2),p=O((134,268,251,220,266,290),(150,269,260,240,264,300),(190,270,288,276,252,318),(222,266,312,290,246,312),(240,252,314,300,246,310))),
 dict(n='Open roof',s=8,fov=68,ev=-.1,p=O((462,26,326,236,270,292),(464,70,326,242,300,292),(462,120,325,250,330,290),(456,160,324,250,350,290))),
 dict(n='The house from above',s=8.5,fov=(40,46,60),ev=-.1,p=O((1080,-560,560,262,200,170),(890,-730,440,262,170,160),(610,-780,280,256,110,158),(370,-745,110,250,40,158))),
]
CONT={'Living room','Upper hall to the new bedroom'}   # these carry on without a cut
def spline(P,u):   # centripetal Catmull-Rom through the points, u = 0..1 by distance
    D=[0]
    for a,b in zip(P,P[1:]):D.append(D[-1]+max(6,math.dist(a[:3],b[:3])+.35*math.dist(a[3:],b[3:]))**.5)
    return D
def cr(P,D,x):
    i=max(0,min(len(P)-2,next((k for k in range(len(D)-1) if x<=D[k+1]),len(P)-2)));e=lambda a,b:tuple(2*p-q for p,q in zip(a,b));p=[P[i-1] if i else e(P[0],P[1]),P[i],P[i+1],P[i+2] if i+2<len(P) else e(P[-1],P[-2])];h=lambda j:D[j] if 0<=j<len(D) else (D[0]-(D[1]-D[0]) if j<0 else D[-1]+(D[-1]-D[-2]));t=[h(i-1),h(i),h(i+1),h(i+2)]
    m=lambda A,B,a,b:tuple((b-x)/(b-a)*q+(x-a)/(b-a)*r for q,r in zip(A,B));a1=m(p[0],p[1],t[0],t[1]);a2=m(p[1],p[2],t[1],t[2]);a3=m(p[2],p[3],t[2],t[3]);b1=m(a1,a2,t[0],t[2]);b2=m(a2,a3,t[1],t[3]);return m(b1,b2,t[1],t[2])
def lerpv(v,x):
    if not isinstance(v,tuple):return v
    k=x*(len(v)-1);i=min(len(v)-2,int(k));return v[i]+(v[i+1]-v[i])*soft(k-i)
def frames():
    out=[];groups=[]
    for s in SHOTS:
        if s['n'] in CONT:groups[-1].append(s)
        else:groups.append([s])
    for g in groups:
        T=sum(s['s'] for s in g);n=round(T*FPS);tab=[]
        for s in g:   # path samples with their length, one table for shots that run together
            D=spline(s['p'],0)
            for k in range(400):
                x=D[-1]*k/399;tab.append((s,k/399,cr(s['p'],D,x)))
        L=[0]
        for a,b in zip(tab,tab[1:]):
            same=a[0] is b[0];d=(math.dist(a[2][:3],b[2][:3])+.30*math.dist(a[2][3:],b[2][3:])) if same else 0;L.append(L[-1]+d/1.0)
        # every shot keeps its own time; inside it the speed is even, with a gentle start and stop only at real cuts
        ends=[];q=0
        for j,s in enumerate(g):q+=400;ends.append((L[q-400],L[q-1]))
        tot=0;st=[]
        for s in g:st.append(tot);tot+=s['s']
        prof=[]
        for f in range(n):
            t=(f+.5)/FPS;j=max(k for k in range(len(g)) if st[k]<=t);s=g[j];x=(t-st[j])/s['s'];prof.append((j,x))
        # smooth speed: integrate a blurred speed curve
        v=[(ends[j][1]-ends[j][0])/(g[j]['s']*FPS) for j,_ in prof];R=int(.9*FPS);vs=[]
        for f in range(n):
            w=[v[min(n-1,max(0,f+k))] for k in range(-R,R+1)];b=sum(w)/len(w);e=1.0*FPS;b*=.35+.65*soft(f/e) if 1 else 1;b*=.35+.65*soft((n-1-f)/e);vs.append(b)
        k=L[-1]/sum(vs);pos=0;i=0
        for f in range(n):
            pos+=vs[f]*k*.5
            while i<len(L)-2 and L[i+1]<pos:i+=1
            a=(pos-L[i])/max(1e-9,L[i+1]-L[i]);a=min(1,max(0,a));A=tab[i];B=tab[i+1];p=tuple(p+(q-p)*a for p,q in zip(A[2],B[2]));s=A[0];x=A[1];door=s.get('door',0);door=door if not isinstance(door,tuple) else soft((x-door[0])/(door[1]-door[0]))
            out.append(dict(eye=p[:3],look=p[3:],fov=lerpv(s['fov'],x),ev=lerpv(s['ev'],x),door=door,shot=s['n'],t=len(out)/FPS,cut=f==0,left=n-f));pos+=vs[f]*k*.5
    return smooth(out)
def smooth(F):   # take the last corners off the turning, never across a cut
    a=0
    G=[dict(f) for f in F]
    while a<len(F):
        b=a+1
        while b<len(F) and not F[b]['cut']:b+=1
        for i in range(a,b):
          for q,R in(('eye',int(.45*FPS)),('look',int(1.0*FPS))):
            r=min(R,i-a,b-1-i);W=[math.cos(math.pi*k/(2*(r+1)))**2 for k in range(-r,r+1)];s=sum(W)
            G[i][q]=tuple(sum(w*F[i+k][q][c] for w,k in zip(W,range(-r,r+1)))/s for c in range(3))
        a=b
    return G
if __name__=='__main__':
    F=frames();print('frames',len(F),'seconds',round(len(F)/FPS,2))
    last=None
    for i,f in enumerate(F):
        if f['shot']!=last:last=f['shot'];print(f"{f['t']:6.1f}s  {last}")
    import itertools
    sp=[];tr=[]
    for a,b in zip(F,F[1:]):
        if b['cut']:continue
        sp.append((math.dist(a['eye'],b['eye'])*FPS,b['t'],b['shot']));u=[p-q for p,q in zip(a['look'],a['eye'])];v=[p-q for p,q in zip(b['look'],b['eye'])];c=sum(p*q for p,q in zip(u,v))/math.hypot(*u)/math.hypot(*v);tr.append((math.degrees(math.acos(min(1,c)))*FPS,b['t'],b['shot']))
    for n,l in(('fastest move in/s',sp),('fastest turn deg/s',tr)):
        d={}
        for v,t,s in l:d[s]=max(d.get(s,(0,0)),(round(v),round(t,1)))
        print(n,d)
