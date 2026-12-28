# Options 5 to 8: walk-in closets. Same measured house and drawing code as options 1 to 4.
import copy,sys
import options as M
from options import base,wall,get,move,lab,sz,bed,it
from plan import symbol as sym0
O1,O2,O3,O4=M.OPT
def symbol(p,i):
    if i['type']!='rack':return sym0(p,i)
    c=p.c;h=i['w']/2;d=i['d'];c.saveState();c.translate(i['x'],i['y']);c.rotate(i['rot']);c.setFillGray(1);c.setStrokeGray(0);p.lw(.22);p.rect(-h,0,h,d);p.lw(.13);p.line((-h,d*.5),(h,d*.5));k=-h+4   # open hanging rail
    while k<h-3:p.line((k-1.1,4),(k+1.1,d-4));k+=4.6
    c.restoreState()
M.symbol=symbol;OPT=[];CL='WALK-IN CLOSET'
def rlab(O,f,n,s,x,y,k,rot=90):O['L'][f].append((n,s,x,y,k,rot))
def drop(O,room,typ=None):O['I']=[i for i in O['I'] if not(i['floor']=='ff' and i['room']==room and (typ is None or i['type']==typ))]
def stairs(O,S,n):
    O['sid']=n;O['st']=copy.deepcopy(S['st']);O['tint']['gf']=list(S['tint']['gf'])
    if 'aff' in S:O['aff']=S['aff']
# ---------------------------------------------------------------- Option 5
O=base();O.update(id=5,name='Walk-in closet off the big bedroom, stairs unchanged',beds=5);stairs(O,O1,1)
wall(O,'ff','Bed5 top','x',9,282,165,['open',184,220],['D2',238,277]);wall(O,'ff','Closet left','y',165,243,57);wall(O,'ff','Closet top','x',57,229.5,238.5);wall(O,'ff','Closet right','y',165,243,225)
O['D']['ff']+=[(276.4,165,270,180,36.5)]
get(O,'ff','Bed4 rear')[6]=[['D2',291,330]];get(O,'ff','Passage/toilet')[6]=[['D3',166,196]];O['D']['ff']=[l for l in O['D']['ff'] if not(abs(l[0]-344.2)<.1)]+[(342,167.4,0,90,27.8)]
O['I']+=bed('ff',118,165,180)+[it('ff','vanity',196,9,0,46,17),it('ff','stool',196,36,0,15,15,round=1),it('ff','armchair',36,34,-45,31,30,round=1),it('ff','small',66,24,0,14,14,round=1),it('ff','plant',24,146,0,12,12,round=1,leaf=11),it('ff','sofa',282,72,90,62,30,n=2),
 it('ff','rack',143.2,238.5,180,163,24),it('ff','shelf',121,169.5,0,118,14),it('ff','mirror',225,199,90,30,3)]
O['tint']['ff']=[(9,9,282,165),(61.5,169.5,225,238.5),(342,162,441,222)]
lab(O,'ff','BEDROOM 5',sz(273,156),208,96,1.0);lab(O,'ff',CL,sz(163.5,69),140,199,.88)
O['notes']=['New bedroom 22\'-9" x 13\'-0" with a 13\'-8" x 5\'-9" walk-in closet.','Stairs and all windows stay exactly as they are.','The store upstairs stays as the storage room.','The upstairs toilet by bedroom 4 opens to the passage, so bedrooms 4 and 5 share it.'];OPT.append(O)
# ---------------------------------------------------------------- Option 6
O=base();O.update(id=6,name='Bedroom suite with a two-sided walk-in closet',beds=5);stairs(O,O2,2)
get(O,'ff','North')[6].append(['w',165,189])
wall(O,'ff','Bed5 top','x',9,282,150,['open',186,222],['D2',236,275]);wall(O,'ff','Bath right','y',154.5,243,100,['D3',181,211]);wall(O,'ff','Bath top','x',9,61.5,221);wall(O,'ff','Bath niche','y',221,243,57);wall(O,'ff','Top','x',57,229.5,238.5);wall(O,'ff','Closet right','y',154.5,243,225)
O['D']['ff']+=[(274.4,150,270,180,36.5),(100,182,180,90,27.8)]
O['I']+=bed('ff',112,150,180)+[it('ff','vanity',196,9,0,46,17),it('ff','stool',196,36,0,15,15,round=1),it('ff','armchair',36,34,-45,31,30,round=1),it('ff','small',66,24,0,14,14,round=1),it('ff','sofa',282,62,90,62,30,n=2),
 it('ff','rack',164.8,238.5,180,120,24),it('ff','rack',144,154.5,0,78.5,24),it('ff','mirror',225,196.5,90,34,3),
 it('ff','shower',33,221,180,48,36),it('ff','wc',9.2,168,-90,16,27),it('ff','basin',81,238.5,180,36,18),it('gf','shelf',205,291,180,54,14)]
O['tint']['ff']=[(9,9,282,150),(9,154.5,100,221),(61.5,221,100,238.5),(104.5,154.5,225,238.5),(9,225.5,57,291),(57,243,177,291)]
lab(O,'ff','BEDROOM 5',sz(273,141),208,90,.95);lab(O,'ff',CL,sz(120.5,84),162,196.5,.88);lab(O,'ff','BATH',sz(91,66.5),71,168,.74)
O['notes']=['New bedroom 22\'-9" x 11\'-9". You go through the closet to its own bathroom.','Walk-in closet 10\'-0" x 7\'-0", with hanging space on both sides.','One small new window for the bathroom, on the left side of the house.','Shorter stairs: 18 steps of 7". The store upstairs stays as the storage room.'];OPT.append(O)
# ---------------------------------------------------------------- Option 7
O=base();O.update(id=7,name='Every upstairs bedroom gets a walk-in closet and a bathroom',beds=5);stairs(O,O2,2)
get(O,'ff','North')[6].append(['w',165,189]);get(O,'ff','Rear')[6]=[['w',214,238],['w',363,435]]
wall(O,'ff','Bed5 top','x',9,164.5,150,['D3',40,70],['open',100,136]);wall(O,'ff','Bath right','y',154.5,238.5,72);wall(O,'ff','Bath top','x',9,72,221);wall(O,'ff','Shaft','x',57,72,225.5,t=13);wall(O,'ff','Top','x',57,229.5,238.5)
wall(O,'ff','Closet right','y',154.5,238.5,160);wall(O,'ff','Bed5 right','y',9,198,206,['D2',156,195]);wall(O,'ff','Hall top','x',164.5,229.5,198);wall(O,'ff','Linen right','y',202.5,238.5,225,['D3',204,234]);wall(O,'ff','Closet4 top','x',210.5,282,142)
get(O,'ff','Lobby/Bed4')[6]=[['D3',18,48]];wall(O,'ff','Bath split','y',348,444,256,['D3',350,380])
O['D']['ff']+=[(69.4,154.5,90,180,27.8),(206,194.4,180,270,36.5),(225,205,180,90,27.8),(282,19,180,90,27.8),(256,379,180,270,27.8)]
drop(O,'mtoilet');drop(O,'bed3','wardrobe');drop(O,'bed4','wardrobe')
O['I']+=bed('ff',206,82,90)+[it('ff','vanity',99,9,0,46,17),it('ff','stool',99,36,0,15,15,round=1),it('ff','armchair',36,34,-45,31,30,round=1),it('ff','small',66,24,0,14,14,round=1),
 it('ff','rack',76.5,196.5,-90,83.5,24),it('ff','rack',160,196.5,90,83.5,24),it('ff','shower',27,221,180,36,34),it('ff','basin',59,221,180,22,16),it('ff','wc',9.2,172,-90,16,27),it('ff','shelf',180.5,238.5,180,31,12),
 it('ff','rack',210.5,75.5,-90,132.5,24),it('ff','shelf',282,97,90,89,14),
 it('ff','rack',318,413,90,61.5,24),it('ff','rack',277.2,444,180,33,24),it('ff','shower',227,444,180,58,32),it('ff','basin',198,363,-90,24,18),it('ff','wc',198.2,385,-90,16,27),it('gf','shelf',205,291,180,54,14)]
O['tint']['ff']=[(9,9,206,150),(164.5,150,206,198),(9,154.5,72,221),(76.5,154.5,160,238.5),(164.5,202.5,225,238.5),(210.5,9,282,142),(198,348,256,444),(260.5,348,318,444),(9,225.5,57,291),(57,243,177,291)]
O['L']['ff']=[l for l in O['L']['ff'] if l[0]!='MASTER TOILET']
lab(O,'ff','BEDROOM 5',sz(197,141),66,92,.92);rlab(O,'ff',CL,sz(83.5,84),118.2,196.5,.82);O['out']=('BATH',sz(63,66.5),-25,219,(-2,219),(57,196));lab(O,'ff','LINEN',sz(60.5,36),180.6,214.5,.64)
rlab(O,'ff',CL,sz(71.5,133),251.2,96,.85);rlab(O,'ff',CL,sz(57.5,96),275,385,.68);lab(O,'ff','BATH',sz(58,96),227,402.5,.64)
O['notes']=['Bedrooms 3, 4 and 5 each get a walk-in closet and their own bathroom.','Bedroom 3 takes its closet from the master toilet, so that bathroom gets smaller.','The small back window moves over and gets 6" narrower. One small new window on the left side.','Shorter stairs: 18 steps of 7". The store stays, plus a new linen cupboard.'];OPT.append(O)
# ---------------------------------------------------------------- Option 8
O=base();O.update(id=8,name='Six bedrooms with one walk-in closet',beds=6);stairs(O,O4,4)
wall(O,'ff','Bed5 top','x',9,237.5,196.5);wall(O,'ff','Bed5 right','y',9,196.5,206,['open',60,96],['D2',152,191]);wall(O,'ff','Closet top','x',210.5,282,142)
wall(O,'ff','Storage left','y',201,249,167);wall(O,'ff','Storage top','x',171.5,237.5,244.5);wall(O,'ff','Storage right','y',201,244.5,233,['D3',205,235])
O['D']['ff']+=[(206,190.4,180,270,36.5),(233,206,180,90,27.8)]
drop(O,'store');drop(O,'mtoilet')
O['I']+=bed('ff',105,196.5,180)+[it('ff','vanity',150,9,0,46,17),it('ff','stool',150,36,0,15,15,round=1),it('ff','armchair',36,34,-45,31,30,round=1),it('ff','small',66,24,0,14,14,round=1),
 it('ff','rack',282,75.5,90,132.5,24),it('ff','shelf',210.5,33,-90,47,14),it('ff','shelf',210.5,121,-90,41,14),it('ff','shelf',188,244.5,180,32,12)]
O['I']+=bed('ff',120,398,90,60,(1,0),False)+[it('ff','wardrobe',44,300,0,68,24)]
get(O,'ff','Rear')[6]=[['w',214,238],['w',277,301],['w',363,435]];get(O,'ff','Pooja front')[6]+=[['D3',201,231]];wall(O,'ff','Bath split','y',348,444,256)
O['D']['ff']+=[(202.4,348,90,0,27.8)]
O['I']+=[it('ff','shower',227,444,180,58,34),it('ff','wc',255.8,385,90,16,27),it('ff','basin',244.5,348,0,22,18),it('ff','shower',289.2,444,180,57.5,34),it('ff','wc',260.7,385,-90,16,27),it('ff','basin',272,348,0,22,18),it('gf','shelf',200,291,180,58,14)];move(O,'console',60,196.4)
O['tint']['ff']=[(9,9,206,196.5),(210.5,9,282,142),(171.5,201,233,244.5),(9,300,120,444),(198,348,256,444),(260.5,348,318,444),(9,201,167,291)]
O['L']['ff']=[l for l in O['L']['ff'] if l[0] not in('STORE','MASTER TOILET')]
lab(O,'ff','BEDROOM 5',sz(197,187.5),112,84,.95);rlab(O,'ff',CL,sz(71.5,133),241.2,78,.85);lab(O,'ff','STORAGE',sz(61.5,43.5),188.3,217,.66);lab(O,'ff','BEDROOM 6',sz(111,144),50,346,.72);lab(O,'ff','BATH',sz(58,96),227,401.5,.66);lab(O,'ff','BATH',sz(57.5,96),289.2,401.5,.66);lab(O,'ff','PATH',"3'-6\" wide",222,271,.7)
O['notes']=['New bedroom 16\'-5" x 15\'-8" with a 6\'-0" x 11\'-1" walk-in closet.','The old store becomes bedroom 6. A smaller storage room goes beside the stairs.','The master toilet becomes two bathrooms: one for bedroom 3, one shared. Two small back windows replace one.','Compact U-shaped stairs: 18 steps of 7". They open up the back of the living room.'];OPT.append(O)
M.OPT=OPT;M.CT='Upper floor, options 5 to 8 side by side'
def main():
    from reportlab.pdfgen import canvas
    from plan import MM
    def new(path,t):c=canvas.Canvas(path,pagesize=(841*MM,594*MM),initialFontName='PR');c.setTitle(t);return c
    D='deliver/options/'
    c=new(D+'0_Compare_5_to_8.pdf','Compare options 5 to 8');M.compare(c);c.save()
    for O in OPT:c=new(D+f"Option_{O['id']}.pdf",f"Option {O['id']}: {O['name']}");M.page(c,O);c.save()
    c=new(D+'Options_5_to_8.pdf','Floor plan options 5 to 8');M.compare(c);c.showPage()
    for O in OPT:M.page(c,O);c.showPage()
    c.save()
if __name__=='__main__':main()
