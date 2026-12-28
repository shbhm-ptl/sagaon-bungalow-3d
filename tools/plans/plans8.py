# Plans A to H. New set: one staircase through three floors, 3 bedrooms and 2 walk-in closets upstairs, four separate balconies.
import copy,math
import options2 as A2            # registers the open hanging-rail symbol
import options as M
import plan as P
from options import base,sz,bed,it,label,inset,north,scale,wrap,notes
from plan import J,BAL,MM,ft
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
CT=(.985,.90,.80);ST_=(.90,.93,.955);CL='WALK-IN CLOSET'
_s=M.symbol
def symbol(p,i):
    if i['type']!='washer':return _s(p,i)
    c=p.c;h=i['w']/2;d=i['d'];c.saveState();c.translate(i['x'],i['y']);c.rotate(i['rot']);c.setFillGray(1);c.setStrokeGray(0);p.lw(.22);p.rect(-h,0,h,d,1.5);p.lw(.11);p.circ(0,d*.46,d*.3,0);p.circ(0,d*.46,d*.22,0);p.line((-h,d-4),(h,d-4));c.restoreState()
# ---------------------------------------------------------------- staircases: 18 steps of 7" per floor, 10" treads, same place on every floor
R=lambda a,b,s:[a+s*k for k in range(int(round((b-a)/s))+1)]
def U(o):return dict(lines=[((x+o,201),(x+o,243)) for x in R(131,51,-10)]+[((x+o,249),(x+o,291)) for x in R(51,131,10)],rects=[(51+o,243,131+o,249)],path=[(126+o,222),(30+o,222),(30+o,270),(126+o,270)],up=[(126+o,222),(74+o,222)],dn=[(126+o,270),(36+o,270)],
    brk=((66+o,201),(58+o,243)),box=[(9+o,201,131+o,291)],zone=[(131+o,201,167+o,243),(131+o,249,167+o,291)],tu=(100+o,222),td=(88+o,270),land=[(9+o,201,51+o,291)],split='9 steps, landing, 9 steps')
ST={'U':U(0),'UM':U(91),
 'L':dict(lines=[((9,y),(57,y)) for y in R(203,243,10)]+[((x,243),(x,291)) for x in R(57,177,10)],rects=[],path=[(33,208),(33,267),(172,267)],up=[(33,207),(33,246)],dn=[(172,267),(64,267)],brk=((9,248),(57,258)),box=[(9,203,57,291),(57,243,177,291)],zone=[(9,161,57,203),(177,243,213,291)],tu=(33,226),td=(118,267),land=[(9,243,57,291)],split='5 steps, landing, 13 steps'),
 'W':dict(lines=[((101,y),(143,y)) for y in R(199,249,10)]+[((x,249),(x,291)) for x in R(101,51,-10)]+[((9,y),(51,y)) for y in R(249,199,-10)],rects=[(51,199,101,249)],path=[(122,204),(122,270),(30,270),(30,204)],up=[(122,203),(122,252)],dn=[(30,204),(30,270),(88,270)],brk=((101,258),(143,268)),box=[(9,199,143,291)],zone=[(101,157,143,199),(9,157,51,199)],tu=(122,226),td=(30,226),land=[(9,249,51,291),(101,249,143,291)],split='three flights of 6 steps around an open middle'),
 'F':dict(lines=[((x,249),(x,291)) for x in R(227,127,-10)]+[((85,y),(127,y)) for y in R(249,189,-10)],rects=[],path=[(222,270),(106,270),(106,194)],up=[(222,270),(146,270)],dn=[(106,194),(106,268)],brk=((138,249),(130,291)),box=[(85,249,227,291),(85,189,127,249)],zone=[(227,249,263,291),(85,147,127,189)],tu=(192,270),td=(106,222),land=[(85,249,127,291)],split='11 steps, landing, 7 steps')}
# ---------------------------------------------------------------- walls with doors that place their own leaves
def D(a,b,h,s):return ('D',a,b,h,s)
def w(O,n,d,a,b,q,*ops,t=4.5,f='ff'):
    o2=[]
    for o in ops:
        if o[0]!='D':o2.append(list(o));continue
        _,u,v,h,s=o;o2.append(['D2' if v-u>34 else 'D3',u,v]);e=u+.6 if h=='a' else v-.6;W=v-u-2.4;face=q+t if s=='+' else q
        O['D'][f].append((e,face,90 if s=='+' else 270,0 if h=='a' else 180,W) if d=='x' else (face,e,0 if s=='+' else 180,90 if h=='a' else 270,W))
    O['W'][f].append([n,d,a,b,q,t,o2])
B=base()
def room(name,*types):return [dict(i) for i in B['I'] if i['floor']=='ff' and i['room']==name and i['type'] not in types]
def lb(O,n,s,x,y,k=.85,rot=0,f='ff'):O['L'][f].append((n,s,x,y,k,rot))
def new(id_,name,stair,front,rear,left,right=(('sl',303,399),),s=222):
    O=base();O.update(id=id_,name=name,stair=stair,S=ST[stair]);O['W']['ff']=[];O['D']['ff']=[];O['cl']=[];O['I']=[i for i in O['I'] if i['floor']=='gf' or (i['room']=='' and i['type']=='plant')]
    O['L']['ff']=[l for l in O['L']['ff'] if l[0]=='BALCONY'];O['L']['gf']=[l for l in O['L']['gf'] if l[0]!='LIVING'];lb(O,'LIVING',"23'-6\" x 22'-9\"",112,150,1.0,f='gf')
    w(O,'Front','x',0,480,0,*front,t=9);w(O,'Rear','x',0,480,444,*rear,t=9);w(O,'North','y',9,444,0,*left,t=9);w(O,'South A','y',9,162,471,t=9);w(O,'South B','y',s,444,471,*right,t=9);w(O,'Duct outer','y',162,s,474,t=6);w(O,'Duct inner','y',162,s,441,('w',177,207),*([('w',246,276)] if s==291 else []),t=9)
    con=next(i for i in O['I'] if i['room']=='living' and i['type']=='console')
    if stair=='U':con.update(x=90,y=197.5)
    if stair=='UM':
        O['I'].remove(con);O['I'].append(it('gf','mirror',161,198,180,52,3));w(O,'gs1','x',9,100,196.5,D(56,86,'a','+'),f='gf');w(O,'gs2','y',201,291,95.5,f='gf');O['I']+=[it('gf','shelf',52,291,180,86,16),it('gf','shelf',9,226,-90,44,14)];lb(O,'STORAGE',sz(86.5,90),53,248,.72,f='gf')
    if stair=='W':con.update(x=53,y=197.5);O['I']+=[it('gf','plant',76,224,0,14,14,round=1,leaf=13)]
    if stair=='F':
        con.update(x=58,y=184);w(O,'gs1','x',9,131.5,184.5,f='gf');w(O,'gs2','y',189,249,127,D(200,230,'a','-'),f='gf');O['I']+=[it('gf','shelf',45,291,180,72,16),it('gf','shelf',9,232,-90,84,14)];lb(O,'STORAGE',"6'-0\" x 8'-6\"",60,228,.72,f='gf')
    O['gfw']={'U':[(9,198,131,201)],'UM':[(100,198,222,201)],'L':[(57,200,60,243),(57,240,177,243)],'W':[(51,199,54,249),(98,199,101,249),(143,199,146,291),(54,246,98,249)],'F':[]}[stair]
    return O
def closet(O,a,b,x,y,lx=None,ly=None,k=.8,rot=0,s=None):O['cl'].append((a,b,x,y));lb(O,CL,s or sz(x-a,y-b),lx if lx is not None else (a+x)/2,ly if ly is not None else (b+y)/2,k,rot)
def right0(O,lob=(),d2='a',bed4=(),wash=True):   # right side as on the original drawing
    w(O,'Lobby/FR','y',9,174,282,*lob,t=9);w(O,'FR rear','x',291,471,153,D(291,330,d2,'-'),D(342,372,'a','+'),t=9);w(O,'Passage','y',162,222,333,t=9);w(O,'RR front','x',291,471,222,D(291,330,'a','+'),t=9);w(O,'Lobby/RR','y',222,339,282,t=9);O['I']+=room('toilet2')+room('bed4',*bed4);lb(O,'TOILET',"8'-3\" x 5'-0\"",388,205,.72)
def frbed(O,lob=(),d2='a',skip=()):
    w(O,'Lobby/FR','y',9,174,282,*lob,t=9);w(O,'FR rear','x',291,471,153,D(291,330,d2,'-'),D(342,372,'a','+'),t=9);O['I']+=room('toilet2')+room('bed4',*skip);lb(O,'TOILET',"8'-3\" x 5'-0\"",388,205,.72);lb(O,'BEDROOM',"15'-0\" x 12'-0\"",346.5,38 if 'wardrobe' not in skip else 34,.78)
def store(O):O['I']+=room('store');lb(O,'STORE',"9'-3\" x 12'-0\"",56,385,.85)
def rear0(O):    # store, pooja and master toilet as on the original drawing
    w(O,'Store/stairs','x',9,234,291,t=9);w(O,'Store/pooja','y',300,444,120,D(300,339,'a','-'),t=9);w(O,'Pooja front','x',129,327,339,('open',141,177),t=9);w(O,'Pooja/MT','y',348,444,189,t=9);w(O,'MT/RR','y',348,444,318,D(348,378,'a','-'),t=9);O['I']+=room('pooja');store(O);lb(O,'POOJA',"5'-0\" x 8'-0\"",159,365,.66);lb(O,'LOBBY',"4'-0\" wide",206,321,.72)
def bathN(O,x0=291):   # bathroom above the powder room, long version
    O['I']+=[it('ff','basin',350,231,0,40,18),it('ff','wc',387,231.2,0,16,27),it('ff','shower',441,261,90,59.5,36)]
def plant(x,y,r=11):return it('ff','plant',x,y,0,12,12,round=1,leaf=r)
def vanity(x,y,r):a=math.radians(r);return [it('ff','vanity',x,y,r,46,17),it('ff','stool',x-math.sin(a)*27,y+math.cos(a)*27,0,15,15,round=1)]
PL=[]
F0=(('sl',51,147),('sl',333,429));N0=(('w',51,147),('w',249,279),('w',336,408));R0=(('w',240,270),('w',363,435))
# ================================================================ A
O=new('A','Closets back to back, each bedroom with its own bathroom','UM',F0,R0,N0);rear0(O);right0(O,[('open',106,136)],'b',('wardrobe','vanity','stool'));O['I']+=room('mtoilet')+room('bed3')+vanity(291,58,-90)
w(O,'FL top','x',9,222,196.5,D(44,74,'a','+'));w(O,'FL right','y',9,196.5,196,('open',23,53),D(156,195,'b','-'));w(O,'Cl mid','x',200.5,282,77);w(O,'Cl top','x',200.5,282,150);w(O,'Bath/stair','y',201,291,95.5)
O['I']+=bed('ff',9,99,-90)+vanity(196,104,90)+[it('ff','sofa',120,196.5,180,62,30,n=2),it('ff','shower',52.2,291,180,86.5,34),it('ff','wc',9.2,228,-90,16,27),it('ff','basin',95.5,232,90,34,18),it('ff','rack',241.2,77,180,81,24),it('ff','shelf',241.2,9,0,81,14),it('ff','rack',241.2,81.5,0,81,24),it('ff','shelf',241.2,150,180,81,14)]
closet(O,200.5,9,282,77,241,38,.76);closet(O,200.5,81.5,282,150,241,121,.76)
lb(O,'NEW BEDROOM',sz(187,187.5),132,150,.85);lb(O,'BATH',sz(86.5,90),58,244,.7);lb(O,'MASTER TOILET',"10'-0\" x 8'-0\"",264,398,.68);lb(O,'BEDROOM',"15'-0\" x 9'-0\" + 12'-0\" x 8'-9\"",400,352,.78);lb(O,'BEDROOM',"15'-0\" x 12'-0\"",350,30,.78)
O['notes']=['The new bedroom and the front right bedroom each get a 6\'-10" x 5\'-8" walk-in closet.','All three bedrooms have their own bathroom.','Store, pooja and the back of the floor stay as on your drawing, so this is the smallest change.','Stairs move to the middle of the back wall. Downstairs that leaves room for a storage room.'];PL.append(O)
# ================================================================ B
def pathstrip(O):   # path to the foot of the next flight, with a storage wall along it
    w(O,'St left','y',199.5,243,57,t=9);w(O,'St top','x',66,229.5,238.5);w(O,'St right','y',199.5,243,225)
def rrsuite(O,left=205):   # back right bedroom with a closet towards the middle and a long bathroom
    w(O,'Lobby/RR','y',222,444,282,D(300,339,'b','+'),('open',378,414),t=9);w(O,'RR bottom','x',291,471,291,D(300,330,'a','-'),t=9);w(O,'N/S','x',291,471,222,t=9);bathN(O);O['I']+=bed('ff',402,300,0)+vanity(322,444,180)+[it('ff','armchair',454,428,135,31,30,round=1),it('ff','rack',left,396,-90,95.5,24),it('ff','shelf',282,362.5,90,28,14),it('ff','shelf',282,429.5,90,28,14)]
    lb(O,'BATH',"12'-6\" x 5'-0\"",362,272,.74);lb(O,'BEDROOM',"15'-0\" x 12'-0\"",395,402,.85)
O=new('B','Stairs where they are now, with a path to a window','L',(F0[0],('w',222,270),F0[1]),R0,(('w',51,147),('w',165,195),('w',249,279),('w',336,408)),s=291)
frbed(O);w(O,'Passage','y',162,222,333,t=9);w(O,'Store/stairs','x',9,234,291,t=9);w(O,'Store/pooja','y',300,444,120,D(300,339,'a','-'),t=9);w(O,'Pooja front','x',129,282,339,('open',146,182),t=9);w(O,'Pooja/cl','y',348,444,200.5);rrsuite(O);store(O)
O['I']+=[it('ff','mandir',165,443.6,180,46,18),it('ff','rug',165,392,0,38,26)];lb(O,'POOJA',sz(71.5,96),165,365,.7);lb(O,'LOBBY',"4'-0\" wide",206,321,.72)
w(O,'FL right','y',9,150,206,D(40,70,'a','+'),('open',100,136));w(O,'Ba/cl','x',210.5,282,79.5);w(O,'FL top','x',9,282,150,D(164,203,'b','-'));pathstrip(O);O['cup']=(66,199.5,225,203)
O['I']+=bed('ff',9,84,-90)+vanity(122,150,180)+[plant(192,24),it('ff','shower',282,44.2,90,70,34),it('ff','wc',224,9.2,0,16,27),it('ff','basin',230,79.5,180,30,12),it('ff','rack',282,117,90,65.5,24),it('ff','shelf',234,150,180,46,14)]
closet(O,210.5,84,282,150,236,118,.62);closet(O,205,348,282,444,248,396,.76,90)
lb(O,'NEW BEDROOM',sz(197,141),146,74,.85);O['out']=('BATH',sz(71.5,70.5),240,-28,(240,-15),(240,46));lb(O,'STORAGE',sz(159,35.5),145,219,.78);lb(O,'PATH',"3'-9\" wide",120,176,.72)
O['notes']=['The stairs keep their L shape in the same corner, but with 18 steps of 7" in place of 25 low ones.','The path runs along the top of the new bedroom to a window, and that is where the next stairs start.','Walk-in closets for the new bedroom, 6\'-0" x 5\'-6", and the back bedroom, 6\'-5" x 8\'-0".','All three bedrooms have their own bathroom. Store and pooja stay, plus a 13\'-3" storage wall.'];PL.append(O)
# ================================================================ C
def rrsmall(O):   # back right bedroom with closet and bathroom side by side below it
    w(O,'Lobby/RR','y',222,444,282,D(300,339,'b','+'),t=9);w(O,'RR bottom','x',291,471,291,('open',306,342),D(372,402,'b','-'),t=9);w(O,'Cl/Ba','y',231,291,365.5);w(O,'N/S','x',291,471,222,t=9)
    O['I']+=bed('ff',291,392,-90,60)+vanity(438,300,0)+[it('ff','armchair',454,428,135,31,30,round=1),it('ff','small',411,430,0,14,14,round=1),it('ff','rack',328.2,231,0,74,24),it('ff','shelf',291,273,-90,34,12),it('ff','shelf',365.5,273,90,34,14),it('ff','shower',441,261,90,59.5,33),it('ff','wc',395,231.2,0,16,27),it('ff','basin',370,244,-90,24,13)]
    closet(O,291,231,365.5,291,328,268,.6);lb(O,'BEDROOM',"15'-0\" x 12'-0\"",408,364,.85)
def rlroom(O,bath=True):   # back left bedroom, exactly above the bedroom below
    w(O,'Rear hall','x',9,234,291,t=9);w(O,'RL right','y',300,444,189,D(300,339,'a','-'),*([D(350,380,'a','+')] if bath else []),t=9);w(O,'Strip top','x',198,282,339,t=9)
O=new('C','Family lounge at the front right','UM',F0,R0,(('w',51,147),('w',249,279),('sl',336,408)),s=291);rlroom(O);rrsmall(O)
w(O,'Lobby/Lounge','y',9,174,282,t=9);w(O,'Lounge rear','x',291,471,153,('open',291,333),t=9);w(O,'Passage','y',162,222,333,D(166,196,'a','+'),t=9)
w(O,'FL top','x',9,222,196.5,D(44,74,'a','+'));w(O,'FL right','y',9,196.5,196,('open',37,71),D(156,195,'b','-'));w(O,'Cl top','x',200.5,282,100);w(O,'Pooja front','x',200.5,282,150,('open',222,262));w(O,'Bath/stair','y',201,291,95.5)
O['I']+=bed('ff',9,99,-90)+vanity(196,108,90)+[it('ff','sofa',120,196.5,180,62,30,n=2),it('ff','shower',52.2,291,180,86.5,34),it('ff','wc',9.2,228,-90,16,27),it('ff','basin',95.5,232,90,34,18),it('ff','rack',282,54.5,90,90.5,24),it('ff','shelf',200.5,85.5,-90,28,14),it('ff','shelf',200.5,22.5,-90,26,14),it('ff','mandir',241,104.5,0,50,18)]
O['I']+=bed('ff',70,300,0)+[it('ff','wardrobe',100,444,180,110,24),it('ff','shower',240,444,180,83.5,34),it('ff','wc',281.8,392,90,16,27),it('ff','basin',262,348,0,34,18)]
O['I']+=[it('ff','rug',388,74,0,110,84),it('ff','sofa',402,153,180,100,30,n=3),it('ff','sofa',471,62,90,84,30,n=3),it('ff','coffee',388,72,0,46,28),it('ff','console',291,72,-90,72,11.4),plant(458,138),it('ff','shelf',391,222,180,98,16),it('ff','shelf',441,184,90,42,14)]
closet(O,200.5,9,282,100,236,55,.76,90);lb(O,'NEW BEDROOM',sz(187,187.5),132,150,.85);lb(O,'BATH',sz(86.5,90),58,244,.7);lb(O,'POOJA',sz(81.5,45.5),241,137,.66);lb(O,'BEDROOM',"15'-0\" x 12'-0\"",142,364,.85);lb(O,'BATH',"7'-0\" x 8'-0\"",228,396,.66);lb(O,'FAMILY LOUNGE',"15'-0\" x 12'-0\"",350,30,.85);lb(O,'STORAGE',"8'-3\" x 5'-0\"",400,188,.7);O['out']=('BATH',sz(71,60),506,261,(489,261),(404,261))
O['notes']=['A 15\'-0" x 12\'-0" family lounge with its own balcony takes the front right corner.','Bedrooms go in the other three corners. The two at the back sit above the bedroom and kitchen below.','Walk-in closets for the new bedroom, 6\'-10" x 7\'-7", and the back right bedroom, 6\'-2" x 5\'-0".','All three bedrooms have their own bathroom. Pooja and storage are off the hall.'];PL.append(O)
# ================================================================ D
O=new('D','Open staircase around a well, lounge at the back right','W',F0,R0,(('w',45,141),('w',249,279),('w',336,408)),s=291);frbed(O)
w(O,'Rear hall','x',9,282,291,D(149,188,'a','+'),t=9);w(O,'RL right','y',300,444,189,('open',314,344),D(382,412,'b','+'),t=9);w(O,'Cl/Ba','x',198,282,367.5);w(O,'Lobby/Lounge','y',222,444,282,t=9);w(O,'Passage','y',162,291,333,D(236,266,'a','+'),t=9);w(O,'S/N','x',342,471,222,t=9);w(O,'Lounge bottom','x',333,471,291,t=9)
w(O,'FL top','x',9,282,147.5,D(164,203,'b','-'),D(244,274,'b','-'));w(O,'FL right','y',9,147.5,206,('open',36,70));w(O,'Cl/St','x',210.5,282,95);w(O,'Pooja left','y',225.5,291,227.5);w(O,'Pooja front','x',227.5,282,225.5,('open',236,272))
O['I']+=bed('ff',9,82,-90)+vanity(122,147.5,180)+[plant(192,24),it('ff','rack',282,52,90,85.5,24),it('ff','shelf',234,95,180,46,14),it('ff','shelf',234,9,0,46,14),it('ff','shelf',210.5,123.5,-90,47,14),it('ff','shelf',253,99.5,0,56,12),it('ff','mandir',257,291,180,46,18)]
O['I']+=bed('ff',9,380,-90)+vanity(140,444,180)+[it('ff','rack',240,367.5,180,83.5,24),it('ff','shelf',240,300,0,83.5,14),it('ff','shower',282,408,90,71.5,34),it('ff','wc',226,443.8,180,16,27),it('ff','basin',232,372,0,30,15)]
O['I']+=[it('ff','shower',423.5,231,0,34.4,59.8),it('ff','wc',391,290.8,180,16,27),it('ff','basin',356,291,180,26,18),it('ff','rug',392,372,0,110,84),it('ff','sofa',392,444,180,110,32,n=4),it('ff','coffee',392,376,0,46,28),it('ff','console',400,300,0,80,11.4),it('ff','armchair',318,376,-90,31,30,round=1)]
closet(O,210.5,9,282,95,235,53,.7,90);closet(O,198,300,282,367.5,240,329,.76)
lb(O,'NEW BEDROOM',sz(197,138.5),146,70,.85);lb(O,'STORAGE',sz(71.5,48),254,126,.6);lb(O,'POOJA',sz(50,61),255,250,.62);lb(O,'BEDROOM',"15'-0\" x 12'-0\"",140,376,.85);O['out']=('BATH',sz(84,72),240,476,(240,467),(236,404));lb(O,'BATH',"8'-3\" x 5'-0\"",392,246,.7);lb(O,'FAMILY LOUNGE',"15'-0\" x 12'-0\"",392,336,.85);lb(O,'PATH',"3'-11\" wide",75,175,.72)
O['notes']=['The stairs turn around an open middle, with a window on the left side.','A 15\'-0" x 12\'-0" family lounge with its own balcony takes the back right corner.','Walk-in closets for the new bedroom, 6\'-0" x 7\'-2", and the back left bedroom, 7\'-0" x 5\'-8".','The front right and back left bedrooms have their own bathroom. The new bedroom uses the hall bathroom.'];PL.append(O)
# ================================================================ E
O=new('E','Sitting area in the middle, largest walk-in closet','U',(F0[0],('w',206,254),F0[1]),(('w',214,238),('w',363,435)),N0);rear0(O);right0(O);O['I']+=room('bed3','wardrobe');w(O,'Split','y',348,444,256,D(350,380,'b','-'))
w(O,'FL top','x',9,178.5,196.5,D(133,172,'a','-'));w(O,'FL right','y',9,196.5,174,D(36,66,'a','+'),('open',108,142));w(O,'Ba/Cl','x',178.5,282,77);w(O,'Cl top','x',178.5,282,169.5)
O['I']+=bed('ff',9,99,-90)+vanity(76,196.5,180)+[it('ff','shower',282,43,90,67.5,36),it('ff','wc',220,9.2,0,16,27),it('ff','basin',226,77,180,34,14),it('ff','rack',230.2,169.5,180,103,24),it('ff','rack',230.2,81.5,0,103,24),it('ff','shelf',282,125.5,90,39,14)]
O['I']+=[it('ff','sofa',206,291,180,56,28,n=2),it('ff','armchair',206,175,0,31,30,round=1),it('ff','rack',318,413,90,61.5,24),it('ff','rack',277.2,444,180,33,24),it('ff','shower',227,444,180,58,32),it('ff','basin',198,363,-90,24,18),it('ff','wc',198.2,385,-90,16,27)]
closet(O,178.5,81.5,282,169.5,223,125.5,.88);closet(O,260.5,348,318,444,275,385,.68,90)
lb(O,'NEW BEDROOM',sz(165,187.5),130,60,.82);O['out']=('BATH',sz(103.5,68),240,-28,(240,-15),(236,45));lb(O,'SITTING AREA',sz(151,90),206,234,.8);lb(O,'BATH',sz(58,96),227,402.5,.64);lb(O,'BEDROOM',"15'-0\" x 9'-0\" + 12'-0\" x 8'-9\"",400,352,.78);lb(O,'BEDROOM',"15'-0\" x 12'-0\"",346.5,34,.72)
O['notes']=['Compact stairs in the back left corner leave a 12\'-7" x 7\'-6" sitting area in the middle of the floor.','The new bedroom has an 8\'-8" x 7\'-4" walk-in closet with hanging rails on both sides.','The back bedroom gets a 4\'-10" x 8\'-0" walk-in closet on the way to its bathroom.','All three bedrooms have their own bathroom. Store and pooja stay where they are.'];PL.append(O)
# ================================================================ F
O=new('F','Full-width front bedroom, separate pooja room','F',F0,R0,(('w',39,135),('w',249,279),('sl',336,408)),s=291);rlroom(O,False);rrsuite(O,198)
w(O,'Lobby/FR','y',9,174,282,t=9);w(O,'FR rear','x',291,471,153,('open',291,333),t=9);w(O,'Passage','y',162,222,333,D(166,196,'a','+'),t=9);w(O,'Store left','y',84,153,333,D(100,130,'a','+'));w(O,'Pooja top','x',291,471,79.5,('open',294,330))
w(O,'FL top','x',9,282,140.5,('open',36,68),D(240,279,'b','-'));w(O,'Strip','y',145,291,80.5);w(O,'Cl/Ba','x',9,80.5,212,D(38,68,'b','+'))
w(O,'Nook left','y',189,249,127);w(O,'Nook bottom','x',131.5,234,189);w(O,'Nook top','x',131.5,234,244.5);w(O,'Nook right','y',193.5,244.5,229.5,D(200,230,'a','-'))
O['I']+=bed('ff',152,140.5,180)+vanity(218,9,0)+[it('ff','armchair',34,32,-45,31,30,round=1),it('ff','sofa',282,62,90,62,30,n=2),it('ff','rack',9,178.5,-90,66,24),it('ff','shelf',80.5,178.5,90,66,11),it('ff','shower',44.7,291,180,71,32),it('ff','wc',9.2,232,-90,16,27),it('ff','basin',80.5,246,90,22,11.5),it('ff','shelf',166,244.5,180,68,14)]
O['I']+=bed('ff',70,300,0)+[it('ff','wardrobe',100,444,180,110,24),it('ff','shower',423.5,162,0,34.4,59.8),it('ff','wc',391,221.8,180,16,27),it('ff','basin',356,222,180,26,18),it('ff','shelf',404,153,180,132,16),it('ff','shelf',404,84,0,132,14),it('ff','mandir',471,44,90,52,20),it('ff','rug',420,44,90,38,26)]
closet(O,9,145,80.5,212,51,180,.62,90,s=sz(71.5,67));closet(O,198,348,282,444,244,396,.78,90)
lb(O,'NEW BEDROOM',sz(273,131.5),60,96,.85);O['out']=('BATH',sz(71.5,74.5),-25,226,(-2,226),(52,250));lb(O,'LINEN',sz(98,51),163,213,.7);lb(O,'BEDROOM',"15'-0\" x 12'-0\"",142,364,.85);lb(O,'HALL BATH',"8'-3\" x 5'-0\"",390,177,.66);lb(O,'STORE',sz(133.5,69),410,119,.8);lb(O,'POOJA ROOM',sz(180,70.5),362,40,.85);lb(O,'PATH',"3'-8\" wide",170,167,.72)
O['notes']=['The new bedroom runs the full width over the living room, 22\'-9" x 11\'-0".','A separate pooja room with a balcony and a store take the front right corner.','Walk-in closets for the new bedroom, 6\'-0" x 5\'-7", and the back right bedroom, 7\'-0" x 8\'-0".','Those two have their own bathroom. The back left bedroom uses the hall bathroom.'];PL.append(O)
# ================================================================ G
O=new('G','Family lounge at the back left','L',(F0[0],('w',222,270),F0[1]),R0,(('w',51,147),('w',165,195),('w',249,279),('sl',336,408)),s=291);frbed(O,[('open',86,116)],'b',('wardrobe','vanity','stool'));O['I']+=vanity(291,42,-90);rrsmall(O)
w(O,'Passage','y',162,222,333,t=9);w(O,'Rear hall','x',9,234,291,t=9);w(O,'Lounge right','y',339,444,193);w(O,'Pooja front','x',193,282,339,('open',220,262),t=9)
w(O,'FL right','y',9,150,206,D(40,70,'a','+'));w(O,'Ba/cl','x',210.5,282,79.5);w(O,'FL top','x',9,282,150,D(164,203,'b','-'));pathstrip(O);O['cup']=(66,199.5,225,203)
O['I']+=bed('ff',9,64,-90)+[it('ff','wardrobe',100,150,180,96,24),plant(192,24),it('ff','shower',282,44.2,90,70,34),it('ff','wc',224,9.2,0,16,27),it('ff','basin',230,79.5,180,30,12),it('ff','rack',210.5,117,-90,65.5,24),it('ff','shelf',258,150,180,47,14),it('ff','mandir',239.7,443.6,180,50,20),it('ff','rug',239.7,396,0,40,28)]
O['I']+=[it('ff','rug',96,378,0,110,84),it('ff','sofa',96,444,180,110,32,n=4),it('ff','coffee',96,378,0,46,28),it('ff','console',96,300,0,80,11.4),it('ff','armchair',178,384,90,31,30,round=1),plant(178,430)]
closet(O,210.5,84,282,150,257,110,.62);lb(O,'NEW BEDROOM',sz(197,141),146,74,.85);O['out']=[('BATH',sz(71.5,70.5),240,-28,(240,-15),(240,46)),('BATH',sz(71,60),506,261,(489,261),(404,261))];lb(O,'STORAGE',sz(159,35.5),145,219,.78);lb(O,'PATH',"3'-9\" wide",120,176,.72);lb(O,'POOJA',sz(84.5,96),239.7,366,.7);lb(O,'FAMILY LOUNGE',sz(184,144),96,337,.85)
O['notes']=['A 15\'-4" x 12\'-0" family lounge with its own balcony takes the back left corner, where the store was.','Walk-in closets for the front right bedroom, 6\'-0" x 5\'-6", and the back right bedroom, 6\'-2" x 5\'-0".','The new bedroom has a wardrobe. All three bedrooms have their own bathroom.','L-shaped stairs in the same corner as now, with a path to a window. The storage wall is 13\'-3" long.'];PL.append(O)
# ================================================================ H
O=new('H','Two suites on the left, laundry and store at the back right','UM',(F0[0],('w',214,262),F0[1]),(('w',222,258),('w',381,453)),(('w',51,147),('w',249,279),('sl',336,408)),s=291);frbed(O)
w(O,'Rear hall','x',9,234,291,D(54,84,'a','-'),t=9);w(O,'RL right','y',300,444,189,D(300,339,'a','-'),('open',378,414),t=9);w(O,'Strip top','x',198,282,339,t=9);w(O,'Lobby/Pooja','y',222,444,282,('open',302,338),t=9);w(O,'Pooja/Store','y',300,444,354);w(O,'Passage','y',162,291,333,D(236,266,'a','+'),t=9);w(O,'S/N','x',342,471,222,t=9);w(O,'RR bottom','x',291,471,291,D(372,402,'a','+'),t=9)
w(O,'FL top','x',9,222,196.5);w(O,'FL right','y',9,196.5,196,D(40,70,'a','+'),('open',100,134),D(156,195,'b','-'));w(O,'Ba/Cl','x',200.5,282,79.5);w(O,'Cl top','x',200.5,282,150);w(O,'Bath/stair','y',201,291,95.5)
O['I']+=bed('ff',9,99,-90)+vanity(118,196.5,180)+[plant(24,180),it('ff','armchair',168,12,0,31,30,round=1),it('ff','shower',282,44.2,90,70,36),it('ff','wc',224,9.2,0,16,27),it('ff','basin',226,79.5,180,34,13),it('ff','rack',282,117,90,65.5,24),it('ff','shelf',229,150,180,57,14)]
O['I']+=bed('ff',100,444,180)+vanity(124,300,0)+[it('ff','shower',52.2,201,0,86.5,34),it('ff','wc',9.2,256,-90,16,27),it('ff','basin',95.5,252,90,30,14),it('ff','rack',282,396,90,95.5,24),it('ff','shelf',198,363,-90,28,14),it('ff','shelf',198,429.5,-90,28,14)]
O['I']+=[it('ff','mandir',322.5,443.6,180,52,20),it('ff','rug',322.5,392,0,38,28),it('ff','washer',400,231,0,27,26),it('ff','washer',427.4,231,0,27,26),it('ff','basin',426,291,180,28,17),it('ff','shelf',358.5,387,-90,112,16),it('ff','shelf',432,300,0,46,14)]
closet(O,200.5,84,282,150,230,116,.68);closet(O,198,348,282,444,235,396,.78,90)
lb(O,'NEW BEDROOM',sz(187,187.5),132,140,.85);O['out']=('BATH',sz(81.5,70.5),240,-28,(240,-15),(238,46));lb(O,'BATH',sz(86.5,90),52,244,.66);lb(O,'BEDROOM',"15'-0\" x 12'-0\"",98,348,.85);lb(O,'POOJA',"5'-3\" x 12'-0\"",322.5,354,.74);lb(O,'LAUNDRY',"8'-3\" x 5'-0\"",391,272,.6);lb(O,'STORE',"9'-5\" x 12'-0\"",422,372,.85)
O['notes']=['Both bedrooms on the left get a walk-in closet, 6\'-10" x 5\'-6" and 7\'-0" x 8\'-0".','All three bedrooms have their own bathroom.','Pooja, a laundry and a 9\'-5" x 12\'-0" store go in the back right corner, above the kitchen.','Stairs sit in the middle of the back wall. Downstairs that leaves room for a storage room.'];PL.append(O)
# ---------------------------------------------------------------- drawing
def arrow(p,pts,t,at,k,fs=3.6):
    c=p.c;p.lw(.2);c.setStrokeGray(0);p.line(*pts);c.setFillGray(0);p.circ(*pts[0],1.4);(x0,y0),(x1,y1)=pts[-2:];l=math.hypot(x1-x0,y1-y0);u,v=(x1-x0)/l,(y1-y0)/l;p.poly([(x1+u*3,y1+v*3),(x1-u*7-v*3.2,y1-v*7+u*3.2),(x1-u*7+v*3.2,y1-v*7-u*3.2)])
    f=fs/k;W=pdfmetrics.stringWidth(t,'PM',f)+4;c.setFillGray(1);c.rect(at[0]-W/2,at[1]-f*.66,W,f*1.3,stroke=0,fill=1);c.setFillGray(0);c.setFont('PM',f);c.drawCentredString(at[0],at[1]-f*.35,t)
def walls(p,Ws):
    c=p.c
    for n,d,u0,u1,q,th,ops in Ws:
        def box(a,b,g,lw=.12):c.setFillGray(g);p.lw(lw);(p.rect(a,q,b,q+th) if d=='x' else p.rect(q,a,q+th,b))
        a=u0
        for o in sorted(ops,key=lambda o:o[1])+[['',u1,u1]]:
            if o[1]>a:box(a,o[1],0)
            a=o[2]
            if o[0]=='sl':
                box(o[1],o[2],1,.12);m=(o[1]+o[2])/2;c.setFillGray(1);p.lw(.16)
                for u,v,z in((o[1],m+2,.2),(m-2,o[2],.55)):(p.rect(u,q+th*z,v,q+th*(z+.25)) if d=='x' else p.rect(q+th*z,u,q+th*(z+.25),v))
            if o[0]=='w':
                box(o[1],o[2],1,.2);p.lw(.12)
                for z in(.36,.64):p.line((o[1],q+th*z),(o[2],q+th*z)) if d=='x' else p.line((q+th*z,o[1]),(q+th*z,o[2]))
def leaf(p,x,y,a,cl,W):
    c=p.c;c.setFillGray(1);c.setStrokeGray(0);p.lw(.22);c.saveState();c.translate(x,y);c.rotate(a);p.rect(0,-.8,W,.8);c.restoreState();p.lw(.1);cl=cl+360*round((a-cl)/360);p.arc(x,y,W,a,cl)
def stair(p,O,f,k):
    S=O['S'];c=p.c;c.setStrokeGray(0)
    for a,b,x,y in S['box']:c.setFillColorRGB(*ST_);c.rect(a,b,x-a,y-b,stroke=0,fill=1)
    p.lw(.18)
    for q in S['lines']:p.line(*q)
    for a,b,x,y in S['rects']:c.setFillGray(1);p.lw(.2);p.rect(a,b,x,y);p.lw(.08);(p.line((a,b),(x,y)),p.line((a,y),(x,b))) if x-a>20 and y-b>20 and f!='gf' else None
    if O['stair']=='F':p.lw(.2);p.line((127,249),(127,291));p.line((85,249),(127,249))
    if f=='gf':
        for a,b,x,y in O['gfw']:c.setFillGray(1);p.lw(.2);p.rect(a,b,x,y)
        arrow(p,S['path'],'UP',S['tu'],k)
    elif f=='ff':
        (x0,y0),(x1,y1)=S['brk'];mx,my=(x0+x1)/2,(y0+y1)/2;l=math.hypot(x1-x0,y1-y0);u,v=(x1-x0)/l,(y1-y0)/l;p.lw(.2);p.line((x0,y0),(mx-u*5,my-v*5),(mx-u*2-v*5,my-v*2+u*5),(mx+u*2+v*5,my+v*2-u*5),(mx+u*5,my+v*5),(x1,y1))
        arrow(p,S['up'],'UP',S['tu'],k);arrow(p,S['dn'],'DOWN',S['td'],k)
    else:arrow(p,S['path'][::-1],'DOWN',S['td'],k)
def draw(c,O,f,org,k,small=False):
    P.W=O['W'];P.K=k;P.ORG=dict(P.ORG);P.ORG[f]=org;P.COMP=small
    with P.Pl(c,f) as p:
        for a,b,x,y,col in O.get('tint',{}).get(f,[]):c.setFillColorRGB(*col);c.rect(a,b,x-a,y-b,stroke=0,fill=1)
        if f=='ff':
            c.setFillColorRGB(*CT)
            for a,b,x,y in O['cl']:c.rect(a,b,x-a,y-b,stroke=0,fill=1)
            c.setStrokeGray(0)
            for n,b in enumerate(BAL):p.lw(.25);p.line(*b);p.lw(.12);p.line(*inset(b,3.4,n%2==1))
            p.lw(.2);p.line((186,-48),(186,-58),(294,-58),(294,-48));p.lw(.16);p.rect(480,160,488,293,0,0)
        else:
            c.setStrokeGray(0);p.lw(.2);c.setFillGray(.8)
            for a in(192,270):[p.rect(a,*q[:1],a+18,q[1]) for q in ([(-58,-47),(-9,0)] if O.get('porch') else [(-58,0)])]
            c.setFillGray(1);p.lw(.14)
            for q in range(5):p.line((190,-58-12*q),(290,-58-12*q))
            p.line((190,-58),(190,-106));p.line((290,-58),(290,-106))
            for a in(170.5,290.5):p.rect(a,-84,a+19,-58);p.rect(a,-110,a+19,-84)
            p.rect(480,160,488,293);p.lw(.09)
            for q in range(16):p.line((481,162+8*q),(487,170+8*q));p.line((487,162+8*q),(481,170+8*q))
        stair(p,O,f,k)
        if f=='ff' and O.get('cup'):
            a,b,x,y=O['cup'];c.setFillGray(1);c.setStrokeGray(0);p.lw(.2);p.rect(a,b,x,y)
            for q in range(1,8):p.line((a+(x-a)*q/8,b),(a+(x-a)*q/8,y))
            p.lw(.12);p.rect(a+2,b+20,x-2,238,0,0);[p.line((a+(x-a)*q/4,b+20),(a+(x-a)*q/4,238)) for q in range(1,4)]
        its=[i for i in O['I'] if i['floor']==f];c.setStrokeGray(0)
        for i in [i for i in its if i['type'] in('rug','shower')]+[i for i in its if i['type'] not in('rug','shower')]:symbol(p,i)
        if f=='gf':
            c.setFillGray(1);c.setStrokeGray(0);p.lw(.22);p.poly([(339.4,444),(471,444),(471,333),(440,333),(440,413),(339.4,413)]);p.lw(.11);p.rect(346,419,375,438,2,0);p.rect(348,421,373,436,2,0);p.circ(360.5,429,1.1,0);p.line((360.5,441),(360.5,432));p.rect(413,419,440,439,1,0)
            for x,y in((420,425),(433,425),(420,434),(433,434)):p.circ(x,y,3.4,0);p.circ(x,y,1.6,0)
            c.setDash([4,2.4]);p.lw(.1);p.rect(459,412.2,471,443.4,0,0);p.rect(341,433.5,365,444,0,0);c.setDash()
        walls(p,O['W'][f])
        for l in O['D'][f]:leaf(p,*l)
        if O.get('extra'):O['extra'](p,f)
        if f=='gf':leaf(p,210.8,4.5,90,0,28.8);leaf(p,269.2,4.5,90,180,28.8);leaf(p,302,451,90,0,35)
        if not small:P.dims(p,f)
        for l in O['L'][f]:
            if small and f=='gf' and l[0]=='BASIN':continue
            label(p,*((l[0],'')+l[2:5] if O.get('nosize') else l[:5]),halo=.96,rot=l[5] if len(l)>5 else 0)
        if f=='ff' and O.get('out'):
            for n,z,x,y,a,b in (O['out'] if isinstance(O['out'],list) else [O['out']]):
                c.setStrokeGray(0);p.lw(.2);p.line(a,b);c.setFillGray(0);p.circ(*b,1.5)
                # keep the pointer visible where it crosses the black outer wall
                c.saveState();h=c.beginPath();h.rect(-1,-1,482,10.5);h.rect(-1,443.5,482,10.5);h.rect(-1,-1,10.5,455);h.rect(470,-1,11,455);c.clipPath(h,stroke=0,fill=0,fillMode=1);c.setStrokeGray(1);p.lw(.3);p.line(a,b);c.restoreState()
                label(p,n,'' if O.get('nosize') else z,x,y,.76)
        if f=='gf':label(p,'DUCT','',463,226.5,.72,None,90)
    P.COMP=False
ROOF=[(-48,-48),(198,-48),(198,0),(282,0),(282,-48),(528,-48),(528,162),(480,162),(480,291),(528,291),(528,501),(282,501),(282,453),(198,453),(198,501),(-48,501),(-48,291),(0,291),(0,162),(-48,162),(-48,-48)]
T3={'U':((9,201,206,291),[('Right','y',201,291,206,D(226,265,'a','+'))]),'UM':((100,201,274,291),[('Right','y',201,291,274,D(226,265,'a','+'))]),'L':((9,203,226,291),[('Right','y',203,291,226,D(226,265,'a','+'))]),'W':((9,151,196,291),[('Right','y',151,291,196,D(160,199,'a','+'))]),'F':((85,143,270,291),[('Right','y',143,291,270,D(160,199,'a','+'))])}
def third(c,O,org,k):
    P.K=k;P.ORG=dict(P.ORG);P.ORG['tf']=org;P.COMP=True
    with P.Pl(c,'tf') as p:
        c.saveState();h=c.beginPath();h.moveTo(*ROOF[0]);[h.lineTo(*q) for q in ROOF[1:]];h.close();c.clipPath(h,stroke=0,fill=0);c.setStrokeGray(.8);p.lw(.07)
        for g in range(-48,540,24):p.line((g,-60),(g,510))
        for g in range(-48,520,24):p.line((-60,g),(540,g))
        c.restoreState();c.setStrokeGray(0);p.lw(.25);p.line(*ROOF);p.lw(.12);q=inset(ROOF+[ROOF[1]],9,True)[1:];p.line(*q)
        (a,b,x,y),ex=T3[O['stair']];c.setFillGray(1);c.rect(a,b,x-a,y-b,stroke=0,fill=1);stair(p,O,'tf',k);o3=dict(W={'t':[]},D={'t':[]})
        w(o3,'l','y',b-9,y+9,a-9,*([('w',249,279)]),t=9,f='t');w(o3,'b','x',a,x+9,b-9,t=9,f='t');w(o3,'t','x',a,x+9,y,t=9,f='t')
        for n,d,u,v,q,*op in ex:w(o3,n,d,u,v,q,*op,t=9,f='t')
        walls(p,o3['W']['t']);[leaf(p,*l) for l in o3['D']['t']];O['t3']=(o3,(a,b,x,y))
        if O.get('roof'):O['roof'](p);P.COMP=False;return
        c.setDash([7,4]);c.setStrokeGray(.35);p.lw(.2);p.rect(330,150,471,330,0,0);c.setDash();c.setStrokeGray(0)
        label(p,'OPEN ROOF','',240,60,1.05);label(p,'SPACE FOR A ROOM','optional, later',400.5,240,.82);cx={'U':168,'UM':248,'L':201,'W':170,'F':198}[O['stair']];label(p,'STAIR HALL','',{'U':170,'UM':246,'L':190,'W':100,'F':198}[O['stair']],{'U':213,'UM':213,'L':214,'W':166,'F':215}[O['stair']],.72)
    P.COMP=False
def swatch(c,x,y,fs,col,t):
    c.setFillColorRGB(*col);c.setStrokeGray(.4);c.setLineWidth(.15*MM);c.rect(x*MM,(y-.6)*MM,fs*1.7*MM,fs*MM,stroke=1,fill=1);c.setFillGray(.1);c.setFont('PR',fs*MM);c.drawString((x+fs*2.2)*MM,y*MM,t)
def head(c,x,y,t,u,a=6.6,b=5):
    c.setFillGray(0);c.setFont('PM',a*MM);c.drawString(x*MM,y*MM,t);W=pdfmetrics.stringWidth(t,'PM',a*MM)/MM;c.setFont('PR',b*MM);c.drawString((x+W+a*.75)*MM,y*MM,u)
def page(c,O):
    k=25.4/40;s=25.4/64;c.setFillGray(1);c.rect(0,0,841*MM,594*MM,stroke=0,fill=1)
    draw(c,O,'ff',(452,174),k);third(c,O,(112,322),s);draw(c,O,'gf',(131,97),s,True)
    c.setFillGray(0);c.setFont('PM',12*MM);t=f"Plan {O['id']}";c.drawString(40*MM,562*MM,t);x=40+pdfmetrics.stringWidth(t,'PM',12*MM)/MM+8;c.setFont('PR',12*MM);c.drawString(x*MM,562*MM,O['name'])
    head(c,452-48*k,174+(453+48+34)*k,'UPPER FLOOR','3 bedrooms, 2 walk-in closets');head(c,112-48*s,322+501*s+6,'THIRD FLOOR','where the stairs come out',5.6,4.4);head(c,112-48*s,97+453*s+6,'GROUND FLOOR','only the stairs change' if O['stair'] in'ULW' else 'new stairs and a storage room',5.6,4.4)
    notes(c,O['notes']+[f"One staircase through all three floors, 18 steps of 7\" each: {O['S']['split']}."],440,104,358,5.2);c.setStrokeGray(.2);c.setLineWidth(.2*MM);c.line(40*MM,40*MM,801*MM,40*MM)
    c.setFillGray(0);c.setFont('PM',5.4*MM);c.drawString(40*MM,28*MM,'Bungalow, Sagoan: new plans');c.setFont('PR',4.2*MM);c.drawString(40*MM,20.5*MM,'Upper floor 1:40, other floors 1:64, on A1. For choosing a layout, not for construction.')
    swatch(c,300,24.5,4.4,CT,'Walk-in closet');swatch(c,372,24.5,4.4,ST_,'Stairs');scale(c,560,26,12*k);north(c,790,26)
def overview(c):
    k=25.4/80;c.setFillGray(1);c.rect(0,0,841*MM,594*MM,stroke=0,fill=1);c.setFillGray(0);c.setFont('PM',12*MM);c.drawString(40*MM,562*MM,'All eight upper floors side by side')
    for n,O in enumerate(PL):
        x0=40+n%4*192.5;y0=(321,57)[n//4];O['nosize']=True;draw(c,O,'ff',(x0+48*k,y0+58*k),k,True);O['nosize']=False
        c.setFillGray(0);y=y0+(559*k)+17;c.setFont('PM',7.4*MM);c.drawString(x0*MM,y*MM,f"Plan {O['id']}");y-=7.6;c.setFont('PR',4.7*MM)
        for t in wrap(O['name'],'PR',4.7*MM,172*MM):c.drawString(x0*MM,y*MM,t);y-=6.2
    c.setStrokeGray(.2);c.setLineWidth(.2*MM);c.line(40*MM,46*MM,801*MM,46*MM);c.setFillGray(0);c.setFont('PR',4.4*MM);c.drawString(40*MM,30*MM,'Each plan has its own sheet with sizes and all three floors.');swatch(c,372,30,4.4,CT,'Walk-in closet');swatch(c,444,30,4.4,ST_,'Stairs');north(c,790,30)
def main():
    def nw(path,t):c=canvas.Canvas(path,pagesize=(841*MM,594*MM),initialFontName='PR');c.setTitle(t);return c
    Dn='deliver/plans8/'
    c=nw(Dn+'All.pdf','Eight new floor plans');overview(c);c.showPage()
    for O in PL:page(c,O);c.showPage()
    c.save()
if __name__=='__main__':main()
