# Four layouts with the double-height opening closed. Same measured walls as before; only what each option names is changed.
import copy,math,sys
import plan as P
from plan import J,ft,symbol,BAL,MM
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
W0={f:[list(w) for w in P.W[f]] for f in P.W};T=4.5;TINT=(.965,.925,.885)
def it(floor,type_,x,y,rot,w,d,**k):return dict(floor=floor,room='',type=type_,x=x,y=y,rot=rot,w=w,d=d,**k)
def base():
    W=copy.deepcopy(W0);I=[dict(i) for i in J['items']];I=[i for i in I if not(i['floor']=='ff' and i['room']=='lobby')]
    D={'gf':[],'ff':[]}
    for f,x,y,a,w in J['leaves']:
        best=None
        for n,d,u0,u1,q,th,ops in W0[f]:
            for o in ops:
                if o[0] not in('D2','D3'):continue
                for e,s in((o[1],1),(o[2],-1)):
                    hx,hy=(e,q+th/2) if d=='x' else (q+th/2,e);r=math.hypot(hx-x,hy-y)
                    if best is None or r<best[0]:best=(r,(0 if s>0 else 180) if d=='x' else (90 if s>0 else 270))
        D[f].append((x,y,a,best[1],w))
    L={'gf':[l for l in P.LAB['gf']],'ff':[l for l in P.LAB['ff'] if l[0] not in('OPEN TO LIVING BELOW',) and not(l[0]=='LOBBY' and l[3]==32)]}
    ad={('gf','LIVING'):(146,186,1.0),('gf','KITCHEN & DINING'):(376,318,.74),('gf','BEDROOM 1'):(121,421,.8),('gf','BEDROOM 2'):(344.5,59,.76),('gf','TOILET'):(388,205,.72),('gf','POWDER'):(402,272,.74),('gf','BASIN'):(315,272,.76),('ff','STORE'):(56,385,.85),('ff','POOJA'):(159,365,.66),('ff','MASTER TOILET'):(264,398,.68),('ff','BEDROOM 3'):(400,352,.78),('ff','BEDROOM 4'):(346.5,38,.72),('ff','TOILET'):(388,205,.72),('ff','LOBBY'):(206,321,.72)}
    for f in L:L[f]=[(l[0],l[1],*ad.get((f,l[0]),(l[2],l[3],l[4]*.85))) for l in L[f]]
    return dict(W=W,I=I,D=D,L=L,tint={'gf':[],'ff':[]},rail={'gf':[],'ff':[]})
def wall(O,f,n,d,a,b,q,*ops,t=T):O['W'][f].append([n,d,a,b,q,t,[list(o) for o in ops]])
def get(O,f,n):return next(w for w in O['W'][f] if w[0]==n)
def move(O,type_,x,y,**k):
    i=next(i for i in O['I'] if i['floor']=='gf' and i['room']=='living' and i['type']==type_);i.update(x=x,y=y,**k)
def lab(O,f,n,s,x,y,k=.95):O['L'][f].append((n,s,x,y,k))
def sz(w,h):return f'{ft(w)} x {ft(h)}'
def bed(f,x,y,rot,w=72,sides=(1,1),rug=True,rw=34):   # bed, bedsides and rug from the headboard centre
    a=math.radians(rot);c,s=math.cos(a),math.sin(a);R=lambda u,v:(x+u*c-v*s,y+u*s+v*c);o=[]
    if rug:o.append(it(f,'rug',*R(0,56),rot,w+rw,62))
    o.append(it(f,'bed',x,y,rot,w,78))
    for k,on in zip((-1,1),sides):
        if on:o.append(it(f,'bedside',*R(k*(w/2+10.2),9),rot,17.2,17.2,round=1))
    return o
def label(p,n,s,x,y,k,halo=1,rot=0):   # larger than on the first plans, so it still reads on A3
    c=p.c;K=P.K;c.saveState();c.translate(x,y);c.rotate(rot);f1,f2=5.5*k/K,4.7*k/K
    if P.COMP:z=.68 if n in('TOILET','BATH','DRESSING','WALK-IN CLOSET','LAUNDRY') or len(s)>22 else .82;f1*=z;f2*=z
    w=max(pdfmetrics.stringWidth(n,'PM',f1),pdfmetrics.stringWidth(s,'PR',f2))
    if halo is not None:c.setFillColorRGB(1,1,1);y0=-f2*1.08 if s else -f1*.3;c.roundRect(-w/2-1.6,y0-.5,w+3.2,(f1*.97 if s else f1*.86)-y0+.6,2,stroke=0,fill=1)
    c.setFillGray(.05);c.setFont('PM',f1);c.drawCentredString(0,f1*.16 if s else 0,n);c.setFont('PR',f2);c.drawCentredString(0,-f2*.84,s);c.restoreState()
P.COMP=False;P.DFS=4.1;P.FE=7
def inset(b,S,left):   # railing thickness, kept on the balcony side
    E=[]
    for (a,c),(d,e) in zip(b[:-1],b[1:]):l=math.hypot(d-a,e-c);u,v=(d-a)/l,(e-c)/l;E.append((-v,u) if left else (v,-u))
    o=[]
    for i,(x,y) in enumerate(b):
        m=E[0] if i==0 else E[-1] if i==len(b)-1 else (E[i-1][0]+E[i][0],E[i-1][1]+E[i][1]);o.append((x+m[0]*S,y+m[1]*S))
    return o
OPT=[];CT='Upper floor, four options side by side'
# ---------------------------------------------------------------- Option 1
O=base();O.update(id=1,name='One large bedroom, stairs unchanged',beds=5)
wall(O,'ff','Bed5 top','x',9,282,165,['D2',238,277]);wall(O,'ff','Storage left','y',165,243,57);wall(O,'ff','Storage top','x',57,229.5,238.5);wall(O,'ff','Storage right','y',165,243,225,['D3',186,216])
O['D']['ff']+=[(276.4,165,270,180,36.5),(225,187,180,90,27.8)]
get(O,'ff','Bed4 rear')[6]=[['D2',291,330]];get(O,'ff','Passage/toilet')[6]=[['D3',166,196]];O['D']['ff']=[l for l in O['D']['ff'] if not(abs(l[0]-344.2)<.1)]+[(342,167.4,0,90,27.8)]
O['I']+=bed('ff',118,165,180)+[it('ff','wardrobe',282,66,90,100,24),it('ff','vanity',196,9,0,46,17),it('ff','stool',196,36,0,15,15,round=1),it('ff','armchair',36,34,-45,31,30,round=1),it('ff','small',66,24,0,14,14,round=1),it('ff','plant',24,146,0,12,12,round=1,leaf=11),it('ff','shelf',140,238.5,180,150,16),it('ff','shelf',61.5,196,-90,46,14)]
O['tint']['ff']=[(9,9,282,165),(61.5,169.5,225,238.5),(342,162,441,222)]
lab(O,'ff','BEDROOM 5',sz(273,156),204,84,1.0);lab(O,'ff','STORAGE',sz(163.5,69),142,196,.85)
O['st']=dict(steps=25,riser=5,tr=[[(9,183+10*k),(57,183+10*k)] for k in range(7)]+[[(57+10*k,243),(57+10*k,291)] for k in range(18)],arrow=[(33,188),(33,267),(222,267)],txt=(110,267),dash=[],gfw=[(57,180,60,243),(57,240,229.5,243)])
O['notes']=['New bedroom 22\'-9" x 13\'-0" at the front, with two existing windows.','New storage room 13\'-8" x 5\'-9" beside the stairs.','Stairs stay exactly as they are now.','The upstairs toilet by bedroom 4 opens to the passage, so bedrooms 4 and 5 share it.'];OPT.append(O)
# ---------------------------------------------------------------- Option 2
O=base();O.update(id=2,name='Two new bedrooms side by side',beds=6)
get(O,'ff','Front')[6].insert(1,['w',204,276]);get(O,'ff','North')[6].append(['w',165,189])
wall(O,'ff','Beds top','x',9,282,150,['D2',124,163],['D2',236,275]);wall(O,'ff','Bed5/Bed6','y',9,150,166)
wall(O,'ff','Bath right','y',154.5,243,80,['D3',158,188]);wall(O,'ff','Bath top','x',9,61.5,221);wall(O,'ff','Bath niche','y',221,243,57);wall(O,'ff','Storage top','x',57,229.5,238.5);wall(O,'ff','Storage right','y',199.5,243,225)
O['D']['ff']+=[(162.4,150,270,180,36.5),(274.4,150,270,180,36.5),(80,159,180,90,27.8)]
O['cup']=(84.5,199.5,225,203)
O['I']+=bed('ff',166,60,90,60)+[it('ff','wardrobe',76,150,180,84,24),it('ff','vanity',52,9,0,46,17),it('ff','stool',52,36,0,15,15,round=1)]
O['I']+=bed('ff',170.5,46,-90,60,(1,0),rw=12)+[it('ff','wardrobe',202,150,180,58,24)]
O['I']+=[it('ff','wc',9.2,172,-90,16,27),it('ff','shower',27,221,180,36,34),it('ff','basin',70.7,238.5,180,18.5,16),it('gf','shelf',205,291,180,54,14)]
O['tint']['ff']=[(9,9,166,150),(170.5,9,282,150),(9,154.5,80,221),(61.5,221,80,238.5),(84.5,203,225,238.5),(9,225.5,57,291),(57,243,177,291)];O['tint']['gf']=[(9,203,57,291),(57,243,234,291)]
lab(O,'ff','BEDROOM 5',sz(157,141),50,84,.72);lab(O,'ff','BEDROOM 6',sz(111.5,141),232,104,.7);O['out']=('BATH',sz(71,66.5),-25,219,(-2,219),(66,206));lab(O,'ff','STORAGE',sz(140.5,35.5),155,219,.72);lab(O,'ff','PATH',"3'-9\" wide",165,176,.7)
O['aff']=[(172,267),(33,267),(33,236)]
O['st']=dict(steps=18,riser=7,tr=[[(9,203+10*k),(57,203+10*k)] for k in range(5)]+[[(57+10*k,243),(57+10*k,291)] for k in range(13)],arrow=[(33,208),(33,267),(172,267)],txt=(110,267),dash=[],gfw=[(57,200,60,243),(57,240,177,243)])
O['notes']=['Two new bedrooms at the front, both with windows. The path runs across the top of them.','Bedroom 6 gets a new window above the front door, like the one in your photo.','New shared bathroom, with one small new window on the left side of the house.','Shorter stairs: 18 steps of 7". Storage wall 11\'-8" long on the path.'];OPT.append(O)
# ---------------------------------------------------------------- Option 3
O=base();O.update(id=3,name='Bedroom suite with its own bathroom',beds=5)
wall(O,'ff','Bed5 top','x',64.5,282,147,['D2',170,209]);wall(O,'ff','Bed5/dressing','y',9,147,211.5,['open',22,58])
wall(O,'ff','Vestibule right','y',147,291,64.5);wall(O,'ff','Bath bottom','x',9,64.5,192.5,['D3',30,60])
wall(O,'ff','Storage left','y',193,243,117);wall(O,'ff','Storage bottom','x',117,234,193);wall(O,'ff','Storage top','x',117,191.5,238.5);wall(O,'ff','Storage ext','y',238.5,291,187);wall(O,'ff','Storage right','y',193,291,229.5,['D3',204,234])
O['D']['ff']+=[(208.4,147,270,180,36.5),(59,197,90,180,27.8),(229.5,205,180,90,27.8)]
O['I']+=bed('ff',115,147,180)+[it('ff','wardrobe',282,78,90,126,24),it('ff','armchair',36,34,-45,31,30,round=1),it('ff','small',66,24,0,14,14,round=1),it('ff','vanity',186,9,0,46,17),it('ff','stool',186,36,0,15,15,round=1),
 it('ff','shower',36.7,291,180,55.5,34),it('ff','wc',9.2,240,-90,16,27),it('ff','basin',9,213,-90,26,18),it('ff','shelf',165,238.5,180,84,14),it('ff','shelf',210.5,291,180,38,14)]
wall(O,'gf','Store bottom','x',9,121.5,188.5);wall(O,'gf','Store right','y',188.5,291,117,['D3',201,231]);wall(O,'gf','Stair side','x',121.5,227,238.5);O['D']['gf']+=[(117,202,180,90,27.8)]
O['I']+=[it('gf','shelf',48,193,0,74,14),it('gf','shelf',9,228,-90,38,14)];move(O,'console',76,188.4)
O['tint']['ff']=[(9,9,211.5,147),(9,147,64.5,192.5),(216,9,282,147),(9,197,64.5,291),(121.5,197.5,229.5,238.5),(191.5,238.5,229.5,291),(69,193,117,291),(117,243,187,291)];O['tint']['gf']=[(9,193,117,291),(121.5,243,227,291)]
O['L']['gf']=[l if l[0]!='LIVING' else ('LIVING',sz(273,179.5),182,210,1.0) for l in O['L']['gf']];lab(O,'gf','STORAGE',sz(108,98),64,262,.8)
lab(O,'ff','BEDROOM 5',sz(202.5,138),182,58,.85);lab(O,'ff','DRESSING',sz(66,138),236.5,110,.78);O['out']=('BATH',sz(55.5,94),-25,229,(-2,229),(42,229));lab(O,'ff','STORAGE',"9'-0\" x 3'-5\" + 3'-2\" x 4'-4\"",160.5,210.5,.73);lab(O,'ff','PATH',"3'-5\" wide",150,171,.7)
O['aff']=[(93,198),(93,267),(178,267)]
O['st']=dict(steps=18,riser=7,tr=[[(227-10*k,243),(227-10*k,291)] for k in range(12)]+[[(69,243-10*k),(117,243-10*k)] for k in range(6)],arrow=[(222,267),(93,267),(93,198)],txt=(170,267),dash=[],gfw=[],over=True)
O['notes']=['New bedroom with its own dressing room and bathroom. All windows stay where they are.','The bathroom takes the stair window, so the stairs need lights. Its pipes drop through the storage below.','Stairs turn round: they start by the kitchen passage. 18 steps of 7".','New storage on both floors: 9\'-0" x 8\'-2" downstairs, 45 sq ft upstairs.'];OPT.append(O)
# ---------------------------------------------------------------- Option 4
O=base();O.update(id=4,name='Large bedroom, plus the store as a sixth bedroom',beds=6)
wall(O,'ff','Bed5 top','x',9,210.5,196.5);wall(O,'ff','Bed5 right','y',9,201,206,['D2',152,191]);wall(O,'ff','Storage top','x',210.5,282,142,['D3',240,270])
O['D']['ff']+=[(206,190.4,180,270,36.5),(269,142,270,180,27.8)]
O['I']+=bed('ff',206,82,90)+[it('ff','wardrobe',84,196.5,180,146,24),it('ff','vanity',99,9,0,46,17),it('ff','stool',99,36,0,15,15,round=1),it('ff','armchair',36,34,-45,31,30,round=1),
 it('ff','shelf',210.5,72,-90,122,16),it('ff','shelf',254,9,0,54,14),it('ff','armchair',190,201,0,31,30,round=1),it('ff','small',215,212,0,14,14,round=1)]
O['I']=[i for i in O['I'] if not(i['floor']=='ff' and i['room'] in('store','mtoilet'))]
O['I']+=bed('ff',120,398,90,60,(1,0),False)+[it('ff','wardrobe',44,300,0,68,24)]
get(O,'ff','Rear')[6]=[['w',214,238],['w',277,301],['w',363,435]];get(O,'ff','Pooja front')[6]+=[['D3',201,231]];wall(O,'ff','Bath split','y',348,444,256)
O['D']['ff']+=[(202.4,348,90,0,27.8)]
O['I']+=[it('ff','shower',227,444,180,58,34),it('ff','wc',255.8,385,90,16,27),it('ff','basin',244.5,348,0,22,18),it('ff','shower',289.2,444,180,57.5,34),it('ff','wc',260.7,385,-90,16,27),it('ff','basin',272,348,0,22,18)]
O['tint']['ff']=[(9,9,206,196.5),(210.5,9,282,142),(171,201,282,291),(9,300,120,444),(198,348,256,444),(260.5,348,318,444),(9,201,171,291)];O['tint']['gf']=[(9,201,234,291)]
O['L']['ff']=[l for l in O['L']['ff'] if l[0] not in('STORE','MASTER TOILET')]
lab(O,'ff','BEDROOM 5',sz(197,187.5),72,140,.95);lab(O,'ff','STORAGE',sz(71.5,133),254.5,74,.84);lab(O,'ff','SITTING',sz(115,90),226,264,.72);lab(O,'ff','BEDROOM 6',sz(111,144),50,346,.72);lab(O,'ff','BATH',sz(58,96),227,401.5,.66);lab(O,'ff','BATH',sz(57.5,96),289.2,401.5,.66)
O['I']+=[it('gf','shelf',200,291,180,58,14)];move(O,'console',60,196.4)
O['st']=dict(steps=18,riser=7,tr=[[(107-10*k,201),(107-10*k,243)] for k in range(6)]+[[(57+10*k,249),(57+10*k,291)] for k in range(12)],arrow=[(102,222),(33,222),(33,270),(162,270)],txt=(112,270),dash=[],gfw=[(9,196.5,107,201),(57,243,167,249)])
O['rail']['ff']=[[(167,201),(167,249)]]
O['notes']=['New bedroom 16\'-5" x 15\'-8", close to square. The path and a small sitting area run past its door.','The old store becomes bedroom 6 and uses its own window. Storage moves beside bedroom 5.','The master toilet becomes two bathrooms: one for bedroom 3, one shared. Two small back windows replace one.','Compact U-shaped stairs: 18 steps of 7". They open up the back of the living room.'];OPT.append(O)

def draw(c,O,f,org,k):
    P.W=O['W'];P.K=k;P.ORG=dict(P.ORG);P.ORG[f]=org
    with P.Pl(c,f) as p:
        c.setFillColorRGB(*TINT)
        for a,b,x,y in O['tint'][f]:c.rect(a,b,x-a,y-b,stroke=0,fill=1)
        c.setStrokeGray(0);c.setFillGray(0)
        if f=='ff':
            for q in O.get('ter',[]):   # joined terrace: paving over the whole surface, then the railing
                c.saveState();h=c.beginPath()
                for ring in q['floor']:
                    h.moveTo(*ring[0]);[h.lineTo(*t) for t in ring[1:]];h.close()
                c.clipPath(h,stroke=0,fill=0);c.setStrokeGray(.74);p.lw(.07)
                for g in range(-48,540,24):p.line((g,-60),(g,510))
                for g in range(-72,520,24):p.line((-60,g),(540,g))
                c.restoreState();c.setStrokeGray(0);p.lw(.25);p.line(*q['rail']);p.lw(.12);p.line(*inset(q['rail'],3.4,q['left']))
            for n,b in enumerate(BAL):
              if n in O.get('bal',(0,1,2,3)):p.lw(.25);p.line(*b);p.lw(.12);p.line(*inset(b,3.4,n%2==1))
            if 0 in O.get('bal',(0,)):p.lw(.2);p.line((186,-48),(186,-58),(294,-58),(294,-48))
            p.lw(.16);p.rect(480,160,488,293,0,0)
        else:
            p.lw(.2);c.setFillGray(.8)
            for a in(192,270):p.rect(a,-58,a+18,0)
            c.setFillGray(1);p.lw(.14)
            for q in range(5):p.line((190,-58-12*q),(290,-58-12*q))
            p.line((190,-58),(190,-106));p.line((290,-58),(290,-106))
            for a in(170.5,290.5):p.rect(a,-84,a+19,-58);p.rect(a,-110,a+19,-84)
            p.rect(480,160,488,293);p.lw(.09)
            for q in range(16):p.line((481,162+8*q),(487,170+8*q));p.line((487,162+8*q),(481,170+8*q))
        # stairs
        s=O['st'];c.setFillGray(1);p.lw(.18);c.setStrokeGray(0)
        for n,q in enumerate(s['tr']):
            if f=='ff' and ((O.get('sid',O['id'])==3 and q[0][0]>188) or (O.get('sid',O['id'])==2 and q[1][1]<225 and q[1][0]<=57 and q[0][0]==9)):continue
            over=s.get('over') and f=='gf' and n>=8
            c.setDash([3.2,2.4]) if over else None;p.line(*q);c.setDash()
        if s.get('over') and f=='gf':p.lw(.2);p.line((158,243),(153,264),(158,267),(150,270),(147,291));c.setDash([3.2,2.4]);p.line((69,193),(69,291));p.line((69,243),(117,243));c.setDash()
        if f=='gf':
            for a,b,x,y in s['gfw']:c.setFillGray(1);p.lw(.2);p.rect(a,b,x,y)
        elif O.get('sid',O['id'])==4:p.lw(.2);p.rect(57,243,167,249)
        A=s['arrow'] if f=='gf' else O.get('aff') or s['arrow'][::-1];cut=s.get('over') and f=='gf';A=[(222,267),(172,267)] if cut else A;p.lw(.2);p.line(*A);c.setFillGray(0);p.circ(*A[0],1.5);(x0,y0),(x1,y1)=A[-2:];l=math.hypot(x1-x0,y1-y0);u,v=(x1-x0)/l,(y1-y0)/l;p.poly([(x1+u*3,y1+v*3),(x1-u*7-v*3.2,y1-v*7+u*3.2),(x1-u*7+v*3.2,y1-v*7-u*3.2)])
        t='UP' if f=='gf' else 'DOWN';tx,ty=(200,267) if cut else (145,267) if f=='ff' and O.get('sid',O['id'])==3 else s['txt'];fs=3.6/k;w=pdfmetrics.stringWidth(t,'PM',fs)+5;c.setFillGray(1);c.rect(tx-w/2,ty-4.6,w,9.2,stroke=0,fill=1);c.setFillGray(0);c.setFont('PM',fs);c.drawCentredString(tx,ty-fs*.35,t)
        for q in O['rail'][f]:p.lw(.22);p.line(*q);p.lw(.1);p.line(*[(x+3,y) for x,y in q])
        if f=='ff' and O.get('cup'):   # storage wall doors
            a,b,x,y=O['cup'];c.setFillGray(1);p.lw(.2);p.rect(a,b,x,y);n=8
            for q in range(1,n):p.line((a+(x-a)*q/n,b),(a+(x-a)*q/n,y))
            p.lw(.12);p.rect(a+2,b+20,x-2,239-1,0,0);[p.line((a+(x-a)*q/4,b+20),(a+(x-a)*q/4,238)) for q in range(1,4)]
        its=[i for i in O['I'] if i['floor']==f];c.setStrokeGray(0)
        for i in [i for i in its if i['type'] in('rug','shower')]+[i for i in its if i['type'] not in('rug','shower')]:symbol(p,i)
        if f=='gf':
            c.setFillGray(1);c.setStrokeGray(0);p.lw(.22);p.poly([(339.4,444),(471,444),(471,333),(440,333),(440,413),(339.4,413)]);p.lw(.11);p.rect(346,419,375,438,2,0);p.rect(348,421,373,436,2,0);p.circ(360.5,429,1.1,0);p.line((360.5,441),(360.5,432));p.rect(413,419,440,439,1,0)
            for x,y in((420,425),(433,425),(420,434),(433,434)):p.circ(x,y,3.4,0);p.circ(x,y,1.6,0)
            c.setDash([4,2.4]);p.lw(.1);p.rect(459,412.2,471,443.4,0,0);p.rect(341,433.5,365,444,0,0);c.setDash()
        for n,d,u0,u1,q,th,ops in O['W'][f]:
            def box(a,b,g,lw=.12):c.setFillGray(g);p.lw(lw);(p.rect(a,q,b,q+th) if d=='x' else p.rect(q,a,q+th,b))
            a=u0
            for o in sorted(ops,key=lambda o:o[1])+[['',u1,u1]]:
                if o[1]>a:box(a,o[1],0)
                a=o[2]
                if o[0]=='sl':   # sliding glass door: two panels that pass each other
                    box(o[1],o[2],1,.12);m=(o[1]+o[2])/2;c.setFillGray(1);p.lw(.16)
                    for u,v,z in((o[1],m+2,.2),(m-2,o[2],.55)):(p.rect(u,q+th*z,v,q+th*(z+.25)) if d=='x' else p.rect(q+th*z,u,q+th*(z+.25),v))
                if o[0]=='w':
                    box(o[1],o[2],1,.2);p.lw(.12)
                    for z in(.36,.64):p.line((o[1],q+th*z),(o[2],q+th*z)) if d=='x' else p.line((q+th*z,o[1]),(q+th*z,o[2]))
        c.setFillGray(1);c.setStrokeGray(0)
        def leaf(x,y,a,cl,w):p.lw(.22);c.saveState();c.translate(x,y);c.rotate(a);p.rect(0,-.8,w,.8);c.restoreState();p.lw(.1);cl=cl+360*round((a-cl)/360);p.arc(x,y,w,a,cl)
        for l in O['D'][f]:leaf(*l)
        if f=='gf':leaf(210.8,4.5,90,0,28.8);leaf(269.2,4.5,90,180,28.8);leaf(302,451,90,0,35)
        P.dims(p,f) if not P.COMP else None
        for l in O['L'][f]:label(p,*l[:5],halo=.96,rot=l[5] if len(l)>5 else 0)
        if f=='ff' and O.get('out'):
            n,z,x,y,a,b=O['out'];p.lw(.2);c.setStrokeGray(1);p.lw(.3);p.line((0,a[1]+(b[1]-a[1])*2/(b[0]+2)),(9,a[1]+(b[1]-a[1])*11/(b[0]+2)));c.setStrokeGray(0);p.lw(.2);p.line(a,(0,a[1]+(b[1]-a[1])*2/(b[0]+2)));p.line((9,a[1]+(b[1]-a[1])*11/(b[0]+2)),b);c.setFillGray(0);p.circ(*b,1.5);label(p,n,z,x,y,.76)
        if f=='gf':label(p,'DUCT','',463,226.5,.72,None,90)
def north(c,nx,ny,r=6.4):
    c.setStrokeGray(.1);c.setFillGray(0);c.setLineWidth(.35*MM);c.circle(nx*MM,ny*MM,r*MM,stroke=1,fill=0);q=c.beginPath();z=r/6.4;q.moveTo((nx-5.4*z)*MM,ny*MM);q.lineTo((nx+3.6*z)*MM,(ny+2.4*z)*MM);q.lineTo((nx+1.8*z)*MM,ny*MM);q.lineTo((nx+3.6*z)*MM,(ny-2.4*z)*MM);q.close();c.drawPath(q,fill=1,stroke=0);c.setFont('PM',4.2*MM);c.drawCentredString((nx-r-4)*MM,(ny-1.5)*MM,'N')
def scale(c,x0,y0,s):
    c.setStrokeGray(0);c.setLineWidth(.2*MM)
    for q in range(4):c.setFillGray(0 if q%2==0 else 1);c.rect((x0+q*4*s)*MM,y0*MM,4*s*MM,2.2*MM,stroke=1,fill=1)
    c.setFillGray(0);c.setFont('PR',3.4*MM)
    for q in range(5):c.drawCentredString((x0+q*4*s)*MM,(y0-4.6)*MM,f"{q*4}'")
def wrap(t,font,size,w):
    out=[''];
    for q in t.split():
        n=(out[-1]+' '+q).strip()
        if pdfmetrics.stringWidth(n,font,size)>w:out.append(q)
        else:out[-1]=n
    return out
def notes(c,L,x,y,w,fs,gap=1.42):
    for n in L:
        c.setFillGray(.1);c.circle((x+1)*MM,(y+fs*.34)*MM,.55*MM*fs/4,stroke=0,fill=1);c.setFont('PR',fs*MM)
        for t in wrap(n,'PR',fs*MM,(w-5)*MM):c.drawString((x+4.6)*MM,y*MM,t);y-=fs*gap
        y-=fs*.42
    return y
def swatch(c,x,y,fs):c.setFillColorRGB(*TINT);c.setStrokeGray(.4);c.setLineWidth(.15*MM);c.rect(x*MM,(y-.6)*MM,fs*1.7*MM,fs*MM,stroke=1,fill=1);c.setFillGray(.1);c.setFont('PR',fs*MM);c.drawString((x+fs*2.2)*MM,y*MM,'New or changed')
def page(c,O):
    k=25.4/40;c.setFillGray(1);c.rect(0,0,841*MM,594*MM,stroke=0,fill=1)
    draw(c,O,'gf',(66,174),k);draw(c,O,'ff',(452,174),k)
    c.setFillGray(0);c.setFont('PM',12*MM);c.drawString(40*MM,558*MM,f"Option {O['id']}");x=40+pdfmetrics.stringWidth(f"Option {O['id']}",'PM',12*MM)/MM+8;c.setFont('PR',12*MM);c.drawString(x*MM,558*MM,O['name'])
    
    for f,xx,t,u in(('gf',66,'GROUND FLOOR','2 bedrooms'),('ff',452-48*k,'FIRST FLOOR',f"{O['beds']-2} bedrooms")):
        yy=174+(453+(48 if f=='ff' else 0)+34)*k;c.setFont('PM',6.6*MM);c.drawString(xx*MM,yy*MM,t);w=pdfmetrics.stringWidth(t,'PM',6.6*MM)/MM;c.setFont('PR',5*MM);c.drawString((xx+w+5)*MM,yy*MM,u)
    notes(c,O['notes'],440,104,350,5.4);c.setStrokeGray(.2);c.setLineWidth(.2*MM);c.line(40*MM,40*MM,801*MM,40*MM)
    c.setFillGray(0);c.setFont('PM',5.4*MM);c.drawString(40*MM,28*MM,'Two-storey bungalow, layout options');c.setFont('PR',4.2*MM);c.drawString(40*MM,20.5*MM,'Scale 1:40 on A1, or 1:80 on A3. For choosing a layout, not for construction.')
    swatch(c,330,24.5,4.4);scale(c,560,26,12*k);north(c,790,26)
def compare(c):
    k=25.4/59;P.COMP=True;c.setFillGray(0);c.setFont('PM',12*MM);c.drawString(40*MM,562*MM,CT)
    for O,(cx,cy) in zip(OPT,((61,331),(446,331),(61,73),(446,73))):
        draw(c,O,'ff',(cx,cy),k);x=cx+528*k+13;y=cy+(501*k)-6;c.setFillGray(0);c.setFont('PM',9*MM);c.drawString(x*MM,y*MM,f"Option {O['id']}");y-=10.5;c.setFont('PM',5.4*MM)
        for t in wrap(O['name'],'PM',5.4*MM,112*MM):c.drawString(x*MM,y*MM,t);y-=7.2
        y-=3;notes(c,[f"{O['beds']} bedrooms in total: 2 down, {O['beds']-2} up."]+O['notes'],x,y,113,4.9)
    P.COMP=False;c.setStrokeGray(.2);c.setLineWidth(.2*MM);c.line(40*MM,36*MM,801*MM,36*MM);c.setFillGray(0);c.setFont('PR',4.4*MM);c.drawString(40*MM,22*MM,'Two-storey bungalow. For comparing the options. Each option has its own sheet at 1:40 with sizes.');swatch(c,500,22,4.4);north(c,790,22)
def main():
    def new(path,t):c=canvas.Canvas(path,pagesize=(841*MM,594*MM),initialFontName='PR');c.setTitle(t);return c
    D='deliver/options/'
    c=new(D+'0_Compare_All_Four.pdf','Compare all four options');compare(c);c.save()
    for O in OPT:c=new(D+f"Option_{O['id']}.pdf",f"Option {O['id']}: {O['name']}");page(c,O);c.save()
    c=new(D+'All_Options.pdf','Floor plan options')
    compare(c);c.showPage()
    for O in OPT:page(c,O);c.showPage()
    c.save()
if __name__=='__main__':main()
