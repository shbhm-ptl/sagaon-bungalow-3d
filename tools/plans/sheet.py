"""Draws the four sheets of Plan 9 (A1) from the sizes in plans/plan_9.json: ground floor, upper floor, roof, heights.
   python3 tools/plans/sheet.py  ->  plans/Plan_9.pdf"""
import sys,os,json;D=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(D));sys.path.insert(0,D)
from plans8 import *
import plans8 as Q
PJ=json.load(open(ROOT+'/plans/plan_9.json'));BA=(.86,.93,.95);PO=(1,.90,.70);KI=(.97,.95,.86);SO=(.80,.85,.95)
O=new('9','Every bathroom above a bathroom or the storage, pooja away from all of them','UM',F0,(('sl',33,105),('w',240,270),('w',363,435)),N0,s=291);O['porch']=1
# front and left, as before
w(O,'Lobby/FR','y',9,174,282,('open',106,136),t=9);w(O,'FR rear','x',291,471,153,('D',291,330,'b','-'),('D',342,372,'a','+'),t=9);w(O,'Passage','y',162,222,333,t=9)
O['I']+=room('toilet2')+room('bed4','wardrobe','vanity','stool')+vanity(291,58,-90);lb(O,'TOILET',"8'-3\" x 5'-0\"",388,205,.72)
w(O,'FL top','x',9,222,196.5,('D',44,74,'a','+'));w(O,'FL right','y',9,196.5,196,('open',23,53),('D',156,195,'b','-'));w(O,'Cl mid','x',200.5,282,77);w(O,'Cl top','x',200.5,282,150);w(O,'Bath/stair','y',201,291,95.5)
O['I']+=bed('ff',9,99,-90)+vanity(196,104,90)+[it('ff','sofa',120,196.5,180,62,30,n=2),it('ff','shower',52.2,291,180,86.5,34),it('ff','wc',9.2,228,-90,16,27),it('ff','basin',95.5,232,90,34,18),it('ff','rack',241.2,77,180,81,24),it('ff','shelf',241.2,9,0,81,14),it('ff','rack',241.2,81.5,0,81,24),it('ff','shelf',241.2,150,180,81,14)]
closet(O,200.5,9,282,77,241,38,.76);closet(O,200.5,81.5,282,150,241,121,.76)
# store with its balcony door, pooja between the store and a closet
w(O,'Store/stairs','x',9,234,291,t=9);w(O,'Store/pooja','y',300,444,120,('D',300,339,'a','-'),t=9);w(O,'Pooja front','x',129,282,339,('open',141,177),t=9);w(O,'Pooja/closet','y',348,444,189,t=9)
O['I']+=room('pooja')+[it('ff','shelf',45,300,0,66,16),it('ff','shelf',120,392,90,62,14)];lb(O,'STORE',"9'-3\" x 12'-0\"",56,372,.85);lb(O,'POOJA',"5'-0\" x 8'-0\"",159,365,.66);lb(O,'LOBBY',"4'-0\" wide",206,321,.72)
# back right: bedroom over the kitchen, closet over the dining table, bathroom over the powder room
w(O,'Lobby/bed3','y',222,444,282,('D',300,339,'b','+'),('open',378,414),t=9);w(O,'Bed3/bath','x',291,471,291,('D',300,330,'a','-'),t=9);w(O,'Toilet/bath','x',291,441,222,t=9)
O['I']+=bed('ff',394,300,0)+vanity(326,444,180)+[it('ff','armchair',454,428,135,31,30,round=1),it('ff','rack',198,396,-90,95.5,24),it('ff','shelf',282,362.5,90,28,14),it('ff','shelf',282,429.5,90,28,14),it('ff','basin',352,231,0,36,20),it('ff','wc',387,231.2,0,16,27),it('ff','shower',441,261,90,59.5,36)]
closet(O,198,348,282,444,245,396,.72,90);lb(O,'BATH',"12'-6\" x 5'-0\"",352,274,.74);lb(O,'BEDROOM',"15'-0\" x 12'-0\"",394,412,.85)
lb(O,'BEDROOM',sz(187,187.5),132,150,.85);lb(O,'BATH',sz(86.5,90),58,244,.7);lb(O,'BEDROOM',"15'-0\" x 12'-0\"",350,30,.78)
O['tint']=dict(ff=[(9,201,95.5,291,BA),(342,162,441,222,BA),(291,231,441,291,BA),(129,348,189,444,PO)],gf=[(342,162,441,222,BA),(348,231,441,291,BA),(198,300,471,444,KI)])
def extra(p,f):
    c=p.c;c.setFillGray(1);c.setStrokeGray(0);p.lw(.12);p.rect(480.4,158,490,295,0,1);p.rect(473.4,179.5,482,273.5,0,1);[(p.line((474,y),(481,y+4.7)),p.line((481,y),(474,y+4.7))) for y in [179.5+4.7*i for i in range(20)]];p.line((474,179.5),(474,273.5));p.line((481,179.5),(481,273.5));c.setStrokeGray(0)
    if f=='gf':
        c.setFillColorRGB(1,.93,.6);p.lw(.25);p.rect(196,249.5,222,291);p.line((222,270),(214,270));label(p,'ELECTRICAL','cupboard',249,270,.6)
        a,b,x,y=PJ['rain']['box'];c.setDash([6,4]);p.lw(.2);c.setFillColorRGB(.90,.95,.98);p.rect(a,b,x,y);c.setDash();label(p,'RAIN TANK','underground',(a+x)/2,(b+y)/2,.7,1,90)
        for q in PJ['roof']['pipes']:c.setFillColorRGB(.2,.45,.75);p.circ(*q,3.2)
    else:
        c.setDash([5,3.4]);c.setStrokeColorRGB(.62,.45,.1);p.lw(.28);p.line((198,300),(471,300),(471,444),(198,444),(198,300));c.setDash();c.setStrokeGray(0)
def roof(p):
    c=p.c;r=PJ['roof'];TI=(.93,.84,.78);x0,x1,y0,yr,yc=-70,550,-70,60,106;sc=2*yr-y0-yc;h=yr-y0
    # tiled slope over the front, with the triangle over the entrance
    c.setFillColorRGB(*TI);c.setStrokeGray(0);p.lw(.25);p.poly([(x0,y0),(x1,y0),(x1,yc),(x0,yc)]);p.lw(.16);A,B,C,D=(x0+h,yr),(x1-h,yr),(x1-sc,yc),(x0+sc,yc)
    for q in(((x0,y0),A),((x1,y0),B),(C,B),(D,A),(A,B)):p.line(*q)
    c.setFillGray(1);p.poly([(108,-90),(372,-90),(372,y0),(240,54),(108,y0)]);c.setFillColorRGB(*TI);p.poly([(108,-90),(240,-90),(240,54),(108,y0)]);p.poly([(372,-90),(240,-90),(240,54),(372,y0)])
    c.setFillGray(1);p.lw(.2);p.rect(236,0,338,98);p.line((250,98),(250,133));p.line((322,98),(322,133))
    for q in r['tanks']:p.circ(*q,21.4);p.circ(*q,8,0)
    label(p,'TANK ROOM','2 tanks, 1,000 litres each',410,76,.74,.96);label(p,'SLOPED ROOF','',70,20,.95,.96);label(p,'TRIANGLE OVER THE ENTRANCE','',240,-76,.6,.96)
    # stair room: tiled, with the sunroof on its back slope
    c.setStrokeColorRGB(.1,.4,.7);p.lw(.35);c.setDash([5,3]);p.rect(138,264,228,302,0,0);c.setDash();c.setStrokeGray(0);label(p,'SUNROOF','',183,283,.62,.96)
    n=r['solar']['each'];g=r['solar']['size'][0]+1.2;p.lw(.18)
    for X,Y in r['solar']['at']:
        for k in range(n):c.setFillColorRGB(*SO);p.lw(.18);p.rect(X,Y+k*g,X+84.8,Y+k*g+44.6);p.lw(.06);[p.line((X+84.8*j/6,Y+k*g),(X+84.8*j/6,Y+k*g+44.6)) for j in range(1,6)]
    label(p,'SOLAR PANELS','12, facing south',392,419,.86,.96);label(p,'ROOF TERRACE','',400,170,1.0)
    for q in r['pipes']:c.setFillColorRGB(.2,.45,.75);p.circ(*q,3.2)
    c.setLineCap(0);fs=P.DFS/P.K
    def chain(pts,ax,pos,ref):   # a row of sizes, with thin lines from the edge it measures
        sg=1 if pos>ref else -1
        for a in pts:
            q=(a,pos) if ax=='x' else (pos,a);e=(a,ref+sg*3) if ax=='x' else (ref+sg*3,a);c.setStrokeGray(.25);p.lw(.07);p.line(e,(q[0],q[1]));p.lw(.2);p.line((q[0]-1.8,q[1]-1.8),(q[0]+1.8,q[1]+1.8))
        p.lw(.1);p.line(*(((pts[0],pos),(pts[-1],pos)) if ax=='x' else ((pos,pts[0]),(pos,pts[-1]))))
        for a,e in zip(pts[:-1],pts[1:]):c.saveState();c.translate(*(((a+e)/2,pos+1.6) if ax=='x' else (pos-1.6,(a+e)/2)));c.rotate(0 if ax=='x' else 90);c.setFillGray(.1);c.setFont('PR',fs);c.drawCentredString(0,0,ft(e-a));c.restoreState()
    chain([-48,91,283,528],'x',518,501);chain([-48,528],'x',534,501);chain([x0,x1],'x',-114,-90);chain([yc,192,300,350,501],'y',548,528);chain([y0,yc,501],'y',-90,x0)
O['extra']=extra;O['roof']=roof
if PJ['roof'].get('straight'):Q.ROOF=[(-48,-48),(198,-48),(198,0),(282,0),(282,-48),(528,-48),(528,501),(-48,501),(-48,-48)]   # left, back and right edges in one line
lb(O,'LIVING',"22'-9\" x 15'-8\"",112,150,1.0,f='gf') if not [O['L'].__setitem__('gf',[l for l in O['L']['gf'] if l[0]!='LIVING'])][0] else None
# every room has its own number (see Names in the README): old label, where it stands, name with number
NUM=dict(gf=[('TOILET',388,205,'BATHROOM 2',391.5,203,.55),('POWDER',404,272,'BATHROOM 1',397,272,.64),('STORAGE',53,248,'STORAGE 1')],ff=[('BEDROOM',132,150,'BEDROOM 5'),('BEDROOM',350,30,'BEDROOM 4'),('BEDROOM',394,412,'BEDROOM 3'),('BATH',58,244,'BATHROOM 5'),('BATH',352,274,'BATHROOM 3'),('TOILET',388,205,'BATHROOM 4',391.5,203,.55),('STORE',56,372,'STORAGE 2'),('WALK-IN CLOSET',241,38,'WALK-IN CLOSET 5'),('WALK-IN CLOSET',241,121,'WALK-IN CLOSET 4'),('WALK-IN CLOSET',245,396,'WALK-IN CLOSET 3'),
  ('LOBBY',206,321,'UPPER HALL'),('BALCONY',75,-25,'BALCONY 5'),('BALCONY',364,-25,'BALCONY 4'),('BALCONY',75,478,'BALCONY 6'),('BALCONY',396,478,'BALCONY 3')])
for f_,N in NUM.items():
    for n_,l_ in enumerate(O['L'][f_]):
        m_=[q for q in N if q[0]==l_[0] and abs(q[1]-l_[2])+abs(q[2]-l_[3])<14]
        if m_:O['L'][f_][n_]=(m_[0][3],l_[1],*(m_[0][4:] or l_[2:5]),*l_[5:])
def fr(c,title,sub,n):
    c.setFillGray(1);c.rect(0,0,841*MM,594*MM,stroke=0,fill=1);c.setFillGray(0);c.setFont('PM',12*MM);c.drawString(40*MM,562*MM,title);W=pdfmetrics.stringWidth(title,'PM',12*MM)/MM;c.setFont('PR',7*MM);c.drawString((46+W)*MM,562*MM,sub);c.setFont('PM',7*MM);c.drawRightString(801*MM,562*MM,f"{PJ['name']}, version {PJ['version']}")
    c.setStrokeGray(.2);c.setLineWidth(.2*MM);c.line(40*MM,40*MM,801*MM,40*MM);c.setFont('PM',5.4*MM);c.drawString(40*MM,28*MM,'Bungalow, Sagaon: '+PJ['name']);c.setFont('PR',4.2*MM);c.drawString(40*MM,20.5*MM,f"Version {PJ['version']}, sheet {n} of 4. Sizes between bare brick walls, before plaster. The engineer sets the final sizes.")
KS=25.4/36;AT=(165,154)   # the same scale and the same place on every sheet, so the walls line up when you turn the page
def side(c,L,sw):
    notes(c,L,600,505,200,5.4)
    for n,(col,t) in enumerate(sw):swatch(c,600,96-n*9.5+(len(sw)-1)*9.5-20,4.8,col,t)
    scale(c,560,26,12*KS);north(c,790,26)
def ground(c):
    fr(c,'Ground floor','2 bedrooms, 2 bathrooms',1);draw(c,O,'gf',AT,KS)
    side(c,['Bathroom 1 is for guests and bedroom 1. Bathroom 2 belongs to bedroom 2.','The porch opens to both front terraces.','Electrical cupboard under the stairs, with one pipe for all cables up to the roof.','The bathrooms get fresh air through the open stone screen on the right side.','Blue dots are rain pipes. They lead to the underground rain tank.'],[(BA,'Bathroom'),(KI,'Kitchen and dining'),(ST_,'Stairs')])
def upper(c):
    fr(c,'Upper floor','3 bedrooms, 3 bathrooms, 3 walk-in closets',2);draw(c,O,'ff',AT,KS)
    side(c,['Bathrooms, closets and balconies have the number of their bedroom. Balcony 6 is at storage 2.','The pooja has storage 2 on one side and walk-in closet 3 on the other. No bathroom touches it.','Nothing wet is above the kitchen and dining area, shown with a dashed line.','Bathroom 3 is above 1, bathroom 4 above 2, and bathroom 5 above storage 1, so pipes run straight down.'],[(BA,'Bathroom'),(PO,'Pooja'),(CT,'Walk-in closet'),(ST_,'Stairs')])
def rooftop(c):
    fr(c,'Roof 3','sloped front, roof terrace at the back',3);third(c,O,AT,KS)
    side(c,['The left, back and right edges are straight, 4 feet outside the house walls.','The front slope ends at an upright wall, so water cannot collect in a joint there.','Two 1,000 litre tanks in the tank room. They need a small pressure pump for the upstairs showers.','12 solar panels, with a 4-foot walkway behind the stair room.','The sunroof is over the stairs, on the back slope of the stair room roof.','Blue dots are drains to the rain pipes.'],[((.93,.84,.78),'Tiled slope'),(SO,'Solar panels'),(ST_,'Stairs')])
# ---------- sheet 4: a cut through the house from front to back, and the size check
def ft(v):
    s='-' if v<0 else '';v=abs(v);f,i=divmod(round(v*2)/2,12);return f"{s}{int(f)}'-{i:g}\""
def heights(c):
    fr(c,'Heights and size check','cut from the front to the back, through the stairs',4);k=25.4/42;X0,Z0=112,192;FF,TF=PJ['floors']['ff'],PJ['floors']['tf'];C=PJ['ceilings'];E=237+55.4*.66;EV=E+5;km=.62
    px=lambda y:(X0+y*k)*MM;pz=lambda z:(Z0+z*k)*MM
    def box(a,b,y,z,g=0,st=0):c.setFillGray(g);c.setStrokeGray(0);c.setLineWidth(.18*MM);c.rect(px(a),pz(b),(y-a)*k*MM,(z-b)*k*MM,stroke=st,fill=1)
    def poly(P,g=None,rgb=None):
        h=c.beginPath();h.moveTo(px(P[0][0]),pz(P[0][1]));[h.lineTo(px(a),pz(b)) for a,b in P[1:]];h.close();c.setStrokeGray(0);c.setLineWidth(.18*MM);c.setFillColorRGB(*(rgb or (g,g,g)));c.drawPath(h,stroke=1,fill=1)
    def ln(a,b,y,z,w=.18,g=0):c.setStrokeGray(g);c.setLineWidth(w*MM);c.line(px(a),pz(b),px(y),pz(z))
    TI=(.93,.84,.78)
    # ground, raised terraces, foundations are left out on purpose
    box(-66,-30,0,-2,.86,1);box(453,-30,519,-2,.86,1);box(0,-30,453,0,.86,1);c.setFillGray(.35);c.rect(px(-110),pz(-34),632*k*MM,4*k*MM,stroke=0,fill=1)
    # slabs with finishes
    box(-48,106,0,125,.55,1);box(453,106,501,125,.55,1);box(0,C['gf'],453,FF,.55,1);box(-48,237,501,TF,.55,1);box(0,FF+C['ff'],453,TF,.55,1)
    # stairs: the well, the flights behind the cut and the half landings
    for z in(FF,TF):box(201,z-(FF-C['gf'] if z==FF else 10)-.6,291,z+.6,1)
    for z in(0,FF):
        for i in range(9):box(201,z+7*i,243,z+7*i+7,.9,1)
        for i in range(9):box(249,z+63+7*i,291,z+70+7*i,.8,1)
        box(201,z+54,291,z+63,.55,1)
    # cut walls: (y, from, to) with the openings of the front, the back and the walls along the stairs
    for a,b,z0,z1 in((0,9,0,36),(0,9,96,C['gf']),(444,453,0,36),(444,453,96,C['gf']),(196.5,201,0,C['gf']),(291,300,0,C['gf']),(0,9,FF+96,FF+C['ff']),(444,453,FF+96,FF+C['ff']),(196.5,201,FF,FF+C['ff']),(291,300,FF,FF+C['ff']),(192,201,TF,TF+106),(291,300,TF,TF+106),(92,98,TF,EV+84*km-3)):box(a,z0,b,z1)
    for y in(4.5,448.5):
        ln(y,36,y,96,.5,.35);ln(y,FF,y,FF+96,.5,.35)
    # roof: front slope, stair room roof, edges and railings
    ridge=EV+130*km;poly([(-74,EV-7),(-70,EV),(60,ridge),(106,EV+84*km),(106,EV+84*km-5),(60,ridge-6),(-66,EV-7)],rgb=TI);zs=TF+134;poly([(178,zs-28),(178,zs),(246,zs+68*.8),(314,zs),(314,zs-28)],rgb=TI);box(192,TF+100,300,TF+106,.55,1)
    c.setStrokeColorRGB(.1,.4,.7);c.setLineWidth(1*MM);c.line(px(302),pz(zs+12*.8+3),px(264),pz(zs+50*.8+3))
    box(492,TF,501,E,.55,1);box(493,E,500,TF+43.8,.8,1);box(-48,237,-39,EV-7,.55,1)
    for y in(-44,497):box(y-2,125,y+2,166,.8,1);box(y-4 if y<0 else y-5,125,y+4 if y>0 else y+5,133,.55,1)
    for y0,y1 in((350,484),):   # solar panels, seen from the side
        box(y0,TF+14,y1,TF+43,.8,1);c.setFillGray(0);c.setFont('PR',3.4*MM);c.drawCentredString(px((y0+y1)/2),pz(TF+26),'SOLAR')
    box(20.2,TF+22,63.8,TF+66,1,1);box(20,TF,64,TF+22,.9,1);c.setFillGray(0);c.setFont('PR',3.2*MM);c.drawCentredString(px(42),pz(TF+42),'TANK')
    c.setFont('PR',4*MM)
    for t,y,z in(('LIVING',100,60),('BEDROOM 1',372,60),('BEDROOM 5',100,FF+60),('STORAGE 2',372,FF+60),('STAIR ROOM',246,TF+78),('ROOF TERRACE',400,TF+62),('STAIRS',246,40)):c.setFillGray(1);w=pdfmetrics.stringWidth(t,'PR',4*MM);c.rect(px(y)-w/2-2,pz(z)-3,w+4,4*MM+3,stroke=0,fill=1);c.setFillGray(0);c.drawCentredString(px(y),pz(z),t)
    c.setFont('PR',4.4*MM);c.drawString(px(-110),pz(-52),'FRONT, road side');c.drawRightString(px(522),pz(-52),'BACK')
    # levels on the right
    lv=[(-30,'Ground outside'),(0,'Ground floor'),(C['gf'],'Ceiling'),(FF,'Upper floor'),(FF+C['ff'],'Ceiling'),(TF,'Roof terrace'),(TF+43.8,'Top of roof railing'),(ridge,'Top of front slope'),(zs+68*.8,'Top of stair room roof')];last=-1e9
    for z,t in lv:
        c.setStrokeGray(.55);c.setLineWidth(.12*MM);c.setDash([4,3]);yy=max(pz(z),last+6.2*MM);c.line(px(526),pz(z),px(560),pz(z));c.setDash();c.line(px(560),pz(z),px(572),yy);last=yy;c.setFillGray(0);c.setFont('PM',4.4*MM);c.drawString(px(576),yy-1.4*MM,('+' if z>0 else '')+ft(z));c.setFont('PR',4.4*MM);c.drawString(px(576)+24*MM,yy-1.4*MM,t)
    # inside heights on the left
    def dim(y,a,b):
        c.setStrokeGray(0);c.setLineWidth(.15*MM);c.line(px(y),pz(a),px(y),pz(b))
        for z in(a,b):c.line(px(y-4),pz(z)-1.2*MM,px(y+4),pz(z)+1.2*MM)
        c.saveState();c.translate(px(y)-1.2*MM,pz((a+b)/2));c.rotate(90);c.setFont('PR',4*MM);w=pdfmetrics.stringWidth(ft(b-a),'PR',4*MM);c.setFillGray(1);c.rect(-w/2-2,-1.5,w+4,4*MM,stroke=0,fill=1);c.setFillGray(0);c.drawCentredString(0,0,ft(b-a));c.restoreState()
    for y,a,b in((-100,-30,0),(-100,0,FF),(-100,FF,TF),(40,0,C['gf']),(40,FF,FF+C['ff']),(165,0,36),(165,36,96),(-62,125,166),(474,TF,TF+43.8)):dim(y,a,b)
    # the check
    rows=[('What','In this model','Rule or real product'),
     ('Room height','9\'-10" ground, 9\'-8" upstairs','at least 9\'-0\u00bc" (2.75 m)'),('Floor to floor','10\'-6"','18 steps of 7"'),('Stair steps','7" high, 10" deep','up to 7\u00bd" high, at least 9\u00be" deep'),('Stair width','3\'-6" each flight','at least 2\'-6" (75 cm) in a private house'),
     ('Stair rail, from the step','3\'-5"','at least 3\'-3" (1 m)'),('Balcony railing','3\'-5"','3\'-3" to 3\'-11" (1 to 1.2 m)'),('Roof railing','3\'-8", posts 3\'-11"','3\'-3" to 3\'-11" (1 to 1.2 m)'),('Balcony, total width','4\'-0"','3\'-3" to 6\'-7" (1 to 2 m)'),
     ('Floor above the ground','2\'-6"','at least 1\'-0" (30 cm), 1\'-6" over flood level'),('Bathroom doors','2\'-6"','at least 2\'-5\u00bd" (75 cm)'),('Bedroom doors','3\'-3"',''),('Main door','5\'-0" x 7\'-0"','at least 2\'-11\u00bd" (90 cm)'),
     ('Smallest bathroom (1)','7\'-9" x 5\'-0", 39 sq ft','at least 16 sq ft (1.5 sq m)'),('Windows, share of the floor','16% or more, but see the last note','at least 10%'),('Walls','9" outside, 4\u00bd" or 9" inside','brick, 230 mm and 115 mm'),
     ('Slab upstairs','8" with plaster and floor','5" slab is an assumption'),('Roof slab','10" with waterproofing','5" slab, 4" waterproofing'),('Front roof slope','32 degrees',''),('Water tanks','43\u00bd" across, 49" high','1,000 litre tank: 1,105 x 1,240 mm'),('Solar panels','44\u00be" x 89\u00be", 19 degrees','1,134 x 2,278 mm panel')]
    x=(540,614,694);y=528;c.setFillGray(0)
    for i,r in enumerate(rows):
        c.setFont('PM' if i==0 else 'PR',4.5*MM)
        for q,t in zip(x,r):c.drawString(q*MM,y*MM,t)
        c.setStrokeGray(.75 if i else .1);c.setLineWidth(.12*MM);c.line(540*MM,(y-2.8)*MM,801*MM,(y-2.8)*MM);y-=9.4
    c.setFont('PR',3.9*MM);c.drawString(540*MM,(y-1)*MM,'Rules: Maharashtra building rules (UDCPR 2020), chapter 9.');y-=14
    c.setFont('PM',5.2*MM);c.drawString(540*MM,y*MM,'Only the engineer can settle these');y-=9;c.setFont('PR',4.5*MM)
    for t in('Foundations, after a soil test.','Columns, beams and steel. They are not in this model yet. Columns can be','  wider than the 9" walls and then show in some room corners.','Beams under the upstairs walls that stand over the open living room.','The 4-foot roof overhang with the stone railing on its edge.','The final slab thickness, which moves the heights by an inch or two.','Bedroom 4: its only opening is the glass balcony door.','  Ask if that counts as its window, or add one on the side wall.'):
        if not t.startswith(' '):c.circ=None;c.setFillGray(0);c.circle(542*MM,(y+1.5)*MM,.7*MM,stroke=0,fill=1)
        c.drawString(546*MM,y*MM,t.strip());y-=7.4
if __name__=='__main__':
    c=canvas.Canvas(ROOT+'/plans/Plan_9.pdf',pagesize=(841*MM,594*MM),initialFontName='PR');c.setTitle('Sagaon bungalow, Plan 9');
    for sheet in(ground,upper,rooftop,heights):sheet(c);c.showPage()
    c.save()
