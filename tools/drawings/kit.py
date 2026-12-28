"""The drawing kit: sheet frame, title block, text, size lines, grid, tags, levels. All positions in millimetres on an A1 sheet."""
import sys,os,json,math
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));sys.path.insert(0,ROOT+'/tools/plans')
MM=72/25.4;W,H=841,594;L,R,B,T=20,831,10,584;SX=725   # frame, and where the title strip starts
INK=(.10,.10,.11);MID=(.38,.39,.41);SOFT=(.60,.61,.63);HAIR=(.78,.79,.80);RED=(.70,.27,.15);BLUE=(.13,.38,.62)
for n,f in(('R','Regular'),('M','Medium'),('B','SemiBold')):pdfmetrics.registerFont(TTFont(n,f'{HERE}/fonts/Inter-{f}.ttf'))
def plan_fonts():   # the furniture symbols use these names
    for n,f in(('PR','Regular'),('PM','Medium'),('PL','Regular')):pdfmetrics.registerFont(TTFont(n,f'{HERE}/fonts/Inter-{f}.ttf'))
class Canvas(canvas.Canvas):   # soft: furniture and fixtures in grey, so the walls stand out
    soft=0
    def setStrokeGray(s,g,alpha=None):super().setStrokeGray(g+(1-g)*s.soft)
    def setLineWidth(s,w):super().setLineWidth(w*(1-.25*bool(s.soft)))
FR={.25:'\u00bc',.5:'\u00bd',.75:'\u00be'}
def ft(v):
    s='-' if v<-1e-6 else '';v=round(abs(v)*4)/4;f=int(v//12);i=v-12*f;n=int(i);q=FR.get(round(i-n,2),'');return f"{s}{f}'-{n}{q}\"" if f or v==0 else f"{s}{n if n or not q else ''}{q}\""
mm=lambda v:f"{v*25.4:,.0f}"
m2=lambda v:f"{v*25.4/1000:.2f}"
sw=lambda t,f,h:pdfmetrics.stringWidth(t,f,h)
class Sheet:
    def __init__(s,c):s.c=c
    def col(s,c):s.c.setFillColorRGB(*c)
    def pen(s,w,c=INK,dash=None):
        s.c.setLineWidth(w*MM);s.c.setStrokeColorRGB(*c);s.c.setDash([d*MM for d in dash] if dash else [])
    def line(s,x0,y0,x1,y1):s.c.line(x0*MM,y0*MM,x1*MM,y1*MM)
    def path(s,P,fill=None,stroke=True,close=True,rule=1):
        q=s.c.beginPath();PP=P if isinstance(P[0][0],(tuple,list)) else [P]
        for p in PP:
            q.moveTo(p[0][0]*MM,p[0][1]*MM);[q.lineTo(a*MM,b*MM) for a,b in p[1:]]
            if close:q.close()
        if fill is not None:s.col(fill)
        s.c.drawPath(q,stroke=int(stroke),fill=int(fill is not None),fillMode=0 if len(PP)>1 else 1)
    def rect(s,x0,y0,x1,y1,fill=None,stroke=True):
        if fill is not None:s.col(fill)
        s.c.rect(x0*MM,y0*MM,(x1-x0)*MM,(y1-y0)*MM,stroke=int(stroke),fill=int(fill is not None))
    def circ(s,x,y,r,fill=None,stroke=True):
        if fill is not None:s.col(fill)
        s.c.circle(x*MM,y*MM,r*MM,stroke=int(stroke),fill=int(fill is not None))
    def text(s,x,y,t,h=3,f='R',a='l',c=INK,rot=0,halo=None,fit=None):
        w=sw(t,f,h)
        if fit and w>fit:h*=fit/w;w=fit
        s.c.saveState();s.c.translate(x*MM,y*MM);s.c.rotate(rot);dx={'l':0,'c':-w/2,'r':-w}[a]
        if halo is not None:s.c.setFillColorRGB(1,1,1,alpha=halo);s.c.roundRect((dx-.7)*MM,-h*.32*MM,(w+1.4)*MM,h*1.28*MM,.6*MM,stroke=0,fill=1);s.c.setFillAlpha(1)
        s.col(c);s.c.setFont(f,h*MM);s.c.drawString(dx*MM,0,t);s.c.restoreState();return w
    def wrap(s,t,f,h,w):
        o=[];l=''
        for q in t.split():
            if l and sw(l+' '+q,f,h)>w:o.append(l);l=q
            else:l=(l+' '+q).strip()
        return o+[l]
    def para(s,x,y,t,w,h=2.9,f='R',c=INK,gap=1.42):
        for l in s.wrap(t,f,h,w):s.text(x,y,l,h,f,c=c);y-=h*gap
        return y
    def bullets(s,x,y,L,w,h=2.9,gap=1.42,num=False):
        for n,t in enumerate(L):
            if num:s.tag(x+1.7,y+h*.36,str(n+1),r=1.9,h=2.4)
            else:s.circ(x+.7,y+h*.35,.42,INK,False)
            y=s.para(x+(5.4 if num else 3),y,t,w-(5.4 if num else 3),h,gap=gap)-h*.42
        return y
    def tag(s,x,y,t,r=2.6,h=2.5,fill=(1,1,1),c=INK,shape='o'):
        s.pen(.18,c)
        if shape=='o':s.circ(x,y,r,fill)
        elif shape=='hex':s.path([(x+r*1.12*math.cos(math.radians(60*k)),y+r*1.12*math.sin(math.radians(60*k))) for k in range(6)],fill)
        else:s.rect(x-r*1.25,y-r*.85,x+r*1.25,y+r*.85,fill)
        s.text(x,y-h*.35,t,h,'M','c',c,fit=r*(1.75 if shape=='o' else 2.0))
    # ---- row of sizes. P: points in inches, X: inches to mm, pos: where the line sits, ref: where the thin lines start
    def chain(s,P,X,pos,ref=None,ax='x',mmtoo=True,h=2.75,gap=1.2,halo=True):
        q=[X(p) for p in P];s.pen(.13,INK);(s.line(q[0],pos,q[-1],pos) if ax=='x' else s.line(pos,q[0],pos,q[-1]))
        for a in q:
            if ref is not None:
                sg=1 if pos>ref else -1;s.pen(.08,SOFT);(s.line(a,ref+sg*gap,a,pos+sg*1.2) if ax=='x' else s.line(ref+sg*gap,a,pos+sg*1.2,a))
            s.pen(.3,INK);(s.line(a-.9,pos-.9,a+.9,pos+.9) if ax=='x' else s.line(pos-.9,a+.9,pos+.9,a-.9))
        for a,b,p,r in zip(q[:-1],q[1:],P[:-1],P[1:]):
            m=(a+b)/2;w=abs(b-a);v=abs(r-p);t=ft(v);k=min(1,(w-1.0)/sw(t,'M',h));place=lambda d,t,hh,f,c:s.text(m if ax=='x' else pos-d,pos+d if ax=='x' else m,t,hh,f,'c',c,0 if ax=='x' else 90,halo=.85 if halo else None)
            if k<.62:place(.8,t,h*.72,'M',INK) if w>1.6 else None;continue
            place(.85,t,h*k,'M',INK)
            if mmtoo and w>6.5:place(-h*.80-.75,mm(v),min(h*.80,h*.80*(w-1)/max(sw(mm(v),'R',h*.8),.1)),'R',MID)
    def level(s,x,y,t,sub,side='r',w=40):   # height mark
        sg=1 if side=='r' else -1;s.pen(.18,INK);s.path([(x,y),(x+sg*1.7,y+2.2),(x-sg*1.7,y+2.2)],INK,False);s.text(x+sg*3,y+.75,t,2.9,'B','l' if side=='r' else 'r');s.text(x+sg*3,y-2.5,sub,2.35,'R','l' if side=='r' else 'r',MID)
    def bubble(s,x,y,t,r=4):s.pen(.25,INK);s.circ(x,y,r,(1,1,1));s.text(x,y-1.45,t,4,'M','c')
    def north(s,x,y,r=8,to=180):   # to: direction of north on the sheet in degrees
        s.pen(.2,INK);s.circ(x,y,r);a=math.radians(to);u,v=math.cos(a),math.sin(a);s.path([(x+u*r,y+v*r),(x-u*r*.72-v*r*.42,y-v*r*.72+u*r*.42),(x-u*r*.36,y-v*r*.36)],INK);s.path([(x+u*r,y+v*r),(x-u*r*.72+v*r*.42,y-v*r*.72-u*r*.42),(x-u*r*.36,y-v*r*.36)],(1,1,1));s.text(x+u*(r+3),y+v*(r+3)-1.4,'N',4,'B','c')
    def bar(s,x,y,k,n=4,unit=60):   # scale bar in feet and metres
        for i in range(n):s.pen(.15);s.rect(x+i*unit*k,y,x+(i+1)*unit*k,y+1.5,INK if i%2==0 else (1,1,1))
        for i in range(n+1):s.text(x+i*unit*k,y+2.4,f"{i*unit//12}'",2.3,'R','c',MID)
        mt=39.37*k
        for i in range(int(n*unit/39.37)):s.pen(.15);s.rect(x+i*mt,y-2.6,x+(i+1)*mt,y-1.1,(1,1,1) if i%2==0 else INK)
        for i in range(int(n*unit/39.37)+1):s.text(x+i*mt,y-5.4,f"{i} m" if i else '0',2.3,'R','c',MID)
    def title(s,x,y,no,t,scale):   # under each drawing
        s.pen(.35);s.circ(x+4,y+1.4,4,(1,1,1));s.text(x+4,y,str(no),4.2,'B','c');w=s.text(x+11,y+1.7,t,4.6,'B');s.text(x+11,y-3,scale,2.7,'R',c=MID);s.pen(.35);s.line(x+11,y+.3,x+11+max(w,30),y+.3)
    def table(s,x,y,cols,rows,h=5.6,fs=2.75,head=True,bold0=False):   # cols: (title,width,align)
        W_=sum(c[1] for c in cols)
        if head:
            s.rect(x,y-h,x+W_,y,(.93,.93,.92),False);q=x
            for n,w,a in cols:s.text(q+(1.4 if a=='l' else w-1.4 if a=='r' else w/2),y-h+h*.34,n,fs*.96,'B',a);q+=w
            y-=h
        for r in rows:
            q=x;tot=r and str(r[0]).startswith('*')
            for i,((n,w,a),v) in enumerate(zip(cols,r)):
                v=str(v).lstrip('*');flag=n=='Result' and v!='OK';s.text(q+(1.4 if a=='l' else w-1.4 if a=='r' else w/2),y-h+h*.34,v,fs,'B' if tot or flag else 'M' if (bold0 and i==0) else 'R',a,RED if flag else INK,fit=w-2);q+=w
            s.pen(.09,HAIR);s.line(x,y-h,x+W_,y-h);y-=h
        s.pen(.2);s.line(x,y,x+W_,y);return y
def strip(s,PJ,no,title,sheet,of,scale,notes=(),key=None,keytitle='Key'):
    """frame and title block"""
    c=s.c;s.pen(.5);s.rect(L,B,R,T);s.pen(.35);s.line(SX,B,SX,T);x=SX+5;w=R-SX-10
    s.text(x,T-11,'Bungalow at Sagaon',7,'B');s.text(x,T-16.6,'Bhiwandi, Thane district, Maharashtra, India',3,'R',c=MID);s.pen(.2);s.line(SX,T-21,R,T-21)
    y=T-28
    if notes:s.text(x,y,'Notes',3.5,'B');y=s.bullets(x,y-6,notes,w,2.85)
    if key:
        y-=3;s.text(x,y,keytitle,3.5,'B');y-=6.2
        for k in key:
            if k[0]=='n':s.tag(x+2,y+1,k[1],r=2.1,h=2.5);y=s.para(x+6.5,y,k[2],w-6.5,2.85)-1.3
            elif k[0]=='c':s.pen(.12,MID);s.rect(x,y-.5,x+5,y+2.6,k[1]);y=s.para(x+7.5,y,k[2],w-7.5,2.85)-1.6
            elif k[0]=='t':s.tag(x+2.8,y+1,k[1],r=2.5,h=2.3,shape=k[3]);y=s.para(x+7.5,y,k[2],w-7.5,2.85)-1.6
            elif k[0]=='l':s.pen(k[1],k[3],k[4] if len(k)>4 else None);s.line(x,y+1,x+6,y+1);s.pen(.1);y=s.para(x+7.5,y,k[2],w-7.5,2.85)-1.6
    low=y
    # fixed part at the bottom
    y=B;s.pen(.2);s.line(SX,y+27,R,y+27);s.text(x,y+7.5,no,17,'B');s.text(R-5,y+16,f'Sheet {sheet} of {of}',3,'M','r');s.text(R-5,y+10.5,'A1',3,'R','r',MID)
    s.line(SX,y+47,R,y+47);s.text(x,y+41.5,'Drawing',2.4,'R',c=MID);s.text(x,y+32.5,title,6.2,'B',fit=w)
    s.line(SX,y+61,R,y+61);cw=w/3
    for i,(a,b) in enumerate((('Scale',scale),('Design',f"{PJ['name']}, version {PJ['version']}"),('Date',PJ['date']))):s.text(x+i*cw,y+56,a,2.4,'R',c=MID);s.text(x+i*cw,y+50.6,b,2.9,'M',fit=cw-2)
    s.rect(SX,y+61,R,y+70,(.965,.93,.915),False);s.pen(.2);s.line(SX,y+61,R,y+61);s.line(SX,y+70,R,y+70);s.text(x,y+64.4,"For the engineer's review. Not for construction.",3.3,'B',c=RED,fit=w)
    n=len(PJ['history']);s.text(x,y+76+n*4.4,'Versions',2.4,'R',c=MID)
    for i,(v,d,t) in enumerate(PJ['history'][::-1]):yy=y+73+i*4.4;s.text(x,yy,str(v),2.6,'M');s.text(x+5,yy,d,2.6,'R',c=MID);s.text(x+25,yy,t,2.6,'R',fit=w-25)
    e=y+81+n*4.4;s.line(SX,e,R,e);s.text(x,e+31,"Engineer's check",2.4,'R',c=MID)
    for i,t in enumerate(('Name','Licence no.','Date','Signature')):
        yy=e+24-i*7;s.text(x,yy,t,2.6,'R');s.pen(.12,SOFT);s.line(x+20,yy-.6,R-5,yy-.6)
    s.pen(.2);s.line(SX,e+36,R,e+36)
    if low<e+37:print('!! strip too full on',no,round(low-e-37))
    s.pen(.1)
