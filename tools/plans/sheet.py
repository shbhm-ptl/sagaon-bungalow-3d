"""Draws the floor plan sheet of the new plan (all three floors, A1) from plans/new_plan.json sizes.
   python3 tools/plans/sheet.py  ->  plans/New_Plan.pdf"""
import sys,os,json;D=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(D));sys.path.insert(0,D)
from plans8 import *
import plans8 as Q
PJ=json.load(open(ROOT+'/plans/new_plan.json'));BA=(.86,.93,.95);PO=(1,.90,.70);KI=(.97,.95,.86);SO=(.80,.85,.95)
O=new('New','Every bathroom above a bathroom or the storage, pooja away from all of them','UM',F0,(('sl',33,105),('w',240,270),('w',363,435)),N0,s=291);O['porch']=1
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
lb(O,'NEW BEDROOM',sz(187,187.5),132,150,.85);lb(O,'BATH',sz(86.5,90),58,244,.7);lb(O,'BEDROOM',"15'-0\" x 12'-0\"",350,30,.78)
O['tint']=dict(ff=[(9,201,95.5,291,BA),(342,162,441,222,BA),(291,231,441,291,BA),(129,348,189,444,PO)],gf=[(342,162,441,222,BA),(348,231,441,291,BA),(198,300,471,444,KI)])
def extra(p,f):
    c=p.c;c.setStrokeGray(0)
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
    label(p,'SOLAR PANELS','12, facing south',390,387,.86,.96);label(p,'OPEN TERRACE','',400,170,1.0)
    for q in r['pipes']:c.setFillColorRGB(.2,.45,.75);p.circ(*q,3.2)
O['extra']=extra;O['roof']=roof
def page(c):
    k=25.4/40;s=25.4/64;c.setFillGray(1);c.rect(0,0,841*MM,594*MM,stroke=0,fill=1);draw(c,O,'ff',(452,174),k);third(c,O,(112,338),s);draw(c,O,'gf',(131,97),s,True)
    c.setFillGray(0);c.setFont('PM',12*MM);c.drawString(40*MM,562*MM,'New plan');c.setFont('PR',12*MM);c.drawString(104*MM,562*MM,f"Version {PJ['version']}")
    head(c,452-48*k,174+(453+48+34)*k,'UPPER FLOOR','3 bedrooms, 3 bathrooms, 3 walk-in closets');head(c,112-48*s,338+501*s+5,'ROOF','sloped front, open terrace at the back',5.6,4.4);head(c,112-48*s,97+453*s+6,'GROUND FLOOR','porch opens to both front terraces',5.6,4.4)
    notes(c,['The pooja has the store on one side and a closet on the other. No bathroom touches it.','Nothing wet is above the kitchen and dining area. The bedroom and its closet are there instead.','All three upstairs bathrooms sit above a ground floor bathroom or the storage, so pipes run straight down.','The store has a sliding door to the back left balcony, which had no way in before.','Electrical cupboard under the stairs, with one pipe for all cables up to the roof.'],440,104,358,5.2)
    c.setStrokeGray(.2);c.setLineWidth(.2*MM);c.line(40*MM,40*MM,801*MM,40*MM);c.setFillGray(0);c.setFont('PM',5.4*MM);c.drawString(40*MM,28*MM,'Bungalow, Sagaon: new plan');c.setFont('PR',4.2*MM);c.drawString(40*MM,20.5*MM,'Upper floor 1:40, other floors 1:64, on A1. For choosing a layout, not for construction.')
    for x,col,t in((272,BA,'Bathroom'),(322,PO,'Pooja'),(362,CT,'Walk-in closet'),(424,ST_,'Stairs'),(462,KI,'Kitchen, dashed upstairs')):swatch(c,x,24.5,4.4,col,t)
    scale(c,560,26,12*k);north(c,790,26)
if __name__=='__main__':
    c=canvas.Canvas(ROOT+'/plans/New_Plan.pdf',pagesize=(841*MM,594*MM),initialFontName='PR');c.setTitle('Sagaon bungalow, new plan');page(c);c.showPage();c.save()
