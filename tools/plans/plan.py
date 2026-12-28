# Draws both floors to scale from the same model data. mode 'line' = black linework, 'color' = labels over the rendered top view
import json,math,sys
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
G='/usr/share/fonts/truetype/google-fonts/'
for n in('Regular','Medium','Light'):pdfmetrics.registerFont(TTFont('P'+n[0],G+f'Poppins-{n}.ttf'))
import os;J=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.json')));W=J['walls'];MM=72/25.4;PW,PH=841,594;K=25.4/40   # A1 landscape, 1:40: one plan inch = .635 mm
ORG={'gf':(68,170),'ff':(451,170)}
ft=lambda i:f"{int(round(i)//12)}'-{int(round(i))%12}\""
class Pl:
    def __init__(s,c,f):s.c=c;s.f=f;s.ox,s.oy=ORG[f]
    def __enter__(s):
        c=s.c;c.saveState();c.translate(s.ox*MM,s.oy*MM);c.scale(K*MM,K*MM);c.setLineJoin(1);c.setLineCap(1);return s
    def __exit__(s,*a):s.c.restoreState()
    def lw(s,w):s.c.setLineWidth(w/K)            # line weight in mm
    def line(s,*p):
        q=s.c.beginPath();q.moveTo(*p[0]);[q.lineTo(*x) for x in p[1:]];s.c.drawPath(q,stroke=1,fill=0)
    def poly(s,p,fill=1,stroke=1):
        q=s.c.beginPath();q.moveTo(*p[0]);[q.lineTo(*x) for x in p[1:]];q.close();s.c.drawPath(q,stroke=stroke,fill=fill)
    def rect(s,x0,y0,x1,y1,r=0,fill=1):
        (s.c.roundRect(x0,y0,x1-x0,y1-y0,min(r,(x1-x0)/2.02,(y1-y0)/2.02),stroke=1,fill=fill) if r else s.c.rect(x0,y0,x1-x0,y1-y0,stroke=1,fill=fill))
    def circ(s,x,y,r,fill=1):s.c.circle(x,y,r,stroke=1,fill=fill)
    def ell(s,x,y,a,b,fill=1):s.c.ellipse(x-a,y-b,x+a,y+b,stroke=1,fill=fill)
    def arc(s,x,y,r,a0,a1):
        n=max(8,int(abs(a1-a0)/4));s.line(*[(x+r*math.cos(math.radians(a0+(a1-a0)*i/n)),y+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)])
def symbol(p,i):
    t,w,d=i['type'],i['w'],i['d'];c=p.c;h=w/2;c.saveState();c.translate(i['x'],i['y']);c.rotate(i['rot']);c.setFillGray(1);c.setStrokeGray(0);p.lw(.22);thin=lambda:p.lw(.11)
    if t=='rug':
        p.lw(.14);c.setStrokeGray(.35);p.rect(-h,-d/2,h,d/2);p.lw(.08);p.rect(-h+3,-d/2+3,h-3,d/2-3,0,0)
        q=c.beginPath();q.rect(-h+3,-d/2+3,w-6,d-6);c.saveState();c.clipPath(q,stroke=0,fill=0);c.setStrokeGray(.72);p.lw(.06)
        for k in range(-20,21):p.line((k*9-60,-60),(k*9+60,60));p.line((k*9-60,60),(k*9+60,-60))
        c.restoreState()
    elif t=='sofa':
        n=i.get('n',3);p.rect(-h,0,h,d,3);thin();p.line((-h+6.5,8.5),(h-6.5,8.5));p.line((-h+6.5,8.5),(-h+6.5,d-.5));p.line((h-6.5,8.5),(h-6.5,d-.5));s=(w-13)/n
        for k in range(n):p.rect(-h+6.5+k*s+.5,9,-h+6.5+(k+1)*s-.5,d-1,2.2,0);p.rect(-h+6.5+k*s+1.2,3.2,-h+6.5+(k+1)*s-1.2,9,1.6,0)
        for k in(-1,1):
            c.saveState();c.translate(k*(h-13.5),12);c.rotate(k*14);p.rect(-6,-2.6,6,2.6,1.6);c.restoreState()
    elif t=='bed':
        p.rect(-h-1.5,0,h+1.5,4,1);p.rect(-h,4,h,d,2.5);thin()
        for k in(-1,1):p.rect(k*17.5-14,7,k*17.5+14,22,4);p.rect(k*14-8.5,17,k*14+8.5,26,3)
        p.line((-h,29),(h,29));p.line((-h,35),(h,35));p.line((-h,d-26),(h,d-26));p.line((-h,d-12),(h,d-12));p.line((-h+3,35),(-h+3,d-26));p.line((h-3,35),(h-3,d-26))
    elif t=='bedside':p.circ(0,0,h);thin();p.circ(0,0,4.6,0);p.circ(0,0,1.2,0)
    elif t=='wardrobe':
        p.rect(-h,0,h,d);thin();p.line((-h,d-1.6),(h,d-1.6));p.line((-h+1,d/2),(h-1,d/2));k=-h+4
        while k<h-3:p.line((k-1.1,4.5),(k+1.1,d-5));k+=4.6
        for q in range(1,4):p.line((-h+q*w/4,d-1.6),(-h+q*w/4,d))
    elif t=='bench':p.rect(-h,0,h,d,3);thin();p.rect(-h+2,2,h-2,d-2,2,0)
    elif t=='dining':
        p.rect(-h,-d/2,h,d/2,2.5);thin()
        for x,y in((-16.4,0),(16.4,0),(0,-13.6),(0,13.6)):p.circ(x,y,5.2,0);p.circ(x,y,3.4,0)
        p.circ(0,0,2.6,0)
    elif t=='chair':p.rect(-h+.5,2.5,h-.5,d,4);p.rect(-h,0,h,3.6,1.7);thin();p.rect(-h+2.5,5.5,h-2.5,d-2,3,0)
    elif t=='coffee':p.rect(-h,-d/2,h,d/2,1.2);thin();p.rect(-h+1.4,-d/2+1.4,h-1.4,d/2-1.4,.8,0);p.rect(-5,-4,4,3,0,0);p.rect(-4,-3,3.4,2.2,0,0)
    elif t=='pouf':
        p.circ(0,0,h);thin()
        p.circ(0,0,h-2.4,0)
        for k in range(12):a=k*math.pi/6;p.line((h*.36*math.cos(a),h*.36*math.sin(a)),((h-2.4)*math.cos(a),(h-2.4)*math.sin(a)))
        for k in range(6):a=k*math.pi/3;p.circ(h*.36*math.cos(a),h*.36*math.sin(a),.5,0)
        p.circ(0,0,.5,0)
    elif t=='console':p.rect(-h,0,h,d,.8);thin();p.rect(-22,-.2,22,1.8);p.circ(-h+6,d/2,2.1,0)
    elif t=='bust':p.rect(-h,-h,h,h);thin();p.circ(0,0,5.4,0);p.ell(0,.5,3,3.8,0)
    elif t=='mirror':c.setFillGray(.0);p.rect(-h,0,h,1.6)
    elif t=='plant':
        r=i.get('leaf',8);p.lw(.12)
        for k in range(16):
            a=k*math.pi/8+.2;q=r*(1 if k%2 else .74);x,y=q*math.cos(a),q*math.sin(a);u,v=-math.sin(a)*r*.13,math.cos(a)*r*.13;m=c.beginPath();m.moveTo(0,0);m.curveTo(x*.4+u,y*.4+v,x*.8+u,y*.8+v,x,y);m.curveTo(x*.8-u,y*.8-v,x*.4-u,y*.4-v,0,0);c.drawPath(m,stroke=1,fill=1)
        p.circ(0,0,r*.12)
    elif t=='fridge':p.rect(-h,0,h,d);thin();p.line((-h,d-2),(h,d-2));p.line((0,d-2),(0,d));p.line((-h,0),(h,d-2));p.line((-h,d-2),(h,0))
    elif t=='island':p.rect(-h,0,h,d,.8);thin();p.rect(-h+1.2,1.2,h-1.2,d-1.2,.4,0);p.circ(-12,15,4.4,0);p.circ(14,16,2.4,0)
    elif t=='basin':p.rect(-h,0,h,d,.5);thin();p.ell(0,d*.54,min(9.5,h-3),d*.33,0);p.ell(0,d*.54,min(7.6,h-5),d*.24,0);p.line((0,1.2),(0,d*.42));p.circ(0,d*.54,.6,0)
    elif t=='wc':p.rect(-8,0,8,7.5,1.2);p.ell(0,17,7,9.8);thin();p.ell(0,17.4,5,7.4,0);p.circ(0,3.6,1,0)
    elif t=='shower':
        p.rect(-h,0,h,d);thin();x=0;y=d*.55
        for q in((-h,0),(h,0),(h,d),(-h,d)):p.line((x,y),q)
        p.circ(x,y,2.2);p.circ(0,d-13,4.6)
        for k in range(8):p.circ(2.8*math.cos(k*.785),d-13+2.8*math.sin(k*.785),.35,0)
    elif t=='screen':c.setFillGray(0);p.rect(0,-.6,w,.6)
    elif t=='tub':p.rect(-h,0,h,d);thin();p.rect(-h+3,3.4,h-3,d-3.4,8,0);p.rect(-h+4.6,7,h-4.6,d-6,7,0);p.circ(0,12,1.2,0);p.line((-h+.2,d*.5),(-h+4,d*.5))
    elif t in('stool','small'):p.circ(0,0,h);thin();p.circ(0,0,h-1.6,0)
    elif t=='armchair':
        p.ell(0,14,15.5,14.4);thin();p.arc(0,17,10.6,150,390)if 0 else p.ell(0,18,10.8,9.6,0);p.line((-10.4,20.6),(-13,20.5));p.line((10.4,20.6),(13,20.5))
    elif t=='shelf':
        p.rect(-h,0,h,d);thin();n=max(2,round(w/22))
        for k in range(1,n):p.line((-h+k*w/n,0),(-h+k*w/n,d))
        p.line((-h,d-1.2),(h,d-1.2));c.setDash(3,2);p.line((-h,0),(h,d));c.setDash()
    elif t=='mandir':p.rect(-h,0,h,d);thin();p.rect(-h+3,2,h-3,d-4,0,0);p.arc(0,3,9,0,180);p.circ(0,7,2.2,0);p.circ(-14,d-7,1.5,0);p.circ(14,d-7,1.5,0)
    elif t=='vanity':p.rect(-h,0,h,d,.6);thin();c.setFillGray(0);p.rect(-10,-.1,10,1.1);c.setFillGray(1);p.circ(h-8,8,2.2,0);p.circ(-h+9,9,1.3,0)
    else:p.rect(-h,0,h,d)
    c.restoreState()
LAB={'gf':[('LIVING',"23'-6\" x 22'-9\"",146,186,1.12),('KITCHEN & DINING',"22'-9\" x 12'-0\"",394,318,.9),('BEDROOM 1',"15'-0\" x 12'-0\"",125,421,.95),('BEDROOM 2',"15'-0\" x 12'-0\"",345,59,.95),('TOILET',"8'-3\" x 5'-0\"",386,207,.72),('POWDER',"7'-9\" x 5'-0\"",404,272.5,.72),('BASIN',"4'-0\" wide",315,272,.72),('ENTRY','',240,27,.75)],
'ff':[('OPEN TO LIVING BELOW',"14'-9\" x 15'-6\"",145.5,152,1.0),('STORE',"9'-3\" x 12'-0\"",60,385,.95),('POOJA',"5'-0\" x 8'-0\"",159,365,.78),('MASTER TOILET',"10'-0\" x 8'-0\"",264,397,.82),('BEDROOM 3',"15'-0\" x 9'-0\" + 12'-0\" x 8'-9\"",402,354,.95),('BEDROOM 4',"15'-0\" x 12'-0\"",347,38,.9),('TOILET',"8'-3\" x 5'-0\"",386,207,.72),('LOBBY',"4'-0\" wide",150,32,.85),('LOBBY',"4'-0\" wide",206,322,.8),('BALCONY',"4'-0\" wide",75,-25,.8),('BALCONY',"4'-0\" wide",364,-25,.8),('BALCONY',"4'-0\" wide",75,478,.8),('BALCONY',"4'-0\" wide",396,478,.8)]}
BAL=[[(198,0),(198,-48),(-48,-48),(-48,162),(0,162)],[(282,0),(282,-48),(528,-48),(528,162),(480,162)],[(0,291),(-48,291),(-48,501),(198,501),(198,453)],[(480,291),(528,291),(528,501),(282,501),(282,453)]]
VOID=[(57,57),(234,57),(234,243),(227,243),(227,291),(9,291),(9,183),(57,183)]
def label(p,n,s,x,y,k,halo,rot=0):
    c=p.c;c.saveState();c.translate(x,y);c.rotate(rot);f1,f2=4.5*k/K,3.7*k/K;w1=pdfmetrics.stringWidth(n,'PM',f1);w2=pdfmetrics.stringWidth(s,'PR',f2);w=max(w1,w2)
    if halo is not None:
        c.setFillColorRGB(1,1,1,alpha=halo);y0=-f2*1.05 if s else -f1*.28;c.roundRect(-w/2-2.2,y0-.6,w+4.4,(f1*.95 if s else f1*.85)-y0+.8,2.4,stroke=0,fill=1)
    c.setFillColorRGB(.1,.07,.05,alpha=1);c.setFont('PM',f1);c.drawCentredString(0,f1*.16 if s else 0,n);c.setFont('PR',f2);c.drawCentredString(0,-f2*.82,s);c.restoreState()
def openings(f,name):return next(w for w in W[f] if w[0]==name)
DFS=3.2;FE=0
def dims(p,f):
    c=p.c;c.setLineCap(0);p.lw(.1);c.setStrokeGray(.25);c.setFillGray(.1);fs=DFS/K;b=48 if f=='ff' else 0
    def chain(pts,ax,pos,ref,sg):
        for a in pts:
            q=(a,pos) if ax=='x' else (pos,a);r=(a,ref) if ax=='x' else (ref,a);d=(0,sg) if ax=='x' else (sg,0);p.lw(.07);p.line((r[0]+d[0]*3,r[1]+d[1]*3),(q[0]+d[0]*3,q[1]+d[1]*3));p.lw(.2);p.line((q[0]-1.8,q[1]-1.8),(q[0]+1.8,q[1]+1.8))
        p.lw(.1);p.line((pts[0],pos),(pts[-1],pos)) if ax=='x' else p.line((pos,pts[0]),(pos,pts[-1]))
        for a,e in zip(pts[:-1],pts[1:]):
            t=ft(e-a);m=(a+e)/2;tw=pdfmetrics.stringWidth(t,'PR',fs);c.setFont('PR',fs)
            c.saveState();c.translate(*((m,pos+1.6) if ax=='x' else (pos-1.6,m)));c.rotate(0 if ax=='x' else 90);
            if tw>e-a-3:c.scale((e-a-3)/tw,(e-a-3)/tw)
            c.drawCentredString(0,0,t);c.restoreState()
    X=lambda n:sorted(set([0,480]+sum([[o[1],o[2]] for o in openings(f,n)[6]],[])));Y=lambda ns:sorted(set([0,453]+sum([[o[1],o[2]] for n in ns for o in openings(f,n)[6]],[])))
    o1,o2=b+17,b+33;e=106 if f=='gf' else FE   # leave room for the entry step
    chain(X('Front'),'x',-o1-e,-b,-1);chain(X('Rear'),'x',453+o1-3,453+b,1);chain(Y(['North']),'y',-o1+3,-b,-1);chain(Y(['South B']),'y',480+o1,480+b,1)
    if f=='ff':chain([-48,0,480,528],'x',-o2-e,-b,-1);chain([-48,0,453,501],'y',-o2+3,-b,-1)
    else:chain([0,480],'x',-o2-e,0,-1);chain([0,453],'y',-o2+3,0,-1)
def floor(c,f,color):
    with Pl(c,f) as p:
        c.setStrokeGray(0);c.setFillGray(0)
        if not color:
            R=J['rooms']
            if f=='ff':
                for b in BAL:
                    p.lw(.25);p.line(*b);cx=sum(q[0] for q in b)/5
                    ins=[]
                    p.lw(.1);S=3.2
                    # inner line of the railing
                    a=b[0][0];o=b[2][0];y1=b[1][1];y2=b[3][1];sx=1 if o<a else -1;sy=1 if y1<0 else -1;p.line((a-sx*S,b[0][1]),(a-sx*S,y1+sy*S),(o+sx*S,y1+sy*S),(o+sx*S,y2-sy*S),(b[4][0],y2-sy*S))
            else:
                p.lw(.2);c.setFillGray(.8)
                for a in(192,270):p.rect(a,-58,a+18,0)
                c.setFillGray(1);p.lw(.14)
                for k in range(5):p.line((190,-58-12*k),(290,-58-12*k))
                p.line((190,-58),(190,-106));p.line((290,-58),(290,-106))
                for a in(170.5,290.5):p.rect(a,-84,a+19,-58);p.rect(a,-110,a+19,-84)
                p.rect(480,160,488,293);p.lw(.09)
                for k in range(16):p.line((481,162+8*k),(487,170+8*k));p.line((487,162+8*k),(481,170+8*k))
                c.setFillGray(0)
            if f=='ff':p.lw(.2);p.line((186,-48),(186,-58),(294,-58),(294,-48));p.lw(.16);p.rect(480,160,488,293,0,0)
            # stairs
            p.lw(.16)
            for k in range(7):p.line((9,183+10*k),(57,183+10*k))
            for k in range(18):p.line((57+10*k,243),(57+10*k,291))
            p.lw(.22);p.line((57,180),(57,243),(227 if f=='gf' else 234,243));p.lw(.1);p.line((60,180),(60,240),(229,240)) if f=='gf' else None
            if f=='gf':p.lw(.22);p.line((60,180),(60,240),(229,240),(229,291));p.line((57,180),(60,180))
            p.lw(.16);p.line((33,190),(33,267),(216,267))
            if f=='gf':p.poly([(222,267),(212,270),(212,264)]);p.circ(33,188,1.4)
            else:p.poly([(33,185),(30,195),(36,195)]);p.circ(218,267,1.4)
            c.setFillGray(1);c.rect(98,262,15 if f=='gf' else 26,10,stroke=0,fill=1);c.setFillGray(0);c.setFont('PM',3.2/K);c.drawCentredString(105.5 if f=='gf' else 110.5,265.2,'UP' if f=='gf' else 'DOWN')
            if f=='ff':
                p.lw(.25);p.line((9,183),(57,183),(57,57),(234,57),(234,243),(227,243));p.lw(.1);p.line((9,180),(53.6,180),(53.6,53.6),(237.4,53.6),(237.4,246.4),(227,246.4))
                p.lw(.09);c.setDash([5,3]);p.line((57,57),(234,243));p.line((57,243),(234,57));c.setDash()
            # furniture from the model
            its=[i for i in J['items'] if i['floor']==f]
            for i in [i for i in its if i['type'] in('rug','shower')]+[i for i in its if i['type'] not in('rug','shower')]:symbol(p,i)
            if f=='gf':   # counters, sink, hob
                c.setFillGray(1);c.setStrokeGray(0);p.lw(.22);p.poly([(339.4,444),(471,444),(471,333),(440,333),(440,413),(339.4,413)]);p.lw(.11);p.rect(346,419,375,438,2,0);p.rect(348,421,373,436,2,0);p.circ(360.5,429,1.1,0);p.line((360.5,441),(360.5,432));p.rect(413,419,440,439,1,0)
                for x,y in((420,425),(433,425),(420,434),(433,434)):p.circ(x,y,3.4,0);p.circ(x,y,1.6,0)
                c.setDash([4,2.4]);p.lw(.1);p.rect(459,412.2,471,443.4,0,0);p.rect(341,433.5,365,444,0,0);c.setDash()
        else:   # fine lines over the rendered picture: treads, stair arrow, door swings, opening
            c.setStrokeColorRGB(.1,.06,.035);p.lw(.34)
            for k in range(7):p.line((9,183+10*k),(56,183+10*k))
            for k in range(18):p.line((57+10*k,243),(57+10*k,291))
            c.setLineWidth(0);c.setFillColorRGB(.87,.85,.81)
            c.rect(450,162 if f=='gf' else 171,24,129 if f=='gf' else 51,stroke=0,fill=1) if f=='gf' else c.rect(450,162,24,60,stroke=0,fill=1)
            if f=='gf':
                c.setFillColorRGB(.365,.325,.29)
                for a_ in(192,270):c.rect(a_,-58,18,58,stroke=0,fill=1)
                c.setStrokeColorRGB(.38,.32,.27);p.lw(.25)
                for k in range(5):p.line((190,-58-12*k),(290,-58-12*k))
            c.setStrokeColorRGB(.62,.57,.52);p.lw(.2)
            for i in J['items']:
                if i['floor']==f and i['type']=='basin':c.saveState();c.translate(i['x'],i['y']);c.rotate(i['rot']);c.ellipse(-min(10,i['w']/2-3),i['d']*.24,min(10,i['w']/2-3),i['d']*.86,stroke=1,fill=0);p.rect(-i['w']/2,0,i['w']/2,i['d'],0,0);c.restoreState()
            c.setStrokeGray(1);c.setFillGray(1);p.lw(.3);p.line((33,190),(33,267),(216,267))
            if f=='gf':p.poly([(222,267),(212,270.5),(212,263.5)]);p.circ(33,188,1.6)
            else:p.poly([(33,185),(29.5,195),(36.5,195)]);p.circ(218,267,1.6)
            c.setFillColorRGB(.36,.25,.17);c.setStrokeColorRGB(.36,.25,.17);c.rect(97,261.5,17 if f=='gf' else 28,11,stroke=0,fill=1);c.setFillGray(1);c.setFont('PM',3.2/K);c.drawCentredString(105.5 if f=='gf' else 111,265.2,'UP' if f=='gf' else 'DOWN')
            if f=='ff':c.setStrokeColorRGB(.3,.22,.16);p.lw(.14);c.setDash([5,3]);p.line((57,57),(234,243));p.line((57,243),(234,57));c.setDash()
            c.setStrokeGray(0);c.setFillGray(0)
        # walls, windows
        for n,d,u0,u1,q,th,ops in W[f]:
            def box(a,b,fill,g=0,lw=.12):
                c.setFillGray(g);p.lw(lw);(p.rect(a,q,b,q+th) if d=='x' else p.rect(q,a,q+th,b))
            a=u0
            for o in sorted(ops,key=lambda o:o[1])+[['',u1,u1]]:
                if o[1]>a and not color:box(a,o[1],1)
                a=o[2]
                if o[0]=='w' and not color:
                    box(o[1],o[2],1,1,.2);p.lw(.12)
                    for k in(.36,.64):p.line((o[1],q+th*k),(o[2],q+th*k)) if d=='x' else p.line((q+th*k,o[1]),(q+th*k,o[2]))
        if True:
            c.setFillGray(1);c.setStrokeGray(0 if not color else .97)
            def leaf(x,y,a,w,cl):
                p.lw(.22);c.saveState();c.translate(x,y);c.rotate(a);p.rect(0,-.8,w,.8);c.restoreState();p.lw(.1 if not color else .24);cl=cl+360*round((a-cl)/360);p.arc(x,y,w,a,cl)
            for F,x,y,a,w in J['leaves']:
                if F!=f:continue
                best=None
                for n,d,u0,u1,q,th,ops in W[f]:
                    for o in ops:
                        if o[0] not in('D2','D3'):continue
                        for e,s in((o[1],1),(o[2],-1)):
                            hx,hy=(e,q+th/2) if d=='x' else (q+th/2,e);D=math.hypot(hx-x,hy-y)
                            if best is None or D<best[0]:best=(D,(0 if s>0 else 180) if d=='x' else (90 if s>0 else 270))
                leaf(x,y,a,w,best[1])
            if f=='gf':leaf(210.8,4.5,90,28.8,0);leaf(269.2,4.5,90,28.8,180);leaf(302,451,90,35,0) if not color else None;c.setStrokeGray(0)
        dims(p,f)
        for l in LAB[f]:label(p,*l,halo=.96 if not color else .86)
        if f=='gf':label(p,'DUCT','',463,226.5,.62,None if not color else .7,90)
        c.setFillGray(0);c.setFont('PM',6.6/K);b=48 if f=='ff' else 0
        c.drawString(-b,453+b+36,{'gf':'GROUND FLOOR','ff':'FIRST FLOOR'}[f]);c.setFont('PR',4.0/K);x=pdfmetrics.stringWidth({'gf':'GROUND FLOOR','ff':'FIRST FLOOR'}[f],'PM',6.6/K);c.drawString(-b+x+10,453+b+36,{'gf':"40'-0\" x 37'-9\"",'ff':"40'-0\" x 37'-9\", 48'-0\" x 45'-9\" with balconies"}[f])
def sheet(path,color=None):
    c=canvas.Canvas(path,pagesize=(PW*MM,PH*MM));c.setTitle('Furnished floor plan' if not color else 'Colored floor plan')
    if color:
        for f,(im,b) in color.items():   # b = plan-inch box of the picture
            ox,oy=ORG[f];c.drawImage(im,(ox+b[0]*K)*MM,(oy+b[1]*K)*MM,(b[2]-b[0])*K*MM,(b[3]-b[1])*K*MM)
    for f in('ff','gf'):floor(c,f,bool(color))
    c.setStrokeGray(.2);c.setLineWidth(.2*MM);y=42;c.line(40*MM,y*MM,801*MM,y*MM);c.setFillGray(0);c.setFont('PM',6.4*MM);c.drawString(40*MM,29*MM,'Furnished floor plan' if not color else 'Colored floor plan');c.setFont('PR',3.8*MM);c.drawString(40*MM,22*MM,'Two-storey bungalow. Scale 1:40 on A1 paper. Sizes are in feet and inches.')
    x0,y0=560,27;s=12*K   # scale bar in feet
    for k in range(4):c.setFillGray(0 if k%2==0 else 1);c.rect((x0+k*4*s)*MM,y0*MM,4*s*MM,1.8*MM,stroke=1,fill=1)
    c.setFillGray(0);c.setFont('PR',2.6*MM)
    for k in range(5):c.drawCentredString((x0+k*4*s)*MM,(y0-3.6)*MM,f"{k*4}'")
    nx,ny=790,27;c.setLineWidth(.35*MM);c.circle(nx*MM,ny*MM,6.4*MM,stroke=1,fill=0);q=c.beginPath();q.moveTo((nx-5.4)*MM,ny*MM);q.lineTo((nx+3.6)*MM,(ny+2.4)*MM);q.lineTo((nx+1.8)*MM,ny*MM);q.lineTo((nx+3.6)*MM,(ny-2.4)*MM);q.close();c.drawPath(q,fill=1,stroke=0);c.setFont('PM',3.4*MM);c.drawCentredString((nx-10)*MM,(ny-1.2)*MM,'N');c.save()
if __name__=='__main__':
    sheet('deliver/1_Furnished_Plan.pdf')
    import os
    if os.path.exists('out/top_ff.png'):sheet('deliver/2_Colored_Plan.pdf',{'gf':('out/top_gf.jpg',(-14,-116,494,468)),'ff':('out/top_ff.jpg',(-60,-72,540,513))})
