"""Plans 13, 14 and 15: two-storey bungalow with the arched porch on the left, sloped slate roof, 11'-6" ceilings. Walls, doors, rooms and furniture.
Plan inches. x: right (south), y: up (east, rear). Ground floor finish is 0, upper floor finish is 146."""
import math
CEIL=138;FU=146
def it(f,t,x,y,r,w,d,**k):return dict(floor=f,room='',type=t,x=x,y=y,rot=r,w=w,d=d,**k)
def bed(f,x,y,r,w=72,side=17.2,rw=34,sides=(1,1)):
    a=math.radians(r);c,s=math.cos(a),math.sin(a);R=lambda u,v:(x+u*c-v*s,y+u*s+v*c)
    return [it(f,'rug',*R(0,56),r,w+rw,62),it(f,'bed',x,y,r,w,78)]+[it(f,'bedside',*R(k*(w/2+side/2+1.6),9),r,side,side,round=1) for k,on in zip((-1,1),sides) if on]
def vanity(f,x,y,r,w=46):a=math.radians(r);return [it(f,'vanity',x,y,r,w,17),it(f,'stool',x-math.sin(a)*27,y+math.cos(a)*27,0,15,15,round=1)]
def table(f,x,y,n,along='y',d=42):   # dining table for 2n+2
    L=n*25+14;o=[]
    for k in range(n):
        u=(k-(n-1)/2)*25
        for s in(-1,1):o.append(it(f,'chair',*((x+s*(d/2+15),y+u) if along=='y' else (x+u,y+s*(d/2+15))),({1:90,-1:-90} if along=='y' else {1:180,-1:0})[s],19,19))
    for s in(-1,1):o.append(it(f,'chair',*((x,y+s*(L/2+15)) if along=='y' else (x+s*(L/2+15),y)),({1:180,-1:0} if along=='y' else {1:90,-1:-90})[s],19,19))
    return o+[it(f,'table8',x,y,0 if along=='x' else 90,L,d)]
plant=lambda f,x,y,r=11:it(f,'plant',x,y,0,12,12,round=1,leaf=r)
D=lambda a,b,h,s:('D',a,b,h,s)     # door between a and b, hinge at a or b, opening to + or -
FR=lambda a,b,s:('F',a,b,s)        # glazed double door
class Plan:
    def inside(s):   # everything inside the outside walls
        a,b=s.G['rec'];m=s.G['mid']-9;F=s.G['F'];return [(9,9),(a-9,9),(a-9,57),(b+9,57),(b+9,9),(m,9),(m+9,9),(m+9,F+9),(s.W-9,F+9),(s.W-9,s.H-9),(9,s.H-9)]
    def __init__(s,no,name,W,H,G):s.no,s.name,s.W,s.H,s.G=no,name,W,H,G;s.walls=dict(gf=[],ff=[]);s.doors=dict(gf=[],ff=[]);s.items=[];s.R=dict(gf={},ff={});s.rails=[];s.void=None;s.beams=dict(gf=[],ff=[])
    def w(s,fl,n,ax,a,b,q,*ops,t=4.5):
        for f in(('gf','ff') if fl=='both' else (fl,)):
            o2=[]
            for o in ops:
                if o[0] not in'DF':o2.append(list(o));continue
                u,v=o[1],o[2];side=o[-1];face=q+t if side=='+' else q;up=90 if side=='+' else 270;rt=0 if side=='+' else 180
                if o[0]=='D':
                    o2.append(['D2' if v-u>34 else 'D3',u,v]);h=o[3];e=u+.6 if h=='a' else v-.6;wi=v-u-2.4
                    s.doors[f].append((e,face,up,0 if h=='a' else 180,wi) if ax=='x' else (face,e,rt,90 if h=='a' else 270,wi))
                else:
                    o2.append(['main',u,v]);wi=(v-u)/2-1.2
                    for e,c in((u+.6,0),(v-.6,180)):s.doors[f].append((e,face,up,c,wi) if ax=='x' else (face,e,rt,c+90,wi))
            s.walls[f].append([n,ax,a,b,q,t,o2])
    def room(s,f,k,n,q,at,/,**o):   # q: box or outline, at: where the name goes
        if not isinstance(q[0],(tuple,list)):a,b,c,d=q;o.setdefault('main',q);q=[(a,b),(c,b),(c,d),(a,d)]
        s.R[f][k]=(n,q,dict(at=at,**o))
    def shell(s,left,rec,mid,F,win):   # outside walls, same on both floors. left: bay wall, rec: recess, mid: right edge of the middle bay, F: front of the right bay
        W,H=s.W,s.H;a,b=rec
        for f in('gf','ff'):
            g=win[f];E=lambda n,ax,p,q,r,*o:s.w(f,'E '+n,ax,p,q,r,*o,t=9)
            E('front left','x',0,a,0,*g['fl']);E('recess side','y',9,57,a-9);E('recess','x',a,b,48,*g['rec']);E('mid side','y',0,57,b);E('front mid','x',b+9,mid,0,*g['mid']);E('jog','y',F,9,mid);E('front right','x',mid+9,W,F,*g['fr']);E('right','y',F+9,H-9,W-9,*g['r']);E('rear','x',0,W,H-9,*g['b']);E('left','y',9,H-9,0,*g['l'])
BATH=dict(bath=1)
def bathset(f,x0,y0,x1,y1,door):   # 8'-6" wide bathroom: shower at the window end, door side '-' (below) or '+' (above)
    H=y1-y0;dn=door=='-'   # fixtures on the wall away from the door
    yy,r=(y1,180) if dn else (y0,0);return [it(f,'basin',x0+20,yy,r,30,19),it(f,'wc',x0+50,yy,r,16,27),it(f,'shower',x1,(y0+y1)/2,90,H,36),it(f,'screen',x1-37.5,y0 if not dn else y1-38,90,38,1.5)]
# ================================================================ Plan 13
def plan13():
    p=Plan(13,"The engineer's layout, made bigger",582,531,dict(left=237,rec=(237,321),mid=420,F=-24,porch=(-36,354),pier=(147,171)))
    p.shell(237,(237,321),411,-24,dict(
        gf=dict(fl=[('w',36,132)],rec=[('main',249,309)],mid=[('w',370,400)],fr=[('w',456,528)],r=[('w',46,106),('w',208,238),('w',296,326),('w',423,483)],b=[('w',135,207),('sl',296,368),('w',452,512)],l=[('w',20,68),('w',192,240),('w',279,327),('w',399,429)]),
        ff=dict(fl=[FR(82,154,'-')],rec=[FR(255,303,'-')],mid=[('w',370,400)],fr=[FR(456,528,'-')],r=[('w',46,106),('w',208,238),('w',296,326),('w',407,479)],b=[('w',135,207),('w',292,322),('sl',428,500)],l=[('w',82,178),('w',279,327),('w',399,429)])))
    p.doors['gf']+=[(249.6,57,90,0,28.8),(308.4,57,90,180,28.8)]
    w=p.w
    w('gf','Living/bed 2','y',57,174,321,t=9);w('gf','Bed 2/hall','x',321,573,174,D(333,372,'a','-'),D(482,512,'a','+'),t=9);w('gf','Closet 2','y',9,96,406.5,('open',34,66));w('gf','Closet 2 back','x',330,411,96)
    w('gf','Hall/store','y',183,264,400.5,D(190,220,'b','+'));w('gf','Store/bath','y',183,354,466.5,D(314,344,'a','+'));w('both','Baths','x',400.5,573,264)
    w('gf','Rear wall','x',9,573,354,D(214,253,'b','+'),('open',285,390),t=9)
    for f in('gf','ff'):w(f,'Bed/bath rear','y',363,522,81,D(421,451,'b','-'),('open',465,495));w(f,'Bath/closet rear','x',9,81,459);w(f,'Bed rear/dining','y',363,522,259.5,t=9)
    w('ff','Hall/lobby','y',57,174,321,('open',104,166),t=9);w('ff','Bed 4 rear','x',321,573,174,('open',420,450),D(482,512,'a','+'),t=9);w('ff','Pooja side','y',9,174,406.5,D(114,153,'b','+'));w('ff','Pooja front','x',330,406.5,96,('open',350,386))
    w('ff','Hall/closets','y',183,354,400.5);w('ff','Closets/baths','y',183,354,466.5)
    w('ff','Rear wall','x',9,573,354,D(214,253,'b','+'),D(288,318,'a','+'),D(357,396,'a','+'),('open',420,450),D(482,512,'a','-'),t=9);w('ff','Store 2/bed 3','y',363,522,345,t=9)
    p.stair=dict(box=(9,252,181,354),ax='x',start=181,land=(9,60),lanes=((252,300),(306,354)),sg=-1)
    p.rails=[((9,252),(181,252)),((181,252),(181,303))];p.beams['gf']=[((321,183),(330,354)),((9,243),(321,252))]
    g=p.room
    g('gf','living','Living room',[(9,9),(228,9),(228,57),(321,57),(321,252),(9,252)],(262,160),main=(9,9,321,252),big=1);g('gf','hall','Hall',[(321,183),(400.5,183),(400.5,268.5),(466.5,268.5),(466.5,354),(181,354),(181,252),(321,252)],(300,303))
    g('gf','bed2','Bedroom 2',[(420,-15),(573,-15),(573,174),(330,174),(330,100.5),(411,100.5),(411,9),(420,9)],(472,132),main=(411,-15,573,174));g('gf','closet2','Walk-in closet 2',(330,9,406.5,96),(368,42),c=1)
    g('gf','store1','Storage 1',(405,183,466.5,264),(436,236));g('gf','bath2','Bathroom 2',(471,183,573,264),(512,222),**BATH);g('gf','powder','Guest bathroom',(471,268.5,573,354),(512,304),**BATH)
    g('gf','bath1','Bathroom 1',(9,363,81,459),(50,392),**BATH);g('gf','closet1','Closet 1',(9,463.5,81,522),(46,483),c=1);g('gf','bed1','Bedroom 1',(85.5,363,259.5,522),(140,397));g('gf','kitchen','Kitchen and dining',(268.5,363,573,522),(410,388),k=1)
    g('ff','lounge','Family lounge',[(9,9),(228,9),(228,57),(321,57),(321,252),(9,252)],(262,160),main=(9,9,321,252),l=1,big=1);g('ff','hall','Upper hall',[(321,183),(400.5,183),(400.5,354),(181,354),(181,252),(321,252)],(300,303));g('ff','pooja','Pooja',(330,9,406.5,96),(368,48),p=1);g('ff','lobby','Lobby',(330,100.5,406.5,174),(362,137))
    g('ff','bed4','Bedroom 4',[(420,-15),(573,-15),(573,174),(411,174),(411,9),(420,9)],(486,150),main=(411,-15,573,174));g('ff','closet4','Closet 4',(405,183,466.5,264),(436,212),c=1);g('ff','bath4','Bathroom 4',(471,183,573,264),(512,222),**BATH);g('ff','closet3','Closet 3',(405,268.5,466.5,354),(436,320),c=1);g('ff','bath3','Bathroom 3',(471,268.5,573,354),(512,308),**BATH)
    g('ff','bath5','Bathroom 5',(9,363,81,459),(50,392),**BATH);g('ff','closet5','Closet 5',(9,463.5,81,522),(46,483),c=1);g('ff','bed5','Bedroom 5',(85.5,363,259.5,522),(140,397));g('ff','store2','Storage 2',(268.5,363,345,522),(310,447));g('ff','bed3','Bedroom 3',(354,363,573,522),(500,399))
    I=p.items
    for f in('gf','ff'):
        I+=bed(f,573,76,90)+bed(f,259.5,459,90)+[it(f,'rack',45,522,180,71,24),it(f,'basin',9,379,-90,26,18),it(f,'wc',9,407,-90,16,27),it(f,'shower',26.5,459,180,35,36)]
        I+=bathset(f,471,183,573,264,'-')
    I+=bathset('gf',471,268.5,573,354,'-')[2:4]+[it('gf','wc',497,268.7,0,16,27),it('gf','basin',520,268.7,0,24,18)];I+=bathset('ff',471,268.5,573,354,'+')
    I+=[it('gf','sofa',214,130,90,120,37,n=4),it('gf','sofa',112,9,0,92,36,n=3),it('gf','sofa',112,248,180,92,36,n=3),it('gf','rug',110,130,0,136,140),it('gf','coffee',110,130,90,58,32),it('gf','console',9,130,-90,92,18),plant('gf',30,26,13),plant('gf',300,236,13),it('gf','console0',321,132,90,60,14),
        it('gf','rack',368,9,0,76,24),it('gf','shelf',368,96,180,76,16),it('gf','shelf',464,-15,0,80,14),it('gf','shelf',436,264,180,61,16),it('gf','basin',434,354,180,30,19)]+table('gf',322,442,2,'x')
    I+=[it('gf','counter',561,457.5,0,24,129),it('gf','counter',489,510,0,120,24),it('gf','sink',482,522,180,32,19),it('gf','hob',573,453,90,30,20),it('gf','fridge',556,363,0,33,29),it('gf','tall',494,363,0,86,24),it('gf','island',467,434,0,62,30)]
    I+=[it('ff','sofa',9,130,-90,110,36,n=4),it('ff','sofa',84,248,180,84,35,n=2),it('ff','rug',106,130,0,112,124),it('ff','coffee',102,130,90,50,28),it('ff','armchair',190,100,90,31,30,round=1),it('ff','armchair',190,160,90,31,30,round=1),it('ff','console0',321,80,90,34,13),plant('ff',24,24),plant('ff',214,24),it('ff','mandir',368,9.5,0,52,20),it('ff','rug',368,60,0,46,30),
        it('ff','rack',436,264,180,61,24),it('ff','rack',436,268.5,0,61,24),it('ff','shelf',268.5,457,-90,126,16)]+bed('ff',354,461,-90,side=15)+vanity('ff',573,496,90,40)+[it('ff','sofa',411,40,-90,58,28,n=2)]
    p.verandah=(262,531,582,631);p.balF=(430,-76,554,-24);p.balR=('Balcony 3',(345,531,582,587));p.balname='Balcony 4';p.util=(480,531,582,631)
    p.good=['Same arrangement as the engineer drew, so he can check it quickly.','Living room 26\' x 20\'-3", open to the hall and the stairs, so it feels bigger than it measures.','Each bathroom upstairs is right above one downstairs.','Upstairs lounge opens to the big front terrace.','Kitchen stays in the south-east corner.']
    p.bad=['People cross the living room to reach the kitchen and both bedrooms.','Bedroom 1 has a window on one side only.','Pooja is upstairs, so older people have to climb.']
    return p
# ================================================================ Plans 14 and 15 share the right side: two bedrooms, two bathrooms, two closets
def rightside(p,x,X):   # x: left wall face, X: right wall face
    w=p.w;I=p.items;m=x+67.5
    for f in('gf','ff'):
        w(f,'Spine','y',-15,p.H-9,x-9,D(96,135,'b','+'),D(324,363,'a','+'),t=9)
        w(f,'Bed front/baths','x',x,X,153,('open',x+18,x+50),D(m+11,m+41,'a','+'),t=9);w(f,'Closets/baths','y',162,310.5,m);w(f,'Bath/bath','x',x,X,234);w(f,'Baths/bed rear','x',x,X,310.5,('open',x+18,x+50),D(m+11,m+41,'a','-'),t=9)
        I+=[it(f,'rack',x+33.5,234,180,67,24),it(f,'rack',x+33.5,238.5,0,67,24)]+bathset(f,m+4.5,162,X,234,'-')+bathset(f,m+4.5,238.5,X,310.5,'+')
        I+=bed(f,X,62,90)+bed(f,X,404,90);I+=vanity(f,x,418,-90)
        a,b=('bed2','bed1') if f=='gf' else ('bed4','bed5');n=lambda k:k[-1]
        p.room(f,a,'Bedroom '+n(a),(x,-15,X,153),(x+52,106));p.room(f,b,'Bedroom '+n(b),(x,319.5,X,p.H-9),(x+62,346))
        for k,y0,y1 in((a,162,234),(b,238.5,310.5)):p.room(f,'closet'+n(k),'Closet '+n(k),(x,y0,m,y1),(x+33.5,y0+22 if k==a else y1-26),c=1);p.room(f,'bath'+n(k),'Bathroom '+n(k),(m+4.5,y0,X,y1),(m+40,y0+30 if k==a else y1-36),bath=1)
def staircore(p,x0,x1):
    w=p.w;xm=(x0+x1)/2
    for f in('gf','ff'):w(f,'Stairs rear','x',x0,x1,310.5,t=9)
    w('gf','Under stairs','x',x0,xm+3,141,D(x0+8,x0+38,'a','+'));w('gf','Under stairs side','y',145.5,262,xm-2.25);p.items+=[it('gf','shelf',x0,226,-90,70,14)]
    p.stair=dict(box=(x0,141,x1,310.5),ax='y',start=141,land=(262,310.5),lanes=((xm+3,x1),(x0,xm-3)),sg=1)
def plan14():
    p=Plan(14,'Both ground floor bedrooms on one side',624,492,dict(left=237,rec=(237,321),mid=441,F=-24,porch=(-36,354),pier=(147,171)))
    p.shell(237,(237,321),432,-24,dict(
        gf=dict(fl=[('w',36,132)],rec=[('main',249,309)],mid=[('w',376,406)],fr=[('w',492,564)],r=[('w',32,92),('w',183,213),('w',259,289),('w',374,434)],b=[('w',20,80),D(112,151,'b','+'),('sl',208,280),('w',366,396),('w',492,564)],l=[('w',18,66),('w',206,254),('w',294,324),('w',386,446)]),
        ff=dict(fl=[FR(82,154,'-')],rec=[FR(255,303,'-')],mid=[('w',376,406)],fr=[FR(492,564,'-')],r=[('w',32,92),('w',183,213),('w',259,289),('w',374,434)],b=[('w',38,68),('sl',178,250),('w',351,411),('w',492,564)],l=[('w',48,138),('w',214,244),('w',360,408)])))
    p.doors['gf']+=[(249.6,57,90,0,28.8),(308.4,57,90,180,28.8)]
    for f in('gf','ff'):p.walls[f]=[q for q in p.walls[f] if q[0]!='E jog']
    w=p.w;rightside(p,441,615);staircore(p,330,432)
    for f in('gf','ff'):[q for q in p.walls[f] if q[0]=='Spine'][0][2]=-24
    w('gf','Mid wall','y',57,483,321,('open',92,140),('open',323,366),t=9);w('gf','Pooja front','x',330,432,84,('open',352,388));w('gf','Wash/bath 3','x',330,432,400,D(396,426,'b','+'))
    w('gf','Living rear','x',9,321,273,('open',186,306),t=9);w('gf','Kitchen side','y',282,483,159,('open',386,446),t=9);w('gf','Pantry','x',9,159,336,D(122,152,'b','-'))
    w('ff','Mid wall','y',57,483,321,('open',92,140),('open',323,366),t=9);w('ff','Study front','x',330,432,367.5,D(341,380,'a','+'))
    w('ff','Bed 3 side','y',57,273,228,D(128,167,'b','-'),t=9);w('ff','Bed 3 rear','x',9,228,177,D(70,100,'b','+'),('open',150,186),t=9);w('ff','Bath 3/closet 3','y',186,273,111);w('ff','Lounge front','x',9,321,273,('open',240,318),t=9);w('ff','Store 2','y',282,483,99,D(290,329,'a','-'),t=9)
    g=p.room
    g('gf','living','Living room',[(9,9),(228,9),(228,57),(321,57),(321,273),(9,273)],(100,70),main=(9,9,321,273),big=1);g('gf','pooja','Pooja',(330,9,432,84),(381,44),p=1);g('gf','store1','Storage 1',(330,145.5,378.75,262),(357,246));g('gf','hall','Passage',(330,319.5,432,400),(390,384))
    g('gf','bath3','Guest bathroom',(330,404.5,432,483),(372,436),bath=1);g('gf','dining','Dining',(168,282,321,483),(200,302),k=1);g('gf','kitchen','Kitchen',(9,340.5,159,483),(112,420),k=1);g('gf','pantry','Pantry',(9,282,159,336),(70,318))
    g('gf','lob','Stair hall',(330,88.5,432,141),(366,116));g('ff','lob','Window seat',(330,9,432,141),(381,50))
    g('ff','bed3','Bedroom 3',(9,9,228,177),(160,138));g('ff','bath3','Bathroom 3',(9,186,111,273),(44,236),bath=1);g('ff','closet3','Walk-in closet 3',(115.5,186,228,273),(172,216),c=1);g('ff','hall','Upper hall',(237,57,321,273),(279,150))
    g('ff','lounge','Family lounge',(108,282,321,483),(214,302),l=1,big=1);g('ff','store2','Storage 2',(9,282,99,483),(54,400));g('ff','hall2','Passage',(330,319.5,432,367.5),(381,343));g('ff','study','Study',(330,372,432,483),(392,412))
    I=p.items
    I+=[it('gf','sofa',214,140,90,124,37,n=4),it('gf','sofa',118,9,0,92,36,n=3),it('gf','sofa',108,269,180,92,36,n=3),it('gf','rug',112,140,0,140,156),it('gf','coffee',112,140,90,60,34),it('gf','console',9,140,-90,96,18),plant('gf',26,24,13),plant('gf',26,256,13),it('gf','console0',321,190,90,64,14),it('gf','armchair',204,46,140,31,30,round=1),it('gf','mandir',381,9.5,0,56,20),it('gf','rug',381,56,0,50,32),
        it('gf','basin',330,384,-90,28,19),it('gf','shower',330,430,-90,50,36),it('gf','wc',389,483,180,16,27),it('gf','basin',417,483,180,24,18)]+table('gf',244,392,3,'y')
    I+=[it('gf','counter',21,426.5,0,24,113),it('gf','counter',69,471,0,72,24),it('gf','sink',9,416,-90,32,19),it('gf','hob',62,483,180,30,20),it('gf','fridge',26,340.5,0,33,29),it('gf','island',92,385,90,54,28),it('gf','shelf',9,309,-90,54,16),it('gf','shelf',60,282,0,66,14),it('gf','shelf',168,390,-90,0.1,0.1)][:-1]
    I+=bed('ff',9,93,-90)+vanity('ff',228,88,90,44)+[it('ff','sofa',118,177,180,60,28,n=2)][:0]+[it('ff','armchair',206,44,120,31,30,round=1),it('ff','shower',26.5,273,180,35,40),it('ff','wc',62,273,180,16,27),it('ff','basin',92,273,180,30,19),it('ff','rack',163,273,180,94,24),it('ff','shelf',228,212,90,50,15),
        it('ff','sofa',321,418,90,90,36,n=3),it('ff','sofa',108,418,-90,90,36,n=3),it('ff','rug',214,418,0,110,92),it('ff','coffee',214,418,0,50,28),it('ff','console0',279,57.2,0,0.1,0.1),plant('ff',122,473,9),plant('ff',306,473,9),it('ff','shelf',9,316,-90,64,16),it('ff','shelf',99,408,90,146,16),it('ff','desk',381,483,180,70,24),it('ff','stool',381,446,0,18,18,round=1),it('ff','shelf',432,420,90,80,13),it('ff','bench',381,9,0,92,22)]
    p.items=[i for i in I if i['w']>1]
    p.verandah=(0,492,330,592);p.balF=(460,-76,596,-24);p.balR=('Balcony 5',(108,492,330,548));p.balname='Balcony 4';p.util=(0,492,152,592);p.beams['gf']=[((9,177),(228,186)),((228,57),(237,273))]
    p.rails=[((378,141),(432,141))]
    p.good=["Living room 26' x 22', closed off from the stairs and the kitchen.",'Bedrooms 1 and 2 are on the quiet right side, away from the kitchen.','Pooja on the ground floor, next to the main door, with its own front window.','Separate kitchen with a pantry and a back door to the wash area.','Walls of the right side stand on top of each other, which makes building easier.']
    p.bad=['Kitchen is in the north-east corner, not in the south-east as the engineer drew it.','Bathroom 3 is above a corner of the living room. Its pipes run down the left outside wall.','The front terrace opens from Bedroom 3 and the hall, not from the lounge.']
    return p
def plan15():
    p=Plan(15,'Open hall with a double-height living room',594,498,dict(left=207,rec=(207,291),mid=411,F=-24,porch=(-36,324),pier=(132,156)))
    p.shell(207,(207,291),402,-24,dict(
        gf=dict(fl=[('w',28,124)],rec=[('main',219,279)],mid=[('w',346,376)],fr=[('w',462,534)],r=[('w',32,92),('w',183,213),('w',259,289),('w',374,434)],b=[('w',27,57),('sl',100,172),('w',236,296),D(352,391,'b','+'),('w',462,534)],l=[('w',18,66),('w',206,254),('w',326,398),('w',443,473)]),
        ff=dict(fl=[('w',67,139)],rec=[FR(225,273,'-')],mid=[('w',346,376)],fr=[FR(462,534,'-')],r=[('w',32,92),('w',183,213),('w',259,289),('w',374,434)],b=[('w',67,139),('sl',268,340),('w',462,534)],l=[('w',18,66),('w',148,196),('w',243,273),('w',326,374)])))
    p.doors['gf']+=[(219.6,57,90,0,28.8),(278.4,57,90,180,28.8)]
    for f in('gf','ff'):p.walls[f]=[q for q in p.walls[f] if q[0]!='E jog']
    w=p.w;rightside(p,411,585);staircore(p,300,402)
    for f in('gf','ff'):[q for q in p.walls[f] if q[0]=='Spine'][0][2]=-24
    w('both','Mid wall','y',57,319.5,291,('open',92,140),t=9)
    w('gf','Bath 3 rear','x',300,402,84,D(310,340,'a','-'));w('ff','Store 2 rear','x',300,402,84,D(310,340,'a','-'))
    w('gf','Kitchen side','y',367.5,489,198,('open',398,456),t=9);w('gf','Kitchen front','x',207,402,367.5,('open',316,356));w('gf','Pooja front','x',9,79.5,424.5);w('gf','Pooja side','y',429,489,75,('open',440,476))
    w('ff','Bath 3 front','x',9,207,216,t=9);w('ff','Bath 3/closet 3','y',225,291,111);w('ff','Bed 3 front','x',9,207,291,D(70,100,'b','-'),('open',140,172),t=9);w('ff','Bed 3 side','y',225,489,198,D(306,345,'a','-'),t=9)
    g=p.room
    g('gf','living','Living room',[(9,9),(198,9),(198,57),(291,57),(291,291),(9,291)],(92,82),main=(9,9,291,291),big=1);g('gf','bath3','Guest bathroom',(300,9,402,84),(338,46),bath=1);g('gf','store1','Storage 1',(300,145.5,348.75,262),(327,246));g('gf','lob','Stair hall',(300,88.5,402,141),(336,116))
    g('gf','hall','Passage',[(207,291),(291,291),(291,319.5),(402,319.5),(402,367.5),(207,367.5)],(262,340));g('gf','dining','Dining',[(9,291),(207,291),(207,319.5),(198,319.5),(198,489),(79.5,489),(79.5,424.5),(9,424.5)],(40,308),main=(9,291,198,489),k=1);g('gf','pooja','Pooja',(9,429,75,489),(44,458),p=1);g('gf','kitchen','Kitchen',(207,372,402,489),(330,404),k=1)
    g('ff','hall','Upper hall',[(198,57),(291,57),(291,319.5),(207,319.5),(207,216),(198,216)],(249,190));g('ff','lob','Stair hall',(300,88.5,402,141),(336,116));g('ff','store2','Storage 2',(300,9,402,84),(362,46));g('ff','bath3','Bathroom 3',(9,225,111,291),(64,268),bath=1);g('ff','closet3','Closet 3',(115.5,225,198,291),(157,244),c=1)
    g('ff','bed3','Bedroom 3',(9,300,198,489),(140,334));g('ff','lounge','Family lounge',(207,319.5,402,489),(304,344),l=1,big=1);p.void=(9,9,198,216)
    I=p.items
    I+=[it('gf','sofa',190,150,90,124,37,n=4),it('gf','sofa',104,9,0,92,36,n=3),it('gf','sofa',104,287,180,92,36,n=3),it('gf','rug',98,150,0,128,168),it('gf','coffee',98,150,90,60,34),it('gf','console',9,138,-90,96,18),plant('gf',26,24,13),plant('gf',26,276,13),it('gf','console0',291,200,90,64,14),
        it('gf','shower',383.5,9,0,37,48),it('gf','wc',316,9,0,16,27),it('gf','basin',340,9,0,26,18),it('gf','mandir',9.5,466,-90,40,19)]+table('gf',116,368,3,'y')[:0]+table('gf',108,364,3,'x')
    I+=[it('gf','counter',214.5+33,477,0,79,24),it('gf','counter',318,477,0,62,24),it('gf','sink',266,489,180,32,19),it('gf','hob',322,489,180,30,20),it('gf','fridge',386,372,0,32,29),it('gf','tall',262,372,0,104,24),it('gf','island',284,418,0,70,28)]
    I+=[it('ff','shower',26.5,291,180,35,40),it('ff','wc',60,225.2,0,16,27),it('ff','basin',90,225.2,0,28,18),it('ff','rack',157,225,0,82,24)]+bed('ff',9,416,-90)+vanity('ff',198,420,90,46)
    I+=[it('ff','sofa',402,412,90,96,36,n=3),it('ff','sofa',207,412,-90,90,36,n=3),it('ff','rug',304,412,0,100,92),it('ff','coffee',304,412,0,46,28),plant('ff',222,474),plant('ff',388,474),it('ff','shelf',351,9,0,100,16),it('ff','shelf',402,58,90,50,16),it('ff','console0',291,200,90,64,14),plant('ff',276,72)]
    p.items=I
    p.verandah=(90,498,402,598);p.balF=(430,-76,566,-24);p.balR=('Balcony 5',(213,498,402,554));p.balname='Balcony 4';p.util=(300,498,402,598);p.beams['gf']=[((9,291),(291,300)),((198,57),(207,291)),((9,216),(198,225))]
    p.rails=[((200,57),(200,216)),((348,141),(402,141))]
    p.good=["Living and dining make one hall, 23'-6\" wide and 40 feet long, from the porch to the garden.",'Half of the living room is open up to the roof, 23\'-8" high. The tall front windows bring light over the porch.','The upper hall looks down into the living room.','Pooja in the north-east corner, next to the dining area.','Bedrooms 1 and 2 are on the quiet right side.']
    p.bad=['The opening takes about 270 sq ft away from the upper floor.','A double-height room costs more to cool, and noise goes up to the bedrooms.','Kitchen is in the middle of the back and has windows on one side only.']
    return p
PLANS=[plan13,plan14,plan15]
