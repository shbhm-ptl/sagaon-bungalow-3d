"""Floor plans and roof plan. Walls, doors and rooms come from plans/plan_9.json, furniture from tools/plans/sheet.py."""
from kit import *
import copy
import sheet as F;import plans8 as Q;import plan as P;plan_fonts()
PJ=F.PJ;O=F.O;K50=25.4/50;S3=PJ['stairs']
WALL=(.16,.16,.17);TINT=dict(bath=(.86,.92,.945),pooja=(1,.91,.74),closet=(.975,.905,.82),kitchen=(.965,.95,.865),stairs=(.90,.925,.945))
FLOOR=dict(gf='Ground floor',ff='Upper floor',tf='Roof');GRID=dict(x=[(4.5,'1'),(193.5,'2'),(286.5,'3'),(475.5,'4')],y=[(4.5,'A'),(157.5,'B'),(295.5,'C'),(448.5,'D')])
area=lambda q:abs(sum(q[i][0]*q[(i+1)%len(q)][1]-q[(i+1)%len(q)][0]*q[i][1] for i in range(len(q))))/2/144
sqm=lambda a:a*.09290304
# ---- types of doors and windows, counted from the plan itself
def kind(w,o):
    n,b=o[0],o[2]-o[1]
    if n=='main':return 'D1'
    if n=='D2':return 'D4' if w[0]=='Rear' or w[0]=='Hall right' else 'D2'
    if n=='D3':return 'D3'
    if n=='sl':return {96:'SD1',72:'SD2'}[b]
    if n=='w':return 'W4' if len(o)>3 else {96:'W1',72:'W2',60:'W3',30:'V1'}[b]
    return 'O1' if n=='open' else n
TYPES=dict(D1=('Main door, two leaves','5\'-0" x 7\'-0"',60,84,0),D2=('Room door',"3'-3\" x 7'-0\"",39,84,0),D3=('Bathroom and storage door',"2'-6\" x 7'-0\"",30,84,0),D4=('Glazed outside door',"3'-3\" x 7'-0\"",39,84,0),D5=('Tank room door, two leaves',"6'-0\" x 6'-0\"",72,72,0),SD1=('Sliding glass door',"8'-0\" x 8'-0\"",96,96,0),SD2=('Sliding glass door',"6'-0\" x 8'-0\"",72,96,0),
 W1=('Window, four panes',"8'-0\" x 5'-0\"",96,60,36),W2=('Window, three panes',"6'-0\" x 5'-0\"",72,60,36),W3=('Window, three panes',"5'-0\" x 5'-0\"",60,60,36),W4=('Stair room window',"2'-6\" x 4'-6\"",30,54,30),V1=('Ventilation window',"2'-6\" x 2'-6\"",30,30,66),RL=('Sunroof',"7'-6\" x 4'-1\"",90,48.7,0))
def openings():
    out=[]
    for f in('gf','ff','tf'):
        for w in PJ['walls'][f]:
            for o in w[6]:out.append((f,w,o,kind(w,o)))
    out.append(('tf',['Tank room','x',0,480,92,6,[]],['D5',250,322],'D5'));out.append(('tf',['Stair roof','x',138,228,0,0,[]],['RL',138,228],'RL'));return out
OPEN=openings()
NAME={k:r['label'] for k,r in PJ['rooms'].items()}
MAIN=dict(living=(9,9,282,196.5),kitchen=(198,300,471,444),lobby=(200.5,300,282,339))   # the clear part of rooms with a bent outline
def box(r,k):
    if k in MAIN:return MAIN[k]
    X=[a[0] for a in r['poly']];Y=[a[1] for a in r['poly']];return min(X),min(Y),max(X),max(Y)
def rooms(f):return [(k,r) for k,r in PJ['rooms'].items() if r['f']==f]
SEE=dict(living=(142,120),kitchen=(334,372),bed1=(99,372),bed2=(381,81),toilet=(391,211),powder=(402,277),storage=(52,247),lobby=(247,256),bed5=(102,106),closet5=(241,43),closet4=(241,116),bath5=(52,240),store=(64.5,372),pooja=(159,394),bed3=(381,372),closet3=(240,396),bath3=(354,262),bed4=(381,81),toilet2=(391,211),hall3=(248,247))
class Map:
    def __init__(s,ox,oy,k):s.ox,s.oy,s.k=ox,oy,k
    def X(s,x):return s.ox+x*s.k
    def Y(s,y):return s.oy+y*s.k
    def r(s,a,b,c,d):return s.X(a),s.Y(b),s.X(c),s.Y(d)
def walls(s,m,f,tags=True,fill=WALL,lw=1):
    c=s.c
    for w in PJ['walls'][f]:
        nm,ax,a,b,q,t,ops=w;R4=(lambda u,v:m.r(u,q,v,q+t)) if ax=='x' else (lambda u,v:m.r(q,u,q+t,v));p=a
        ops=sorted(ops,key=lambda o:o[1]);scr=nm=='Duct outer'
        if scr:ops=[['scr',179.5,273.5]]
        for o in ops+[['',b,b]]:
            if o[1]>p:s.pen(.1,fill);s.rect(*R4(p,o[1]),fill,True)
            p=o[2]
            if not o[0]:continue
            x0,y0,x1,y1=R4(o[1],o[2]);L2=lambda z,u0=0,u1=1:(s.line(x0+(x1-x0)*u0,y0+(y1-y0)*z,x0+(x1-x0)*u1,y0+(y1-y0)*z) if ax=='x' else s.line(x0+(x1-x0)*z,y0+(y1-y0)*u0,x0+(x1-x0)*z,y0+(y1-y0)*u1))
            if o[0]=='w':s.pen(.25*lw);s.rect(x0,y0,x1,y1,(1,1,1));s.pen(.13*lw);L2(.38);L2(.62)
            elif o[0]=='sl':
                s.pen(.13*lw);s.rect(x0,y0,x1,y1,(1,1,1));s.pen(.2*lw)
                for u0,u1,z in((0,.52,.2),(.48,1,.55)):
                    s.rect(*((x0+(x1-x0)*u0,y0+(y1-y0)*z,x0+(x1-x0)*u1,y0+(y1-y0)*(z+.25)) if ax=='x' else (x0+(x1-x0)*z,y0+(y1-y0)*u0,x0+(x1-x0)*(z+.25),y0+(y1-y0)*u1)),(1,1,1))
            elif o[0]=='scr':
                s.pen(.15*lw);s.rect(x0,y0,x1,y1,(1,1,1));s.pen(.08);n=20
                for i in range(n):s.line(x0,y0+(y1-y0)*i/n,x1,y0+(y1-y0)*(i+1)/n);s.line(x1,y0+(y1-y0)*i/n,x0,y0+(y1-y0)*(i+1)/n)
            elif o[0] in('open','main','D2','D3'):
                s.pen(.09,SOFT,(.8,.6));(s.line(x0,y0,x1,y0),s.line(x0,y1,x1,y1)) if ax=='x' else (s.line(x0,y0,x0,y1),s.line(x1,y0,x1,y1));s.pen(.1)
def leaf(s,m,x,y,a,cl,w,lw=1):
    c=s.c;c.saveState();c.translate(m.X(x)*MM,m.Y(y)*MM);c.rotate(a);s.pen(.2*lw);c.setFillGray(1);c.rect(0,-.8*m.k*MM,w*m.k*MM,1.6*m.k*MM,stroke=1,fill=1);c.restoreState()
    cl=cl+360*round((a-cl)/360);s.pen(.1*lw,MID);n=20;s.path([(m.X(x+w*math.cos(math.radians(a+(cl-a)*i/n))),m.Y(y+w*math.sin(math.radians(a+(cl-a)*i/n)))) for i in range(n+1)],None,True,False)
def doors(s,m,f,lw=1):
    for l in O['D'].get(f,[]):leaf(s,m,*l,lw=lw)
    if f=='gf':leaf(s,m,210.8,4.5,90,0,28.8,lw);leaf(s,m,269.2,4.5,90,180,28.8,lw);leaf(s,m,302,451,90,0,35,lw)
def outline(s,m,f,lw=1):   # what lies outside the walls
    if f=='gf':
        s.pen(.16*lw,MID)
        for q in[[-66,-66,170,-54],[309,-66,546,-54],[534,-54,546,507],[-66,507,292,519],[348,507,546,519],[-66,-54,-54,507]]:s.rect(*m.r(*q),(.955,.945,.925))
        for k in range(5):s.line(m.X(190),m.Y(-58-12*k),m.X(291),m.Y(-58-12*k))
        for a in(170.5,290.5):s.rect(*m.r(a,-110,a+19,-58),(.955,.945,.925))
        for k in range(4):s.line(m.X(292),m.Y(507+12*k),m.X(348),m.Y(507+12*k))
        s.line(m.X(292),m.Y(507),m.X(292),m.Y(543));s.line(m.X(348),m.Y(507),m.X(348),m.Y(543))
        s.pen(.2*lw)
        for a in(192,270):
            for u,v in((-58,-47),(-9,0)):s.rect(*m.r(a,u,a+18,v),(.72,.72,.73))
    if f=='ff':
        for n,b in enumerate(Q.BAL):
            s.pen(.22*lw);s.path([(m.X(x),m.Y(y)) for x,y in b],None,True,False);s.pen(.1*lw,MID);s.path([(m.X(x),m.Y(y)) for x,y in Q.inset(b,6.5,n%2==1)],None,True,False)
        s.pen(.16*lw);s.path([(m.X(x),m.Y(y)) for x,y in((186,-48),(186,-58),(294,-58),(294,-48))],None,True,False)
def fixtures(s,m,f,types=None,soft=.45):
    c=s.c;P.K=m.k;P.ORG=dict(P.ORG);P.ORG[f]=(m.ox,m.oy);c.soft=soft
    with P.Pl(c,f) as p:
        its=[i for i in O['I'] if i['floor']==f and (types is None or i['type'] in types)];c.setStrokeGray(0)
        for i in sorted(its,key=lambda i:i['type'] not in('rug','shower')):c.setDash();c.setStrokeGray(0);Q.symbol(p,i)
        if f=='gf':
            c.setDash();c.setFillGray(1);c.setStrokeGray(0);p.lw(.22);p.poly([(339.4,444),(471,444),(471,333),(440,333),(440,413),(339.4,413)]);p.lw(.11);p.rect(346,419,375,438,2,0);p.rect(348,421,373,436,2,0);p.circ(360.5,429,1.1,0);p.line((360.5,441),(360.5,432));p.rect(413,419,440,439,1,0)
            for x,y in((420,425),(433,425),(420,434),(433,434)):p.circ(x,y,3.4,0);p.circ(x,y,1.6,0)
    c.soft=0
def stairs(s,m,f,h=2.7,num=True):
    x0,x1=100,222;s.col(TINT['stairs']);s.rect(*m.r(100,201,222,291),TINT['stairs'],False);s.pen(.14)
    for k in range(9):
        x=222-10*k
        if x>=142:s.line(m.X(x),m.Y(201),m.X(x),m.Y(243));s.line(m.X(x),m.Y(249),m.X(x),m.Y(291))
    s.line(m.X(142),m.Y(201),m.X(142),m.Y(291));s.pen(.16);s.rect(*m.r(142,243,222,249),(1,1,1))
    def arrow(P,t,at):
        s.pen(.18);q=[(m.X(a),m.Y(b)) for a,b in P];s.path(q,None,True,False);s.circ(*q[0],.55,INK);(a,b),(c,d)=q[-2:];l=math.hypot(c-a,d-b);u,v=(c-a)/l,(d-b)/l;s.path([(c,d),(c-u*2.6-v*.9,d-v*2.6+u*.9),(c-u*2.6+v*.9,d-v*2.6-u*.9)],INK,False);s.text(m.X(at[0]),m.Y(at[1])-h*.35,t,h,'M','c',halo=1)
    if f=='gf':arrow([(217,222),(121,222),(121,270),(190,270)],'UP 18',(172,222))
    if f=='ff':arrow([(217,270),(150,270)],'DOWN 18',(186,270));arrow([(217,222),(150,222)],'UP 18',(186,222))
    if f=='tf':arrow([(217,270),(121,270),(121,222),(190,222)],'DOWN 18',(172,270))
    if num and f!='tf':
        for k,(x,y) in{1:(217,206),9:(121,206),18:(152,286)}.items():s.text(m.X(x),m.Y(y)-.7,str(k),2.1,'R','c',MID)
def grid(s,m,x0,x1,y0,y1,both=False):
    for ax in('x','y'):
        for g,n in GRID[ax]:
            s.pen(.1,(.70,.27,.15),(4,1,.6,1))
            if ax=='x':s.line(m.X(g),y0+4,m.X(g),y1);s.bubble(m.X(g),y0,n)
            else:s.line(x0+4,m.Y(g),x1,m.Y(g));s.bubble(x0,m.Y(g),n)
def outer(f,side):
    w=next(w for w in PJ['walls'][f] if w[0]==side);return sorted(set([w[2] if side!='North' else 0,w[3] if side!='North' else 453]+sum([[o[1],o[2]] for o in w[6]],[])))
def sizes(s,f,m):
    """the plan with walls and sizes only"""
    off=66*m.k if f=='gf' else 48*m.k;d=8.2;low=(110 if f=='gf' else 58)*m.k;top=(543-453 if f=='gf' else 48)*m.k
    XL,XR,YB,YT=m.X(0),m.X(480),m.Y(0),m.Y(453)
    grid(s,m,XL-off-3*d-13,XR+off-2,YB-low-3*d-13,YT+top-2);outline(s,m,f)
    for k,r in rooms(f):
        if r.get('bath'):s.path([(m.X(x),m.Y(y)) for x,y in r['poly']],TINT['bath'],False)
    stairs(s,m,f);fixtures(s,m,f,('wc','basin','shower','screen'),.5)
    if f=='gf':
        s.pen(.2);s.rect(*m.r(196,249.5,222,291),(1,.93,.62));s.text(m.X(209),m.Y(270)-.8,'EC',2.5,'M','c')
        for x,y in PJ['roof']['pipes']:pass
    walls(s,m,f);doors(s,m,f)
    for x,y in PJ['roof']['pipes']:s.pen(.15);s.circ(m.X(x),m.Y(y),.9,BLUE)
    # ---- outside sizes: openings, walls, overall
    CX=lambda P,n,ref:s.chain(P,m.X,YB-low-7-n*d,ref);full=[0,480]
    y0=YB-low-7;s.chain(outer(f,'Front'),m.X,y0,YB-low+1);s.chain([0,193.5-4.5 if f=='gf' else 196,286.5-4.5,291,480],m.X,y0-d,None);s.chain([0,480] if f=='gf' else [-48,0,480,528],m.X,y0-2*d,None if f=='gf' else YB-low+1)
    y1=YT+top+7;s.chain(outer(f,'Rear'),m.X,y1,YT+top-1)
    if f=='ff':s.chain([-48,198,282,528],m.X,y1+d,YT+top-1)
    x0=XL-off-7;s.chain(outer(f,'North'),m.Y,x0,XL-off+1,'y');s.chain([0,9,196.5,201,291,300,444,453],m.Y,x0-d,None,'y');s.chain([0,453] if f=='gf' else [-48,0,453,501],m.Y,x0-2*d,None if f=='gf' else XL-off+1,'y')
    sb=next(w for w in PJ['walls'][f] if w[0]=='South B')[6][0];x1=XR+off+8;s.chain([0,162,179.5,273.5,sb[1],sb[2],453],m.Y,x1,XR+off-1,'y')
    # ---- inside sizes
    ch=lambda P,y:s.chain(P,m.X,m.Y(y),None,mmtoo=True,h=2.45);cv=lambda P,x:s.chain(P,m.Y,m.X(x),None,'y',h=2.45)
    if f=='gf':ch([9,282],52);ch([291,471],30);ch([9,189],420);ch([198,471],311);cv([9,196.5],34);cv([300,444],30);cv([9,153],448);cv([300,444],424);ch([9,95.5],276);ch([342,441],196);cv([162,222],434);ch([348,441],261);cv([231,291],434);cv([201,291],20);ch([222,282],236);ch([291,339],285)
    if f=='ff':ch([9,196],36);cv([9,196.5],30);ch([200.5,282],14.5);cv([9,77],275);ch([200.5,282],142);cv([81.5,150],275);ch([291,471],30);cv([9,153],448);ch([9,120],428);cv([300,444],24);ch([129,189],356);cv([348,444],183);ch([198,282],433);cv([348,444],276);ch([291,471],428);cv([300,444],446);ch([9,95.5],281);cv([201,291],20);ch([342,441],196);cv([162,222],434);ch([291,441],283);cv([231,291],434);ch([222,282],236);cv([300,339],190)
    # ---- names
    for k,r in rooms(f):
        x,y=SEE[k];a,b,c_,e=box(r,k);small=k in('toilet','toilet2','powder','bath3','bath5','closet4','closet5','closet3','pooja','storage','lobby');h=2.75 if small else 3.7;n=NAME[k]
        L_=n.split(' closet ') if False else [n];X_,Y_=m.X(x),m.Y(y);s.text(X_,Y_+.6,n,h,'B','c',halo=.9)
        if k!='lobby':s.text(X_,Y_-h*.95+.2,f"{area(r['poly']):.0f} sq ft",h*.74,'R','c',MID,halo=.9)
    # ---- door and window tags
    for ff_,w,o,t in OPEN:
        if ff_!=f or t=='O1':continue
        u=(o[1]+o[2])/2;ax,q,th=w[1],w[4],w[5];hx='hex' if t[0] in'WV' else 'o';dd=4.6/m.k
        if w[0] in('Front',):X_,Y_=u,-dd if t!='D1' else -20
        elif w[0]=='Rear':X_,Y_=u,453+dd
        elif w[0]=='North':X_,Y_=-dd,u
        elif w[0].startswith('South'):X_,Y_=480+dd,u
        elif w[0]=='Duct inner':X_,Y_=462,u
        else:X_,Y_={('gf','Bed1/dining'):(204.5,319.5),('gf','Bed2 rear','D2'):(310,146),('gf','Bed2 rear','D3'):(357,146),('gf','Basin/powder'):(333,276),('gf','Living/storage'):(71,190),('ff','Store/pooja'):(135,319.5),('ff','FR rear','D2'):(310,146),('ff','FR rear','D3'):(357,146),('ff','New'):(0,0)}.get((f,w[0]) if (f,w[0],t) not in(('gf','Bed2 rear','D2'),('gf','Bed2 rear','D3'),('ff','FR rear','D2'),('ff','FR rear','D3')) else (f,w[0],t),(None,None))
        if X_ is None:
            X_,Y_={'Bedroom 5/stairs':(59,190),'Bedroom 5/closets':(189,175.5),'Bed3/bath':(315,306),'Lobby/bed3':(297,319.5)}[w[0]]
        s.tag(m.X(X_),m.Y(Y_),t,r=2.35,h=2.15,shape=hx)
    s.level(m.X(248) if f=='gf' else m.X(250),m.Y(180 if f=='gf' else 190),"\u00b10'-0\"" if f=='gf' else "+10'-6\"",'0.00 m' if f=='gf' else '+3.20 m')
    if f=='gf':s.level(m.X(-30),m.Y(-40),"-0'-2\"",'-0.05 m');s.level(m.X(330),m.Y(-90),"-2'-6\"",'-0.76 m');s.text(m.X(462),m.Y(226)-.8,'DUCT',2.4,'M','c',rot=90,halo=.9)
    else:
        for n_,x,y in(('Balcony 5',110,-26),('Balcony 4',392,-26),('Balcony 6',66,476),('Balcony 3',420,476)):s.text(m.X(x),m.Y(y)-1,n_,2.9,'M','c')
    # ---- where the cuts are
    for t,ax,at in(('A','y',256),('C','y',400),('B','x',215),('D','x',370)):cutmark(s,m,t,ax,at,XL-off,XR+off,YB-low,YT+top)
def cutmark(s,m,t,ax,at,xl,xr,yb,yt):
    c=RED
    ends=(((m.X(at),yb-1.5),(m.X(at),yb+3)),((m.X(at),yt+1.5),(m.X(at),yt-3))) if ax=='y' else (((xl-1.5,m.Y(at)),(xl+3,m.Y(at))),((xr+1.5,m.Y(at)),(xr-3,m.Y(at))))
    for (x0,y0),(x1,y1) in ends:
        s.pen(.6,c);s.line(x0,y0,x1,y1);s.pen(.2,c)
        if ax=='y':s.path([(x0,y0-1.3),(x0-3.6,y0),(x0,y0+1.3)],c,False);s.text(x0-5.8,y0-1.3,t,3.6,'B','c',c,halo=.9)
        else:s.path([(x0-1.3,y0),(x0,y0+3.6),(x0+1.3,y0)],c,False);s.text(x0,y0+4.4,t,3.6,'B','c',c,halo=.9)
def furnished(s,f,m):
    outline(s,m,f)
    for a,b,x,y,col in O.get('tint',{}).get(f,[]):s.rect(*m.r(a,b,x,y),col,False)
    if f=='ff':
        for a,b,x,y in O['cl']:s.rect(*m.r(a,b,x,y),TINT['closet'],False)
    stairs(s,m,f,2.5,False);fixtures(s,m,f,None,.38)
    if f=='gf':s.pen(.2);s.rect(*m.r(196,249.5,222,291),(1,.93,.62))
    walls(s,m,f);doors(s,m,f)
    if f=='ff':s.pen(.18,(.62,.45,.1),(2.4,1.4));s.path([(m.X(x),m.Y(y)) for x,y in((198,300),(471,300),(471,444),(198,444))],None);s.pen(.1)
    AT=dict(living=(112,150),kitchen=(394,318),bed1=(125,421),bed2=(343,58),toilet=(391,203),powder=(397,272),storage=(53,250),lobby=(206,321),bed5=(132,150),closet5=(241,38),closet4=(241,121),bath5=(58,244),store=(56,372),pooja=(159,364),bed3=(394,414),closet3=(243,396),bath3=(352,276),bed4=(347,28),toilet2=(391,203))
    for k,r in rooms(f):
        x,y=AT[k];small=k in('toilet','toilet2','powder','bath3','bath5','pooja','storage','lobby','closet4','closet5','closet3');h=2.55 if small else 3.4;n=NAME[k]
        if k in('toilet','toilet2'):h=2.15
        if k=='closet3':s.text(m.X(x)+.8,m.Y(y),n,h,'M','c',rot=90,halo=.93)
        else:s.text(m.X(x),m.Y(y)-h*.35,n,h,'M','c',halo=.93)
    if f=='gf':
        s.text(m.X(249),m.Y(262),'Electrical',2.1,'R','c',MID,halo=.9);s.text(m.X(249),m.Y(256),'cupboard',2.1,'R','c',MID,halo=.9);s.text(m.X(315),m.Y(280),'Basin',2.4,'M','c',halo=.9)
        for n_,x,y in(('Front terrace',85,-28),('Front terrace',400,-28),('Porch',240,-30)):s.text(m.X(x),m.Y(y),n_,2.6,'R','c',MID)
    else:
        for n_,x,y in(('Balcony 5',85,-26),('Balcony 4',385,-26),('Balcony 6',75,476),('Balcony 3',405,476)):s.text(m.X(x),m.Y(y)-1,n_,2.6,'M','c')
def roomlist(s,f,x,y):
    cols=[('Room',47,'l'),('Clear size, ft',38,'l'),('Clear size, m',32,'l'),('Sq ft',17,'r'),('Sq m',17,'r'),('Height',18,'r'),('',5,'l'),('Doors',28,'l'),('Windows',31,'l'),('Window share',26,'r')];rows=[];ta=0
    for k,r in rooms(f):
        a,b,c_,d=box(r,k);A=area(r['poly']);ta+=A;q=r['poly'];D=[];Wn=[];wa=0
        for ff_,w,o,t in OPEN:
            if ff_!=f:continue
            for i in range(len(q)):
                u,v=q[i],q[(i+1)%len(q)]
                hit=(w[1]=='x' and u[1]==v[1] and u[1] in(w[4],w[4]+w[5]) and min(u[0],v[0])-.1<=o[1] and o[2]<=max(u[0],v[0])+.1) or (w[1]=='y' and u[0]==v[0] and u[0] in(w[4],w[4]+w[5]) and min(u[1],v[1])-.1<=o[1] and o[2]<=max(u[1],v[1])+.1)
                if hit:
                    if t[0] in'WV':Wn.append(t);wa+=TYPES[t][2]*TYPES[t][3]/144
                    elif t!='O1':D.append(t)
                    if t[:2]=='SD':Wn.append(t)
        cnt=lambda L_:', '.join((f'{L_.count(t)} x ' if L_.count(t)>1 else '')+t for t in sorted(set(L_))) or '-'
        sl=any(t[:2]=='SD' for t in Wn);share=f'{100*wa/A:.0f}%'+(' + door' if sl else '') if wa else ('glass door' if sl else '-')
        rows.append([NAME[k]+(' *' if k in MAIN else ''),f'{ft(c_-a)} x {ft(d-b)}',f'{m2(c_-a)} x {m2(d-b)}',f'{A:.0f}',f'{sqm(A):.1f}',ft(PJ["ceilings"][f]),'',cnt(D),cnt([t for t in Wn if t[:2]!='SD']),share])
    order=['living','kitchen','bed1','bed2','powder','toilet','storage'] if f=='gf' else ['bed3','closet3','bath3','bed4','closet4','toilet2','bed5','closet5','bath5','store','pooja','lobby'];ks=[k for k,_ in rooms(f)];rows=[rows[ks.index(k)] for k in order]
    if f=='ff':rows[-1][:3]=[NAME['lobby'],"3'-3\" to 5'-0\" wide",'0.99 to 1.52 wide']
    rows.append(['*Total clear floor area','','',f'*{ta:.0f}',f'*{sqm(ta):.1f}','','','','',''])
    yy=s.table(x,y,cols,rows,h=5.3,bold0=True);f=='gf' and s.text(x,yy-4.6,'* Size of the main part. The area is for the whole room, with its passage.' ,2.4,'R',c=MID);return yy,ta

def typelist(s,f,x,y):   # doors and windows on one floor
    from collections import Counter
    n=Counter(t for g,_,_,t in OPEN if g==f and t!='O1');cols=[('Type',16,'l'),('What',66,'l'),('Opening, ft',34,'l'),('Opening, mm',34,'l'),('Sill',18,'r'),('Number',20,'r')];rows=[]
    for t in TYPES:
        if n[t]:a,b,w,h,sl=TYPES[t];rows.append([t,a,b,f'{w*25.4:.0f} x {h*25.4:.0f}',ft(sl) if sl else '-',n[t]])
    return s.table(x,y,cols,rows,h=5.3,bold0=True)
ROOFC=(.90,.80,.735)
def roofplan(s,m):
    R=PJ['roof'];X,Y=m.X,m.Y;d=8.2;XL,XR,YB,YT=X(-70),X(550),Y(-90),Y(501)
    grid(s,m,XL-3*d-9,XR-2,YB-2*d-14,YT-2)
    s.pen(.22);s.path([(X(a),Y(b)) for a,b in((-48,106),(-48,501),(528,501),(528,106))],(.985,.98,.97));s.pen(.12,MID);s.path([(X(a),Y(b)) for a,b in((-39,106),(-39,492),(519,492),(519,106))],None,True,False)
    # slope of the floor to the four pipes
    for (x,y),(u,v) in(((120,160),(-2.8+9,186)),((60,330),(6,293)),((190,330),(202,447)),((330,330),(280,447)),((440,300),(300,430)),((420,150),(290,120))):
        pass
    x0,x1,y0,yr,yc=-70,550,-70,60,106;h=yr-y0;sc=yr+h-yc;s.pen(.22);s.path([(X(a),Y(b)) for a,b in((x0,y0),(x1,y0),(x1,yc),(x0,yc))],ROOFC);s.path([(X(108),Y(-90)),(X(372),Y(-90)),(X(372),Y(-70)),(X(240),Y(49)),(X(108),Y(-70))],(.915,.82,.755));s.pen(.2)
    for a,b in(((x0,y0),(x0+h,yr)),((x1,y0),(x1-h,yr)),((x0+h,yr),(x1-h,yr)),((x1-h,yr),(x1-sc,yc)),((x0+h,yr),(x0+sc,yc)),((240,-90),(240,49))):s.line(X(a[0]),Y(a[1]),X(b[0]),Y(b[1]))
    s.pen(.2,MID,(2,1.2));s.rect(*m.r(236,0,338,98));s.pen(.16,MID,(2,1.2))
    for q in R['tanks']:s.circ(X(q[0]),Y(q[1]),21.75*m.k)
    s.pen(.2);s.line(X(250),Y(98),X(245),Y(133));s.line(X(322),Y(98),X(327),Y(133))
    # stair room: cut above the door
    s.rect(*m.r(77,178,297,314),None);stairs(s,m,'tf',2.5,False);s.pen(.1);walls(s,m,'tf');leaf(s,m,278.5,227,0,90,37)
    s.pen(.2,BLUE,(2,1.2));s.rect(*m.r(138,264,228,302))
    s.pen(.12,MID,(2.4,1.2));s.rect(*m.r(77,178,297,314));s.pen(.1)
    n=R['solar']['each'];g=R['solar']['size'][0]+1.2
    for a,b in R['solar']['at']:
        for i in range(n):
            s.pen(.18);s.rect(*m.r(a,b+i*g,a+84.8,b+i*g+44.6),(.80,.86,.93));s.pen(.05,MID);[s.line(X(a+84.8*j/6),Y(b+i*g),X(a+84.8*j/6),Y(b+i*g+44.6)) for j in range(1,6)]
    for q in R['pipes']:s.pen(.18);s.circ(X(q[0]+(8 if q[0]<0 else 0)),Y(q[1]-(8 if q[1]>400 else 0)),1.5,(1,1,1));s.circ(X(q[0]+(8 if q[0]<0 else 0)),Y(q[1]-(8 if q[1]>400 else 0)),.7,BLUE)
    def fall(x,y,u,v,t):   # arrow that shows which way water runs
        a,b,c_,d_=X(x),Y(y),X(u),Y(v);l=math.hypot(c_-a,d_-b);p,q=(c_-a)/l,(d_-b)/l;s.pen(.2,BLUE);s.line(a,b,c_,d_);s.path([(c_,d_),(c_-p*2.6-q*.95,d_-q*2.6+p*.95),(c_-p*2.6+q*.95,d_-q*2.6-p*.95)],BLUE,False)
        if t:s.text((a+c_)/2,(b+d_)/2+.9,t,2.4,'M','c',BLUE,halo=.85)
    fall(66,160,14,186,'1 in 100');fall(66,322,14,296,'');fall(180,340,202,440,'1 in 100');fall(300,340,280,440,'');fall(400,250,300,335,'1 in 100');fall(420,140,330,175,'')
    fall(20,20,-30,-20,'');fall(120,40,120,-52,'32\u00b0');fall(400,40,400,-52,'32\u00b0');fall(470,20,525,-10,'32\u00b0');fall(400,70,400,100,'');fall(205,-55,140,-62,'');fall(275,-55,340,-62,'')
    s.chain([-48,91,283,528],X,YT+8,YT+1);s.chain([-48,528],X,YT+8+d,None)
    s.chain([-70,108,372,550],X,YB-8,YB-1);s.chain([-70,550],X,YB-8-d,None)
    s.chain([-90,98,192,300,350,501],Y,XL-8,XL-1,'y');s.chain([-90,501],Y,XL-8-d,None,'y')
    s.edge=lambda:s.chain([-90,-70,60,106,501],Y,XR+7,XR+1,'y')   # drawn after the picture beside it
    s.chain([-34,50.8,80,164.8],X,Y(343),None,h=2.4);s.chain([290,374.8,410,494.8],X,Y(343),None,h=2.4)
    s.level(X(440),Y(296),"+21'-0\"",'+6.40 m');s.level(X(470),Y(36),"+29'-11\"",'ridge, +9.12 m');s.level(X(486),Y(-62),"+23'-2\"",'eaves, +7.08 m')
    for t,x,y,z in(('Roof terrace',400,215,3.6),('Tank room',287,14,2.7),('2 x 1,000 litres',287,6,2.2),('Solar panels',392,470,2.7),('Stair room',248,247,2.7),('Sunroof',183,291,2.4),('Tiled slope',40,-8,3.2),('Triangle over the entrance',240,-83,2.4)):s.text(X(x),Y(y)-1,t,z,'B' if z>3 else 'M','c',halo=.88)
    for t,ax,at in(('A','y',256),('C','y',400),('B','x',215),('D','x',370)):cutmark(s,m,t,ax,at,X(-70),X(550),YB,YT)
