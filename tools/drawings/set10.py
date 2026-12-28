"""Draws the whole drawing set of Plan 10 (A1 sheets):  python3 tools/drawings/set10.py  ->  plans/Plan_10.pdf
   Sizes come from plans/plan_10.json. Elevations, sections and details come from the 3D model (first: FOR=drawing node model/scene.mjs && python3 tools/drawings/views.py)."""
import sys,os,importlib.util;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
_s=importlib.util.spec_from_file_location('options10',HERE+'/options.py');OP=importlib.util.module_from_spec(_s);_s.loader.exec_module(OP)
import plans as PL
from collections import Counter
PJ=json.load(open(ROOT+'/plans/plan_10.json'));P=OP.plan10();PL.PJ=PJ;K=PL.K50;N=10;SC='1:50, A3 1:100';RP=PJ['roof'];WATER=(.12,.42,.72);DRAIN=(.50,.33,.18);RAIN=(.10,.55,.42);POWER=(.78,.22,.16);EC=(1,.93,.62)
import faces as FC
FF,TF=FC.FF,FC.TF;CG=PJ['ceilings']['gf'];TOP=TF+PJ['ceilings']['tf'];UPX=42;EDGE=237+55.4*.7+UPX;EAVE=TOP+21;RIDGE=EAVE+64*.6
# ---------------------------------------------------------------- types of doors and windows
PL.TYPES.clear();PL.TYPES.update(D1=('Main door, two leaves',"5'-0\" x 8'-0\"",60,96,0),D2=('Room door',"3'-3\" x 8'-0\"",39,96,0),D3=('Bathroom door',"2'-6\" x 8'-0\"",30,96,0),D4=('Kitchen back door, glazed',"3'-3\" x 8'-0\"",39,96,0),D5=('Stair room door, glazed',"3'-3\" x 7'-0\"",39,84,0),D6=('Tank room door',"3'-3\" x 7'-0\"",39,84,0),SD1=('Sliding glass door',"8'-0\" x 8'-8\"",96,104,0),SD2=('Sliding glass door',"6'-0\" x 8'-8\"",72,104,0),
 W1=('Window, four panes',"8'-0\" x 5'-8\"",96,68,36),W2=('Window, three panes',"6'-0\" x 5'-8\"",72,68,36),W3=('Window, three panes',"5'-0\" x 5'-8\"",60,68,36),W4=('Window, rooms on the roof',"2'-6\" x 3'-0\"",30,36,36),V1=('High window',"2'-6\" x 2'-6\"",30,30,74),RL=('Sunroof',"7'-6\" x 3'-4\"",90,40,0))
def kind(w,o):
    n,b=o[0],o[2]-o[1]
    if n=='main':return 'D1'
    if n=='D2':return 'D4' if w[0]=='Rear' else ('D5' if o[1]==236 else 'D6') if w[0]=='Hall rear' else 'D2'
    if n=='sl':return {96:'SD1',72:'SD2'}[b]
    if n=='w':return 'W4' if len(o)>3 else {96:'W1',72:'W2',60:'W3',30:'V1'}[b]
    return 'O1' if n=='open' else n
PL.kind=kind;OPEN=[(f,w,o,kind(w,o)) for f in('gf','ff','tf') for w in PJ['walls'][f] for o in w[6]]+[('tf',['Roof','x',110,200,0,0,[]],['RL',110,200],'RL')];PL.OPEN=OPEN
OP.info=lambda p:PJ;OP.N=N
CUTS=(('A','y',256),('C','y',400),('B','x',218),('D','x',370))
GOOD=dict(living=(9,9,282,291))
def cupboard(s,m):s.pen(.2);s.rect(*m.r(203,266,225,291),EC);s.text(m.X(214),m.Y(278.5)-.8,'EC',2.3,'M','c')
def pipes(s,m):
    for x,y in RP['pipes']:s.pen(.15);s.circ(m.X(x),m.Y(y),.9,BLUE)
def floor(s,f):
    gf=f=='gf';R=OP.GFR if gf else P['R'];no='A-01' if gf else 'A-02'
    notes=['Use the written sizes. Do not measure from the print.','Feet and inches lead. Millimeters are converted.','Room sizes are between bare brick walls, before plaster. Ceilings are 11\'-6" clear.','Outside walls 9" (230 mm) brick. Inside walls 9" or 4\u00bd" (115 mm).']
    notes+=[OP.ENG,'The stairs keep the engineer\'s shape: 25 steps, now 5.84" (148 mm) high because of the higher ceiling.','The space under the stairs is closed: storage and the electrical cupboard (EC), doors facing the passage.','Bathroom 1: the engineer\'s label says 8\'-3", his drawing measures 7\'-9". Please confirm.','Porch, terrace, outside steps, furniture and the open screen on the right are proposals.'] if gf else ['No bathroom above the kitchen or dining area. No bathroom next to the pooja.','Bathroom 3 is above 1, bathroom 4 above 2. Bathroom 5 is over the foot of the stairs.','The stairs go on to the roof: 22 steps, 6\u00be" (171 mm) high, 10" deep.','The slab stays open above the whole staircase, 13\'-4" x 8\'-0".']
    key=[('l',.6,'Where a section is cut (sheet A-05)',RED),('l',.1,'Grid line on the middle of a wall',RED,(4,1,.6,1)),('t','D2','Door type, see sheet A-07','o'),('t','W1','Window type, see sheet A-07','hex'),('c',BLUE,'Rain pipe'),('c',OP.BA,'Bathroom')]+([('c',OP.KI,'Kitchen and dining'),('c',EC,'EC: electrical cupboard')] if gf else [('c',OP.CL,'Walk-in closet'),('c',OP.PO,'Pooja')])
    strip(s,PJ,no,'Ground floor plan' if gf else 'Upper floor plan',2 if gf else 3,N,SC,notes,key)
    oy=278 if gf else 270;a=PL.Map(97 if gf else 88,oy,K);b=PL.Map(442 if gf else 441,oy,K);OP.sized(s,P,f,a,R);OP.furnished(s,P,f,b,R)
    if gf:cupboard(s,a);cupboard(s,b)
    pipes(s,a);off,low,top=(66,110,90) if gf else (48,58,48)
    for t,ax,at in CUTS:PL.cutmark(s,a,t,ax,at,a.X(-off),a.X(480+off),a.Y(-low)+(4 if gf else 0),a.Y(453+top))
    s.level(a.X(250) if gf else a.X(236),a.Y(200 if gf else 240) if gf else a.Y(188),"\u00b10'-0\"" if gf else '+'+ft(FF),'0.00 m' if gf else f'+{m2(FF)} m')
    if gf:s.level(a.X(330),a.Y(-90),"-2'-6\"",'-0.76 m');s.level(a.X(-30),a.Y(-40),"-0'-2\"",'-0.05 m')
    ty=174 if gf else 176;s.title(52,ty,1,'Plan with sizes','1:50 on A1, 1:100 on A3');s.title(b.X(-48),ty,2,'Furniture layout','1:50 on A1, 1:100 on A3. Furniture is an idea only.');s.north(b.X(505),ty+22,7);s.bar(b.X(290),ty+3,K);ty-=14
    OP.roomlist(s,P,f,R,28,ty);OP.typelist(s,P,f,226,ty);x=396
    if gf:s.text(x,ty-3.4,'What follows from the 11\'-6" ceiling',4,'B');s.bullets(x,ty-11,['Floor to floor becomes 12\'-2": 11\'-6" clear, plus 8" for slab, floor and plaster.','The engineer\'s 25 steps still fit. Each one is 5.84" high and 10" deep, which is a gentle staircase.','Doors go up to 8\'-0" and big windows to 8\'-8", so they do not look small under the high ceiling.','If 11\'-6" was meant from floor to floor, the clear height would be 10\'-10". To be settled first.'],300,3,1.42)
    else:s.text(x,ty-3.4,'Points to know about this floor',4,'B');s.bullets(x,ty-11,['The wall between bedroom 5 and the stairs stands over the open living room. It needs a beam 22\'-9" long.','Bathroom 5 is 4\'-5\u00bd" wide. Its toilet is on the inner wall, so the waste pipe runs under the floor to the left wall. Lower the slab there, or hide the pipe above the foot of the stairs.','Bedroom 4 has only a glass balcony door. A window on the right wall is possible.','The free space above closets and bathrooms, about 3 feet, can hold loft storage.'],300,3,1.42)
# ---------------------------------------------------------------- roof
E0=[(-48,-48),(198,-48),(198,0),(282,0),(282,-48),(528,-48),(528,501),(-48,501)]
def grow(d):return [(-48-d,-48-d),(198+d,-48-d),(198+d,0-d),(282-d,0-d),(282-d,-48-d),(528+d,-48-d),(528+d,501+d),(-48-d,501+d)]
def roofstairs(s,m):
    s.rect(*m.r(67,195,227,291),PL.TINT['stairs'],False);s.pen(.14);L_=lambda a,b,c,d:s.line(m.X(a),m.Y(b),m.X(c),m.Y(d))
    for k in range(11):L_(127+10*k,195,127+10*k,240);L_(127+10*k,246,127+10*k,291)
    s.pen(.16);s.rect(*m.r(127,240,227,246),(1,1,1));OP.arrow(s,m,[(222,268),(97,268),(97,218),(160,218)],'DOWN 22',(180,268))
def panels(s,m,line=True):
    g=RP['solar']['size'][0]+1.2;X,Y=m.X,m.Y
    for a,b in RP['solar']['at']:
        for i in range(RP['solar']['each']):
            s.pen(.18);s.rect(*m.r(a,b+i*g,a+84.8,b+i*g+44.6),(.80,.86,.93));s.pen(.05,MID)
            if line:[s.line(X(a+84.8*j/6),Y(b+i*g),X(a+84.8*j/6),Y(b+i*g+44.6)) for j in range(1,6)]
def roof(s):
    s.last=('A-03','Roof plan',4,N,SC,['This is Roof 5: a flat roof terrace with a deep molded edge, and one tiled roof over the stair room and the tank room.','The roof edge steps back only at the front, over the entrance. Left, back and right are one straight line, 4\'-0" outside the house walls.','Two 1,000 litre tanks stand in the tank room. Full, they weigh about 2 tonnes.','The tanks are low, so plan a small pressure pump for the upstairs showers.','12 solar panels, tilted 19\u00b0 to the south, behind the rooms.','Waterproof the terrace and around every pipe, post and the sunroof. Turn it up the walls by at least 1\'-0".','Railing: black steel on the roof edge, top 3\'-6" above the floor, gaps under 4".'],
        [('l',.2,'Which way the water runs',BLUE),('c',BLUE,'Drain to a rain pipe'),('c',PL.ROOFC,'Clay tile roof'),('c',(.80,.86,.93),'Solar panels'),('l',.2,'Parts above the cut, dashed',MID,(2,1.2))])
    m=PL.Map(97,262,K);X,Y=m.X,m.Y;d=8.2;XL,XR,YB,YT=X(-64),X(544),Y(-64),Y(517);PL.grid(s,m,XL-2*d-9,XR-2,YB-2*d-14,YT-2)
    q=lambda P_:[(X(a),Y(b)) for a,b in P_];s.pen(.12,MID);s.path(q(grow(15.6)),(.93,.90,.84));s.pen(.22);s.path(q(grow(0)),(.97,.955,.93));s.pen(.16);s.path(q(grow(-9)),(.985,.98,.97))
    for a,b in RP['pipes']:x_,y_=a,b;s.pen(.18);s.circ(X(x_),Y(y_),1.5,(1,1,1));s.circ(X(x_),Y(y_),.7,BLUE)
    s.rect(*m.r(58,186,384,300),(1,1,1),False);roofstairs(s,m);PL.walls(s,m,'tf');PL.leaf(s,m,274.5,300,90,180,37);PL.leaf(s,m,331.5,300,90,180,37)
    for a,b in RP['tanks']:s.pen(.2);s.circ(X(a),Y(b),21.75*m.k,(.95,.97,.99));s.pen(.1);s.circ(X(a),Y(b),8*m.k)
    for a in(170,294):s.pen(.1,PL.WALL);s.rect(*m.r(a,76,a+16,92),PL.WALL)
    s.pen(.18,MID,(2,1.2));s.rect(*m.r(170,76,310,186));s.rect(*m.r(182,88,298,186));[s.line(X(182+116*i/7),Y(88),X(182+116*i/7),Y(186)) for i in range(1,7)];s.pen(.16);s.rect(*m.r(206,104,274,146),(.90,.93,.86))
    s.pen(.2,MID,(2,1.2));s.rect(*m.r(51,179,391,307));[s.line(X(a),Y(b),X(c),Y(e)) for a,b,c,e in((51,179,115,243),(51,307,115,243),(391,179,327,243),(391,307,327,243),(115,243,327,243))];s.pen(.2,BLUE,(2,1.2));s.rect(*m.r(110,261,200,295));s.pen(.1)
    panels(s,m)
    def fall(x,y,u,v,t):
        a,b,c_,d_=X(x),Y(y),X(u),Y(v);l=math.hypot(c_-a,d_-b);p,q_=(c_-a)/l,(d_-b)/l;s.pen(.2,BLUE);s.line(a,b,c_,d_);s.path([(c_,d_),(c_-p*2.6-q_*.95,d_-q_*2.6+p*.95),(c_-p*2.6+q_*.95,d_-q_*2.6-p*.95)],BLUE,False)
        if t:s.text((a+c_)/2,(b+d_)/2+.9,t,2.4,'M','c',BLUE,halo=.85)
    fall(120,40,4,181,'1 in 100');fall(40,340,3,297,'');fall(190,345,202,446,'');fall(270,345,275,446,'1 in 100');fall(-38,60,-8,180,'');fall(480,40,480,300,'1 in 100');fall(480,316,400,338,'')
    s.chain([-48,58,384,528],X,YT+7,YT+1);s.chain([-48,528],X,YT+7+d,None);s.chain([-48,198,282,528],X,YB-7,YB-1);s.chain([-48,528],X,YB-7-d,None)
    s.chain([-48,0,76,186,300,350,501],Y,XL-7,XL-1,'y');s.chain([-48,501],Y,XL-7-d,None,'y')
    s.chain([-34,50.8,80,164.8],X,Y(343),None,h=2.4);s.chain([290,374.8,410,494.8],X,Y(343),None,h=2.4);s.chain([195,291],Y,X(276),None,'y',h=2.2);s.chain([170,310],X,Y(66),None,h=2.4)
    s.level(X(420),Y(120),'+'+ft(TF),f'+{m2(TF)} m');s.level(X(330),Y(-28),'+'+ft(EDGE),f'top of the edge, +{m2(EDGE)} m')
    for t,a,b,z in(('Roof terrace',44,0,3.6),('Roof terrace',420,150,3.6),('Tank room',311,246,2.3),('Stair room',250,232,2.3),('2 x 1,000',353,216,2.1),('litres',353,264,2.1),('Solar panels',332,419,2.7),('Solar panels',122,419,2.7),('Sunroof',155,283,2.4),('Open frame above',240,160,2.4),('Plants',240,124,2.2)):s.text(X(a),Y(b)-1,t,z,'B' if z>3 else 'M','c',halo=.88)
    for t,ax,at in CUTS:PL.cutmark(s,m,t,ax,at,X(-64),X(544),YB,YT)
    b=FC.Face(s,'top',433,262,K);b.picture();b.lines((.05,.1,.22));s.title(52,176,1,'Roof plan','1:50 on A1, 1:100 on A3. Cut above the doors.');s.title(b.X(-48),176,2,'The roof from above','From the 3D model, with the sun from the back left');s.north(b.X(510),196,7);s.bar(b.X(290),179,K)
    A=round((PL.area(grow(-9))-326*114/144))
    s.table(28,160,[('Part',48,'l'),('What it is',92,'l'),('Good to know',92,'l')],[['Roof terrace',f'{A:,} sq ft ({PL.sqm(A):.0f} sq m) inside the edge','Floor falls 1 in 100 to four drains'],['Rooms on top',"27'-2\" x 9'-6\" outside, 7'-10\" high inside",'Flat slab above, tiled roof on a light frame'],['Stair room, tank room','4\'-7" x 8\'-0" plus the stairs, 7\'-0" x 8\'-0"','Two separate doors to the terrace, opening outwards'],['Tiled roof','31\u00b0, clay tiles, gutter all round','Sunroof 7\'-6" x 3\'-4" on the back slope'],['Open frame','11\'-8" x 9\'-2", two posts 16" x 16"','Concrete beams, wood or metal bars'],['Drains and rain pipes','4 pipes, 4" (110 mm)','Down the house walls to the rain tank'],['Water tanks','2 x 1,000 litres, 43\u00bd" across, 49" high','On a stand 22" above the floor'],['Solar panels','12 panels, 1,134 x 2,278 mm','14" to 43" above the floor, 19\u00b0']],h=5.6,bold0=True)
# ---------------------------------------------------------------- elevations
KEY=[('n','1','Clay roof tiles on the rooms on the roof, 31\u00b0'),('n','2','Open frame with bars over the front terrace'),('n','3','Molded roof edge with small blocks'),('n','4','Black steel railing, top 3\'-6" above the roof floor'),('n','5','Cream plaster with grooves'),('n','6','Gray stone cladding'),('n','7','Balcony: stone posts, glass, terracotta panels at the corners, wood handrail, 3\'-5\u00bd"'),('n','8','Black sliding glass door, cream surround'),('n','9','Black window, dark brown surround'),('n','10','Arched porch and wooden main door'),('n','11','Rough stone terrace wall'),('n','12','Open stone screen, gives air to four bathrooms'),('n','13','Rain pipe'),('n','14','Sunroof'),('n','15','Solar panels behind the edge'),('n','16','Doors of the stair room and the tank room')]
LV=[(-30,'Ground outside'),(0,'Ground floor'),(FF,'Upper floor'),(TF,'Roof terrace'),(TF+42,'Roof railing'),(TOP+20,'Edge of the top rooms'),(RIDGE,'Ridge of the tiled roof')]
def sides(s):
    s.last=('A-04','Elevations',5,N,SC,['These drawings come straight from the 3D model, so they match the plans.','Colors and materials are a first idea. Ask for real samples.','Heights are from the finished ground floor.'],KEY,'Materials')
    T1,T2=341,63;cap=[]
    for (nm,ox,oy,ax,sg,no,t,tags) in(('front',65.5,T1,'x',1,1,'Front elevation (west)',TAGS['front']),('back',681,T1,'x',-1,2,'Back elevation (east)',TAGS['back']),('left',304,T2,'y',-1,3,'Left elevation (north)',TAGS['left']),('right',440,T2,'y',1,4,'Right elevation (south)',TAGS['right'])):
        F=FC.Face(s,nm,ox,oy,K);F.picture();F.lines();F.ground(F.u0+8,F.u1-8);F.grid(ax,sg,oy-27.5,-31);[F.tag(*q) for q in tags];cap.append((F.X((F.u0+F.u1)/2)-34,oy-41.5,no,t))
    [s.title(*q,'1:50 on A1, 1:100 on A3') for q in cap]
    FC.levels(s,373,T1,LV,[(353,393)]*4+[(65.5+544*K,681-544*K),(65.5+395*K,681-395*K),(65.5+327*K,681-327*K)],K,38);FC.levels(s,374.2,T2,LV,[(362,382),(360,384)]+[(353,391)]*2+[(304+64*K,440-64*K),(304-168*K,440+168*K),(304-243*K,440+243*K)],K,34)
TAGS=dict(front=[(1,300,425),(2,200,396),(3,20,300),(4,420,331),(5,24,226),(6,24,24),(7,440,164),(8,381,215),(9,381,76),(10,240,48),(11,40,-14)],back=[(1,-330,425),(3,-440,300),(4,-20,331),(5,-215,226),(6,-160,18),(7,-420,164),(8,-69,215),(9,-399,216),(13,-204,60),(14,-155,424),(15,-450,318),(16,-255.5,345),(16,-312.5,345)],
 left=[(1,-243,425),(2,-110,396),(3,-300,300),(4,0,331),(5,-225,226),(6,-225,30),(7,-400,164),(9,-372,76),(11,-200,-14),(13,-190,100),(15,-420,318)],right=[(1,243,425),(2,110,396),(3,300,300),(4,20,331),(5,130,226),(6,100,40),(7,440,164),(8,351,215),(9,372,76),(11,250,-14),(12,226,160),(15,420,318)])
# ---------------------------------------------------------------- sections
CP=[(a*.68,237+(z-237)*.7+UPX) for a,z in[(8,237),(8,242),(10,243.4),(10,247),(12,249),(12,264),(14,266),(14,269.5),(18,273.6),(18,278.4),(23,283.6),(23,290),(19,292.4)]]
BP=[(a,z+20) for a,z in FC.BP];BOTTOM=[(0,-5),(2.6,-5),(2.6,1),(4,2.4),(4,6),(7,9),(7,11),(11,15),(11,18.6),(8.4,20)]
def edge10(F,e,sg):
    F.poly([(e-sg*3,279.1),(e,279.1)]+[(e+sg*a,z) for a,z in CP]+[(e-sg*3,EDGE)],FC.MOLD,.25);a,b=sorted((e-sg*9,e-sg*3));F.box(a,279.1,b,EDGE,FC.RCC,.3)
def balc10(F,wall,e,sg):
    a,b=sorted((wall,e-sg*8.5));F.box(a,138.5,b,143.5,FC.RCC);F.box(a,143.5,b,145,FC.FIN,.15);F.poly([(e-sg*3.5,153)]+[(e+sg*x,z) for x,z in BP[::-1]]+[(e-sg*6,126),(e-sg*6,128),(e-sg*3.5,128)],FC.MOLD,.25);a,b=sorted((e-sg*8.5,e-sg*3.5));F.box(a,128,b,153,FC.RCC,.3);F.s.pen(.15);F.s.line(F.X(wall),F.Y(126),F.X(e-sg*6),F.Y(126))
def molding(F,e,g,z=TOP):F.poly([(e,z-5)]+[(e+g*a,z+b) for a,b in BOTTOM]+[(e,z+20)],FC.MOLD,.25);a,b=sorted((e-g*6,e));F.box(a,z+5,b,z+20,FC.RCC,.25)
def oz(w,o):
    H_=PJ['heights']
    if len(o)>3:return o[3],o[4]
    if o[0]=='w':return (H_['vent'],H_['head']) if w[0].startswith('Duct') or o[2]-o[1]==30 else (H_['sill'],H_['head'])
    return (0,H_['head']) if o[0]=='sl' else (0,H_['door'])
def section(F,at,axis):
    s=F.s;x_=axis=='x';N0,N1=(0,453) if x_ else (0,480);RCC,BR,FIN,SOIL=FC.RCC,FC.BRICK,FC.FIN,FC.SOIL
    F.box(N0,-30,N1,-6.5,SOIL,0);F.box(N0,-6.5,N1,-2.5,RCC,.15);F.box(N0,-2.5,N1,0,FIN,.15)
    if x_:
        if 170<=at<=309:F.box(-58,-30,0,-3,SOIL,0);F.box(-58,-4.6,0,-.6,RCC,.15);F.poly([(-58,-30),(-58,-6.5),(-70,-6.5),(-70,-12.4),(-82,-12.4),(-82,-18.2),(-94,-18.2),(-94,-24.1),(-106,-24.1),(-106,-30)],RCC,.2)
        else:F.box(-54,-30,0,-5,SOIL,0);F.box(-54,-5,0,-2,RCC,.15);F.box(-66,-34,-54,4,BR);F.box(-67.6,4,-52.4,7.6,FIN,.2)
        F.box(453,-30,507,-5,SOIL,0);F.box(453,-5,507,-2,RCC,.15);F.box(507,-34,519,4,BR);F.box(505.4,4,520.6,7.6,FIN,.2)
    else:
        for a,b,c,d in((-66,-54,-54,0),(534,546,480,534)):F.box(min(c,b if a<0 else c),-30,d,-5,SOIL,0);F.box(min(c,d),-5,max(c,d),-2,RCC,.15);F.box(a,-34,b,4,BR);F.box(a-1.6,4,b+1.6,7.6,FIN,.2)
    hole=(67,227) if not x_ and 195<at<291 else (195,291) if x_ and 67<at<227 else None
    for z0,zc,t1 in((FF,CG,FF-2.5),(TF,FF+PJ['ceilings']['ff'],TF-4.5)):
        lo,hi=(N0,N1) if z0==FF else ((-39,492) if x_ else (-39,519))
        if x_ and z0==TF and 198<at<282:lo=0
        for a,b in(((lo,hole[0]),(hole[1],hi)) if hole else ((lo,hi),)):F.box(a,t1-5,b,t1,RCC,.2);F.box(a,t1,b,z0,FIN,.12);s.pen(.12);s.line(F.X(max(a,0)),F.Y(zc),F.X(min(b,N1)),F.Y(zc))
    for f,z0,h in(('gf',0,CG+.5),('ff',FF,CG+.5),('tf',TF,94)):
        for w in PJ['walls'][f]:
            nm,ax,a,b,q,t,ops=w
            if ax!=('x' if x_ else 'y') or not a<at<b:continue
            gap=[oz(w,o) for o in ops if o[1]<at<o[2]]
            if nm=='Duct outer' and 179.5<at<273.5:gap=[(6 if f=='gf' else 0,h if f=='gf' else TF-27-FF)]
            p=-30 if f=='gf' else 0
            for u,v in gap+[(h,h)]:F.box(q,z0+p,q+t,z0+u,BR,.3);p=v
            for u,v in gap:
                if v<h-1 and nm!='Duct outer':F.box(q,z0+v,q+t,z0+min(v+6,h),RCC,.3)
    if x_:
        edge10(F,501,1);rec=198<at<282;edge10(F,0 if rec else -48,-1)
        if at>282:balc10(F,0,-48,-1);balc10(F,453,501,1)
        if 192<at<288:za=104+math.sqrt(max(0,900-(at-240)**2));F.box(-58,za,-49,177.9,BR);F.box(-49,za,0,za+5,RCC);F.box(-60.5,177.9,0,182.9,RCC);F.poly([(-58,138),(-58,145),(-59.6,146),(-59.6,151),(-61,152.5),(-61,156),(-58,156.5)],BR,.2)
        if 58<at<384:
            F.box(186,TOP,300,TOP+5,RCC);molding(F,186,-1) if not 170<at<310 else None;molding(F,300,1);P_=[(179,EAVE),(243,RIDGE),(307,EAVE)];F.poly(P_+[(301,EAVE),(243,RIDGE-5.8),(185,EAVE)],FC.TILE,.25)
        if 170<at<310:F.box(76,TOP-5,88,TOP+20,RCC);F.poly([(76,TOP-5)]+[(76-a,TOP+b) for a,b in BOTTOM]+[(76,TOP+20)],FC.MOLD,.25)
    else:
        edge10(F,-48,-1);edge10(F,528,1)
        if at>291 or at<162:balc10(F,0,-48,-1);balc10(F,480,528,1)
        if 195<at<291:
            a,b=(104,204);F.box(58,TOP,a,TOP+5,RCC);F.box(b,TOP,384,TOP+5,RCC);molding(F,58,-1);molding(F,384,1);t=min(at-179,307-at,64);P_=[(51,EAVE),(51+t,EAVE+t*.6),(391-t,EAVE+t*.6),(391,EAVE)];F.poly(P_+[(385,EAVE),(391-t-2,EAVE+t*.6-5),(51+t+2,EAVE+t*.6-5),(57,EAVE)],FC.TILE,.25)
            r1,r2=FF/25,(TF-FF)/22
            if at<243:   # both first flights are cut
                k=min(6,int((at-183)//10)+1);F.box(9,max(0,(at-183)*r1/10-8.4),57,k*r1,RCC,.25)
                Q=[(227,FF)]
                for j in range(1,11):Q+=[(227-10*(j-1),FF+r2*j),(227-10*j,FF+r2*j)]
                zm=FF+11*r2;Q+=[(127,zm),(67,zm),(67,zm-8),(127,zm-8),(127,FF+10*r2-8.4),(227,FF-8)];F.poly(Q,RCC,.25)
def cuts(s):
    s.last=('A-05','Sections',6,N,SC,['A section is a cut through the house. The red marks on the plans show where.','A and C look to the left side (north). B and D look to the back (east).','Slabs are drawn 5" thick. The engineer sets the real thickness.','Columns, beams and foundations are not shown. The engineer adds them.','Beams over doors and windows are drawn 6" high as a placeholder.'],
        [('c',FC.BRICK,'Brick, cut'),('c',FC.RCC,'Concrete, cut'),('c',FC.MOLD,'Light molding (GRC or coated foam)'),('c',FC.FIN,'Floor finish, waterproofing, coping'),('c',FC.TILE,'Clay tiles with frame'),('c',FC.SOIL,'Filled and compacted soil')])
    T1,T2=341,63;cap=[];R_=lambda F,L_:[s.text(F.X(u),F.Y(z),t,2.7,'M','c',halo=.88) for t,u,z in L_]
    for (nm,ox,oy,ax,at,no,t,lab) in(('A',79,T1,'x',256,'A','Section A: porch, hall, stair room',[('Living room',150,116),('Kitchen and dining',372,70),('Walk-in',43,226),('closet 5',43,219),('Walk-in',113,226),('closet 4',113,219),('Upper hall',235,230),('Walk-in closet 3',396,252),('Stair room',243,372),('Porch',-27,70),('Roof terrace',400,345),('Open frame',130,350)]),('B',439,T1,'y',218,'B','Section B: stairs and bathrooms',[('Living room',196,30),('Hall',306,60),('Bathroom 2',392,116),('Bath 5',35.5,232),('Upper hall',256,250),('Bathroom 4',392,250),('Stair room',250,374),('Tank room',318,374),('Roof terrace',450,345)]),
        ('C',79,T2,'x',400,'C','Section C: bedrooms and bathrooms',[('Bedroom 2',81,116),('Bathroom 2',192,118),('Bathroom 1',261,118),('Kitchen',380,116),('Bedroom 4',81,262),('Bathroom 4',192,262),('Bathroom 3',261,262),('Bedroom 3',372,262),('Balcony 4',-24,206),('Balcony 3',477,206),('Roof terrace',400,345)]),('D',439,T2,'y',370,'D','Section D: back rooms',[('Bedroom 1',99,116),('Kitchen and dining',330,122),('Storage 2',64,262),('Pooja',159,262),('Walk-in closet 3',240,262),('Bedroom 3',381,262),('Balcony 6',-24,206),('Balcony 3',504,206),('Roof terrace',240,345)])):
        F=FC.Face(s,nm,ox,oy,K);F.picture(.12);F.lines((.05,.08,.16),(.3,.3,.31));section(F,at,ax);F.ground(F.u0+6,F.u1-6);F.grid('y' if ax=='x' else 'x',1,oy-27.5,-36);R_(F,lab);cap.append((F.X(120),oy-41.5,no,t))
        X=lambda z:F.Y(z);ch=lambda P_,u:s.chain(P_,X,F.X(u),None,'y',mmtoo=True,h=2.3);H1,H2=[0,CG],[FF,FF+CG]
        if nm=='A':ch(H1,322);ch(H2,330);ch([-30,0,FF,TF],-104);ch([TF,TOP],207);ch([TF,EDGE],480)
        if nm=='B':ch(H1,250);ch(H2,300);ch([TF,TOP],270);ch([-30,0,FF,TF],-62)
        if nm=='C':ch(H1,24);ch(H2,24);ch([-30,0,FF,TF],-104);ch([145,186.5],488)
        if nm=='D':ch(H1,20);ch(H2,20);ch([-30,0,FF,TF],-62);ch([TF,TF+42],506)
    [s.title(*q,'1:50 on A1, 1:100 on A3') for q in cap]
    e=[(366,399)]*4;FC.levels(s,381.5,T1,LV,e+[(79+517*K,439-64*K),(79+300*K,439+45*K),(79+243*K,439+115*K)],K,34);FC.levels(s,381.5,T2,LV[:5],e+[(79+517*K,439-64*K)],K,34)
# ---------------------------------------------------------------- stairs and details
def note(s,x,y,tx,ty,t,w=52,h=2.6):
    L_=s.wrap(t,'M',h,w);W_=max(sw(l,'M',h) for l in L_);n=len(L_);y0=ty-(n-1)*h*1.3-h*.45;y1=ty+h;x0=tx-1;x1=tx+W_+1;ex=min(max(x,x0),x1);ey=y0 if y<y0 else y1 if y>y1 else ty+h*.3;ex=(x1 if x>x1 else x0 if x<x0 else ex) if y0<=y<=y1 else ex
    s.pen(.16);s.line(x,y,ex,ey);s.circ(x,y,.6,INK,False);s.pen(.1,SOFT);s.rect(x0,y0,x1,y1,(1,1,1));[s.text(tx,ty-i*h*1.3,l,h,'M') for i,l in enumerate(L_)]
def details(s):
    s.last=('A-06','Stairs and details',7,N,'1:50 to 1:5 on A1',['All details show the shape and size we want. The engineer adds the steel, the fixing and the final thickness.','Make the moldings from light parts (GRC or coated foam) fixed to a slim concrete edge. Solid concrete would be too heavy for a 4\'-0" overhang.','Give every edge a small groove below, so rain drips off and does not stain the wall.','White edges stain in the monsoon. Use a washable outside paint.','Turn the waterproofing up behind every railing and wall.','Railing glass: toughened and laminated, at least 12 mm in two layers.'],
        [('c',FC.BRICK,'Brick, cut'),('c',FC.RCC,'Concrete, cut'),('c',FC.MOLD,'Light molding (GRC or coated foam), not solid concrete'),('c',FC.FIN,'Floor finish and waterproofing'),('c',FC.TILE,'Clay tiles with frame')])
    k=25.4/25;F=FC.Face(s,'stair',33,262,k);F.picture(.12);F.lines((.06,.1,.18),(.3,.3,.31));F.clip();section(F,218,'y');s.c.restoreState();X,Y=F.X,F.Y;zm=FF+(TF-FF)/2
    s.chain([0,FF*7/25,FF,zm,TF],Y,X(300)+7,X(300),'y');s.chain([0,FF,TF],Y,X(300)+15,None,'y');s.chain([9,57,67,127,227,282],X,Y(-8)-6,Y(-8))
    for t,a,b in(('6 steps up to the corner landing,',188,64),('17 more along the back wall',188,57),('Closed below: storage and',188,40),('electrical cupboard',188,33),('Rail 3\'-5" above the step',160,118),('11 steps up to the landing',250,206),('11 more to the roof',250,199),('Landing 5\'-0"',97,228)):s.text(X(a),Y(b),t,2.7,'M' if 'Rail' in t else 'R','c',halo=.9)
    s.title(33,Y(-8)-22,1,'Stairs, section B','1:25 on A1')
    k2=25.4/50;m=PL.Map(46,60-183*k2,k2)
    for i,(f,t,sub) in enumerate((('gf','Stairs, ground floor','25 steps: 5.84" high, 10" deep, 4\'-0" wide'),('ff','Stairs, upper floor','22 steps to the roof: 6\u00be" high, 10" deep, 3\'-9" wide'))):
        M_=PL.Map(40+i*170,92-183*k2,k2);c=s.c;c.saveState();q=c.beginPath();q.rect(M_.X(-6)*MM,M_.Y(168)*MM,300*k2*MM,140*k2*MM);c.clipPath(q,stroke=0,fill=0);OP.use(P,f);OP.stairs(s,M_,f,P);PL.walls(s,M_,f);c.restoreState()
        if f=='gf':s.chain([9,57,227],M_.X,M_.Y(168)-4,M_.Y(168),h=2.4);s.chain([183,243,291],M_.Y,M_.X(294)+5,M_.X(294),'y',h=2.4)
        else:s.chain([67,127,227,282],M_.X,M_.Y(168)-4,M_.Y(168),h=2.4);s.chain([195,240,246,291],M_.Y,M_.X(294)+5,M_.X(294),'y',h=2.4)
        s.title(M_.X(-6),M_.Y(168)-26,2+i,t,sub+'. 1:50 on A1')
    k=2.54;F=FC.Face(s,'edge',385-430*k,384-270*k,k);F.picture(.12);F.lines((.09,.15,.25),(.3,.3,.31));F.clip();section(F,400,'x');s.c.restoreState();X,Y=F.X,F.Y
    s.chain([TF,EDGE,TF+42],Y,X(528)+6,X(524),'y');s.chain([453,501],X,Y(270)-6,Y(270));note(s,X(470),Y(291.8),X(434),Y(303),'4\u00bd" waterproofing and tile, falling 1 in 100 to the drains',56);note(s,X(474),Y(287),X(456),Y(275),'5" concrete slab, 4\'-0" past the wall',56);note(s,X(495),Y(306),X(448),Y(313),'Concrete edge, 6" thick',44);note(s,X(511),Y(300),X(508),Y(277),'Light molding',30);note(s,X(491.5),Y(333),X(446),Y(336),'Black steel railing on the edge, gaps under 4"',52)
    s.title(385,Y(270)-20,4,'Roof edge and railing','1:10 on A1')
    F=FC.Face(s,'balc',385-448*k,154-116*k,k);F.picture(.12);F.lines((.09,.15,.25),(.3,.3,.31));F.clip();section(F,400,'x');s.c.restoreState();X,Y=F.X,F.Y
    s.chain([145,153,186.5],Y,X(528)+6,X(524),'y');s.chain([453,501],X,Y(116)-6,Y(116));note(s,X(468),Y(141),X(456),Y(131),'5" concrete slab',40);note(s,X(464),Y(144.4),X(455),Y(157),'Floor 1" lower than the room, falling to a drain',46);note(s,X(497.6),Y(184),X(456),Y(180),'Wood handrail on a black steel frame, 3\'-5\u00bd" above the floor',54);note(s,X(497.6),Y(170),X(508),Y(174),'Toughened, laminated glass',32);note(s,X(495),Y(150),X(508),Y(160),'8" curb keeps the water in',32);note(s,X(503),Y(144),X(508),Y(126),'Light molding',30)
    s.title(385,Y(116)-20,5,'Balcony edge and railing','1:10 on A1')
    k=25.4/5;x0,x1=664,712
    for y0,t,L_ in((272,'Roof terrace, 10"',[(.5,(.93,.92,.90),'\u00bd" plaster'),(5,FC.RCC,'5" concrete slab'),(3.5,(.80,.72,.62),'3\u00bd" waterproofing, sloped'),(1,FC.FIN,'1" outdoor tile with bedding')]),(198,'Upper floor, 8"',[(.5,(.93,.92,.90),'\u00bd" plaster'),(5,FC.RCC,'5" concrete slab'),(1.75,(.84,.83,.80),'1\u00be" mortar bed and pipes'),(.75,(.72,.58,.45),'\u00be" floor: wood or tile')])):
        y=y0
        for th,cl,tx in L_:s.pen(.2);s.rect(x0,y,x1,y+th*k,cl);s.pen(.12);ym=y+th*k/2;s.line(x0-1,ym,x0-5,ym);s.text(x0-6.5,ym-.9,tx,2.6,'R','r',fit=36);y+=th*k
        s.text(x0,y+3,t,3.2,'B');T_=[0];[T_.append(T_[-1]+l[0]) for l in L_];s.chain([0,T_[-1]],lambda v:y0+v*k,x1+6,x1+1,'y')
    s.title(624,180,6,'Layers of the floors','1:5 on A1. The thickness is an assumption.')
    k=25.4/30;F=FC.Face(s,'roomtop',385-64*k,47-366*k,k);F.picture(.12);F.lines((.07,.12,.2),(.3,.3,.31));F.clip();section(F,256,'x');s.c.restoreState();X,Y=F.X,F.Y
    note(s,X(82),Y(400),X(92),Y(432),'Beam of the open frame, 12" x 25"',46);note(s,X(130),Y(396),X(98),Y(372),'Bars, wood or metal, 8\'-2" long',46);note(s,X(200),Y(419),X(216)+24,Y(424),'Clay tiles on battens and a light frame, 31\u00b0',46);note(s,X(196),Y(390.5),X(216)+24,Y(396),'5" concrete slab over the stair room and the tank room',46)
    s.chain([76,88,186],X,Y(366)-6,Y(366));s.chain([TOP,TOP+20,RIDGE],Y,X(216)+5,X(216),'y');s.title(385,Y(366)-22,7,'Open frame and tiled roof','1:30 on A1')
# ---------------------------------------------------------------- doors and windows
def panel(s,x,y,w,h,k,pan,two=False):
    s.pen(.2);s.rect(x-2*k,y,x+(w+2)*k,y+(h+2)*k,(.95,.945,.93));s.pen(.25);n=2 if two else 1;lw=w/n
    for i in range(n):
        a=x+i*lw*k;s.rect(a,y,a+lw*k,y+h*k,(.985,.98,.97))
        for u,v in pan:
            for d in(0,1.1,2.2):s.pen(.12);s.rect(a+(5+d)*k,y+(u+d)*k,a+(lw-5-d)*k,y+(v-d)*k)
        hx=a+(lw-3)*k;s.pen(.3,(.65,.5,.25));s.line(hx,y+36*k,hx-5*k,y+36*k)
def openings(s):
    s.last=('A-07','Doors and windows',8,N,'1:25 on A1',['Sizes are the brick openings. The maker measures on site before cutting.','Frames, glass and colors are a first idea.','Add mosquito mesh and safety grilles where the family wants them.','Low glass and glass in doors should be safety glass.','Numbers are counted from the plan by the drawing program.'],[('t','D2','Door','o'),('t','W1','Window','hex')])
    k=25.4/25;x=40;y=424;row=[('D1','oD1',240,0),('D2',None,0,0),('D3',None,0,0),('D4','oD4',-319.5,0),('D5','oD5',-255.5,TF),('D6',None,0,0),('SD1','oSD1',99,FF),('SD2','oSD2',-69,FF)];row2=[('W1','oW1',99,0),('W2','oW2',-372,0),('W3','oW3',-240,0),('W4','oW4',-243,TF),('V1','oV1',-264,0)]
    def one(t,v,mid,z0,x,y,sill):
        w,h=PL.TYPES[t][2:4]
        if v:
            F=FC.Face(s,v,0,0,k,200);F.ox=x+w*k/2+4-mid*k;F.oy=y-(z0+sill)*k
            if v=='oD5':c=s.c;c.saveState();q=c.beginPath();q.rect((x-4)*MM,(y-4)*MM,(w*k+16)*MM,(h*k+12)*MM);c.clipPath(q,stroke=0,fill=0);F.picture();F.lines((.08,.14,.22));c.restoreState()
            else:F.picture();F.lines((.08,.14,.22))
            a=F.X(mid-w/2)
        else:a=x+4;panel(s,a,y,w,h,k,[(7,30),(37,h-7)])
        b=a+w*k;W_=t[0] in'WV';s.chain([0,w],lambda q:a+q*k,y-(15 if W_ else 9),y-(9 if W_ else 1));s.chain([0,h]+([h+38] if t=='D1' else []),lambda q:y+q*k,a-13,a-(9 if v else 3),'y');s.tag(a+4,y-(26 if W_ else 20),t,r=3.4,h=3,shape='hex' if W_ else 'o');s.text(a+10,y-(27 if W_ else 21),PL.TYPES[t][0],2.9,'M',fit=w*k+14);return b
    for t,v,mid,z0 in row:x=one(t,v,mid,z0,x,y,0)+22
    x=40;y=262
    for t,v,mid,z0 in row2:x=one(t,v,mid,z0,x,y,PL.TYPES[t][4])+36
    a=x+4;s.pen(.25);s.rect(a,y,a+90*k,y+40*k,(.30,.30,.31));[(s.pen(.12),s.rect(a+(3+i*29)*k,y+4*k,a+(29+i*29)*k,y+35.7*k,(.80,.87,.90))) for i in range(3)]
    s.chain([0,90],lambda q:a+q*k,y-15,y-1);s.chain([0,40],lambda q:y+q*k,a-13,a-1,'y');s.tag(a+4,y-26,'RL',r=3.4,h=3);s.text(a+10,y-27,'Sunroof over the stairs, along the slope',2.9,'M')
    C=Counter((g,t) for g,_,_,t in OPEN);where=dict(D1='Main entrance',D2='All bedrooms, storage 2',D3='All bathrooms',D4='Kitchen to the back terrace',D5='Stair room to the roof terrace, opens outwards',D6='Tank room, opens outwards',SD1='Bedrooms 3, 4 and 5 to their balconies',SD2='Storage 2 to balcony 6',W1='Living room, bedrooms 1, 2 and 5',W2='Bedrooms 1 and 3, kitchen, storage 2',W3='Dining area',W4='Stair room and tank room',V1='Bathrooms, stairs, walk-in closet 3',RL='Tiled roof, over the stairs')
    made=dict(D1='Solid wood, brown, arched panel above it',D2='Painted wood, white',D3='Painted wood, white, moisture proof',D4='Painted wood and safety glass',D5='Painted wood and safety glass',D6='Painted steel or wood',SD1='Black aluminum, safety glass',SD2='Black aluminum, safety glass',W1='Black aluminum, clear glass',W2='Black aluminum, clear glass',W3='Black aluminum, clear glass',W4='Black aluminum, clear glass',V1='Black aluminum, frosted glass',RL='Black aluminum, laminated safety glass')
    cols=[('Type',16,'l'),('What',58,'l'),('Opening, ft',32,'l'),('Opening, mm',32,'l'),('Sill',14,'r'),('Ground',17,'r'),('Upper',15,'r'),('Roof',13,'r'),('Total',14,'r'),('',5,'l'),('Where',95,'l'),('Made of (idea)',88,'l'),('Glass area each',30,'r')];rows=[];tt=[0,0,0]
    for t,(n,sz,w,h,sl) in PL.TYPES.items():
        q=[C[(f,t)] for f in('gf','ff','tf')];tt=[a+b for a,b in zip(tt,q)];gl=t[0] in'WVR' or t[:2]=='SD';rows.append([t,n,sz,f'{w*25.4:.0f} x {h*25.4:.0f}',ft(sl) if sl else '-',*[v or '-' for v in q],sum(q),'',where[t],made[t],f'{w*h/144:.0f} sq ft' if gl else '-'])
    rows.append(['*Total','','','','',*[f'*{v}' for v in tt],f'*{sum(tt)}','','','',''])
    s.table(30,206,cols,rows,h=6.5,fs=2.95,bold0=True)
ROOFA=PL.area(grow(0))
# ---------------------------------------------------------------- water and power
def services(s):
    s.last=('A-08','Water and power',9,N,'1:100 on A1',['These routes are a proposal. The plumber and the electrician set the sizes.','Four bathrooms share one duct, so their pipes run straight down. Bathroom 5 has its own pipe on the left wall.','The waste pipe of bathroom 5 runs under its floor, above the foot of the stairs. Lower the slab there, or cover the pipe.','Every cable for power, internet, TV and cameras runs in a pipe inside the walls and slabs.','Place the empty pipes before the slabs are poured and the walls are plastered. Add a few spare ones.','The rain tank stays 5\'-0" clear of the terrace wall. The plot survey fixes its final place.','Plan the solar cable pipe and the fixing points now, even if the panels come later.'],
        [('l',.7,'Clean water',WATER),('l',.7,'Waste water',DRAIN,(2.4,1.2)),('l',.7,'Rain water',RAIN,(.9,.9)),('l',.7,'Power and data',POWER,(4,1.2,.8,1.2)),('t','W1','Pipe going up or down','o')])
    k=.254;lt=(.60,.61,.63);dd=(2.4,1.2);rr=(.9,.9);pp=(4,1.2,.8,1.2);rt=[]
    def route(m,Q,c,dash=None,w=.55):s.pen(w,c,dash);s.path([(m.X(a),m.Y(b)) for a,b in Q],None,True,False);s.pen(.1)
    def riser(m,x,y,t,c):rt.append((m.X(x),m.Y(y),t,c))
    a=PL.Map(84,398,k);b=PL.Map(312,398,k);c=PL.Map(512,398,k)
    for m_,f in((a,'gf'),(b,'ff')):OP.use(P,f);PL.outline(s,m_,f,.65);OP.stairs(s,m_,f,P);PL.fixtures(s,m_,f,('wc','basin','shower'),.45);PL.walls(s,m_,f,fill=lt,lw=.6)
    X,Y=c.X,c.Y;s.pen(.2);s.path([(X(u),Y(v)) for u,v in E0],(.985,.98,.97));s.rect(*c.r(58,186,384,300),(1,1,1),False);PL.walls(s,c,'tf',fill=lt,lw=.6);s.pen(.15);[s.circ(X(u),Y(v),21.75*k,(1,1,1)) for u,v in RP['tanks']];s.pen(.18,MID,(1.6,1));s.rect(*c.r(170,76,310,186));panels(s,c,False)
    # clean water
    route(c,[(331,218),(318,218),(318,178),(458,178)],WATER);route(c,[(318,178),(-12,178),(-12,232)],WATER);riser(c,458,176,'W1',WATER);riser(c,-12,238,'W2',WATER)
    route(b,[(458,176),(458,286)],WATER);route(b,[(458,212),(360,212)],WATER);route(b,[(458,241),(352,241)],WATER);route(b,[(-12,238),(54,238)],WATER);route(b,[(54,215),(54,274)],WATER);riser(b,458,176,'W1',WATER);riser(b,-12,238,'W2',WATER)
    route(a,[(458,176),(458,296),(466,296),(466,438),(360,438)],WATER);route(a,[(458,212),(360,212)],WATER);route(a,[(458,241),(312,241)],WATER);riser(a,458,176,'W1',WATER)
    # waste water
    route(b,[(455,226),(400,226)],DRAIN,dd);route(b,[(50,228),(-10,228)],DRAIN,dd);riser(b,455,230,'S1',DRAIN);riser(b,-14,216,'S2',DRAIN)
    route(a,[(455,230),(400,230)],DRAIN,dd);route(a,[(360,446),(360,476),(566,476),(566,230),(455,230)],DRAIN,dd);route(a,[(-14,216),(-30,216),(-30,-124),(566,-124),(566,230)],DRAIN,dd);riser(a,455,230,'S1',DRAIN);riser(a,-14,216,'S2',DRAIN)
    s.pen(.55,DRAIN);s.line(a.X(566),a.Y(140),a.X(592),a.Y(140));s.path([(a.X(600),a.Y(140)),(a.X(586),a.Y(147)),(a.X(586),a.Y(133))],DRAIN,False);s.text(a.X(604),a.Y(150),'To the septic tank',2.3,'R');s.text(a.X(604),a.Y(136),'or sewer: engineer',2.3,'R')
    # rain
    for n,(u,v) in enumerate(RP['pipes']):
        du,dv=(-9,0) if u<0 else (0,9)
        for m_ in(a,b):riser(m_,u+du*1.6,v+dv*1.6+(0 if u>0 else (-10 if n==0 else 14)),f'R{n+1}',RAIN)
        riser(c,u+(12 if u<0 else 0),v-(12 if v>400 else 0),f'R{n+1}',RAIN)
    r_=PJ['rain'];fx,fy=r_['filter'];x0,y0,x1,y1=r_['box'];px,py=r_['pit'];s.pen(.25,RAIN,(1.6,1));s.rect(*a.r(x0,y0,x1,y1),(.90,.96,.94));s.text(a.X((x0+x1)/2),a.Y(378),'Rain tank',2.4,'M','c');s.text(a.X((x0+x1)/2),a.Y(364),'10,000 litres,',2.1,'R','c');s.text(a.X((x0+x1)/2),a.Y(351),'underground',2.1,'R','c')
    route(a,[(-17,180),(-48,180),(-48,400),(-126,400)],RAIN,rr);route(a,[(-17,302),(-48,302)],RAIN,rr);route(a,[(276,470),(276,488),(fx,488),(fx,fy+12)],RAIN,rr);route(a,[(204,470),(204,488)],RAIN,rr)
    s.pen(.25,RAIN);s.rect(*a.r(fx-12,fy-12,fx+12,fy+12),(1,1,1));s.text(a.X(fx+16),a.Y(fy-6),'Filter',2.2,'R');s.circ(a.X(px),a.Y(py),17*k,(1,1,1));route(a,[(px,fy+12),(px,py-17)],RAIN,rr);s.text(a.X(px+22),a.Y(py-4),'Soak pit for extra water',2.2,'R');s.chain([x1,-66],a.X,a.Y(y0)-5,a.Y(y0),h=2.2,mmtoo=False)
    # power
    s.pen(.2);s.rect(*a.r(196,257,225,291),EC);s.text(a.X(210.5),a.Y(274)-.7,'EC',2.1,'B','c')
    for m_ in(a,b,c):riser(m_,231,299,'E1',POWER)
    route(c,[(231,300),(231,342),(-20,342)],POWER,pp);route(c,[(231,342),(500,342)],POWER,pp);[route(c,[(u+42,342),(u+42,352)],POWER,pp) for u,_ in RP['solar']['at']]
    for m_,n,t in((a,1,'Ground floor'),(b,2,'Upper floor'),(c,3,'Roof')):s.title(m_.X(-40),358,n,t,'1:100 on A1')
    for x_,y_,t_,c_ in rt:s.tag(x_,y_,t_,r=2.4,h=2.2,c=c_)
    s.north(a.X(-150),384,6)
    for t,u,v in(('Tanks',353,242),('Pump',311,204),('Solar panels',240,480),('Stair room',165,243)):s.text(c.X(u),c.Y(v),t,2.4,'M','c',halo=.9)
    # how the water runs
    x0,x1,y=62,330,142;Z=lambda z:y+z*.37;s.pen(.5);s.line(x0-14,Z(-30),x1+20,Z(-30))
    for z,t in((0,'Ground floor'),(FF,'Upper floor'),(TF,'Roof')):s.pen(.35);s.line(x0,Z(z),x1,Z(z));s.text(x0+2,Z(z)+1.6,t,2.7,'M')
    s.pen(.35);s.line(x0,Z(-30),x0,Z(TF));s.line(x1,Z(-30),x1,Z(TF))
    for i in(0,1):s.pen(.25,WATER);s.rect(118+i*30,Z(TF+18),142+i*30,Z(TF+70),(.92,.96,.99));s.text(130+i*30,Z(TF+42),'1,000 L',2.6,'M','c')
    L_=lambda Q,c_,d=None,w=.7:(s.pen(w,c_,d),s.path([(u,Z(v)) for u,v in Q],None,True,False),s.pen(.1))
    t0=TF+10;L_([(130,TF+18),(130,t0),(190,t0),(190,t0+4)],WATER);L_([(160,TF+18),(160,t0)],WATER);s.pen(.25,WATER);s.circ(194,Z(t0)+1,4.2,(1,1,1));s.text(194,Z(t0)+.1,'Pump',2.3,'M','c');L_([(198.4,t0+1),(300,t0+1),(300,14)],WATER)
    for z,t,q in((258,'Bathrooms 3 and 4',240),(112,'Bathrooms 1 and 2',240),(44,'Kitchen',240)):L_([(300,z),(q+22,z)],WATER);s.text(q+20,Z(z)-1,t,2.7,'R','r');L_([(q+22,z-10),(310,z-10)],DRAIN,dd)
    L_([(310,250),(310,-46),(352,-46)],DRAIN,dd);s.text(354,Z(-46)-1,'Septic tank or sewer',2.7,'R')
    L_([(190,t0-6),(96,t0-6),(96,258),(114,258)],WATER);s.text(116,Z(258)-1,'Bathroom 5',2.7,'R');L_([(114,248),(88,248),(88,-46),(310,-46)],DRAIN,dd)
    L_([(x0-6,TF),(x0-6,-40),(x0-14,-40)],RAIN,rr);s.pen(.25,RAIN,(1.6,1));s.rect(26,Z(-76),x0-14,Z(-34),(.90,.96,.94));s.text(37,Z(-58),'Rain tank',2.5,'M','c');s.text(x0-8,Z(150),'Rain pipes',2.6,'R','c',rot=90)
    L_([(48,-76),(48,-90),(150,-90),(150,-34)],RAIN,rr);s.text(154,Z(-90)-1,'Used for the garden, toilets and cleaning after filtering',2.6,'R');s.pen(.1);s.title(62,86,4,'How the water runs','Not to scale')
    s.table(408,276,[('Line',14,'l'),('What',66,'l'),('Where it goes',150,'l'),('Usual size to start from',74,'l')],[['W1','Clean water, right side','Tank room, down the duct to bathrooms 1 to 4 and the kitchen','1" main, \u00bd" to \u00be" branches'],['W2','Clean water, left side','Roof, down the left wall to bathroom 5','\u00be"'],['S1','Waste water, duct','Bathrooms 1 to 4, straight down','4" (110 mm) with a vent above the roof'],['S2','Waste water, left side','Bathroom 5, down the left wall','4" (110 mm) with a vent above the roof'],['R1 to R4','Rain pipes','Roof terrace to the underground rain tank through the filter','4" (110 mm)'],['E1','Cable pipe','From the electrical cupboard (EC) up inside the wall behind the stairs to the solar panels','At least two 2" pipes'],['EC','Electrical cupboard','Under the stairs: meter, inverter, batteries, internet box','2\'-5" x 2\'-10"']],h=6.4,fs=2.8,bold0=True)
    s.text(408,212,'Numbers for planning',3.4,'B');s.table(408,207,[('What',80,'l'),('Number',60,'l'),('How we got it',164,'l')],[['Water on the roof','2,000 litres','About 2 days for 5 people at 200 litres a day'],['Rain tank','10,000 litres','6\'-4" x 11\'-8" x 5\'-0" inside'],['Rain from the roof in one hour of 50 mm rain','%s litres'%f"{round(ROOFA*.0929*50*.85,-2):,.0f}",f'About {ROOFA*.0929:.0f} sq m of roof, 85% of the rain is caught'],['Solar','About 6.5 kW','12 panels of about 540 W each'],['Weight of the full tanks','About 2 tonnes','2,000 litres of water plus the tanks']],h=6.4,fs=2.8,bold0=True)
# ---------------------------------------------------------------- points for the engineer
def share():   # window area as a share of the floor, living rooms and bedrooms
    o={}
    for k in('living','kitchen','bed1','bed2','bed3','bed4','bed5'):
        q=PJ['rooms'][k]['poly'];f=PJ['rooms'][k]['f'];wa=0
        for ff_,w,op,t in OPEN:
            if ff_!=f or t[0] not in'W':continue
            for i in range(len(q)):
                u,v=q[i],q[(i+1)%len(q)]
                if (w[1]=='x' and u[1]==v[1] and u[1] in(w[4],w[4]+w[5]) and min(u[0],v[0])-.1<=op[1] and op[2]<=max(u[0],v[0])+.1) or (w[1]=='y' and u[0]==v[0] and u[0] in(w[4],w[4]+w[5]) and min(u[1],v[1])-.1<=op[1] and op[2]<=max(u[1],v[1])+.1):wa+=PL.TYPES[t][2]*PL.TYPES[t][3]/144
        o[k]=100*wa/PL.area(q)
    return o
def check(s):
    sh=share();lo=min(v for v in sh.values() if v>0);b5=PL.area(PJ['rooms']['bath5']['poly'])
    C=[('Room height','9.2.2','11\'-6"','3.51 m','At least 2.75 m','OK'),('Smallest bathroom','9.4.1',f'{b5:.0f} sq ft, 4\'-5\u00bd" wide',f'{PL.sqm(b5):.1f} sq m','At least 1.5 sq m, 1.0 m wide','OK'),('Floor above the ground','9.1','2\'-6"','0.76 m','At least 0.30 m, 0.45 m above flood level','Flood level?'),('Balcony width','9.14','4\'-0"','1.22 m','1.0 to 2.0 m','OK'),('Windows, share of the floor','9.20.1',f'{lo:.0f}% or more','','At least 10%, doors not counted','Bedroom 4'),('Bathroom window','9.20.1','2\'-6" x 2\'-6"','0.58 sq m','At least 0.30 sq m','OK'),('Air for bathrooms 1 to 4','9.20.2','Open screen, 7\'-10" wide','2.39 m','A closed duct would need 0.9 m','OK'),('Balcony railing','9.22','3\'-5\u00bd"','1.05 m','1.0 to 1.2 m','OK'),('Roof railing','9.22','3\'-6"','1.07 m','1.0 to 1.2 m','OK'),('Garden wall','9.26','4\'-11"','1.50 m','Up to 1.5 m','OK'),('Stair width','9.28.8','4\'-0", 3\'-9"','1.22, 1.14 m','At least 0.75 m in a private house','OK'),('Stair tread','9.29.3','10"','254 mm','At least 250 mm','OK'),('Stair riser','9.29.3','5.84", 6\u00be"','148, 171 mm','At most 190 mm','OK'),('Steps in one flight','9.29.3','18 along the back wall','','At most 15','Extra landing?'),('Stair rail above the step','9.29.3','3\'-5"','1.04 m','At least 1.0 m','OK'),('Bathroom door','9.29.1','2\'-6"','0.76 m','At least 0.75 m','OK'),('Main door','9.29.1','5\'-0" x 8\'-0"','1.52 x 2.44 m','At least 0.90 x 2.00 m','OK'),('Narrowest passage','9.29.5','4\'-0", upper hall','1.22 m','1.0 m for corridors','OK')]
    s.last=('A-09','Points for the engineer',10,N,'1:100 on A1',['The rules are the Maharashtra building rules (UDCPR 2020), chapter 9. The numbers in the table are their clauses.','The rules have a separate part for the Bhiwandi Surrounding Notified Area (10.13). Ask which office covers this plot.','For the building permit the drawings must be in metric only, and a site plan is needed.'],[('c',(.75,.75,.76),'Ground floor walls'),('c',RED,'Upper floor walls with no wall below'),('c',(.90,.72,.45),'Tank room, about 2 tonnes when full')])
    s.text(30,566,'Size check against the building rules',4.6,'B');s.table(30,561,[('What',58,'l'),('Clause',18,'l'),('In this design',48,'l'),('Metric',30,'l'),('Rule',74,'l'),('Result',30,'l')],C,h=6.4,fs=2.9,bold0=True)
    k=.254;m=PL.Map(330,392,k);PL.outline(s,m,'gf',.6);PL.walls(s,m,'gf',fill=(.75,.75,.76),lw=.5);tot=0
    under=lambda ax,q,t,u:any(w[1]==ax and w[2]-.1<=u<=w[3]+.1 and w[4]-.1<=q+t/2<=w[4]+w[5]+.1 for w in PJ['walls']['gf'])
    for nm,ax,a,b,q,t,o in PJ['walls']['ff']:
        if nm in('Front','Rear','North','South A','South B','Duct outer','Duct inner'):continue
        u=a;st=None
        while u<=b+1:
            bad=u<b and not under(ax,q,t,u+.5)
            if bad and st is None:st=u
            if not bad and st is not None:
                e=min(u,b)
                if e-st>10:s.pen(.1);s.rect(*(m.r(st,q,e,q+t) if ax=='x' else m.r(q,st,q+t,e)),RED,False);tot+=e-st
                st=None
            u+=1
    s.pen(.25,(.75,.5,.15),(1.6,1));s.rect(*m.r(291,195,375,291),None);s.pen(.1)
    for g,n in PL.GRID['x']:s.bubble(m.X(g),m.Y(-110)-6,n,3.2)
    for g,n in PL.GRID['y']:s.bubble(m.X(-66)-7,m.Y(g),n,3.2)
    s.title(m.X(-60),340,1,'Upper walls that need a beam','1:100 on A1, drawn over the ground floor');s.text(m.X(-60)+11,331.5,f'In all about {round(tot/12)} feet ({tot*.0254:.0f} m) of wall.',2.8,'R')
    x=512;y=566;s.text(x,y,'What the engineer decides',4.6,'B');y=s.bullets(x,y-9,['Foundations, after a soil test on the plot.','Columns, beams and steel. None are drawn yet. Columns can be wider than the 9" walls and then show in some room corners.','The beam across the living room, 22\'-9" without a support. It carries the wall between bedroom 5 and the stairs. The high ceiling leaves room for a deep beam.','Beams under the other upper walls marked red.','The 4\'-0" roof overhang with the molded edge, on three sides.','The four balconies, which stick out 4\'-0", with glass railings.','The slab under the two water tanks and the solar panels, also for wind.','Higher walls mean more weight and more wind on the frame. Column sizes should be worked out for floors 12\'-2" high.','Fixing of the light moldings and railings. We drew them as light parts, not solid concrete.','Final slab thickness. We assumed 5". It moves the heights by an inch or two.','Earthquake and wind design for this place.'],200,3,1.42,True)
    y-=5;s.text(x,y,'Questions to answer first',4.6,'B');y=s.bullets(x,y-9,['Is 11\'-6" the clear ceiling height, or the height from floor to floor? This set uses clear height.','The long flight has 18 steps without a landing. The rules say 15. Is it accepted for a private house, or should we add a landing half way?','Bathroom 1: the label says 8\'-3", the drawing measures 7\'-9". Which one is right?','Which office approves this plot, and how far must the house stay from the plot edges and the road?','What is the highest flood level near the plot?','Bedroom 4 has only a glass balcony door. Does it count as a window, or do we add one on the right wall?','The pooja has no window. Can we add a small vent high in the back wall for the lamp smoke?','Is there a sewer, or do we need a septic tank?'],200,3,1.42,True)
    yy=426;s.text(30,yy,'Still to come before building',4.6,'B');s.table(30,yy-5,[('Drawing or paper',70,'l'),('Who makes it',52,'l'),('Why',136,'l')],[['Plot survey and site plan','Surveyor, architect','The plot edges, the road, levels and trees are not known yet'],['Soil test','Soil laboratory','Decides the foundations'],['Structure drawings','Structural engineer','Columns, beams, slabs, steel, foundations'],['Water and waste drawings','Plumbing engineer','Pipe sizes, slopes, septic tank'],['Electrical drawings','Electrical engineer','Lights, sockets, load, earthing, lightning'],['Permit drawings','Licensed architect or engineer','Metric only, with the colors and forms the office asks for']],h=6.6,fs=2.9,bold0=True)
    s.text(30,362,"Engineer's remarks",4.6,'B');[(s.pen(.1,HAIR),s.line(30,352-j*9.5,288,352-j*9.5)) for j in range(34) if 352-j*9.5>30]
    s.pen(.15,HAIR);s.rect(310,30,712,296);s.c.setFillColorRGB(*HAIR);[s.c.circle((310+10*i)*MM,(296-10*j)*MM,.22*MM,stroke=0,fill=1) for i in range(1,40) for j in range(1,27)];s.text(310,303,"Engineer's sketches and changes",4.6,'B')
# ---------------------------------------------------------------- cover
def cover(s):
    from PIL import Image
    c=s.c;im=Image.open(HERE+'/cover_10.jpg').convert('RGB');w,h=im.size;W_,H_=811,430;hh=int(w*H_/W_);top=int((h-hh)*.6);im=im.crop((0,max(0,top),w,min(h,max(0,top)+hh)));im.save(FC.TMP+'/cover.jpg',quality=93)
    y0=T-H_;c.drawImage(FC.TMP+'/cover.jpg',L*MM,y0*MM,W_*MM,H_*MM);s.pen(.5);s.rect(L,B,R,T);s.line(L,y0,R,y0);y=y0-24
    s.text(L+12,y,'Bungalow at Sagaon',17,'B');s.text(L+12,y-10,'Bhiwandi, Thane district, Maharashtra, India',5,'R',c=MID);s.text(L+12,y-25,f"{PJ['name']}, version {PJ['version']}",7,'M');s.text(L+12,y-33,PJ['date'],4,'R',c=MID);s.rect(L+12,y-50,L+150,y-40,(.965,.93,.915),False);s.text(L+15,y-46.8,"For the engineer's review. Not for construction.",4,'B',c=RED)
    s.para(L+12,y-61,'A two-storey family house in a neoclassical style: 5 bedrooms, 5 bathrooms, 3 walk-in closets and a pooja, with stairs up to a roof terrace. The ground floor follows the engineer\'s drawing. Water tanks, solar panels and rain water collection are part of the design.',205,3.5,gap=1.5)
    s.text(L+12,B+16,"All drawings come from one set of plan data and one 3D model, so plans, elevations and sections match.",2.9,'R',c=MID);s.text(L+12,B+11,'Use the written sizes. Feet and inches lead, millimeters are converted.',2.9,'R',c=MID)
    x=270;s.text(x,y0-13,'Drawings',4.6,'B');s.table(x,y0-17,[('No.',18,'l'),('Drawing',74,'l'),('Scale on A1',46,'l')],[[n,TITLES[n],{'A-00':'-','A-06':'1:50 to 1:5','A-07':'1:25','A-08':'1:100','A-09':'1:100'}.get(n,'1:50')] for n,_ in SHEETS],h=6.6,fs=3.1,bold0=True)
    s.text(x,y0-17-6.6*11-7,'Print on A1 for the scales above. On A3 every drawing is half the size: 1:50 becomes 1:100.',2.9,'R',c=MID,fit=138)
    a0=480*453/144;st=326*114/144;f=lambda v:(f'{v:,.0f}',f'{PL.sqm(v):.1f}');cl=lambda g:sum(PL.area(r['poly']) for r in PJ['rooms'].values() if r['f']==g);B4=sum(PL.area(q) for q in([(0,0),(0,162),(-48,162),(-48,-48),(198,-48),(198,0)],[(480,0),(282,0),(282,-48),(528,-48),(528,162),(480,162)],[(0,453),(198,453),(198,501),(-48,501),(-48,291),(0,291)],[(480,453),(480,291),(528,291),(528,501),(282,501),(282,453)]))
    x=430;s.text(x,y0-13,'Areas',4.6,'B');s.table(x,y0-17,[('Part',78,'l'),('Sq ft',24,'r'),('Sq m',24,'r')],[['Ground floor, outside of walls',*f(a0)],['Upper floor, outside of walls',*f(a0)],['Stair room and tank room on the roof',*f(st)],['*House, built area',*['*'+v for v in f(2*a0+st)]],['Four balconies',*f(B4)],['Roof terrace, inside the edge',*f(PL.area(grow(-9))-st)],['Clear floor area, ground floor',*f(cl('gf'))],['Clear floor area, upper floor',*f(cl('ff'))]],h=6.6,fs=3.1)
    x=574;s.text(x,y0-13,'The house in numbers',4.6,'B');s.table(x,y0-17,[('What',62,'l'),('Feet',44,'l'),('Meters',34,'l')],[['House, side to side',ft(480),m2(480)],['House, front to back',ft(453),m2(453)],['Roof, side to side',ft(576),m2(576)],['Ground to the top of the tiled roof',ft(RIDGE+30),m2(RIDGE+30)],['Ground to the roof terrace',ft(TF+30),m2(TF+30)],['Floor to floor, ground to upper',ft(FF),m2(FF)],['Room height, both floors',ft(CG),m2(CG)],['Ground floor above the ground',ft(30),m2(30)],['Plot','About 1 acre','About 4,000 sq m'],['Style','Neoclassical','']],h=6.6,fs=3.1)
    s.text(R-6,B+7,'A-00',13,'B','r');s.text(R-6,B+22,f'Sheet 1 of {N}, A1',3,'R','r',MID);s.north(R-100,B+16,7);s.text(R-190,B+15,'North is on the left of the plans. The front faces west.',2.9,'R',c=MID)
SHEETS=[('A-00',cover),('A-01',lambda s:floor(s,'gf')),('A-02',lambda s:floor(s,'ff')),('A-03',roof),('A-04',sides),('A-05',cuts),('A-06',details),('A-07',openings),('A-08',services),('A-09',check)]
TITLES={'A-00':'Cover and areas','A-01':'Ground floor plan','A-02':'Upper floor plan','A-03':'Roof plan','A-04':'Elevations','A-05':'Sections','A-06':'Stairs and details','A-07':'Doors and windows','A-08':'Water and power','A-09':'Points for the engineer'}
def build(which=None):
    out=ROOT+'/plans/Plan_10.pdf' if not which else FC.TMP+'/part10.pdf';c=Canvas(out,pagesize=(W*MM,H*MM),initialFontName='R',pageCompression=1);c.setTitle('Bungalow at Sagaon, Plan 10');c.setAuthor('');c.setSubject("Drawing set for the engineer's review")
    for n,fn in SHEETS:
        if which and n not in which:continue
        S=Sheet(c);S.last=None;PL.PJ=PJ;fn(S)
        if S.last:strip(S,PJ,*S.last)
        c.bookmarkPage(n);c.addOutlineEntry(n+' '+TITLES[n],n,0);c.showPage()
    c.save();print(out,round(os.path.getsize(out)/1e6,1),'MB')
if __name__=='__main__':build(sys.argv[1:])
