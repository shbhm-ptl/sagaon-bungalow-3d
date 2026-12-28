"""Furniture and room names of Plan 9 for the drawing set. The sheets themselves are drawn by tools/drawings/sheets.py."""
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
