"""Draws the whole drawing set of Plan 9 (A1 sheets):  python3 tools/drawings/sheets.py  ->  plans/Plan_9.pdf"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import plans as PL
PJ=PL.PJ;K=PL.K50;N=10;SC='1:50, A3 1:100'
def floor(s,f):
    gf=f=='gf';no='A-01' if gf else 'A-02';top=66*K if gf else 48*K
    key=[('l',.6,'Where a section is cut (sheet A-05)',RED),('l',.1,'Grid line on the middle of a wall',RED,(4,1,.6,1)),('t','D2','Door type, see sheet A-07','o'),('t','W1','Window type, see sheet A-07','hex'),('c',BLUE,'Rain pipe'),('c',PL.TINT['bath'],'Bathroom')]
    if gf:key+=[('c',PL.TINT['kitchen'],'Kitchen and dining'),('c',(1,.93,.62),'EC: electrical cupboard under the stairs')]
    else:key+=[('c',PL.TINT['closet'],'Walk-in closet'),('c',PL.TINT['pooja'],'Pooja'),('l',.18,'Kitchen and dining area below',(.62,.45,.1),(2.4,1.4))]
    notes=['Use the written sizes. Do not measure from the print.','Feet and inches lead. Millimeters are converted.','Room sizes are between bare brick walls, before plaster.','Outside walls 9" (230 mm) brick. Inside walls 9" or 4\u00bd" (115 mm).']
    notes+=['Grid lines are for reference. The engineer sets the columns.'] if gf else ['No bathroom above the kitchen or dining area. No bathroom next to the pooja.','Bathroom 3 is above 1, bathroom 4 above 2, bathroom 5 above storage 1.']
    strip(s,PJ,no,PL.FLOOR[f]+' plan',2 if gf else 3,N,SC,notes,key)
    oy=274 if gf else 279
    a=PL.Map(97 if gf else 88,oy,K);b=PL.Map(442 if gf else 441,oy,K);PL.sizes(s,f,a);PL.furnished(s,f,b)
    ty=166 if gf else 180
    s.title(52,ty,1,'Plan with sizes','1:50 on A1, 1:100 on A3');s.title(b.X(-48),ty,2,'Furniture layout','1:50 on A1, 1:100 on A3. Furniture is an idea only.')
    s.north(b.X(505),ty+20 if gf else ty+25,7);s.bar(b.X(290),ty+3,K)
    PL.roomlist(s,f,28,ty-15);PL.typelist(s,f,b.X(-66),ty-15)
    return s
import faces as FC
def roof(s):
    s.last=('A-03','Roof plan',4,N,SC,['This is Roof 3: tiled slope over the front half, roof terrace over the back half.','The left, back and right edges run 4\'-0" outside the house walls.','The front slope ends at an upright wall, so no water collects in the joint.','Two 1,000 litre tanks stand in the tank room behind the slope. Full, they weigh about 2 tonnes.','The tanks are low, so plan a small pressure pump for the upstairs showers.','12 solar panels, tilted 19\u00b0 to the south, all below the railing.','Waterproof the terrace, the joint at the slope, and around each pipe and the sunroof. Turn it up the walls by at least 1\'-0".','Railing: 3\'-8" high, corner posts 3\'-11".'],
        [('l',.2,'Which way the water runs',BLUE),('c',BLUE,'Drain to a rain pipe'),('c',PL.ROOFC,'Clay tile roof'),('c',(.80,.86,.93),'Solar panels'),('l',.2,'Parts below the tiles, dashed',MID,(2,1.2))])
    a=PL.Map(100,262,K);PL.roofplan(s,a);b=FC.Face(s,'top',433,262,K)
    b.picture();b.lines((.05,.1,.22));s.edge();s.title(52,176,1,'Roof plan','1:50 on A1, 1:100 on A3');s.title(b.X(-48),176,2,'The roof from above','From the 3D model, with the sun from the back left');s.north(b.X(510),196,7);s.bar(b.X(290),179,K)
    rows=[['Tiled front slope','32\u00b0, clay tiles on a frame','Frame and fixing by the engineer'],['Stair room roof','39\u00b0, clay tiles','Sunroof 7\'-6" x 4\'-1" on the back slope'],['Roof terrace','1,186 sq ft inside the railing','Floor falls 1 in 100 to four drains'],['Drains and rain pipes','4 pipes, 4" (110 mm)','Down the house walls to the rain tank'],['Water tanks','2 x 1,000 litres, 43\u00bd" across, 49" high','On a stand 22" above the floor'],['Solar panels','12 panels, 1,134 x 2,278 mm','14" to 43" above the floor, 19\u00b0'],['Tank room','8\'-6" x 7\'-8", door 6\'-0" x 6\'-0"','Two vents in the back wall']]
    A=round((519+39)*(492-98)/144-192*108/144)
    rows[2][1]=f'{A:,} sq ft ({PL.sqm(A):.0f} sq m) inside the railing'
    s.table(28,160,[('Part',48,'l'),('What it is',92,'l'),('Good to know',92,'l')],rows,h=5.6,bold0=True)
KEY=[('n','1','Clay roof tiles on the slope, 32\u00b0 in front, 39\u00b0 on the stair room'),('n','2','Triangle (pediment) over the entrance, on two round columns'),('n','3','Molded roof edge with small blocks'),('n','4','Stone railing, 3\'-8"'),('n','5','Cream plaster with grooves'),('n','6','Gray stone cladding'),('n','7','Balcony with black steel railing, 3\'-5"'),('n','8','Black sliding glass door, cream surround'),('n','9','Black window, dark brown surround'),('n','10','Arched porch and wooden main door'),('n','11','Rough stone terrace wall'),('n','12','Open stone screen, gives air to four bathrooms'),('n','13','Rain pipe'),('n','14','Sunroof'),('n','15','Solar panels behind the railing'),('n','16','Tank room door and vent')]
def sides(s):
    s.last=('A-04','Elevations',5,N,SC,['These drawings come straight from the 3D model, so they match the plans.','Colors and materials are a first idea.','Heights are from the finished ground floor.'],KEY,'Materials')
    T1,T2=341,65
    for (nm,ox,oy,ax,sg,no,t,tags) in(('front',65.5,T1,'x',1,1,'Front elevation (west)',[(1,420,322),(2,330,300),(3,-20,262),(5,24,196),(6,24,24),(7,440,120),(8,381,190),(9,381,70),(10,240,40),(11,40,-14)]),('back',681,T1,'x',-1,2,'Back elevation (east)',[(1,-400,325),(3,-440,262),(4,-300,284),(5,-240,180),(6,-160,18),(7,-420,118),(8,-69,190),(9,-240,80),(13,-204,60),(14,-183,412),(16,-404,303)]),
        ('left',304,T2,'y',-1,3,'Left elevation (north)',[(1,20,318),(3,-300,262),(4,-250,284),(5,-225,190),(6,-225,30),(7,-400,118),(9,-372,70),(11,-200,-14),(13,-190,100),(15,-420,275)]),('right',440,T2,'y',1,4,'Right elevation (south)',[(1,30,300),(3,300,262),(4,200,284),(5,130,196),(6,100,40),(7,440,118),(8,351,190),(9,372,70),(11,250,-14),(12,226,140),(15,420,275)])):
        F=FC.Face(s,nm,ox,oy,K);F.picture();F.lines();F.ground(F.u0+8,F.u1-8);F.grid(ax,sg,oy-27.5,-31);[F.tag(*q) for q in tags];s.title(F.X((F.u0+F.u1)/2)-34,oy-41.5,no,t,'1:50 on A1, 1:100 on A3')
    L_=FC.LV;xm=373;FC.levels(s,xm,T1,L_,[(353,393)]*4+[(65.5+528*K,681-528*K),(65.5+420*K,681-420*K),(65.5+229*K,681-229*K)],K,38)
    FC.levels(s,374.2,T2,L_,[(362,382),(360,384)]+[(353,391)]*2+[(304-110*K,440+110*K),(304-60*K,440+60*K),(304-246*K,440+246*K)],K,34)
def cuts(s):
    s.last=('A-05','Sections',6,N,SC,['A section is a cut through the house. The red marks on the plans show where.','A and C look to the left side (north). B and D look to the back (east).','Slabs are drawn 5" thick. The engineer sets the real thickness.','Columns, beams and foundations are not shown. The engineer adds them.','Beams over doors and windows are drawn 6" high as a placeholder.'],
        [('c',FC.BRICK,'Brick, cut'),('c',FC.RCC,'Concrete, cut'),('c',FC.MOLD,'Light molding (GRC or coated foam)'),('c',FC.FIN,'Floor finish, waterproofing, coping'),('c',FC.TILE,'Clay tiles with frame'),('c',FC.SOIL,'Filled and compacted soil')])
    T1,T2=341,65;R_=lambda F,L_:[s.text(F.X(u),F.Y(z),t,2.7,'M','c',halo=.88) for t,u,z in L_]
    for (nm,ox,oy,ax,at,no,t,lab) in(('A',79,T1,'x',256,'A','Section A: porch, hall, stair room',[('Living room',110,64),('Kitchen and dining',372,64),('Walk-in closet 5',43,186),('Walk-in closet 4',116,186),('Upper hall',247,186),('Walk-in closet 3',396,186),('Tank room',62,322),('Stair room',246,300),('Porch',-27,60),('Roof terrace',400,318)]),('B',439,T1,'y',215,'B','Section B: stairs and bathrooms',[('Storage 1',52,60),('Hall',255,46),('Bathroom 2',392,62),('Bathroom 5',52,186),('Upper hall',252,170),('Bathroom 4',392,188),('Stair room',190,330),('Roof terrace',410,318)]),
        ('C',79,T2,'x',400,'C','Section C: bedrooms and bathrooms',[('Bedroom 2',81,56),('Bathroom 2',192,96),('Bathroom 1',261,96),('Kitchen',380,56),('Bedroom 4',81,170),('Bathroom 4',192,222),('Bathroom 3',261,222),('Bedroom 3',372,176),('Balcony 4',-24,186),('Balcony 3',477,186),('Roof terrace',400,318)]),('D',439,T2,'y',370,'D','Section D: back rooms',[('Bedroom 1',99,30),('Kitchen and dining',300,100),('Storage 2',64,170),('Pooja',159,226),('Walk-in closet 3',240,166),('Bedroom 3',420,180),('Balcony 6',-24,186),('Balcony 3',504,186),('Roof terrace',240,318)])):
        F=FC.Face(s,nm,ox,oy,K);F.picture(.12);F.lines((.05,.08,.16),(.3,.3,.31));FC.section(F,at,ax);F.ground(F.u0+6,F.u1-6);F.grid('y' if ax=='x' else 'x',1,oy-27.5,-36);R_(F,lab);s.title(F.X(120),oy-41.5,no,t,'1:50 on A1, 1:100 on A3')
        # heights inside
        X=lambda z:F.Y(z);u={'A':330,'B':470-216,'C':330,'D':332}[nm]
        ch=lambda P,u:s.chain(P,X,F.X(u),None,'y',mmtoo=True,h=2.3)
        if nm=='A':ch([0,118],300+22);ch([126,242],328);ch([-30,0,126,252],-104);ch([252,295.8],480)
        if nm=='B':ch([0,118],300);ch([126,242],300);ch([252,352],262);ch([-30,0,126,252],-62)
        if nm=='C':ch([0,118],24);ch([126,242],24);ch([-30,0,126,252],-104);ch([125,166],488)
        if nm=='D':ch([0,118],20);ch([126,242],20);ch([-30,0,126,252],-62);ch([252,295.8],506)
    L_=FC.LV;FC.levels(s,381.5,T1,L_,[(366,399)]*4+[(79+503*K,439-50*K),(79+108*K,410),(79+248*K,439+107*K)],K,34);FC.levels(s,381.5,T2,L_,[(366,399)]*4+[(79+503*K,439-50*K),(79+62*K,410),(79+248*K,410)],K,34)

def note(s,x,y,tx,ty,t,w=52,a='l',h=2.6):   # a label with a thin pointer
    L_=s.wrap(t,'M',h,w);W_=max(sw(l,'M',h) for l in L_);n=len(L_);y0=ty-(n-1)*h*1.3-h*.45;y1=ty+h;x0=tx-1;x1=tx+W_+1
    ex=min(max(x,x0),x1);ey=y0 if y<y0 else y1 if y>y1 else ty+h*.3;ex=(x1 if x>x1 else x0 if x<x0 else ex) if y0<=y<=y1 else ex
    s.pen(.16);s.line(x,y,ex,ey);s.circ(x,y,.6,INK,False);s.pen(.1,SOFT);s.rect(x0,y0,x1,y1,(1,1,1))
    for i,l in enumerate(L_):s.text(tx,ty-i*h*1.3,l,h,'M')
def details(s):
    s.last=('A-06','Stairs and details',7,N,'1:25, 1:20, 1:10, 1:5',['All details show the shape and size we want. The engineer adds the steel, the fixing and the final thickness.','Make the moldings from light parts (GRC or coated foam) fixed to a slim concrete edge. Solid concrete would be too heavy for a 4\'-0" overhang.','Give every edge a small groove below, so rain drips off and does not stain the wall.','White edges stain in the monsoon. Use a washable outside paint.','Turn the waterproofing up behind every railing and wall.'],
        [('c',FC.BRICK,'Brick, cut'),('c',FC.RCC,'Concrete, cut'),('c',FC.MOLD,'Light molding (GRC or coated foam), not solid concrete'),('c',FC.FIN,'Floor finish and waterproofing'),('c',FC.TILE,'Clay tiles with frame')])
    k=25.4/25;F=FC.Face(s,'stair',33-88*k,300,k);F.picture(.12);F.lines((.06,.1,.18),(.3,.3,.31));F.clip();FC.section(F,215,'y');s.c.restoreState()
    Y=F.Y;X=F.X;s.chain([0,63,126,189,252],Y,X(290)+7,X(290),'y');s.chain([0,126,252],Y,X(290)+15,None,'y');s.chain([100,142,222],X,Y(-8)-6,Y(-8))
    s.text(X(250),Y(66),'9 steps up to the landing,',2.7,'R','c',halo=.9);s.text(X(250),Y(62.4),'9 more to the next floor',2.7,'R','c',halo=.9);s.text(X(238),Y(200),'Each step 7" high, 10" deep',2.7,'M','c',halo=.9);s.text(X(120),Y(48),'Landing 3\'-6"',2.7,'R','c',halo=.9);s.text(X(182),Y(182),'Rail 3\'-5" above the step',2.7,'R','c',halo=.9)
    s.title(33,Y(-8)-22,1,'Stairs, section B','1:25 on A1')
    M_=PL.Map(33-88*k,60-188*k,k);c=s.c;c.saveState();q=c.beginPath();q.rect(M_.X(88)*MM,M_.Y(190)*MM,(236-88)*k*MM,(302-190)*k*MM);c.clipPath(q,stroke=0,fill=0);PL.stairs(s,M_,'ff',3.2,False);PL.walls(s,M_,'ff');c.restoreState()
    s.chain([100,142,222],M_.X,M_.Y(188)-5,M_.Y(188));s.chain([201,243,249,291],M_.Y,M_.X(236)+7,M_.X(236),'y');s.title(33,30,2,'Stairs, upper floor plan','1:25 on A1. The same on every floor.')
    # roof edge
    k=2.54;F=FC.Face(s,'edge',272-430*k,372-228*k,k);F.picture(.12);F.lines((.09,.15,.25),(.3,.3,.31));F.clip();FC.section(F,400,'x');s.c.restoreState();X,Y=F.X,F.Y
    s.chain([252,EDGE_,295.8],Y,X(528)+6,X(524),'y');s.chain([252,295.8],Y,X(528)+15,None,'y');s.chain([453,501],X,Y(228)-6,Y(228))
    note(s,X(458),Y(249.8),X(434),Y(257.5),'4½" waterproofing and tile, falling 1 in 100 to the drains',58);note(s,X(474),Y(245),X(464),Y(232),'5" concrete slab, 4\'-0" past the wall',60);note(s,X(495),Y(264),X(452),Y(266.5),'Concrete edge, 6" thick',44);note(s,X(512),Y(262),X(511),Y(236),'Light molding, not solid concrete',30);note(s,X(499),Y(284),X(508),Y(290),'Light stone railing (GRC), 3\'-8" above the floor',36)
    s.title(272,Y(228)-22,3,'Roof edge and railing','1:10 on A1')
    F=FC.Face(s,'balc',548-448*k,372-98*k,k);F.picture(.12);F.lines((.09,.15,.25),(.3,.3,.31));F.clip();FC.section(F,400,'x');s.c.restoreState();X,Y=F.X,F.Y
    s.chain([125,133,166],Y,X(512)+5,X(508),'y');s.chain([453,501],X,Y(98)-6,Y(98));note(s,X(470),Y(121),X(459),Y(111.5),'5" concrete slab',40);note(s,X(466),Y(124.4),X(457),Y(134.5),'Floor 1" lower than the room, falling to a drain',50);note(s,X(476),Y(164.8),X(457),Y(169),'Black steel rail, 3\'-5" above the floor',56);note(s,X(495),Y(130),X(480),Y(114.5),'8" curb keeps the water in',36);note(s,X(502),Y(124),X(496),Y(102),'Light molding',30)
    s.title(548,Y(98)-22,4,'Balcony edge and railing','1:10 on A1')
    # front slope
    k=25.4/20;F=FC.Face(s,'eave',272+98*k,102-232*k,k);F.picture(.12);F.lines((.07,.12,.2),(.3,.3,.31));F.clip();FC.section(F,400,'x');s.c.restoreState();X,Y=F.X,F.Y
    s.chain([-70,0,60,106],X,Y(232)-6,Y(232));s.chain([252,FC.EAVE,FC.RIDGE],Y,X(-98)-5,X(-98),'y');note(s,X(20),Y(330),X(-60),Y(362),'Clay tiles on battens and a steel or timber frame, 32\u00b0',62);note(s,X(95),Y(300),X(20),Y(300),'A 6" upright wall closes the slope at the back',54);note(s,X(100),Y(253),X(28),Y(272),'Waterproofing turns up the wall by at least 1\'-0"',54);note(s,X(-42),Y(262),X(-93),Y(240),'Concrete edge carries the tiles',38);note(s,X(-74),Y(275.5),X(-96),Y(292),'Gutter, empties through the roof edge onto the terrace at both ends',44)
    s.title(272,Y(232)-22,5,'Front slope and tank room','1:20 on A1')
    # layers
    k=25.4/5;x0,x1=592,680
    for y0,t,L_ in((206,'Roof terrace, 10"',[(.5,(.93,.92,.90),'\u00bd" plaster'),(5,FC.RCC,'5" concrete slab'),(3.5,(.80,.72,.62),'3\u00bd" waterproofing, sloped'),(1,FC.FIN,'1" outdoor tile with bedding')]),(122,'Upper floor, 8"',[(.5,(.93,.92,.90),'\u00bd" plaster'),(5,FC.RCC,'5" concrete slab'),(1.75,(.84,.83,.80),'1\u00be" mortar bed and pipes'),(.75,(.72,.58,.45),'\u00be" floor: wood or tile')])):
        y=y0
        for th,cl,tx in L_:
            s.pen(.2);s.rect(x0,y,x1,y+th*k,cl);s.pen(.12);ym=y+th*k/2;s.line(x0-1,ym,x0-6,ym);s.text(x0-7.5,ym-.9,tx,2.6,'R','r',fit=36);y+=th*k
        s.text(x0,y+3,t,3.2,'B');T_=[0];[T_.append(T_[-1]+l[0]) for l in L_];s.chain([0,T_[-1]],lambda v:y0+v*k,x1+6,x1+1,'y')
    s.title(556,58,6,'Layers of the floors','1:5 on A1. The thickness is an assumption.')
EDGE_=FC.EDGE
def panel(s,x,y,w,h,k,pan,two=False):   # painted door leaf with its raised panels
    s.pen(.2);s.rect(x-2*k,y,x+(w+2)*k,y+(h+2)*k,(.95,.945,.93));s.pen(.25);n=2 if two else 1;lw=w/n
    for i in range(n):
        a=x+i*lw*k;s.rect(a,y,a+lw*k,y+h*k,(.985,.98,.97))
        for u,v in pan:
            for d in(0,1.1,2.2):s.pen(.12);s.rect(a+(5+d)*k,y+(u+d)*k,a+(lw-5-d)*k,y+(v-d)*k)
        hx=a+(lw-3 if not two or i==0 else 3)*k;s.pen(.3,(.65,.5,.25));s.line(hx,y+36*k,hx+(-5 if not two or i==0 else 5)*k,y+36*k)
def openings(s):
    s.last=('A-07','Doors and windows',8,N,'1:25 on A1',['Sizes are the brick openings. The maker measures on site before cutting.','Frames, glass and colors are a first idea.','Add mosquito mesh and safety grilles where the family wants them.','Low glass and glass in doors should be safety glass.','Numbers are counted from the plan by the drawing program.'],[('t','D2','Door','o'),('t','W1','Window','hex')])
    from collections import Counter
    k=25.4/25;x=40;y=424
    row=[('D1','oD1',60,84,0),('D2',None,39,84,0),('D3',None,30,84,0),('D4','glazed',39,84,0),('D5',None,72,72,0),('SD1','oSD1',96,96,FC.FF),('SD2','oSD2',72,96,FC.FF)]
    row2=[('W1','oW1',96,60,0),('W2','oW2',72,60,0),('W3','oW3',60,60,0),('W4','oW4',30,54,FC.TF),('V1','oV1',30,30,0)]
    MID_={'oD1':240,'oD4':-319.5,'oSD1':99,'oSD2':-69,'oW1':99,'oW2':-372,'oW3':-240,'oW4':-264,'oV1':-264}
    def one(t,v,w,h,z0,x,y,sill):
        if v and v[0]=='o':
            F=FC.Face(s,v,0,0,k,200);F.ox=x+w*k/2+4-MID_[v]*k;F.oy=y-(z0+sill)*k;F.picture();F.lines((.08,.14,.22));a=F.X(MID_[v]-w/2)
        else:
            a=x+4;panel(s,a,y,w,h,k,[(7,30),(37,h-7)] if v!='glazed' else [(5,27)],t=='D5')
            if v=='glazed':
                s.pen(.2);s.rect(a+5*k,y+32*k,a+(w-5)*k,y+(h-5)*k,(.80,.87,.90));s.pen(.35,(.9,.9,.9));[s.line(a+5*k,y+z*k,a+(w-5)*k,y+z*k) for z in(47,62.5)];s.line(a+w/2*k,y+32*k,a+w/2*k,y+(h-5)*k);s.pen(.08);[s.line(a+5*k,y+z*k,a+(w-5)*k,y+z*k) for z in(46.5,47.5,62,63)];[s.line(a+(w/2+d)*k,y+32*k,a+(w/2+d)*k,y+(h-5)*k) for d in(-.5,.5)]
                hx=a+(w-2.5)*k;s.pen(.6,(.65,.5,.25));s.line(hx,y+33*k,hx,y+41*k)
        b=a+w*k;s.chain([0,w],lambda q:a+q*k,y-(15 if t[0] in'WV' else 9),y-(9 if t[0] in'WV' else 1));s.chain([0,h]+([h+30] if t=='D1' else []),lambda q:y+q*k,a-15,a-(9 if v and v[0]=='o' else 3),'y');s.tag(a+4,y-(26 if t[0] in'WV' else 20),t,r=3.4,h=3,shape='hex' if t[0] in'WV' else 'o');s.text(a+10,y-(27 if t[0] in'WV' else 21),PL.TYPES[t][0],2.9,'M');return b
    for t,v,w,h,z0 in row:b=one(t,v,w,h,z0,x,y,0);x=b+27
    x=40;y=274
    for t,v,w,h,z0 in row2:b=one(t,v,w,h,z0,x,y,PL.TYPES[t][4]);x=b+36
    # sunroof, as seen along the slope
    a=x+4;s.pen(.25);s.rect(a,y,a+90*k,y+48.7*k,(.30,.30,.31))
    for i in range(3):s.pen(.12);s.rect(a+(3+i*29)*k,y+4*k,a+(29+i*29)*k,y+44.7*k,(.80,.87,.90))
    s.chain([0,90],lambda q:a+q*k,y-15,y-1);s.chain([0,48.7],lambda q:y+q*k,a-15,a-1,'y');s.tag(a+4,y-26,'RL',r=3.4,h=3);s.text(a+10,y-27,'Sunroof over the stairs, along the slope',2.9,'M')
    C=Counter((g,t) for g,_,_,t in PL.OPEN);where=dict(D1='Main entrance',D2='All bedrooms, storage 2',D3='All bathrooms, storage 1',D4='Kitchen to the back, stair room to the roof',D5='Tank room on the roof',SD1='Bedrooms 3, 4 and 5 to their balconies',SD2='Storage 2 to balcony 6',W1='Living room, bedrooms 1, 2 and 5',W2='Bedrooms 1 and 3, kitchen, storage 2',W3='Dining area',W4='Stair room',V1='Bathrooms, storage 1, walk-in closet 3',RL='Stair room roof')
    made=dict(D1='Solid wood, brown, arched panel 2\'-6" high above it',D2='Painted wood, white',D3='Painted wood, white, moisture proof',D4='Painted wood and safety glass',D5='Painted steel or wood',SD1='Black aluminum, safety glass',SD2='Black aluminum, safety glass',W1='Black aluminum, clear glass',W2='Black aluminum, clear glass',W3='Black aluminum, clear glass',W4='Black aluminum, clear glass',V1='Black aluminum, frosted glass',RL='Black aluminum, laminated safety glass')
    cols=[('Type',16,'l'),('What',58,'l'),('Opening, ft',32,'l'),('Opening, mm',32,'l'),('Sill',14,'r'),('Ground',17,'r'),('Upper',15,'r'),('Roof',13,'r'),('Total',14,'r'),('',5,'l'),('Where',95,'l'),('Made of (idea)',88,'l'),('Glass area each',30,'r')];rows=[];tt=[0,0,0]
    for t,(n,sz,w,h,sl) in PL.TYPES.items():
        q=[C[(f,t)] for f in('gf','ff','tf')];tt=[a+b for a,b in zip(tt,q)];gl=t[0] in'WVR' or t[:2]=='SD';rows.append([t,n,sz,f'{w*25.4:.0f} x {h*25.4:.0f}',ft(sl) if sl else '-',*[v or '-' for v in q],sum(q),'',where[t],made[t],f'{w*h/144:.0f} sq ft' if gl else '-'])
    rows.append(['*Total','','','','',*[f'*{v}' for v in tt],f'*{sum(tt)}','','','',''])
    s.table(30,214,cols,rows,h=6.6,fs=2.95,bold0=True);return tt
ROOFA=(576*395+620*176+264*20)/144;WATER=(.12,.42,.72);DRAIN=(.50,.33,.18);RAIN=(.10,.55,.42);POWER=(.78,.22,.16)
def services(s):
    s.last=('A-08','Water and power',9,N,'1:100 on A1',['These routes are a proposal. The plumber and the electrician set the sizes.','Four bathrooms share one duct, so their pipes run straight down. Bathroom 5 has its own pipe on the left wall.','Every cable for power, internet, TV and cameras runs in a pipe inside the walls and slabs.','Place the empty pipes before the slabs are poured and the walls are plastered. Add a few spare ones.','The rain tank stays 5\'-0" clear of the terrace wall. The plot survey fixes its final place.','The front and side gutters fall to the back and empty through the roof edge onto the terrace, so all rain reaches pipes R1 to R4.','Plan the solar cable pipe and the fixing points now, even if the panels come later.'],
        [('l',.7,'Clean water',WATER),('l',.7,'Waste water',DRAIN,(2.4,1.2)),('l',.7,'Rain water',RAIN,(.9,.9)),('l',.7,'Power and data',POWER,(4,1.2,.8,1.2)),('t','W1','Pipe going up or down','o')])
    k=.254
    def route(m,P,c,dash=None,w=.55):s.pen(w,c,dash);s.path([(m.X(a),m.Y(b)) for a,b in P],None,True,False);s.pen(.1)
    def riser(m,x,y,t,c):rt.append((m.X(x),m.Y(y),t,c))
    lt=(.60,.61,.63);dd=(2.4,1.2);rr=(.9,.9);pp=(4,1.2,.8,1.2)
    a=PL.Map(84,398,k);b=PL.Map(312,398,k);c=PL.Map(512,398,k);rt=[]
    PL.outline(s,a,'gf',.6);PL.fixtures(s,a,'gf',('wc','basin','shower'),.45);PL.walls(s,a,'gf',fill=lt,lw=.6);PL.outline(s,b,'ff',.7);PL.fixtures(s,b,'ff',('wc','basin','shower'),.45);PL.walls(s,b,'ff',fill=lt,lw=.6)
    # roof, simple
    X,Y=c.X,c.Y;s.pen(.2);s.path([(X(u),Y(v)) for u,v in((-48,106),(-48,501),(528,501),(528,106))],(.985,.98,.97));s.rect(X(-70),Y(-70),X(550),Y(106),PL.ROOFC);PL.walls(s,c,'tf',fill=lt,lw=.6);s.pen(.18,MID,(1.6,1));s.rect(*c.r(236,0,338,98));s.pen(.15);[s.circ(X(u),Y(v),21.75*k,(1,1,1)) for u,v in PJ['roof']['tanks']]
    for u,v in PJ['roof']['solar']['at']:s.rect(*c.r(u,v,u+84.8,v+136.2),(.80,.86,.93))
    # clean water
    route(c,[(311,62),(311,84),(458,84),(458,172)],WATER);route(c,[(262,62),(262,84),(-26,84),(-26,246),(-6,246)],WATER);riser(c,458,176,'W1',WATER);riser(c,-12,246,'W2',WATER)
    route(b,[(458,176),(458,286)],WATER);route(b,[(458,212),(360,212)],WATER);route(b,[(458,241),(352,241)],WATER);route(b,[(-12,246),(20,246),(88,246)],WATER);riser(b,458,176,'W1',WATER);riser(b,-12,246,'W2',WATER)
    route(a,[(458,176),(458,296),(466,296),(466,438),(360,438)],WATER);route(a,[(458,212),(360,212)],WATER);route(a,[(458,241),(312,241)],WATER);riser(a,458,176,'W1',WATER)
    # waste water
    route(b,[(455,226),(400,226)],DRAIN,dd);route(b,[(20,222),(-10,222)],DRAIN,dd);riser(b,455,230,'S1',DRAIN);riser(b,-14,216,'S2',DRAIN)
    route(a,[(455,230),(400,230)],DRAIN,dd);route(a,[(360,446),(360,476),(566,476),(566,230),(455,230)],DRAIN,dd);route(a,[(-14,216),(-30,216),(-30,-124),(566,-124),(566,230)],DRAIN,dd);riser(a,455,230,'S1',DRAIN);riser(a,-14,216,'S2',DRAIN)
    s.pen(.55,DRAIN);s.line(a.X(566),a.Y(140),a.X(592),a.Y(140));s.path([(a.X(600),a.Y(140)),(a.X(586),a.Y(147)),(a.X(586),a.Y(133))],DRAIN,False);s.text(a.X(604),a.Y(150),'To the septic tank',2.3,'R');s.text(a.X(604),a.Y(136),'or sewer: engineer',2.3,'R')
    # rain
    for n,(u,v) in enumerate(PJ['roof']['pipes']):
        du,dv=(-9,0) if u<0 else (0,9)
        for m_ in(a,b):riser(m_,u+du*1.6,v+dv*1.6+(0 if u>0 else (-10 if n==0 else 14)),f'R{n+1}',RAIN)
        riser(c,u+(12 if u<0 else 0),v-(12 if v>400 else 0),f'R{n+1}',RAIN)
    r_=PJ['rain'];fx,fy=r_['filter'];x0,y0,x1,y1=r_['box'];s.pen(.25,RAIN,(1.6,1));s.rect(*a.r(x0,y0,x1,y1),(.90,.96,.94));s.text(a.X((x0+x1)/2),a.Y(378),'Rain tank',2.4,'M','c');s.text(a.X((x0+x1)/2),a.Y(364),'10,000 litres,',2.1,'R','c');s.text(a.X((x0+x1)/2),a.Y(351),'underground',2.1,'R','c')
    route(a,[(-17,180),(-48,180),(-48,400),(-126,400)],RAIN,rr);route(a,[(-17,302),(-48,302)],RAIN,rr);route(a,[(276,470),(276,488),(fx,488),(fx,fy+12)],RAIN,rr);route(a,[(204,470),(204,488)],RAIN,rr)
    fx,fy=r_['filter'];px,py=r_['pit'];s.pen(.25,RAIN);s.rect(*a.r(fx-12,fy-12,fx+12,fy+12),(1,1,1));s.text(a.X(fx+16),a.Y(fy-6),'Filter',2.2,'R');s.circ(a.X(px),a.Y(py),17*k,(1,1,1));route(a,[(px,fy+12),(px,py-17)],RAIN,rr);s.text(a.X(px+22),a.Y(py-4),'Soak pit for extra water',2.2,'R');s.chain([x1,-66],a.X,a.Y(y0)-5,a.Y(y0),h=2.2,mmtoo=False)
    # power
    route(a,[(209,270),(228,270),(228,296)],POWER,pp);s.pen(.2);s.rect(*a.r(196,249.5,222,291),(1,.93,.62));s.text(a.X(209),a.Y(270)-.7,'EC',2.1,'B','c')
    for m_ in(a,b,c):riser(m_,232,302,'E1',POWER)
    route(c,[(232,302),(232,342),(-20,342)],POWER,pp);route(c,[(232,342),(500,342)],POWER,pp);[route(c,[(u+42,342),(u+42,352)],POWER,pp) for u,_ in PJ['roof']['solar']['at']]
    for m_,n,t in((a,1,'Ground floor'),(b,2,'Upper floor'),(c,3,'Roof')):s.title(m_.X(-40),358,n,t,'1:100 on A1')
    for x_,y_,t_,c_ in rt:s.tag(x_,y_,t_,r=2.4,h=2.2,c=c_)
    s.north(a.X(-150),384,6)
    for t,u,v in(('Tanks and pump',287,-22),('Solar panels',240,480),('Stair room',187,246)):s.text(c.X(u),c.Y(v),t,2.4,'M','c',halo=.9)
    # how the water runs: a simple picture from the roof down
    x0,x1,y=62,330,142;Z=lambda z:y+z*.42;s.pen(.5);s.line(x0-14,Z(-30),x1+20,Z(-30))
    for z,t in((0,'Ground floor'),(FC.FF,'Upper floor'),(FC.TF,'Roof')):s.pen(.35);s.line(x0,Z(z),x1,Z(z));s.text(x0+2,Z(z)+1.6,t,2.7,'M')
    s.pen(.35);s.line(x0,Z(-30),x0,Z(252));s.line(x1,Z(-30),x1,Z(252))
    for i in(0,1):s.pen(.25,WATER);s.rect(118+i*30,Z(270),142+i*30,Z(320),(.92,.96,.99));s.text(130+i*30,Z(293),'1,000 L',2.6,'M','c')
    P=lambda Q_,c_,d=None,w=.7:(s.pen(w,c_,d),s.path([(u,Z(v)) for u,v in Q_],None,True,False),s.pen(.1))
    P([(130,270),(130,262),(190,262),(190,266)],WATER);P([(160,270),(160,262)],WATER);s.pen(.25,WATER);s.circ(194,Z(262)+1,4.2,(1,1,1));s.text(194,Z(262)+.1,'Pump',2.3,'M','c');P([(198.4,263),(300,263),(300,14)],WATER);s.pen(.1)
    for z,t,q in((222,'Bathrooms 3 and 4',240),(96,'Bathrooms 1 and 2',240),(40,'Kitchen',240)):P([(300,z),(q+22,z)],WATER);s.text(q+20,Z(z)-1,t,2.7,'R','r');P([(q+22,z-10),(310,z-10)],DRAIN,dd)
    P([(310,214),(310,-46),(352,-46)],DRAIN,dd);s.text(354,Z(-46)-1,'Septic tank or sewer',2.7,'R')
    P([(190,256),(96,256),(96,222),(114,222)],WATER);s.text(116,Z(222)-1,'Bathroom 5',2.7,'R');P([(114,212),(88,212),(88,-46),(310,-46)],DRAIN,dd)
    P([(x0-6,252),(x0-6,-40),(x0-14,-40)],RAIN,rr);s.pen(.25,RAIN,(1.6,1));s.rect(26,Z(-72),x0-14,Z(-34),(.90,.96,.94));s.text(37,Z(-56),'Rain tank',2.5,'M','c');s.text(x0-8,Z(150),'Rain pipes',2.6,'R','c',rot=90)
    P([(48,-72),(48,-84),(150,-84),(150,-34)],RAIN,rr);s.text(154,Z(-84)-1,'Used for the garden, toilets and cleaning after filtering',2.6,'R');s.pen(.1)
    s.title(62,86,4,'How the water runs','Not to scale')
    cols=[('Line',14,'l'),('What',66,'l'),('Where it goes',150,'l'),('Usual size to start from',74,'l')]
    rows=[['W1','Clean water, right side','Tank room, down the duct to bathrooms 1 to 4 and the kitchen','1" main, \u00bd" to \u00be" branches'],['W2','Clean water, left side','Roof, down the left wall to bathroom 5','\u00be"'],['S1','Waste water, duct','Bathrooms 1 to 4, straight down','4" (110 mm) with a vent above the roof'],['S2','Waste water, left side','Bathroom 5, down the left wall','4" (110 mm) with a vent above the roof'],['R1 to R4','Rain pipes','Roof terrace to the underground rain tank through the filter','4" (110 mm)'],['E1','Cable pipe','From the electrical cupboard (EC) up inside the wall behind the stairs to the solar panels','At least two 2" pipes'],['EC','Electrical cupboard','Under the stairs: meter, inverter, batteries, internet box','2\'-2" x 3\'-6"']]
    s.table(408,276,cols,rows,h=6.4,fs=2.8,bold0=True)
    s.text(408,212,'Numbers for planning',3.4,'B');s.table(408,207,[('What',80,'l'),('Number',60,'l'),('How we got it',164,'l')],[['Water on the roof','2,000 litres','About 2 days for 5 people at 200 litres a day'],['Rain tank','10,000 litres','6\'-4" x 11\'-8" x 5\'-0" inside'],['Rain from the roof in one hour of 50 mm rain','%s litres'%f"{round(ROOFA*.0929*50*.85,-2):,.0f}",f'About {ROOFA*.0929:.0f} sq m of roof, 85% of the rain is caught'],['Solar','About 6.5 kW','12 panels of about 540 W each'],['Weight of the full tanks','About 2 tonnes','2,000 litres of water plus the tanks']],h=6.4,fs=2.8,bold0=True)
CHECK=[('Room height','9.2.2','9\'-10" and 9\'-8"','2.95 m','At least 2.75 m','OK'),('Bathroom size','9.4.1','39 sq ft or more','3.6 sq m','At least 1.5 sq m, 1.0 m wide','OK'),('Floor above the ground','9.1','2\'-6"','0.76 m','At least 0.30 m, 0.45 m above flood level','Flood level?'),('Balcony width','9.14','4\'-0"','1.22 m','1.0 to 2.0 m','OK'),('Windows, share of the floor','9.20.1','16% or more','','At least 10%, doors not counted','Bedroom 4'),('Bathroom window','9.20.1','2\'-6" x 2\'-6"','0.58 sq m','At least 0.30 sq m','OK'),('Air for bathrooms 1 to 4','9.20.2','Open screen, 7\'-10" wide','2.39 m','A closed duct would need 0.9 m','OK'),('Balcony railing','9.22','3\'-5"','1.04 m','1.0 to 1.2 m','OK'),('Roof railing','9.22','3\'-8", posts 3\'-11"','1.11 m','1.0 to 1.2 m','OK'),('Garden wall','9.26','4\'-11"','1.50 m','Up to 1.5 m','OK'),('Stair width','9.28.8','3\'-6"','1.07 m','At least 0.75 m in a private house','OK'),('Stair tread and riser','9.29.3','10" and 7"','254, 178 mm','At least 250, at most 190 mm','OK'),('Steps in one flight','9.29.3','9','','At most 15','OK'),('Stair rail above the step','9.29.3','3\'-5"','1.04 m','At least 1.0 m','OK'),('Bathroom door','9.29.1','2\'-6"','0.76 m','At least 0.75 m','OK'),('Main door','9.29.1','5\'-0" x 7\'-0"','1.52 x 2.13 m','At least 0.90 x 2.00 m','OK'),('Narrowest passage','9.29.5','3\'-3", upper hall','0.99 m','1.0 m for corridors','Widen a little')]
def check(s):
    s.last=('A-09','Points for the engineer',10,N,'1:100 on A1',['The rules are the Maharashtra building rules (UDCPR 2020), chapter 9. The numbers in the table are their clauses.','The rules have a separate part for the Bhiwandi Surrounding Notified Area (10.13). Ask which office covers this plot.','For the building permit the drawings must be in metric only, and a site plan is needed.','All 20 rooms in the 3D model were measured and match these drawings.'],[('c',(.75,.75,.76),'Ground floor walls'),('c',RED,'Upper floor walls with no wall below'),('c',(.90,.72,.45),'Tank room, about 2 tonnes when full')])
    s.text(30,566,'Size check against the building rules',4.6,'B');cols=[('What',58,'l'),('Clause',18,'l'),('In this design',48,'l'),('Metric',30,'l'),('Rule',74,'l'),('Result',30,'l')]
    s.table(30,561,cols,CHECK,h=6.6,fs=2.9,bold0=True)
    # upper walls without support
    k=.254;m=PL.Map(330,392,k);PL.outline(s,m,'gf',.6);PL.walls(s,m,'gf',fill=(.75,.75,.76),lw=.5);tot=0
    def under(ax,q,t,u):
        for w in PJ['walls']['gf']:
            if w[1]==ax and w[2]-.1<=u<=w[3]+.1 and w[4]-.1<=q+t/2<=w[4]+w[5]+.1:return True
        return False
    for w in PJ['walls']['ff']:
        nm,ax,a,b,q,t,o=w
        if nm in('Front','Rear','North','South A','South B','Duct outer','Duct inner'):continue
        u=a;st=None
        while u<=b+.01:
            bad=u<b and not under(ax,q,t,u+.5)
            if bad and st is None:st=u
            if not bad and st is not None:
                if u-st>10:s.pen(.1);s.rect(*(m.r(st,q,u,q+t) if ax=='x' else m.r(q,st,q+t,u)),RED,False);tot+=u-st
                st=None
            u+=1
        if st is not None and b-st>10:s.rect(*(m.r(st,q,b,q+t) if ax=='x' else m.r(q,st,q+t,b)),RED,False);tot+=b-st
    s.pen(.25,(.75,.5,.15),(1.6,1));s.rect(*m.r(236,0,338,98),None);s.pen(.1)
    for g,n in PL.GRID['x']:s.bubble(m.X(g),m.Y(-110)-6,n,3.2)
    for g,n in PL.GRID['y']:s.bubble(m.X(-66)-7,m.Y(g),n,3.2)
    s.title(m.X(-60),340,1,'Upper walls that need a beam','1:100 on A1, drawn over the ground floor');s.text(m.X(-60)+11,331.5,f'In all about {round(tot/12)} feet ({tot*.0254:.0f} m) of wall.',2.8,'R')
    x=512;y=566;s.text(x,y,'What the engineer decides',4.6,'B');y=s.bullets(x,y-9,['Foundations, after a soil test on the plot.','Columns, beams and steel. None are drawn yet. Columns can be wider than the 9" walls and then show in some room corners.','Beams under the upper walls marked red, mainly over the open living room.','The 4\'-0" roof overhang with the stone railing on its edge, on three sides.','The four balconies, which stick out 4\'-0".','The slab under the two water tanks and the solar panels, also for wind.','The frame of the tiled roof and the triangle on its two columns.','Fixing of the light moldings and railings. We drew them as light parts, not solid concrete.','Final slab thickness. We assumed 5". It moves the heights by an inch or two.','Earthquake and wind design for this place.'],200,3,1.45,True)
    y-=6;s.text(x,y,'Questions to answer first',4.6,'B');y=s.bullets(x,y-9,['Which office approves this plot, and how far must the house stay from the plot edges and the road?','What is the highest flood level near the plot?','Bedroom 4 has only a glass balcony door. Does it count as a window, or do we add one on the side wall?','The upper hall is 3\'-3" wide in front of the pooja. Can we make it 3\'-9" or 4\'-0"? The pooja and walk-in closet 3 would get 6" to 9" shorter.','The pooja has no window. Can we add a small vent high in the back wall for the lamp smoke?','Is there a sewer, or do we need a septic tank?'],200,3,1.45,True)
    # what a full set still needs
    s.text(30,300 if False else 420,'',3);yy=424;s.text(30,yy,'Still to come before building',4.6,'B')
    s.table(30,yy-5,[('Drawing or paper',70,'l'),('Who makes it',52,'l'),('Why',136,'l')],[['Plot survey and site plan','Surveyor, architect','The plot edges, the road, levels and trees are not known yet'],['Soil test','Soil laboratory','Decides the foundations'],['Structure drawings','Structural engineer','Columns, beams, slabs, steel, foundations'],['Water and waste drawings','Plumbing engineer','Pipe sizes, slopes, septic tank'],['Electrical drawings','Electrical engineer','Lights, sockets, load, earthing, lightning'],['Permit drawings','Licensed architect or engineer','Metric only, with the colors and forms the office asks for']],h=6.6,fs=2.9,bold0=True)
    for i,(t,L_) in enumerate((("Engineer's remarks",34),)):
        s.text(30,362,t,4.6,'B')
        for j in range(L_):s.pen(.1,HAIR);s.line(30,352-j*9.5,288,352-j*9.5) if 352-j*9.5>30 else None
    s.pen(.15,HAIR);s.rect(310,30,712,308);s.c.setFillColorRGB(*HAIR);[s.c.circle((310+10*i)*MM,(308-10*j)*MM,.22*MM,stroke=0,fill=1) for i in range(1,40) for j in range(1,28)]
    s.text(310,316,"Engineer's sketches and changes",4.6,'B')
def cover(s):
    c=s.c;hero=ROOT+'/tools/drawings/cover.jpg'   # rendered in Blender from the same model
    from PIL import Image
    im=Image.open(hero).convert('RGB');w,h=im.size;W_,H_=811,430;hh=int(w*H_/W_);top=int((h-hh)*.75);im=im.crop((0,max(0,top),w,min(h,max(0,top)+hh)));im.save(FC.TMP+'/cover.jpg',quality=93)
    y0=T-H_;c.drawImage(FC.TMP+'/cover.jpg',L*MM,y0*MM,W_*MM,H_*MM);s.pen(.5);s.rect(L,B,R,T);s.line(L,y0,R,y0)
    y=y0-24;s.text(L+12,y,'Bungalow at Sagaon',17,'B');s.text(L+12,y-10,'Bhiwandi, Thane district, Maharashtra, India',5,'R',c=MID)
    s.text(L+12,y-25,f"{PJ['name']}, version {PJ['version']}",7,'M');s.text(L+12,y-33,PJ['date'],4,'R',c=MID);s.rect(L+12,y-50,L+150,y-40,(.965,.93,.915),False);s.text(L+15,y-46.8,"For the engineer's review. Not for construction.",4,'B',c=RED)
    s.para(L+12,y-61,'A two-storey family house in a neoclassical style: 5 bedrooms, 5 bathrooms, 3 walk-in closets and a pooja, with one staircase up to a roof terrace. Water tanks, solar panels and rain water collection are part of the design.',205,3.5,gap=1.5)
    s.text(L+12,B+16,"All drawings come from one set of plan data and one 3D model, so plans, elevations and sections match.",2.9,'R',c=MID);s.text(L+12,B+11,'Use the written sizes. Feet and inches lead, millimeters are converted.',2.9,'R',c=MID)
    x=270;s.text(x,y0-13,'Drawings',4.6,'B');s.table(x,y0-17,[('No.',18,'l'),('Drawing',74,'l'),('Scale on A1',46,'l')],[[n,TITLES[n],{'A-00':'-','A-04':'1:50','A-05':'1:50','A-06':'1:25 to 1:5','A-07':'1:25','A-08':'1:100','A-09':'1:100'}.get(n,'1:50')] for n,_ in SHEETS],h=6.6,fs=3.1,bold0=True)
    s.text(x,y0-17-6.6*11-7,'Print on A1 for the scales above. On A3 every drawing is half the size: 1:50 becomes 1:100.',2.9,'R',c=MID,fit=138)
    # areas
    a0=480*453/144;bal=[sum(PL.area(q) for q in [[(0,0),(0,162),(-48,162),(-48,-48),(198,-48),(198,0)]])]*4;st=192*108/144;tk=102*98/144;carp=lambda f:sum(PL.area(r['poly']) for k,r in PL.rooms(f));B4=[PL.area(q) for q in([(0,0),(0,162),(-48,162),(-48,-48),(198,-48),(198,0)],[(480,0),(282,0),(282,-48),(528,-48),(528,162),(480,162)],[(0,453),(198,453),(198,501),(-48,501),(-48,291),(0,291)],[(480,453),(480,291),(528,291),(528,501),(282,501),(282,453)])]
    x=430;s.text(x,y0-13,'Areas',4.6,'B');f=lambda v:(f'{v:,.0f}',f'{PL.sqm(v):.1f}');ter=(519+39)*(492-98)/144-st
    rows=[['Ground floor, outside of walls',*f(a0)],['Upper floor, outside of walls',*f(a0)],['Stair room on the roof',*f(st)],['Tank room',*f(tk)],['*House, built area',*['*'+v for v in f(2*a0+st+tk)]],['Four balconies',*f(sum(B4))],['Roof terrace, inside the railing',*f(ter)],['Clear floor area, ground floor',*f(carp('gf'))],['Clear floor area, upper floor',*f(carp('ff'))]]
    s.table(x,y0-17,[('Part',78,'l'),('Sq ft',24,'r'),('Sq m',24,'r')],rows,h=6.6,fs=3.1)
    x=574;s.text(x,y0-13,'The house in numbers',4.6,'B')
    s.table(x,y0-17,[('What',62,'l'),('Feet',44,'l'),('Meters',34,'l')],[['House, side to side',ft(480),m2(480)],['House, front to back',ft(453),m2(453)],['Roof, side to side',ft(620),m2(620)],['Ground to stair room ridge',ft(FC.TOPS+30),m2(FC.TOPS+30)],['Floor to floor',ft(126),m2(126)],['Room height, ground and upper','9\'-10", 9\'-8"','3.00, 2.95'],['Ground floor above the ground',ft(30),m2(30)],['Plot','About 1 acre','About 4,000 sq m'],['Style','Neoclassical','']],h=6.6,fs=3.1)
    s.text(R-6,B+7,'A-00',13,'B','r');s.text(R-6,B+22,f'Sheet 1 of {N}, A1',3,'R','r',MID);s.north(R-100,B+16,7);s.text(R-190,B+15,'North is on the left of the plans. The front faces west.',2.9,'R',c=MID)
def build(which=None):
    out=ROOT+'/plans/Plan_9.pdf' if not which else FC.TMP+'/part.pdf';c=Canvas(out,pagesize=(W*MM,H*MM),initialFontName='R',pageCompression=1);c.setTitle('Bungalow at Sagaon, Plan 9');c.setAuthor('');c.setSubject("Drawing set for the engineer's review")
    for n,fn in SHEETS:
        if which and n not in which:continue
        S=Sheet(c);S.last=None;fn(S)
        if S.last:strip(S,PJ,*S.last)
        c.bookmarkPage(n);c.addOutlineEntry(n+' '+TITLES[n],n,0);c.showPage()
    c.save();print(out,round(os.path.getsize(out)/1e6,1),'MB')
SHEETS=[('A-00',cover),('A-01',lambda s:floor(s,'gf')),('A-02',lambda s:floor(s,'ff')),('A-03',roof),('A-04',sides),('A-05',cuts),('A-06',details),('A-07',openings),('A-08',services),('A-09',check)]
TITLES={'A-00':'Cover and areas','A-01':'Ground floor plan','A-02':'Upper floor plan','A-03':'Roof plan','A-04':'Elevations','A-05':'Sections','A-06':'Stairs and details','A-07':'Doors and windows','A-08':'Water and power','A-09':'Points for the engineer'}
if __name__=='__main__':build(sys.argv[1:])
