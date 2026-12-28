"""Plans 10, 11 and 12: the engineer's own ground floor, 11'-6" ceilings, and three ways to lay out the upper floor.
   python3 tools/drawings/options.py  ->  plans/Plans_10_11_12.pdf and pictures in out/drawings/options/"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import plans as PL,plans8 as Q,copy
from plans8 import w,D,bed,it,room,vanity,frbed,F0
K=PL.K50;CEIL=138;FU=CEIL+8;TU=FU+CEIL+10;R1=FU/25;R2=(TU-FU)/22;DATE='28 Dec 2026'
BA,PO,CL,KI=PL.TINT['bath'],PL.TINT['pooja'],PL.TINT['closet'],PL.TINT['kitchen'];LO=(.945,.93,.90)
PL.TYPES.update(D1=('Main door, two leaves',"5'-0\" x 8'-0\"",60,96,0),D2=('Room door',"3'-3\" x 8'-0\"",39,96,0),D3=('Bathroom, storage door',"2'-6\" x 8'-0\"",30,96,0),D4=('Glazed outside door',"3'-3\" x 8'-0\"",39,96,0),SD1=('Sliding glass door',"8'-0\" x 8'-8\"",96,104,0),SD2=('Sliding glass door',"6'-0\" x 8'-8\"",72,104,0),
 W1=('Window, four panes',"8'-0\" x 5'-8\"",96,68,36),W2=('Window, three panes',"6'-0\" x 5'-8\"",72,68,36),W3=('Window, three panes',"5'-0\" x 5'-8\"",60,68,36),V1=('High window',"2'-6\" x 2'-6\"",30,30,74))
ENG="Ground floor: walls, doors, windows and stairs exactly as in the engineer's drawing."
def base(rear,north,front=F0):
    O=Q.base();O['W']['ff']=[];O['D']['ff']=[];O['I']=[i for i in O['I'] if i['floor']=='gf' or (i['room']=='' and i['type']=='plant')]
    w(O,'Front','x',0,480,0,*front,t=9);w(O,'Rear','x',0,480,444,*rear,t=9);w(O,'North','y',9,444,0,*north,t=9);w(O,'South A','y',9,162,471,t=9);w(O,'South B','y',291,444,471,('sl',303,399),t=9);w(O,'Duct outer','y',162,291,474,t=6);w(O,'Duct inner','y',162,291,441,('w',177,207),('w',246,276),t=9);w(O,'Toilet/bath','x',291,441,222,t=9);w(O,'Passage','y',162,222,333,t=9);return O
sh=lambda x,y,r,a,d=14:it('ff','shelf',x,y,r,a,d);rk=lambda x,y,r,a:it('ff','rack',x,y,r,a,24)
POLY=lambda a,b,c,d:[[a,b],[c,b],[c,d],[a,d]]
BED4=dict(bed4=('Bedroom 4',POLY(291,9,471,153),{}),bath4=('Bathroom 4',POLY(342,162,441,222),dict(bath=1)))
HALLB=[[282,222],[282,174],[291,174],[291,162],[333,162],[333,222]]
# ---------------------------------------------------------------- Plan 10
def plan10():
    O=base((('sl',33,105),('w',240,270),('w',363,435)),(('w',51,147),('w',249,279),('w',336,408)));frbed(O,(('open',101,131),),'b',('wardrobe','vanity','stool'));O['I']+=vanity(291,58,-90)
    w(O,'Bed5/stairs','x',9,200.5,190.5,D(14,44,'a','+'));w(O,'Bath5/stairs','y',195,291,62.5);w(O,'Bed5/closets','y',9,190.5,196,('open',23,53),D(150.5,189.5,'b','-'));w(O,'Closet/closet','x',200.5,282,77);w(O,'Closet/hall','x',200.5,282,145)
    w(O,'Store/stairs','x',9,234,291,t=9);w(O,'Store/pooja','y',300,444,120,D(304,343,'a','-'),t=9);w(O,'Pooja front','x',129,282,348,('open',141,177));w(O,'Pooja/closet','y',352.5,444,189,t=9)
    w(O,'Hall/bed3','y',222,444,282,D(302,341,'b','+'),('open',384,414),t=9);w(O,'Bed3/bath','x',291,471,291,D(300,330,'a','-'),t=9)
    O['I']+=bed('ff',9,99,-90)+vanity(196,104,90)+[it('ff','sofa',112,190.5,180,62,30,n=2),rk(241.2,77,180,81),sh(241.2,9,0,81),rk(241.2,81.5,0,81),sh(241.2,145,180,81),
      it('ff','basin',62.5,215,90,26,17),it('ff','wc',62.5,243,90,16,27),it('ff','shower',35.75,291,180,53.2,36),sh(45,300,0,66,16),sh(120,398,90,62)]+room('pooja')+bed('ff',394,300,0)+vanity(326,444,180)+[it('ff','armchair',454,428,135,31,30,round=1),rk(198,398.2,-90,91),sh(282,367,90,28),sh(282,429.5,90,28),it('ff','basin',352,231,0,36,20),it('ff','wc',387,231.2,0,16,27),it('ff','shower',423,231,0,35.4,59.5),it('ff','screen',405,231.2,90,35,1.5)]
    R=dict(bed5=('Bedroom 5',POLY(9,9,196,190.5),dict(at=(104,104))),closet5=('Walk-in closet 5',POLY(200.5,9,282,77),dict(c=1,at=(241,40))),closet4=('Walk-in closet 4',POLY(200.5,81.5,282,145),dict(c=1,at=(241,115))),bath5=('Bathroom 5',POLY(9,195,62.5,291),dict(bath=1,at=(33,231),sm=1)),
      store=('Storage 2',POLY(9,300,120,444),dict(at=(62,366))),pooja=('Pooja',POLY(129,352.5,189,444),dict(p=1,at=(159,392))),closet3=('Walk-in closet 3',POLY(198,352.5,282,444),dict(c=1,at=(247,398),wrap=1)),bed3=('Bedroom 3',POLY(291,300,471,444),dict(at=(394,404))),bath3=('Bathroom 3',POLY(291,231,441,291),dict(bath=1,at=(352,268))),**BED4,
      hall=('Upper hall',[[200.5,149.5],[282,149.5]]+HALLB[2:3][:0]+[[282,174],[291,174],[291,162],[333,162],[333,222],[282,222],[282,348],[129,348],[129,300],[234,300],[234,291],[227,291],[227,195],[200.5,195]],dict(size="4'-0\" to 4'-7\" wide",m='1.22 to 1.40 wide',at=(254,240))))
    return dict(no=10,name='Three suites',O=O,R=R,inch=[(9,196,30),(200.5,282,54),(200.5,282,128),(9,62.5,252),(9,120,428),(129,189,360),(198,282,360),(291,471,436),(291,441,283),(291,471,30),(342,441,196)],incv=[(9,190.5,28),(9,77,275),(81.5,145,275),(195,291,20),(300,444,24),(352.5,444,137),(352.5,444,276),(300,348,214),(300,444,458),(231,291,434),(9,153,448),(162,222,434)],
      good=['Three bedrooms, each with its own bathroom and walk-in closet.','The storage room and the pooja stay almost where the engineer drew them.','Bathrooms 3 and 4 stand right above the two ground floor bathrooms.'],
      bad=['Bathroom 5 is narrow, 4\'-5\u00bd", because it fits in the free corner over the foot of the stairs.','No sitting area upstairs.','The wall of bedroom 5 needs a beam across the living room, 22\'-9" long.'])
# ---------------------------------------------------------------- Plan 11
def plan11():
    O=base((('sl',117,189),('w',210,270),('w',363,435)),(('w',51,147),('w',249,279),('w',386,416)));frbed(O,(('open',23,53),),'b',('wardrobe','vanity','stool'));O['I']+=vanity(291,100,-90)
    w(O,'Lounge/stairs','x',9,67,190.5,D(14,44,'a','+'));w(O,'Store/stairs','y',195,291,62.5);w(O,'Lounge/closets','y',9,149.5,196,('open',92,128));w(O,'Closet/pooja','x',200.5,282,77);w(O,'Pooja/hall','x',200.5,282,145)
    w(O,'Bed5/stairs','x',9,282,291,D(238,277,'a','+'),t=9);w(O,'Bed5/bath','y',300,444,100,('open',308,338),D(362,392,'b','+'));w(O,'Closet/bath','x',9,100,354)
    w(O,'Hall/bed3','y',222,444,282,D(238,277,'a','+'),t=9);w(O,'Bed3/bath','x',333,471,291,t=9);w(O,'Entry/bath3','y',231,291,333,D(248,278,'b','+'),t=9)
    O['I']+=[it('ff','rug',98,98,0,120,96),it('ff','sofa',9.5,98,-90,96,34,n=3),it('ff','coffee',98,98,0,26,40),it('ff','console',196,64,90,54,12),it('ff','armchair',74,166,180,31,30,round=1),it('ff','armchair',118,166,180,31,30,round=1),it('ff','plant',24,24,0,12,12,round=1,leaf=11),it('ff','plant',180,22,0,12,12,round=1,leaf=10),
      rk(241.2,77,180,81),sh(241.2,9,0,81),it('ff','rug',241,108,0,38,26),it('ff','mandir',241,144.6,180,46,18),sh(62.5,252,90,76,16),
      *bed('ff',282,386,90),*vanity(160,300,0),rk(54.5,354,180,91),it('ff','shower',9,401.2,-90,85.2,36),it('ff','screen',45,358.8,90,50,1.5),it('ff','basin',74,358.5,0,40,20),it('ff','wc',80,443.8,180,16,27),
      *bed('ff',394,300,0),it('ff','wardrobe',291,392,-90,96,24),it('ff','armchair',454,428,135,31,30,round=1),it('ff','basin',357,231,0,26,16),it('ff','wc',389,231.2,0,16,27),it('ff','shower',423.5,231,0,34.6,59.8),it('ff','screen',406,231.2,90,35,1.5)]
    R=dict(lounge=('Family lounge',POLY(9,9,196,190.5),dict(l=1,at=(98,130))),closet4=('Walk-in closet 4',POLY(200.5,9,282,77),dict(c=1,at=(241,40))),pooja=('Pooja',POLY(200.5,81.5,282,145),dict(p=1,at=(241,109))),store=('Storage 2',POLY(9,195,62.5,291),dict(at=(35,262),sm=1)),
      bed5=('Bedroom 5',POLY(104.5,300,282,444),dict(at=(166,372))),closet5=('Walk-in closet 5',POLY(9,300,100,354),dict(c=1,at=(54,317))),bath5=('Bathroom 5',POLY(9,358.5,100,444),dict(bath=1,at=(70,398))),
      bed3=('Bedroom 3',[[333,300],[471,300],[471,444],[291,444],[291,231],[333,231],[333,300]],dict(main=(291,300,471,444),at=(394,404))),bath3=('Bathroom 3',POLY(342,231,441,291),dict(bath=1,at=(383,274))),**BED4,
      hall=('Upper hall',[[200.5,149.5],[282,149.5],[282,174],[291,174],[291,162],[333,162],[333,222],[282,222],[282,291],[227,291],[227,195],[196,195],[196,149.5]],dict(size="4'-7\" wide",m='1.40 wide',at=(254,212))))
    return dict(no=11,name='Family lounge',O=O,R=R,rail=1,inch=[(9,196,30),(200.5,282,54),(200.5,282,128),(9,62.5,232),(104.5,282,436),(9,100,346),(9,100,436),(291,471,436),(342,441,238),(291,333,236),(291,471,30),(342,441,196)],incv=[(9,190.5,190),(9,77,275),(81.5,145,275),(195,291,56),(300,444,112),(300,354,92),(358.5,444,18),(300,444,458),(231,291,434),(9,153,448),(162,222,434)],
      good=['A family lounge upstairs with its own balcony, open to the stairs and their light.','All three bedrooms stand above ground floor rooms, not above the open living room. That is easier to build.','Bathroom 5 is a proper size, 7\'-7" x 7\'-1\u00bd".','The pooja opens to the lounge, so the family can sit together in front of it.'],
      bad=['Bedroom 3 has a wardrobe, not a walk-in closet.','Storage 2 is small, 4\'-5\u00bd" x 8\'-0".','Bathroom 5 is above a corner of bedroom 1. Its pipes run in a lowered ceiling there.'])
# ---------------------------------------------------------------- Plan 12
def plan12():
    O=base((('sl',33,105),('w',240,270),('w',363,435)),(('w',42,138),('w',249,279),('w',336,408)),(('sl',51,147),('w',226,256),('sl',333,429)));frbed(O,(),'b')
    w(O,'Bed5/bath','x',9,67,145);w(O,'Bath5/stairs','y',149.5,291,62.5,D(153,183,'a','-'));w(O,'Bed5/stairs','x',67,200.5,190.5);w(O,'Bed5/closet','y',9,190.5,196,('open',62,92),D(150.5,189.5,'b','-'));w(O,'Closet/hall','x',200.5,282,145)
    w(O,'Store/stairs','x',9,234,291,t=9);w(O,'Store/pooja','y',300,444,120,D(304,343,'a','-'),t=9);w(O,'Pooja front','x',129,282,348,('open',141,177));w(O,'Pooja/closet','y',352.5,444,189,t=9)
    w(O,'Hall/bed3','y',222,444,282,D(302,341,'b','+'),('open',384,414),t=9);w(O,'Bed3/bath','x',291,471,291,D(300,330,'a','-'),t=9)
    O['I']+=bed('ff',9,78,-90)+vanity(196,126,90)+[it('ff','sofa',112,190.5,180,66,30,n=2),rk(282,77,90,134),sh(200.5,35,-90,50),sh(200.5,119,-90,48),
      it('ff','basin',9,172,-90,34,18),it('ff','wc',62.5,216,90,16,27),it('ff','shower',35.75,291,180,53.2,48),sh(45,300,0,66,16),sh(120,398,90,62)]+room('pooja')+bed('ff',394,300,0)+vanity(326,444,180)+[it('ff','armchair',454,428,135,31,30,round=1),rk(198,398.2,-90,91),sh(282,367,90,28),sh(282,429.5,90,28),it('ff','basin',352,231,0,36,20),it('ff','wc',387,231.2,0,16,27),it('ff','shower',423,231,0,35.4,59.5),it('ff','screen',405,231.2,90,35,1.5)]
    p=plan10();R=dict(p['R']);R.pop('closet4');R['bed5']=('Bedroom 5',[[9,9],[196,9],[196,190.5],[67,190.5],[67,145],[9,145]],dict(main=(9,9,196,190.5),at=(116,96)));R['closet5']=('Walk-in closet 5',POLY(200.5,9,282,145),dict(c=1,at=(236,77)));R['bath5']=('Bathroom 5',POLY(9,149.5,62.5,291),dict(bath=1,at=(35,234),sm=1))
    ih=[q for q in p['inch'] if q[2] not in(54,128,252)]+[(200.5,282,28),(9,62.5,281)];iv=[q for q in p['incv'] if q[2] not in(275,20,28)]+[(9,145,28),(9,190.5,176),(9,145,270),(149.5,291,20)]
    return dict(no=12,name='One main suite',O=O,R=R,inch=ih,incv=iv,
      good=['Bedroom 5 becomes a main suite with an 11\'-4" long dressing room and an 11\'-9\u00bd" long bathroom.','The storage room and the pooja stay almost where the engineer drew them.','Two walk-in closets.'],
      bad=['Bedroom 4 has a wardrobe, not a walk-in closet.','Bathroom 5 is long but narrow, 4\'-5\u00bd".','No sitting area upstairs, and the same long beam as in Plan 10.'])
# ================================================================ drawing
GFR={k:(r['label'],r['poly'],{}) for k,r in PL.PJ['rooms'].items() if r['f']=='gf' and k!='storage'}
GFR['living']=('Living room',[[9,9],[282,9],[282,174],[291,174],[291,162],[333,162],[333,222],[282,222],[282,300],[234,300],[234,291],[9,291]],dict(main=(9,9,282,291),at=(140,146)));GFR['kitchen']=('Kitchen and dining',GFR['kitchen'][1],dict(main=(198,300,471,444),at=(336,372)))
for k,a,o in(('bed1',(104,372),{}),('bed2',(381,81),{}),('toilet',(391,211),dict(bath=1)),('powder',(402,277),dict(bath=1))):GFR[k]=(GFR[k][0],GFR[k][1],dict(at=a,**o))
BED4['bed4'][2]['at']=(381,81);BED4['bath4'][2]['at']=(391,211)
def use(p,f):   # hand this plan to the shared drawing code
    PL.O=p['O'];PL.PJ=dict(PL.PJ,walls=dict(PL.PJ['walls'],**{f:[[q[0],q[1],q[2],q[3],q[4],q[5],q[6]] for q in p['O']['W'][f]]}))
def openings(p,f):return [(q,o,PL.kind(q,o)) for q in p['O']['W'][f] for o in q[6]]
def tint(s,m,R):
    for k,(n,q,o) in R.items():
        c=BA if o.get('bath') else PO if o.get('p') else CL if o.get('c') else KI if k=='kitchen' else LO if o.get('l') else None
        if c:s.path([(m.X(x),m.Y(y)) for x,y in q],c,False)
def arrow(s,m,P,t,at,h=2.6):
    s.pen(.18);q=[(m.X(a),m.Y(b)) for a,b in P];s.path(q,None,True,False);s.circ(*q[0],.55,INK);(a,b),(c,d)=q[-2:];l=math.hypot(c-a,d-b);u,v=(c-a)/l,(d-b)/l;s.path([(c,d),(c-u*2.6-v*.9,d-v*2.6+u*.9),(c-u*2.6+v*.9,d-v*2.6-u*.9)],INK,False);s.text(m.X(at[0]),m.Y(at[1])-h*.35,t,h,'M','c',halo=1)
def stairs(s,m,f,p=None):
    L_=lambda a,b,c,d:s.line(m.X(a),m.Y(b),m.X(c),m.Y(d));T_=PL.TINT['stairs']
    if f=='gf':   # as the engineer drew them: 6 steps along the wall, a corner landing, 17 steps to the right
        s.path([(m.X(a),m.Y(b)) for a,b in((9,183),(57,183),(57,243),(227,243),(227,291),(9,291))],T_,False);s.pen(.14)
        for k in range(7):L_(9,183+10*k,57,183+10*k)
        for k in range(18):L_(57+10*k,243,57+10*k,291)
        s.pen(.3);s.path([(m.X(57),m.Y(183)),(m.X(57),m.Y(243)),(m.X(227),m.Y(243))],None,True,False);arrow(s,m,[(33,188),(33,267),(216,267)],'UP 25',(120,267));return
    s.rect(*m.r(67,195,227,291),T_,False);s.pen(.14)
    for k in range(11):L_(127+10*k,195,127+10*k,240);L_(127+10*k,246,127+10*k,291)
    s.pen(.16);s.rect(*m.r(127,240,227,246),(1,1,1));arrow(s,m,[(222,218),(97,218),(97,268),(150,268)],'UP 22',(184,218));arrow(s,m,[(222,268),(168,268)],'DOWN 25',(196,268))
    s.pen(.3);s.line(m.X(67),m.Y(195),m.X(227),m.Y(195))
    if p and p.get('rail'):s.pen(.16);s.rect(*m.r(67,191.5,227,194.5),(1,1,1));s.line(m.X(67),m.Y(193),m.X(227),m.Y(193))
def doors(s,m,f):
    for l in PL.O['D'].get(f,[]):PL.leaf(s,m,*l)
    if f=='gf':PL.leaf(s,m,210.8,4.5,90,0,28.8);PL.leaf(s,m,269.2,4.5,90,180,28.8);PL.leaf(s,m,337.6,445,270,180,35)
def names(s,m,R,big=3.7,sizes=False):
    for k,(n,q,o) in R.items():
        x,y=o['at'];sm=k.startswith(('closet','bath','pooja','store','hall','toilet','powder'));h=big*(.72 if sm else 1)*(.9 if o.get('sm') else 1);X,Y=m.X(x),m.Y(y)
        a,b,c,d=o.get('main') or (min(v[0] for v in q),min(v[1] for v in q),max(v[0] for v in q),max(v[1] for v in q));wd=(c-a)*m.k-1.6
        L_=n.split(' closet') if o.get('wrap') or sw(n,'B',h)>wd+1 else [n]
        if len(L_)==2:L_=[L_[0],'closet'+L_[1]]
        elif sw(n,'B',h)>wd:L_=n.rsplit(' ',1)
        t=o.get('size') or f'{ft(c-a)} x {ft(d-b)}';h2=h*.76;yy=Y+(len(L_)-1)*h*1.12/2+h*.35
        for l in L_:s.text(X,yy,l,h,'B','c',halo=.86,fit=max(wd,8));yy-=h*1.14
        if sizes:
            T_=[t] if sw(t,'M',h2)<=wd+2 else [t.split(' x ')[0]+' x',t.split(' x ')[1]] if ' x ' in t else [t]
            for l in T_:s.text(X,yy+h*.12,l,h2,'M','c',MID,halo=.86);yy-=h2*1.18
        elif k!='hall':s.text(X,yy+h*.12,f'{PL.area(q):.0f} sq ft',h2,'R','c',MID,halo=.86)
def furnished(s,p,f,m,R,soft=.35,lab=True,big=3.7):
    use(p,f);tint(s,m,R);PL.outline(s,m,f);stairs(s,m,f,p);PL.fixtures(s,m,f,soft=soft);PL.walls(s,m,f);doors(s,m,f)
    if f=='ff':
        for n_,x,y in(('Balcony 5',98,-26),('Balcony 4',385,-26),('Balcony 6',90,476),('Balcony 3',395,476)):s.text(m.X(x),m.Y(y)-1,n_,big*.72,'M','c',halo=.8)
    if lab:names(s,m,R,big,True)
def sized(s,p,f,m,R):
    use(p,f);off=66*m.k if f=='gf' else 48*m.k;d=8.2;low=(110 if f=='gf' else 58)*m.k;top=(90 if f=='gf' else 48)*m.k;XL,XR,YB,YT=m.X(0),m.X(480),m.Y(0),m.Y(453)
    PL.grid(s,m,XL-off-3*d-13,XR+off-2,YB-low-3*d-13,YT+top-2);tint(s,m,{k:r for k,r in R.items() if r[2].get('bath')});PL.outline(s,m,f);stairs(s,m,f,p);PL.fixtures(s,m,f,('wc','basin','shower','screen'),.55);PL.walls(s,m,f);doors(s,m,f)
    y0=YB-low-7;s.chain(PL.outer(f,'Front'),m.X,y0,YB-low+1);s.chain([0,480] if f=='gf' else [-48,0,480,528],m.X,y0-d,None if f=='gf' else YB-low+1)
    y1=YT+top+7;s.chain(PL.outer(f,'Rear'),m.X,y1,YT+top-1)
    if f=='ff':s.chain([-48,198,282,528],m.X,y1+d,YT+top-1)
    x0=XL-off-7;s.chain(PL.outer(f,'North'),m.Y,x0,XL-off+1,'y');s.chain([0,453] if f=='gf' else [-48,0,453,501],m.Y,x0-d,None if f=='gf' else XL-off+1,'y')
    sb=next(q for q in p['O']['W'][f] if q[0]=='South B')[6][0];s.chain([0,162,291,sb[1],sb[2],453],m.Y,XR+off+8,XR+off-1,'y')
    for a,b,y in(p['inch'] if f=='ff' else [(9,282,60),(291,471,30),(9,189,420),(198,471,318),(342,441,196),(348,441,284),(291,339,285)]):s.chain([a,b],m.X,m.Y(y),None,h=2.4)
    for a,b,x in(p['incv'] if f=='ff' else [(9,291,258),(300,444,24),(300,444,458),(9,153,448),(162,222,434),(231,291,434)]):s.chain([a,b],m.Y,m.X(x),None,'y',h=2.4)
    names(s,m,R,3.4)
    for q,o,t in openings(p,f):
        if t=='O1':continue
        u=(o[1]+o[2])/2;ax,g,th=q[1],q[4],q[5];e=4.6/m.k;n=q[0]
        if n=='Front':X_,Y_=u,-e if t!='D1' else -20
        elif n=='Rear':X_,Y_=u,453+e
        elif n=='North':X_,Y_=-e,u
        elif n.startswith('South'):X_,Y_=480+e,u
        elif n=='Duct inner':X_,Y_=462,u
        else:X_,Y_=(u,g+th+e*.9) if ax=='x' else (g-e*.9,u);X_,Y_=((u,g-e*.9) if ax=='x' and n in('Bed5/stairs','Lounge/stairs','Bed3/bath') else (X_,Y_))
        s.tag(m.X(X_),m.Y(Y_),t,shape='hex' if t[0] in'WV' else 'o',r=2.1,h=2.0)
def roomlist(s,p,f,R,x,y):
    cols=[('Room',46,'l'),('Clear size, ft',46,'l'),('Clear size, m',36,'l'),('Sq ft',17,'r'),('Sq m',17,'r'),('Height',20,'r')];rows=[];ta=0
    for k,(n,q,o) in R.items():
        a,b,c,d=o.get('main') or (min(v[0] for v in q),min(v[1] for v in q),max(v[0] for v in q),max(v[1] for v in q));A=PL.area(q);ta+=A
        rows.append([n+(' *' if o.get('main') else ''),o.get('size') or f'{ft(c-a)} x {ft(d-b)}',o.get('m') or f'{m2(c-a)} x {m2(d-b)}',f'{A:.0f}',f'{PL.sqm(A):.1f}',"11'-6\""])
    rows.append(['*Total clear floor area','','',f'*{ta:.0f}',f'*{PL.sqm(ta):.1f}','']);yy=s.table(x,y,cols,rows,h=5.4,bold0=True)
    if any(o.get('main') for _,_,o in R.values()):s.text(x,yy-4.4,'* Size of the main part. The area is for the whole room.',2.4,'R',c=MID)
    return ta
def typelist(s,p,f,x,y):
    from collections import Counter
    n=Counter(t for _,_,t in openings(p,f) if t!='O1');rows=[]
    for t in PL.TYPES:
        if n[t]:a,b,wi,he,sl=PL.TYPES[t];rows.append([t,a,b,f'{wi*25.4:.0f} x {he*25.4:.0f}',ft(sl) if sl else '-',n[t]])
    return s.table(x,y,[('Type',14,'l'),('What',48,'l'),('Opening, ft',32,'l'),('Opening, mm',32,'l'),('Sill',16,'r'),('No.',12,'r')],rows,h=5.4,bold0=True)
def info(p):return dict(name=f"Plan {p['no']}" if p else 'Plans 10, 11, 12',version=1,date=DATE,history=[[1,DATE,"Engineer's ground floor, 11'-6\" ceilings"]])
KEY=[('l',.1,'Grid line on the middle of a wall',RED,(4,1,.6,1)),('t','D2','Door type, see the list','o'),('t','W1','Window type, see the list','hex'),('c',BA,'Bathroom')]
SC='1:50, A3 1:100';N=6
def sheet_floor(s,p,f,no,i):
    gf=f=='gf';R=GFR if gf else p['R'];notes=[ENG if gf else "Stands on the engineer's ground floor. That floor is not changed.",'Ceilings 11\'-6" on both floors, from the finished floor to the plaster.','Room sizes are between bare brick walls, before plaster.','Outside walls 9" (230 mm) brick. Inside walls 9" or 4\u00bd" (115 mm).']
    notes+=['The stairs keep the engineer\'s shape: 25 steps, now 5.84" (148 mm) high because of the higher ceiling.','Bathroom 1: the engineer\'s label says 8\'-3", but his drawing measures 7\'-9". Please ask him which one is right.','The porch, terrace, steps, furniture and the open screen on the right side are our idea. The engineer drew only the house.'][:3] if gf else ['No bathroom above the kitchen or dining area. No bathroom next to the pooja.','The stairs go on to the roof: 22 steps, 6\u00be" (171 mm) high, 10" deep.','The free space above closets and bathrooms, about 3 feet, can hold loft storage.']
    strip(s,info(None if gf else p),no,'Ground floor plan' if gf else f"Upper floor, Plan {p['no']}",i,N,SC,notes,KEY+([('c',KI,'Kitchen and dining')] if gf else [('c',CL,'Walk-in closet'),('c',PO,'Pooja')]+([('c',LO,'Family lounge')] if p['no']==11 else [])))
    oy=278 if gf else 270;a=PL.Map(97 if gf else 88,oy,K);b=PL.Map(442 if gf else 441,oy,K);sized(s,p,f,a,R);furnished(s,p,f,b,R);ty=174 if gf else 176
    s.title(52,ty,1,'Plan with sizes','1:50 on A1, 1:100 on A3');s.title(b.X(-48),ty,2,'Furniture layout','1:50 on A1, 1:100 on A3. Furniture is an idea only.');s.north(b.X(505),ty+22,7);s.bar(b.X(290),ty+3,K);ty-=14
    roomlist(s,p,f,28,ty,) if False else roomlist(s,p,f,R,28,ty);typelist(s,p,f,226,ty);x=b.X(-48)+0
    x=396
    if gf:
        s.text(x,ty-3.4,'What follows from the 11\'-6" ceiling',4,'B');s.bullets(x,ty-11,['Floor to floor becomes 12\'-2": 11\'-6" clear, plus 8" for slab, floor and plaster.','The engineer\'s 25 steps still fit. Each one is 5.84" high and 10" deep, which is a gentle staircase.','Doors go up to 8\'-0" and big windows to 8\'-8", so they do not look small under the high ceiling.','If the engineer means 11\'-6" from floor to floor, the ceiling will be 10\'-10". Please settle this with him first.'],300,3,1.42)
    else:
        s.text(x,ty-3.4,f"Plan {p['no']}: {p['name']}",5,'B');y=ty-12;s.text(x,y,'Good',3.4,'B',c=(.16,.42,.24));s.text(x+158,y,'Less good',3.4,'B',c=RED);s.bullets(x,y-6.5,p['good'],146,3.2,1.42);s.bullets(x+158,y-6.5,p['bad'],146,3.2,1.42)
def sheet_heights(s,no,i):
    strip(s,info(None),no,'Stairs and heights',i,N,SC,['Cut through the stairs, looking to the back (east).','The first staircase is the engineer\'s. The second one, up to the roof, turns back over it.','The upper floor covers the foot of the stairs up to 4\'-10" from the wall. Headroom there is 7\'-7" (2.32 m).','The roof slab stays open above the whole staircase, so there is full headroom on the landing.','Slabs are drawn 5" thick. The engineer sets the real thickness, the beams and the steel.','Roof 5 is shown, see sheet A-06.'],[('c',(.60,.33,.27),'Brick, cut'),('c',(.13,.13,.14),'Concrete, cut'),('c',(.80,.79,.77),'Floor finish, waterproofing')])
    ox,oz=92,170;X=lambda x:ox+x*K;Z=lambda z:oz+z*K;BR=(.60,.33,.27);RC=(.13,.13,.14);FI=(.80,.79,.77)
    B_=lambda a,b,c,d,f:(s.pen(.15),s.rect(X(a),Z(b),X(c),Z(d),f))
    s.pen(.6);s.line(X(-70),Z(-30),X(550),Z(-30))
    for x in(0,471):
        for a,b in((-30,FU-8),(FU,TU-10)):B_(x,a,x+9,b,BR)
    B_(9,-5.75,471,-.75,RC);B_(9,-.75,471,0,FI);B_(9,-30,471,-5.75,(.90,.875,.84))
    B_(-48,FU-7.75,67,FU-2.5,RC);B_(9,FU-2.5,67,FU,FI);B_(227,FU-7.75,528,FU-2.5,RC);B_(227,FU-2.5,471,FU,FI);B_(-48,FU-3.5,0,FU-1,FI);B_(480,FU-3.5,528,FU-1,FI)
    B_(-48,TU-9.5,71,TU-4.5,RC);B_(-48,TU-4.5,62,TU,FI);B_(227,TU-9.5,528,TU-4.5,RC);B_(227,TU-4.5,528,TU,FI)
    for q in(282,):B_(q,0,q+9,FU-8,BR);B_(q,FU,q+9,TU-10,BR)
    B_(62.5,FU,67,TU-10,BR);B_(-52,FU-14,-46,FU+7,RC);B_(526,FU-14,532,FU+7,RC);B_(-54,TU-16,-48,TU+20,RC);B_(528,TU-16,534,TU+20,RC)
    def flight(x0,dr,z0,r,n,cut,waist=6):   # n steps of 10"
        P=[(x0,z0)]
        for k in range(n):P+=[(x0+dr*10*k,z0+r*(k+1)),(x0+dr*10*(k+1),z0+r*(k+1))]
        e=x0+dr*10*n;P+=[(e,z0+r*n-waist*1.1),(x0,z0-waist*1.1+r*.4)];s.pen(.18 if cut else .12,INK if cut else MID);s.path([(X(a),Z(b)) for a,b in P],RC if cut else (.90,.925,.945))
        s.pen(.2,(.45,.32,.2));s.line(X(x0),Z(z0+r+40),X(e),Z(z0+r*n+40));[s.line(X(x0+dr*(10*k+5)),Z(z0+r*(k+1)),X(x0+dr*(10*k+5)),Z(z0+r*(k+1.5)+36)) for k in range(0,n,2)]
    s.pen(.12,MID)
    for k in range(7):s.rect(X(9),Z(0),X(57),Z(R1*(7-k)),(.90,.925,.945))
    B_(9,R1*7-6,57,R1*7,RC);flight(57,1,R1*7,R1,17,True);flight(227,-1,FU,R2,10,False);B_(67,FU+R2*11-6,127,FU+R2*11,RC);flight(127,1,FU+R2*11,R2,10,True)
    # block on the roof
    for x in(62,375):B_(x,TU,x+9,TU+94,BR)
    B_(56,TU+94,390,TU+99,RC);B_(51,TU+99,395,TU+115,(.87,.80,.70));s.pen(.2);s.path([(X(55),Z(TU+115)),(X(391),Z(TU+115)),(X(327),Z(TU+153)),(X(119),Z(TU+153))],(.76,.48,.36));B_(287,TU,291.5,TU+94,BR)
    for t,x,z in(('Living room',250,60),('Bedroom 2 side',380,60),('Upper hall',254,FU+60),('Bedroom 4 side',380,FU+60),('Stair room',180,TU+66),('Tank room',334,TU+50),('Roof terrace',445,TU+30),('Bathroom 5 or storage 2',35.5,FU+44)):s.text(X(x),Z(z),t if z!=FU+44 else 'Bath 5 or',2.7 if z!=FU+44 else 2.3,'M','c',halo=.9)
    s.text(X(35.5),Z(FU+37),'storage 2',2.3,'M','c',halo=.9)
    s.chain([-30,0,CEIL,FU,FU+CEIL,TU],Z,X(-84),X(-60),'y',h=2.7);s.chain([-30,TU+153],Z,X(-104),None,'y',h=2.7);s.chain([0,FU,TU],Z,X(566),X(545),'y',h=2.7);s.chain([TU,TU+94],Z,X(420),None,'y',h=2.6)
    s.chain([9,57,227,282],X,Z(-30)-9,Z(-30),h=2.5);s.chain([0,480],X,Z(-30)-17,Z(-30))
    s.title(X(60),Z(-30)-32,1,'Section through the stairs','1:50 on A1, 1:100 on A3')
    x=430;y=520;s.text(x,y,'Heights',4.4,'B');y=s.table(x,y-5,[('What',92,'l'),('Feet',52,'l'),('Millimeters',50,'l'),('Rule in Maharashtra',84,'l')],[['Ceiling, ground floor',"11'-6\" clear",mm(138),"At least 2.75 m (9'-0\")"],['Ceiling, upper floor',"11'-6\" clear",mm(138),"At least 2.75 m (9'-0\")"],['Ground floor to upper floor',ft(FU),mm(FU),'-'],['Upper floor to roof terrace',ft(TU-FU),mm(TU-FU),'-'],['Ground floor above the ground',"2'-6\"",'762',"At least 0.30 m (1'-0\")"],['Ground to roof terrace',ft(TU+30),mm(TU+30),'-'],['Ground to the top of the stair room',ft(TU+183),mm(TU+183),'Ask the planning office']],h=6.4,fs=2.9,bold0=True)
    y-=16;s.text(x,y,'Stairs',4.4,'B');y=s.table(x,y-5,[('What',92,'l'),('Ground to upper floor',62,'l'),('Upper floor to roof',62,'l'),('Rule in Maharashtra',62,'l')],[['Steps up','25','22','-'],['Height of one step','5.84" (148 mm)','6\u00be" (171 mm)','At most 190 mm'],['Depth of one step','10" (254 mm)','10" (254 mm)','At least 250 mm'],['Width','4\'-0" (1,219 mm)','3\'-9" (1,143 mm)','At least 750 mm'],['Shape',"As the engineer drew it",'U shape with a landing','-']],h=6.4,fs=2.9,bold0=True)
    y-=16;s.text(x,y,'For the engineer to check',4.4,'B');s.bullets(x,y-9,['Is 11\'-6" the clear ceiling height, or the height from floor to floor? This set uses clear height.','In Plans 10 and 12 a beam has to carry the bedroom 5 wall across the living room, 22\'-9" without a support. The high ceiling leaves room for a deep beam.','In Plan 11 the front left part is a lounge with light walls only, so the load above the living room is smaller.','Higher walls mean more weight and more wind on the frame, so column sizes should be worked out for this height.','Air conditioners need more power in rooms this high. Ceiling fans need longer rods.'],278,3.1,1.42)
PIC=HERE+'/pictures/'   # rendered in Blender from the same model
STYLES=[('Balcony style 1: stone posts, glass, terracotta corners','balcony_1',['Keeps the stone posts of the house and adds terracotta panels, glass and a wood handrail from the reference photo.','Wood ceiling under the balconies and the roof edge.'],['The glass needs regular cleaning. It must be toughened and laminated.']),
 ('Balcony style 2: cream screens, dark slats, glass','balcony_2',['Same idea in the colors of the house, so it looks the calmest.','The tall slats and screens give shade and privacy.'],['Glass to clean, and the slats collect dust. Use metal slats, not real wood.']),
 ('Balcony style 3: stone posts, terracotta all round','balcony_3',['Least care: no glass and no wood. Air moves through it.','Closest to the classic look, with terracotta in place of the iron.'],['You see less of the garden from a chair, and more color shows from the street.'])]
def sheet_look(s,no,i):
    strip(s,info(None),no,'Outside: roof and balconies',i,N,'Pictures, no scale',['The outside is the same for Plans 10, 11 and 12.','Roof 5 is a size between the big roof in the reference photo and the small flat roof of the first design.','The balcony styles take ideas from a second photo: terracotta screens, wood tones and glass. The stone moldings stay.','All railings are 3\'-5" high, with no gap wider than 4".','Make the moldings from light parts (GRC or coated foam) on a slim concrete edge.','Colors are a first idea. Ask for real samples.'])
    def pic(n,x,y,w_):
        f=PIC+n+'.jpg';h_=w_*9/16;s.c.drawImage(f,x*MM,(y-h_)*MM,w_*MM,h_*MM);s.pen(.2);s.rect(x,y-h_,x+w_,y);return y-h_
    x0=30;y=566;b=pic('roof_5',x0,y,340);x=x0+352
    s.text(x,y-6,'Roof 5',6,'B');yy=s.table(x,y-12,[('What',74,'l'),('Reference photo (estimate)',62,'l'),('Roof 5',62,'l'),('First flat roof',62,'l'),('',68,'l')][:4],[['Height of the roof edge',"4'-7\"","3'-3\"","3'-9\", with stone railing on top"],['Room on top',"34'-10\" x 12'-3\"","26'-10\" x 9'-6\"","16'-0\" x 9'-0\""],['Tiled roof','Big','On the room on top only','None'],['Open frame in front','Heavy','Light, with wood bars','None'],['Edge railing','None, the edge is high enough','Slim black steel, 1\'-6" above the edge','Stone']],h=6.4,fs=2.9,bold0=True)
    y2=yy-10;s.text(x,y2,'What is on the roof',4,'B');s.bullets(x,y2-7.5,['The room on top holds the end of the stairs and the two water tanks.','Terrace at the front under the open frame, solar panels at the back facing south.','Rain falls to the four drains at the back and on the left side, then to the rain tank.','The roof edge steps back between the balconies, as in the reference photo. One straight edge on the left, back and right is possible too.'],300,3.1,1.42)
    wd=222;gap=11.5;y3=b-9
    for k,(t,n,g,l) in enumerate(STYLES):
        xx=x0+k*(wd+gap);s.text(xx,y3-3,t,4.2,'B');q=pic(n,xx,y3-7,wd);q=pic(n+'_close',xx,q-3,wd);q=s.bullets(xx,q-6.5,g,wd-4,2.9,1.38);s.text(xx,q-.6,'Less good:',2.9,'B',c=RED);s.para(xx+17,q-.6,l[0],wd-20,2.9)
SHEETS=lambda P:[('A-01','Ground floor plan',lambda s:sheet_floor(s,P[0],'gf','A-01',1))]+[(f'A-0{i+2}',f"Upper floor, Plan {p['no']}",(lambda p,i:lambda s:sheet_floor(s,p,'ff',f'A-0{i+2}',i+2))(p,i)) for i,p in enumerate(P)]+[('A-05','Stairs and heights',lambda s:sheet_heights(s,'A-05',5))]+([('A-06','Outside: roof and balconies',lambda s:sheet_look(s,'A-06',6))] if os.path.exists(PIC+'roof_5.jpg') else [])
def picture(p,f,out):   # one furnished plan for the phone
    k=.62;W_,H_=(612*k+16,(690 if f=='gf' else 588)*k+34);c=Canvas(out+'.pdf',pagesize=(W_*MM,H_*MM));s=Sheet(c);c.setFillGray(1);c.rect(0,0,W_*MM,H_*MM,stroke=0,fill=1);m=PL.Map(W_/2-240*k,(128 if f=='gf' else 72)*k+8,k)
    R=GFR if f=='gf' else p['R'];furnished(s,p,f,m,R,.25,big=5.6);t="Ground floor, as the engineer drew it" if f=='gf' else f"Plan {p['no']}: {p['name']}";s.text(12,H_-13,t,8.6,'B');s.text(12,H_-20.5,"Ceilings 11'-6\". Front of the house is at the bottom, north is on the left." if f=='gf' else "Upper floor. Ceilings 11'-6\". Front of the house is at the bottom, north is on the left.",4.3,'R',c=MID);c.showPage();c.save();os.system(f'pdftoppm -r 130 -png -singlefile {out}.pdf {out}')
def check(p):   # furniture against walls, doors and other furniture
    bad=[];its=[i for i in p['O']['I'] if i['floor']=='ff' and i['type'] not in('rug','mirror','screen','plant')]
    def rc(i):
        a=math.radians(i['rot']);c,s=math.cos(a),math.sin(a);o=0 if i['type'] in('bedside','stool','coffee') else i['d']/2;cx,cy=i['x']-s*o,i['y']+c*o;wx=abs(c)*i['w']/2+abs(s)*i['d']/2;hy=abs(s)*i['w']/2+abs(c)*i['d']/2;return cx-wx,cy-hy,cx+wx,cy+hy
    ov=lambda a,b,e=.8:min(a[2],b[2])-max(a[0],b[0])>e and min(a[3],b[3])-max(a[1],b[1])>e
    for n,i in enumerate(its):
        a=rc(i)
        for j in its[n+1:]:
            if ov(a,rc(j)):bad.append((i['type'],j['type'],[round(v) for v in a],[round(v) for v in rc(j)]))
        for q in p['O']['W']['ff']:
            r=(q[2],q[4],q[3],q[4]+q[5]) if q[1]=='x' else (q[4],q[2],q[4]+q[5],q[3])
            if ov(a,r):bad.append(('in wall',i['type'],q[0],[round(v) for v in a]))
            for o in q[6]:
                if o[0] in('open','D2','D3','sl') and i['type'] not in('stool',):
                    r2=(o[1],q[4]-18,o[2],q[4]+q[5]+18) if q[1]=='x' else (q[4]-18,o[1],q[4]+q[5]+18,o[2])
                    if ov(a,r2,2):bad.append(('in front of',o[0],q[0],i['type'],[round(v) for v in a]))
        for x,y,an,cl,wi in p['O']['D']['ff']:
            c1=(x+wi*math.cos(math.radians(an)),y+wi*math.sin(math.radians(an)));c2=(x+wi*math.cos(math.radians(cl)),y+wi*math.sin(math.radians(cl)));r=(min(x,c1[0],c2[0]),min(y,c1[1],c2[1]),max(x,c1[0],c2[0]),max(y,c1[1],c2[1]))
            if ov(a,r,1.5):
                nx=min(max(x,a[0]),a[2]);ny=min(max(y,a[1]),a[3])
                if math.hypot(nx-x,ny-y)<wi-1:bad.append(('door swing',i['type'],[round(v) for v in a],[round(v) for v in r]))
    return bad
if __name__=='__main__':
    P=[plan10(),plan11(),plan12()]
    for p in P:print('Plan',p['no'],'problems:',check(p) or 0)
    G=ROOT+'/out/drawings/options';os.makedirs(G,exist_ok=True);out=ROOT+'/plans/Plans_10_11_12.pdf';c=Canvas(out,pagesize=(W*MM,H*MM));c.setTitle('Bungalow at Sagaon, Plans 10, 11 and 12');s=Sheet(c)
    for no,t,fn in SHEETS(P):fn(s);c.bookmarkPage(no);c.addOutlineEntry(f'{no}  {t}',no);c.showPage()
    c.save()
    if 'pictures' in sys.argv:
        picture(P[0],'gf',G+'/ground')
        for p in P:picture(p,'ff',f"{G}/plan_{p['no']}")
    print(out)
