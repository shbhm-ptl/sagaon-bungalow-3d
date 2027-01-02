"""Draws Plans 13, 14 and 15: five A1 sheets and the pictures for the phone.
   python3 tools/drawings/sheets13.py   ->  plans/Plans_13_14_15.pdf and pictures in out/drawings/options13/"""
import sys,os,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import plans as PL,plans13 as Q,check13 as CK,plans8 as P8
P=PL.P;DATE='2 Jan 2027';T=PL.TINT;BA,PO,CL,KI,ST=T['bath'],T['pooja'],T['closet'],T['kitchen'],T['stairs'];LO=(.945,.93,.90);VE=(.955,.945,.925);STONE=(.80,.77,.70)
K=25.4/60
def sym(p,i):
    t=i['type'];c=p.c;h=i['w']/2;d=i['d']
    if t not in('table8','counter','sink','hob','tall','console0','desk','swing'):return P8.symbol(p,i)
    c.saveState();c.translate(i['x'],i['y']);c.rotate(i['rot']);c.setFillGray(1);c.setStrokeGray(0);p.lw(.22)
    if t=='table8':
        p.rect(-h,-d/2,h,d/2,2.5);p.lw(.11);n=max(2,round((i['w']-14)/25))
        for k in range(n):
            for s in(-1,1):p.circ((k-(n-1)/2)*25,s*11.5,5,0)
        p.circ(0,0,3,0)
    elif t=='counter':p.rect(-h,-d/2,h,d/2)
    elif t=='sink':p.lw(.11);p.rect(-h,1.5,h,d,2,0);p.rect(-h+2,3.5,h-2,d-2,2,0);p.circ(0,d*.55,1.1,0);p.line((0,1),(0,8))
    elif t=='hob':
        p.lw(.11);p.rect(-h,1,h,d+1,1,0)
        for x,y in((-7,6),(7,6),(-7,15),(7,15)):p.circ(x,y,3.4,0);p.circ(x,y,1.6,0)
    elif t=='tall':
        p.rect(-h,0,h,d);p.lw(.11);n=max(2,round(i['w']/24))
        for k in range(1,n):p.line((-h+k*i['w']/n,0),(-h+k*i['w']/n,d))
        p.line((-h,d-1.6),(h,d-1.6))
    elif t in('console0','desk'):p.rect(-h,0,h,d,1);p.lw(.11);p.circ(-h+8,d/2,min(3,d/4),0)
    elif t=='swing':p.rect(-h,0,h,d,3);p.lw(.11);p.rect(-h+3,3,h-3,d-3,2,0);p.circ(-h+3,d/2,1.4,0);p.circ(h-3,d/2,1.4,0)
    c.restoreState()
def use(p,f):PL.PJ=dict(PL.PJ,walls={k:p.walls[k] for k in('gf','ff')});PL.O=dict(D=p.doors)
def furniture(s,p,f,m,soft=.3):
    c=s.c;P.K=m.k;P.ORG=dict(P.ORG);P.ORG[f]=(m.ox,m.oy);c.soft=soft
    with P.Pl(c,f) as q:
        c.setStrokeGray(0)
        for i in sorted([i for i in p.items if i['floor']==f],key=lambda i:i['type'] not in('rug','shower')):c.setDash();c.setStrokeGray(0);sym(q,i)
    c.soft=0
def arrow(s,m,P_,t,at,h):
    s.pen(.18);q=[(m.X(a),m.Y(b)) for a,b in P_];s.path(q,None,True,False);s.circ(*q[0],.55,INK);(a,b),(c,d)=q[-2:];l=math.hypot(c-a,d-b);u,v=(c-a)/l,(d-b)/l;z=h
    s.path([(c,d),(c-u*z-v*z*.35,d-v*z+u*z*.35),(c-u*z+v*z*.35,d-v*z-u*z*.35)],INK,False);s.text(m.X(at[0]),m.Y(at[1])-h*.35,t,h,'M','c',halo=1)
def stairs(s,p,m,f,h=2.3):
    S=p.stair;x0,y0,x1,y1=S['box'];V=S['ax']=='x';la,lb=S['land'];(a0,a1),(b0,b1)=S['lanes'];box=lambda u0,u1,v0,v1:m.r(u0,v0,u1,v1) if V else m.r(v0,u0,v1,u1)
    st=S['start'];n=11;lo=lb if st>lb else la;e=lambda k:lo+(st-lo)*k/n;under=f=='gf' and not V
    def lane(v0,v1,dash=None):
        s.rect(*box(min(st,lo),max(st,lo),v0,v1),ST,False);s.pen(.13,INK if not dash else SOFT,dash)
        for k in range(n+1):
            u=e(k);s.line(m.X(u),m.Y(v0),m.X(u),m.Y(v1)) if V else s.line(m.X(v0),m.Y(u),m.X(v1),m.Y(u))
        s.pen(.13)
    lane(a0,a1)
    if not under:lane(b0,b1,(1.2,.8) if f=='gf' else None)
    if under:s.rect(*box(la,lb,a0-3,a1),ST,False)
    else:s.rect(*box(la,lb,min(a0,b0),max(a1,b1)),ST,False);s.pen(.16);s.rect(*box(min(st,lo),max(st,lo),min(a1,b1),max(a0,b0)),(1,1,1))
    s.pen(.13);u=lo;v0,v1=(a0-3,a1) if under else (min(a0,b0),max(a1,b1));s.line(m.X(u),m.Y(v0),m.X(u),m.Y(v1)) if V else s.line(m.X(v0),m.Y(u),m.X(v1),m.Y(u))
    am,bm=(a0+a1)/2,(b0+b1)/2;sg=1 if lo>st else -1;L=(la+lb)/2;pt=lambda u,v:(u,v) if V else (v,u)
    if f=='gf':arrow(s,m,[pt(st+sg*5,am),pt(L,am)]+([pt(L,bm),pt(st+sg*30,bm)] if not under else [pt(L,bm)]),'UP',pt(st+sg*52,am),h)
    else:arrow(s,m,[pt(st+sg*5,bm),pt(L,bm),pt(L,am),pt(st+sg*40,am)],'DOWN',pt(st+sg*52,bm),h)
def outside(s,p,m,f,h=2.6):
    x0,x1=p.G['porch'];a,b=p.G['pier'];s.pen(.16,MID);r=lambda *q:m.r(*q)
    if f=='gf':
        rec=p.G['rec'];s.path([(m.X(x),m.Y(y)) for x,y in((x0,-126),(x1,-126),(x1,0),(rec[1],0),(rec[1],48),(rec[0],48),(rec[0],0),(x0,0))],VE)
        for k in range(1,5):s.line(m.X(x0-6),m.Y(-126-12*k),m.X(x1+6),m.Y(-126-12*k))
        s.line(m.X(x0-6),m.Y(-126),m.X(x0-6),m.Y(-174));s.line(m.X(x1+6),m.Y(-126),m.X(x1+6),m.Y(-174));s.line(m.X(x0-6),m.Y(-126),m.X(x1+6),m.Y(-126))
        s.pen(.2)
        for q in((x0,x0+24),(a,b),(x1-24,x1)):s.rect(*r(q[0],-126,q[1],-108),PL.WALL)
        s.rect(*r(x0,-18,x0+24,0),PL.WALL)
        v=p.verandah;s.pen(.16,MID);s.rect(*r(*v),VE)
        for k in range(1,4):s.line(m.X(v[0]+40),m.Y(v[3]+12*k),m.X(v[2]-40),m.Y(v[3]+12*k))
        s.line(m.X(v[0]+40),m.Y(v[3]),m.X(v[0]+40),m.Y(v[3]+36));s.line(m.X(v[2]-40),m.Y(v[3]),m.X(v[2]-40),m.Y(v[3]+36));n=4;s.pen(.2)
        for k in range(n):x=v[0]+(v[2]-v[0]-14)*k/(n-1);s.rect(*r(x,v[3]-14,x+14,v[3]),PL.WALL)
        u=p.util;s.pen(.12,SOFT,(1.2,.8));ux=u[0] if u[0]>v[0] else u[2];s.line(m.X(ux),m.Y(v[1]),m.X(ux),m.Y(v[3]-14));s.pen(.1)
        c=s.c;c.soft=.3;P.K=m.k;P.ORG=dict(P.ORG);P.ORG['gf']=(m.ox,m.oy)
        with P.Pl(c,'gf') as q:
            sym(q,Q.it('gf','swing',x0+40,-66,-90,66,25));sym(q,Q.it('gf','sofa',(x0+24+a)/2+14,-4,180,78,28,n=3));sym(q,Q.it('gf','plant',b+28,-18,0,12,12,leaf=11));sym(q,Q.it('gf','basin',u[0]+(24 if p.no==15 else 62),v[1]+.5,0,34,20))
        c.soft=0
        s.text(m.X((x0+x1)/2),m.Y(-88)-h*.3,'Front porch',h*1.15,'B','c',halo=.9);s.text(m.X((x0+x1)/2),m.Y(-88)-h*1.35,f"{ft(x1-x0)} x 10'-6\"",h*.85,'M','c',MID,halo=.9)
        w_=(u[0]+u[2])/2;o_=(v[0]+u[0])/2 if u[0]>v[0] else (u[2]+v[2])/2;s.text(m.X(o_),m.Y((v[1]+v[3])/2+4),'Back verandah',h*1.0,'B','c',halo=.9);s.text(m.X(w_),m.Y((v[1]+v[3])/2-8),'Wash area',h*.9,'B','c',halo=.9)
    else:
        rec=p.G['rec'];s.pen(.2);s.path([(m.X(x),m.Y(y)) for x,y in((x0,-126),(x1,-126),(x1,0),(rec[1],0),(rec[1],48),(rec[0],48),(rec[0],0),(x0,0))],VE);s.pen(.12,MID)
        for q in((x0+4,-122,x1-4,-122),(x0+4,-122,x0+4,0),(x1-4,-122,x1-4,0)):s.line(m.X(q[0]),m.Y(q[1]),m.X(q[2]),m.Y(q[3]))
        for q,nm in((p.balF,p.balname),(p.balR[1],p.balR[0])):
            s.pen(.2);s.rect(*r(*q),VE);s.pen(.12,MID);g=4;up=q[1]>0;s.path([(m.X(q[0]+g),m.Y(q[1] if up else q[3])),(m.X(q[0]+g),m.Y(q[3]-g if up else q[1]+g)),(m.X(q[2]-g),m.Y(q[3]-g if up else q[1]+g)),(m.X(q[2]-g),m.Y(q[1] if up else q[3]))],None,True,False);s.text(m.X((q[0]+q[2])/2),m.Y((q[1]+q[3])/2)-h*.35,nm,h*.95,'B','c',halo=.9)
        s.text(m.X((x0+x1)/2),m.Y(-58),'Front terrace',h*1.15,'B','c',halo=.9);s.text(m.X((x0+x1)/2),m.Y(-58)-h*1.05,f"{ft(x1-x0)} x 10'-6\", above the porch",h*.85,'M','c',MID,halo=.9)
def size(q,o):
    a,b,c,d=o.get('main') or (min(v[0] for v in q),min(v[1] for v in q),max(v[0] for v in q),max(v[1] for v in q));return c-a,d-b
def names(s,p,f,m,big=3.3,sizes=True):
    for k,(n,q,o) in p.R[f].items():
        if k in('lob',) and f=='gf' and m.k<.3:continue
        x,y=o['at'];w_,d_=size(q,o);bed_=k.startswith(('bed','living','kitchen','dining','lounge'));h=big*(1.12 if o.get('big') else 1 if bed_ else .74);wd=(w_*m.k-1.4);X,Y=m.X(x),m.Y(y)
        L_=[n]
        if sw(n,'B',h)>wd:
            L_=n.rsplit(' ',1) if ' ' in n else [n]
            if n.startswith('Walk-in closet'):L_=['Walk-in',n[8:]]
            if n.startswith('Guest'):L_=['Guest','bathroom']
        t=f'{ft(w_)} x {ft(d_)}';h2=h*.78;tl=[t] if sw(t,'M',h2)<wd+1 else [t.split(' x ')[0]+' x',t.split(' x ')[1]]
        if k in('hall','hall2','lob','lobby'):tl=[]
        yy=Y+(len(L_)*h*1.1+len(tl)*h2*1.15)/2-h*.8
        for l in L_:s.text(X,yy,l,h,'B','c',halo=.86,fit=max(wd,9));yy-=h*1.14
        if sizes:
            for l in tl:s.text(X,yy+h*.14,l,h2,'M','c',MID,halo=.86,fit=max(wd,9));yy-=h2*1.18
def plan(s,p,f,m,big=3.3,soft=.3,sizes=True,h=2.5,furn=True):
    use(p,f)
    for k,(n,q,o) in p.R[f].items():
        c=BA if o.get('bath') else PO if o.get('p') else CL if o.get('c') else KI if o.get('k') else LO if o.get('l') else None
        if c:s.path([(m.X(x),m.Y(y)) for x,y in q],c,False)
    outside(s,p,m,f,h);stairs(s,p,m,f,h*.92)
    if f=='ff' and p.void:
        a,b,c,d=p.void;s.rect(*m.r(a,b,c,d),(.93,.945,.96),False);s.pen(.14,SOFT,(2,1.2));s.line(m.X(a),m.Y(b),m.X(c),m.Y(d));s.line(m.X(a),m.Y(d),m.X(c),m.Y(b));s.pen(.1)
        s.text(m.X((a+c)/2),m.Y((b+d)/2+6),'Open to the living room',big*.84,'B','c',halo=.95,fit=(c-a)*m.k-3);s.text(m.X((a+c)/2),m.Y((b+d)/2+6)-big*.95,f'{ft(c-a)} x {ft(d-b)}, 23\'-8" high',big*.66,'M','c',MID,halo=.95,fit=(c-a)*m.k-3)
    if furn:furniture(s,p,f,m,soft)
    PL.walls(s,m,f);PL.doors(s,m,f) if False else [PL.leaf(s,m,*l) for l in p.doors[f]]
    if f=='ff':
        for (a,b),(c,d) in p.rails:s.pen(.7,(.35,.3,.26));s.line(m.X(a),m.Y(b),m.X(c),m.Y(d))
    else:
        for (a,b),(c,d) in p.beams['gf']:s.pen(.16,RED,(2.2,1));s.rect(*m.r(a,b,c,d));s.pen(.1)
    names(s,p,f,m,big,sizes)
# ---------------------------------------------------------------- front view
CREAM=(.945,.915,.85);DEEP=(.875,.84,.77);WHITE=(.99,.98,.955);SLATE=(.33,.35,.40);WOOD=(.38,.22,.14);GLASS=(.62,.70,.74);IRON=(.17,.14,.12);SK=(.93,.955,.975)
def stone(s,X,Z,a,b,c,d,seed=1):
    R_=random.Random(seed);s.rect(X(a),Z(b),X(c),Z(d),(.70,.67,.61),False);cw=13;ch=10;nx=max(1,round((c-a)/cw));nz=max(1,round((d-b)/ch));P_={}
    for i in range(nx+1):
        for j in range(nz+1):P_[i,j]=(a+(c-a)*i/nx+(R_.uniform(-3.6,3.6) if 0<i<nx else 0),b+(d-b)*j/nz+(R_.uniform(-2.8,2.8) if 0<j<nz else 0))
    for i in range(nx):
        for j in range(nz):
            q=[P_[i,j],P_[i+1,j],P_[i+1,j+1],P_[i,j+1]];mx=sum(v[0] for v in q)/4;mz=sum(v[1] for v in q)/4;g=R_.uniform(-.05,.05);s.path([(X(mx+(x-mx)*.91),Z(mz+(z-mz)*.89)) for x,z in q],(STONE[0]+g,STONE[1]+g,STONE[2]+g),False)
def arc_(x0,x1,z,rise,n=18):   # segmental arch from right to left
    w=(x1-x0)/2;R_=(w*w+rise*rise)/(2*rise);cx=(x0+x1)/2;cz=z+rise-R_;a=math.asin(min(1,w/R_));return [(cx+R_*math.sin(a-2*a*i/n),cz+R_*math.cos(a-2*a*i/n)) for i in range(n+1)]
def window(s,X,Z,x0,x1,z0,z1,arch=0,n=2,bars=2,trim=5,fill=GLASS,key=True):
    O_=lambda e,b=0:[(X(x0-e),Z(z0-b)),(X(x1+e),Z(z0-b))]+([(X(x),Z(z)) for x,z in arc_(x0-e,x1+e,z1,arch+e*.9)] if arch else [(X(x1+e),Z(z1+e)),(X(x0-e),Z(z1+e))])
    s.pen(.08,MID);s.path(O_(trim),WHITE);s.path(O_(0),WOOD)
    if arch and key:s.path([(X((x0+x1)/2+a),Z(z1+arch+b)) for a,b in((-3.5,-1),(3.5,-1),(5.5,11),(-5.5,11))],WHITE)
    w=(x1-x0)/n;A_=arc_(x0+3,x1-3,z1-1,arch)[::-1] if arch else None
    def top(x):
        if not arch:return z1-3.5
        for (a0,b0),(a1,b1) in zip(A_,A_[1:]):
            if a0<=x<=a1:return b0+(b1-b0)*(x-a0)/(a1-a0)-3
        return A_[0][1]-3
    for i in range(n):
        a,b=x0+i*w+3.2,x0+(i+1)*w-3.2;m=9;s.path([(X(a),Z(z0+4)),(X(b),Z(z0+4))]+[(X(b+(a-b)*t/m),Z(top(b+(a-b)*t/m))) for t in range(m+1)],fill,False);zt=z1-3
        for j in range(1,bars+1):s.pen(.2,WOOD);zz=z0+4+(zt-z0-4)*j/(bars+(0 if arch else 1));s.line(X(a),Z(zz),X(b),Z(zz))
        s.line(X((a+b)/2),Z(z0+4),X((a+b)/2),Z(top((a+b)/2)))
def railing(s,X,Z,x0,x1,z):
    s.pen(.16,IRON);n=max(6,round((x1-x0)/4.4))
    for i in range(n+1):x=x0+(x1-x0)*i/n;s.line(X(x),Z(z+2),X(x),Z(z+38))
    for zz in(3,10,33):s.line(X(x0),Z(z+zz),X(x1),Z(z+zz))
    m_=max(1,round((x1-x0)/62))
    for i in range(m_):
        cx=x0+(x1-x0)*(i+.5)/m_;s.pen(.14,IRON);[s.circ(X(cx+a),Z(z+21.5),r*(X(1)-X(0)),None) for a,r in((0,9),(0,4.5),(-14,5),(14,5))]
    s.pen(.1,WOOD);s.rect(X(x0-1),Z(z+38),X(x1+1),Z(z+41.5),WOOD,False)
def lamp(s,X,Z,x,z):s.pen(.1,IRON);s.rect(X(x-2.6),Z(z-7),X(x+2.6),Z(z+5),IRON,False);s.rect(X(x-1.6),Z(z-5.5),X(x+1.6),Z(z+3),(1,.88,.6),False)
def cornice(s,X,Z,x0,x1,z,h=20,out=13,br=True):
    for a,b,e in((0,.22,.28),(.22,.5,.5),(.5,.72,.78),(.72,1,1)):s.pen(.06,MID);s.rect(X(x0-out*e),Z(z+h*a),X(x1+out*e),Z(z+h*b),WHITE)
def roof(s,X,Z,x0,x1,z,h=58,run=38,out=14,l=True,r=True):
    f=[(0,0),(.26,.13),(.48,.31),(.70,.56),(.86,.79),(1,1)];P_=[(x0-out+(run+out)*a*(1 if l else 0),z+h*b) for a,b in f]+[(x1+out-(run+out)*a*(1 if r else 0),z+h*b) for a,b in f[::-1]];s.pen(.12);s.path([(X(a),Z(b)) for a,b in P_],SLATE)
    def at(u):
        for (a0,b0),(a1,b1) in zip(f,f[1:]):
            if b0<=u<=b1:return a0+(a1-a0)*(u-b0)/(b1-b0)
    R_=random.Random(3);n=int(h/5.5)
    for j in range(1,n):
        u=j/n;a=x0-out+(run+out)*at(u)*(1 if l else 0);b=x1+out-(run+out)*at(u)*(1 if r else 0);s.pen(.07,(.52,.54,.59));s.line(X(a),Z(z+h*u),X(b),Z(z+h*u));x=a+R_.uniform(2,9)
        v=min(1,(j+1)/n);a2=x0-out+(run+out)*at(v);b2=x1+out-(run+out)*at(v)
        while x<b2-1:
            if x>a2+1:s.line(X(x),Z(z+h*u),X(x),Z(z+h*v))
            x+=10
    s.pen(.1,MID);a=x0-out+(run+out)*(1 if l else 0);b=x1+out-(run+out)*(1 if r else 0);s.rect(X(a-3),Z(z+h),X(b+3),Z(z+h+5),WHITE)
def dormer(s,X,Z,x,z):
    s.pen(.1,MID);s.path([(X(a),Z(b)) for a,b in [(x-17,z),(x+17,z)]+arc_(x-17,x+17,z+30,14)],WHITE);window(s,X,Z,x-10.5,x+10.5,z+5,z+29,9,1,2,2,(.45,.52,.57),False)
def front(s,p,ox,oz,k,dims=True,sky=True):
    X=lambda x:ox+x*k;Z=lambda z:oz+(z+30)*k;G=p.G;r0,r1=G['rec'];md=G['mid']-9;W_=p.W;x0,x1=G['porch'];a,b=G['pier'];op=lambda f,n:[o for q in p.walls[f] if q[0]=='E '+n for o in q[6]]
    R_=lambda u0,z0,u1,z1,c,e=None:(s.pen(.1,MID),s.rect(X(u0),Z(z0),X(u1),Z(z1),c,bool(e)))
    if sky:s.rect(X(-95),Z(-30),X(W_+95),Z(425),SK,False)
    t0,t1=(r1-4,md+4) if p.stair['ax']=='y' else (r0-8,r1+8)   # water tank room above the stairs
    R_(t0,290,t1,380,CREAM,1);cornice(s,X,Z,t0,t1,374,16,10)
    R_(0,-30,r0,292,CREAM,1);R_(r1,-30,md,292,CREAM,1);R_(md,-30,W_,292,CREAM,1);stone(s,X,Z,r0,0,r1,290,p.no);s.pen(.1,MID);s.rect(X(r0),Z(-30),X(r1),Z(292))
    for u,v in((md+4,md+16),(W_-16,W_-4),(6,18),(r0-18,r0-6)):R_(u,154,v,278,WHITE,1)
    R_(0,-30,W_,0,(.77,.75,.70),1);R_(r1,134,W_,148,WHITE,1)
    # upper floor
    for o in op('ff','front left'):u,v=o[1:3];d=o[0]!='w';window(s,X,Z,u,v,148 if d else 170,238,14,2,2);[lamp(s,X,Z,e,216) for e in(u-19,v+19)]
    for o in op('ff','recess'):window(s,X,Z,o[1],o[2],148,226,20,2,2)
    for o in op('ff','front right'):window(s,X,Z,o[1],o[2],148,238,14,2,2);[lamp(s,X,Z,e,216) for e in(o[1]-19,o[2]+19)]
    o=op('gf','front mid')[0];u,v=o[1:3];R_(u-8,4,v+8,262,WHITE,1);stone(s,X,Z,u-3,8,v+3,258,7);window(s,X,Z,u,v,24,104,0,1,3,2);window(s,X,Z,u,v,168,250,0,1,3,2)
    for o in op('gf','front right'):window(s,X,Z,o[1],o[2],30,104,0,3,2,6)
    q=p.balF;s.pen(.1,MID);s.path([(X(x),Z(z)) for x,z in((q[0]+6,112),(q[2]-6,112),(q[2]-2,130),(q[0]+2,130))],CREAM);R_(q[0]-3,130,q[2]+3,137,WHITE,1);R_(q[0]-7,137,q[2]+7,147,WHITE,1);railing(s,X,Z,q[0]-3,q[2]+3,147)
    # porch: the wall behind it, then the arches in front
    R_(x0,0,x1,126,DEEP);stone(s,X,Z,r0,0,r1,126,p.no+5);s.pen(.08,MID);s.line(X(0),Z(0),X(0),Z(126))
    for o in op('gf','front left'):window(s,X,Z,o[1],o[2],24,100,0,3,2,5)
    for o in op('gf','recess'):
        u,v=o[1:3];R_(u-7,0,v+7,106,WHITE,1);R_(u,0,v,100,WOOD,1);s.pen(.2,(.24,.13,.08));s.line(X((u+v)/2),Z(0),X((u+v)/2),Z(100))
        for e in(u+4,(u+v)/2+4):
            for z0,z1 in((8,30),(36,62),(68,92)):s.rect(X(e),Z(z0),X(e+(v-u)/2-8),Z(z1))
    lamp(s,X,Z,op('gf','front left')[0][1]-17,80);lamp(s,X,Z,r0-14,80)
    hole=lambda u,v:[(u,0),(v,0),(v,92)]+arc_(u,v,92,24)[1:-1]+[(u,92)];H_=[hole(x0+24,a),hole(b,x1-24)];s.pen(.12,MID);s.path([[(X(x),Z(z)) for x,z in q] for q in [[(x0,0),(x1,0),(x1,132),(x0,132)]]+H_],CREAM)
    for q in H_:s.pen(.9,WHITE);s.path([(X(x),Z(z)) for x,z in q[1:]+[q[0]]],None,True,False);s.pen(.1,MID);s.path([(X(x),Z(z)) for x,z in q[1:]+[q[0]]],None,True,False);m_=(q[0][0]+q[1][0])/2;s.path([(X(m_+u),Z(115+v)) for u,v in((-4,0),(4,0),(6,13),(-6,13))],WHITE)
    for u,v in((x0,x0+24),(a,b),(x1-24,x1)):R_(u-2,86,v+2,93,WHITE,1);R_(u-2,0,v+2,8,WHITE,1);lamp(s,X,Z,(u+v)/2,70)
    R_(x0-3,128,x1+3,135,WHITE,1);R_(x0-8,135,x1+8,147,WHITE,1);railing(s,X,Z,x0-3,x1+3,147)
    for j in range(5):R_(x0-6-j*0,-30+6*(4-j),x1+6,-30+6*(5-j),(.62,.58,.53) if j%2 else (.66,.62,.57),1)
    # roof
    cornice(s,X,Z,r0,r1,286,16,0);cornice(s,X,Z,0,r0,286);cornice(s,X,Z,r1,W_,286);roof(s,X,Z,0,r0,306);roof(s,X,Z,r1,W_,306)
    dormer(s,X,Z,(op('ff','front left')[0][1]+op('ff','front left')[0][2])/2,309);o=op('ff','front right')[0];dormer(s,X,Z,(o[1]+o[2])/2,309)
    Rn=random.Random(5)   # planting
    for x in range(int(md)+6,int(W_)+40,15):
        h=Rn.uniform(12,24);g=Rn.uniform(-.05,.05);s.c.setFillColorRGB(.36+g,.48+g,.30+g);s.c.ellipse(X(x-11)*MM,Z(-34)*MM,X(x+12)*MM,Z(-30+h)*MM,stroke=0,fill=1)
    s.pen(.5);s.line(X(-95),Z(-30),X(W_+95),Z(-30))
    if dims:
        s.chain([-30,0,146,292,369],Z,X(W_+62),X(W_+20),'y',h=2.3,mmtoo=False);s.chain([-30,390],Z,X(W_+84),None,'y',h=2.3,mmtoo=False);s.chain([x0,0,r0,r1,md,W_],X,Z(-30)-7,Z(-30)-1,h=2.4,mmtoo=False);s.chain([0,W_],X,Z(-30)-13,None,h=2.4)
# ---------------------------------------------------------------- sheets
def info(p=None):return dict(name=f'Plan {p.no}' if p else 'Plans 13, 14, 15',version=1,date=DATE,history=[[1,DATE,'Arched porch, sloped roof, bigger rooms']])
N=5
def sheet_plan(s,p,no,i):
    A=CK.areas(p);strip(s,info(p),no,f'Plan {p.no}',i,N,'1:60, A3 1:120',['Ceilings 11\'-6" clear on both floors, 12\'-2" from floor to floor.','Carpet area is everything inside the outside walls, with the inside walls. Porch, verandah and balconies are not counted.','Room sizes are between bare brick walls. Outside walls 9", inside walls 9" or 4\u00bd".','Stairs: 24 steps, 6.1" high and 11" deep, 12 steps per flight, 4\'-0" wide.','Red dashed lines: beams in the ceiling where there is no wall below.','No bathroom is above the kitchen, dining area or pooja. No bathroom shares a wall with the pooja.','Furniture is an idea only. Engineer to set columns, beams and steel.'],
        [('c',BA,'Bathroom'),('c',CL,'Walk-in closet'),('c',PO,'Pooja'),('c',KI,'Kitchen and dining'),('c',LO,'Family lounge'),('c',ST,'Stairs')])
    oy=576-(p.H+136)*K;m=PL.Map(74,oy,K);n=PL.Map(74+(p.W+148)*K,oy,K);plan(s,p,'gf',m);plan(s,p,'ff',n);G=p.G
    for q,f in((m,'gf'),(n,'ff')):
        y=q.Y(-174 if f=='gf' else -126)-7;md=G['mid']-9;s.chain([G['porch'][0],0,*G['rec'],md,p.W],q.X,y,y+5,h=2.4);s.chain([0,p.W],q.X,y-7.6,None,h=2.4);yt=p.H
        bed_=next(w for w in p.walls[f] if w[0] in('Spine','Bed 2/hall','Bed 4 rear'));x=q.X(min(G['porch'][0],-36))-8 if f=='gf' else q.X(-36)-8
        ys=[0,252,354,p.H] if p.no==13 else [0,273,p.H] if p.no==14 else [0,291,p.H];s.chain(ys,q.Y,x,x+4,'y',h=2.4);s.chain([G['F'],p.H],q.Y,x-8,None,'y',h=2.4)
    tx={13:(0,0),14:(345,345),15:(416,416)}[p.no];tl=lambda q,x,no,t:(s.title(q.X(x)-(0 if x else 4),q.Y(p.H)+13,no,t[0],'1:60 on A1, 1:120 on A3'),s.text(q.X(x)+(11 if x else 7),q.Y(p.H)+21,t[1],3.3,'M',c=MID))
    tl(m,tx[0],1,('Ground floor',f"{A['gf']:,.0f} sq ft carpet area"));tl(n,tx[1],2,('Upper floor',f"{A['ff']:,.0f} sq ft carpet area"));s.north(704,568,5.5);s.bar(586,568,K)
    front(s,p,74,37,K*.84);s.title(40,15,3,'Front view','Shape only, not to a fixed scale. Materials and colors come later.')
    x=356;y=200
    for f,t,xx in(('gf','Ground floor',x),('ff','Upper floor',x+184)):
        rows=[]
        od=['living','lounge','dining','kitchen','pantry','pooja','bed1','bath1','closet1','bed2','bath2','closet2','bed3','bath3','closet3','bed4','bath4','closet4','bed5','bath5','closet5','powder','study','store1','store2'];g_=lambda k:od.index('powder') if k=='bath3' and f=='gf' else od.index(k) if k in od else 99
        for k,(nm,q,o) in sorted(p.R[f].items(),key=lambda v:g_(v[0])):
            if k in('hall','hall2','lob','lobby','store1'):continue
            a,b=size(q,o);rows.append([nm,f'{ft(a)} x {ft(b)}',f'{m2(a)} x {m2(b)}',f'{PL.area(q):.0f}'])
        s.table(xx,y,[(t,52,'l'),('Size, ft',56,'l'),('Size, m',40,'l'),('Sq ft',22,'r')],rows,h=5.3,fs=2.75,bold0=True)
    y=112;s.text(x,y,f'Plan {p.no}: {p.name}',5,'B');y-=9;s.text(x,y,'Good',3.4,'B',c=(.16,.42,.24));s.text(x+184,y,'Less good',3.4,'B',c=RED);s.bullets(x,y-6.5,p.good,172,3.05,1.4);s.bullets(x+184,y-6.5,p.bad,172,3.05,1.4)
def sheet_over(s,PS,no,i):
    strip(s,info(),no,'Three plans at a glance',i,N,'1:120, A3 1:240',['All three plans have the front from the pictures: arched porch on the left with a big terrace on top, entrance set back behind the right arch, a narrow middle part, and a bedroom with a balcony on the right.','All have 2 bedrooms on the ground floor and 3 on the upper floor, each with its own bathroom and closet, plus a guest bathroom.','Ceilings 11\'-6" on both floors.','There is no roof terrace any more. The stairs stop at the upper floor.'],[('c',BA,'Bathroom'),('c',CL,'Walk-in closet'),('c',PO,'Pooja'),('c',KI,'Kitchen and dining'),('c',LO,'Family lounge'),('c',ST,'Stairs')])
    k=25.4/120;cw=232;rows=[]
    for j,p in enumerate(PS):
        x=30+j*cw;s.text(x,566,f'Plan {p.no}',8,'B');s.text(x,558.5,p.name,3.6,'M',c=MID);ox=x+cw/2-7-p.W*k/2;front(s,p,ox,452,k,False)
        m=PL.Map(ox,444-(p.H+136)*k,k);plan(s,p,'gf',m,2.15,.45,False,1.75);n=PL.Map(ox,106,k);plan(s,p,'ff',n,2.15,.45,False,1.75);s.text(x,m.Y(p.H)-4,'Ground',3.4,'B');s.text(x,m.Y(p.H)-8.5,'floor',3.4,'B');s.text(x,n.Y(p.H)-4,'Upper',3.4,'B');s.text(x,n.Y(p.H)-8.5,'floor',3.4,'B')
    A=[CK.areas(p) for p in PS];liv=[PL.area(p.R['gf']['living'][1]) for p in PS];row=lambda t,f:[t]+[f(k) for k in range(3)]
    s.table(30,56,[('',100,'l')]+[(f'Plan {p.no}',194,'l') for p in PS],[row('Carpet area, ground floor',lambda k:f"{A[k]['gf']:,.0f} sq ft"),row('Carpet area, upper floor',lambda k:f"{A[k]['ff']:,.0f} sq ft"+(' (without the opening)' if PS[k].void else '')),row('Living room',lambda k:f"{ft(size(PS[k].R['gf']['living'][1],PS[k].R['gf']['living'][2])[0])} x {ft(size(PS[k].R['gf']['living'][1],PS[k].R['gf']['living'][2])[1])}, {liv[k]:.0f} sq ft"),row('House, outside walls',lambda k:f"{ft(PS[k].W)} wide, {ft(PS[k].H-PS[k].G['F'])} deep"),row('Pooja',lambda k:['Upper floor','Ground floor, next to the main door','Ground floor, next to the dining area'][k]),row('Kitchen',lambda k:['South-east corner','North-east corner','Middle of the back (east)'][k])],h=5.6,fs=3.0,bold0=True)
PICS=[HERE+f'/pictures/front_{k}.jpg' for k in range(1,7)]
TX=[('Front 1','Cream plaster, pale stone in the recess. Flat box with slats on the right side of the roof.'),('Front 2','Two balconies of the same kind, a small tower in the middle, three roof windows. The most formal one.'),('Front 3','Tall arch in the middle, stone posts on the terrace, brown stone. Stronger pillars.'),('Front 4','White plaster, one dark roof over everything, no stone. The simplest and probably the cheapest to build.'),('Front 5','Stone on the whole right side of the ground floor. Two roof windows.'),('Front 6','Like Front 3, with a triangle over the tall arch and a gate.')]
def sheet_pics(s,no,i):
    strip(s,info(),no,'Your pictures, numbered',i,N,'No scale',['The 14 pictures show 6 different fronts. Numbers are in the order they were sent.','The house shape is nearly the same in all of them, so the plan does not depend on the choice.','Use the numbers for mixing, for example "walls of Front 4 with the stone of Front 5".','These are computer-made pictures. Some details do not match each other, for example floor heights and railings, so sizes come from the plans.'])
    w=338
    for j,(f,(t,d)) in enumerate(zip(PICS,TX)):
        x=30+(j%2)*(w+12);h=w*9/16*.82;y=574-(j//2)*188;s.c.saveState();q=s.c.beginPath();q.rect(x*MM,(y-h)*MM,w*MM,h*MM);s.c.clipPath(q,stroke=0);s.c.drawImage(f,x*MM,(y-h-w*9/16*.10)*MM,w*MM,w*9/16*MM);s.c.restoreState();s.text(x,y-h-8,t,5,'B');s.para(x+28,y-h-7.4,d,w-30,3.1)
def sheets(PS):return [('A-01','Three plans at a glance',lambda s:sheet_over(s,PS,'A-01',1))]+[(f'A-0{j+2}',f'Plan {p.no}',(lambda p,j:lambda s:sheet_plan(s,p,f'A-0{j+2}',j+2))(p,j)) for j,p in enumerate(PS)]+[('A-05','Your pictures, numbered',lambda s:sheet_pics(s,'A-05',5))]
def picture(p,out):   # both floors under each other, for the phone
    k=.62;A=CK.areas(p);W_=(p.W+36+60)*k+10;g=(174+p.H+104+40)*k;u=(126+p.H+62)*k;H_=g+u+76;c=Canvas(out+'.pdf',pagesize=(W_*MM,H_*MM));s=Sheet(c);c.setFillGray(1);c.rect(0,0,W_*MM,H_*MM,stroke=0,fill=1);ox=36*k+14
    s.text(12,H_-14,f'Plan {p.no}',11,'B');s.text(12,H_-21.5,p.name,5.4,'M',c=MID);y=H_-33;s.text(12,y,f"Ground floor, {A['gf']:,.0f} sq ft carpet area",6.4,'B');m=PL.Map(ox,y-6-(p.H+140)*k,k);plan(s,p,'gf',m,5.5,.25,True,4.2)
    y=m.Y(-174)-14;s.text(12,y,f"Upper floor, {A['ff']:,.0f} sq ft carpet area",6.4,'B');m=PL.Map(ox,y-6-(p.H+62)*k,k);plan(s,p,'ff',m,5.5,.25,True,4.2);s.text(12,5,'Front of the house is at the bottom (west). North is on the left. Ceilings 11\'-6". Red dashed lines are beams in the ceiling.',4.2,'R',c=MID);c.showPage();c.save();os.system(f'pdftoppm -r 110 -jpeg -jpegopt quality=90 -singlefile "{out}.pdf" "{out}"')
def fronts(PS,out):
    k=.5;W_=(624+190)*k+24;h=(425+30)*k+30;H_=h*len(PS)+8;c=Canvas(out+'.pdf',pagesize=(W_*MM,H_*MM));s=Sheet(c);c.setFillGray(1);c.rect(0,0,W_*MM,H_*MM,stroke=0,fill=1)
    for j,p in enumerate(PS):
        y=H_-h*(j+1)+8;ox=12+(814-p.W)/2*k;front(s,p,ox,y,k,False);s.text(12,y+(455)*k+4,f'Plan {p.no}',7.4,'B');s.text(12+sw(f'Plan {p.no}','B',7.4)+4,y+455*k+4,f'{p.W/12:.0f} feet wide' if p.W%12==0 else f'{ft(p.W)} wide',4.6,'M',c=MID)
    c.showPage();c.save();os.system(f'pdftoppm -r 110 -jpeg -jpegopt quality=90 -singlefile "{out}.pdf" "{out}"')
if __name__=='__main__':
    PS=[f() for f in Q.PLANS]
    for p in PS:b=CK.check(p);print('Plan',p.no,'problems',len(b),b[:3] or '')
    G=ROOT+'/out/drawings/options13';os.makedirs(G,exist_ok=True);only=sys.argv[1:];out=ROOT+'/plans/Plans_13_14_15.pdf';c=Canvas(out,pagesize=(W*MM,H*MM));c.setTitle('Bungalow at Sagaon, Plans 13, 14 and 15');s=Sheet(c)
    for no,t,fn in sheets(PS):fn(s);c.bookmarkPage(no);c.addOutlineEntry(f'{no}  {t}',no);c.showPage()
    c.save()
    for p in PS:picture(p,f'{G}/Plan {p.no}')
    fronts(PS,G+'/Front view');print(out)
