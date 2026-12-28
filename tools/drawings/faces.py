"""Elevations and sections: the view comes from the 3D model (views.py), the cut parts are drawn here from the plan sizes."""
from kit import *
import plans as PL,numpy as np
from PIL import Image
from reportlab.lib.utils import ImageReader
PJ=PL.PJ;D=ROOT+'/out/drawings/';TMP=D+'tmp';os.makedirs(TMP,exist_ok=True);FF,TF=PJ['floors']['ff'],PJ['floors']['tf'];CE=PJ['ceilings'];EDGE=237+55.4*.66;EAVE=EDGE+5;KM=.62;RIDGE=EAVE+130*KM;ZS=TF+134;TOPS=ZS+68*.8
RCC=(.13,.13,.14);BRICK=(.50,.33,.28);FIN=(.80,.79,.77);TILE=(.70,.45,.33);SOIL=(.90,.875,.84);MOLD=(.87,.80,.70)
class Face:   # a drawing seen straight on: u to the right, z up
    def __init__(s,sh,name,ox,oy,k,dpi=290):
        s.s=sh;s.ox,s.oy,s.k=ox,oy,k;q=np.load(D+name+'.npz');s.u0,s.u1,s.v0,s.v1=q['box'];s.seg,s.wt=q['seg'],q['weight'];s.name=name;s.dpi=dpi
    def X(s,u):return s.ox+u*s.k
    def Y(s,z):return s.oy+z*s.k
    def picture(s,fade=0):
        im=Image.open(D+s.name+'.jpg');w=int((s.u1-s.u0)*s.k/25.4*s.dpi);im=im.resize((w,int(w*im.height/im.width)),Image.LANCZOS)
        if fade:im=Image.blend(im,Image.new('RGB',im.size,(255,255,255)),fade)
        s.s.c.saveState();q=s.s.c.beginPath();q.rect((L+.3)*MM,(B+.3)*MM,(SX-L-.6)*MM,(T-B-.6)*MM);s.s.c.clipPath(q,stroke=0,fill=0)
        t=f'{TMP}/{s.name}_{s.dpi}.jpg';im.save(t,quality=88,dpi=(s.dpi,s.dpi));s.s.c.drawImage(t,s.X(s.u0)*MM,s.Y(s.v0)*MM,(s.u1-s.u0)*s.k*MM,(s.v1-s.v0)*s.k*MM);s.s.c.restoreState()
    def clip(s):
        c=s.s.c;c.saveState();q=c.beginPath();q.rect(s.X(s.u0)*MM,s.Y(s.v0)*MM,(s.u1-s.u0)*s.k*MM,(s.v1-s.v0)*s.k*MM);c.clipPath(q,stroke=0,fill=0)
    def lines(s,w=(.07,.13,.28),c=INK):
        s.clip()
        for i in range(3):
            q=s.s.c.beginPath();s.s.pen(w[i],c);s.s.c.setLineCap(1);n=0
            for (a,b,x,y) in s.seg[s.wt==i]:q.moveTo(round(s.X(a)*MM,2),round(s.Y(b)*MM,2));q.lineTo(round(s.X(x)*MM,2),round(s.Y(y)*MM,2));n+=1
            if n:s.s.c.drawPath(q,stroke=1,fill=0)
        s.s.c.setLineCap(0);s.s.c.restoreState()
    def poly(s,P,fill,w=.3,c=INK):s.s.pen(w,c);s.s.path([(s.X(a),s.Y(b)) for a,b in P],fill,w>0)
    def box(s,a,b,c,d,fill,w=.3):
        if c>a and d>b:s.poly([(a,b),(c,b),(c,d),(a,d)],fill,w)
    def ground(s,a,b,z=-30,h=5):s.s.pen(.7);s.s.line(s.X(a),s.Y(z),s.X(b),s.Y(z))
    def tag(s,n,u,z):s.s.tag(s.X(u),s.Y(z),str(n),r=2.2,h=2.5)
    def grid(s,ax,sg=1,y=None,up=None):
        for g,n in PL.GRID[ax]:x=s.X(sg*g);s.s.pen(.1,RED,(4,1,.6,1));s.s.line(x,y+4,x,s.Y(-30) if up is None else s.Y(up));s.s.bubble(x,y,n)
def oz(w,o):
    if len(o)>3:return o[3],o[4]
    if o[0]=='w':return (66,96) if w[0].startswith('Duct') or o[2]-o[1]==30 else (36,96)
    return (0,96) if o[0]=='sl' else (0,84)
CP=[(8,237),(8,242),(10,243.4),(10,247),(12,249),(12,264),(14,266),(14,269.5),(18,273.6),(18,278.4),(23,283.6),(23,290),(19,292.4)];CP=[(a,237+(z-237)*.66) for a,z in CP]
BP=[(0,106),(0,110),(1.6,111),(1.6,114),(3.2,116),(3.2,121),(4.6,122.6),(4.6,125.4),(7,128),(7,131.4),(4,133)]
def roofedge(F,e,sg,rail=True):   # e: outer edge line, sg: which way is out
    F.poly([(e-sg*3,237.1),(e,237.1)]+[(e+sg*a,z) for a,z in CP]+[(e-sg*3,EDGE)],MOLD,.25);a,b=sorted((e-sg*9,e-sg*3));F.box(a,237.1,b,EDGE,RCC,.3)
def balcony(F,wall,e,sg):
    a,b=sorted((wall,e-sg*8.5));F.box(a,118.5,b,123.5,RCC);F.box(a,123.5,b,125,FIN,.15);F.poly([(e-sg*3.5,133)]+[(e+sg*x,z) for x,z in BP[::-1]]+[(e-sg*6,106),(e-sg*6,108),(e-sg*3.5,108)],MOLD,.25);a,b=sorted((e-sg*8.5,e-sg*3.5));F.box(a,108,b,133,RCC,.3);F.s.pen(.15);F.s.line(F.X(wall),F.Y(106),F.X(e-sg*6),F.Y(106))
def section(F,at,axis,wet=()):
    """axis 'x': the cut is the line x = at, seen looking north. axis 'y': the line y = at, seen looking east"""
    s=F.s;dirn='x' if axis=='x' else 'y';N0,N1=(0,453) if axis=='x' else (0,480)
    # ground, fill and ground floor
    F.box(N0,-30,N1,-6.5,SOIL,0);F.box(N0,-6.5,N1,-2.5,RCC,.15);F.box(N0,-2.5,N1,0,FIN,.15)
    outer=[]
    if axis=='x':
        fr=170<=at<=309;bk=292<=at<=348
        if fr:F.box(-58,-30,0,-3,SOIL,0);F.box(-58,-4.6,0,-.6,RCC,.15);F.poly([(-58,-30),(-58,-6.5),(-70,-6.5),(-70,-12.4),(-82,-12.4),(-82,-18.2),(-94,-18.2),(-94,-24.1),(-106,-24.1),(-106,-30)],RCC,.2)
        else:F.box(-54,-30,0,-5,SOIL,0);F.box(-54,-5,0,-2,RCC,.15);F.box(-66,-34,-54,4,BRICK);F.box(-67.6,4,-52.4,7.6,FIN,.2)
        if not bk:F.box(453,-30,507,-5,SOIL,0);F.box(453,-5,507,-2,RCC,.15);F.box(507,-34,519,4,BRICK);F.box(505.4,4,520.6,7.6,FIN,.2)
    else:
        for a,b,c,d in((-66,-54,-54,0),(534,546,480,534)):F.box(min(c,b if a<0 else c),-30,max(d if a<0 else d,d),-5,SOIL,0);F.box(min(c,d),-5,max(c,d),-2,RCC,.15);F.box(a,-34,b,4,BRICK);F.box(a-1.6,4,b+1.6,7.6,FIN,.2)
    # slabs
    stair=axis=='y' and 201<at<291
    for z0,zc,t1,t2 in((FF,CE['gf'],123.5,FF),(TF,FF+CE['ff'],247.5,TF)):
        lo,hi=(N0,N1) if z0==FF else ((-39,492) if axis=='x' else (-39,519))
        if axis=='x' and z0==TF and 198<at<282:lo=0
        for a,b in(((lo,100),(222,hi)) if stair else ((lo,hi),)):F.box(a,t1-5,b,t1,RCC,.2);F.box(a,t1,b,t2,FIN,.12);s.pen(.12);s.line(F.X(max(a,0)),F.Y(zc),F.X(min(b,N1)),F.Y(zc))
    # walls
    for f,z0,h in(('gf',0,118.5),('ff',FF,242.5-FF),('tf',TF,106)):
        for w in PJ['walls'][f]:
            nm,ax,a,b,q,t,ops=w
            if ax!=dirn or not a<at<b:continue
            gap=[oz(w,o) for o in ops if o[1]<at<o[2]]
            if nm=='Duct outer' and 179.5<at<273.5:gap=[(6-z0 if f=='gf' else 0,h if f=='gf' else 225-z0)]
            bot=-30 if f=='gf' else 0;p=bot
            for u,v in gap+[(h,h)]:F.box(q,z0+p,q+t,z0+u,BRICK,.3);p=v
            for u,v in gap:
                if v<h-1 and nm!='Duct outer':F.box(q,z0+v,q+t,z0+min(v+6,h),RCC,.3)   # beam over the opening
    # roof edges, balconies, front slope
    if axis=='x':
        roofedge(F,501,1)
        if at>282 or at<198:roofedge(F,-48,-1)
        if at>282:balcony(F,0,-48,-1);balcony(F,453,501,1)
        F.poly([(-70,EAVE),(60,RIDGE),(106,EAVE+84*KM),(106,EAVE+84*KM-5.5),(60,RIDGE-6.4),(-66,EAVE-3.6),(-70,EAVE-5)],TILE,.25)
        top=EAVE+84*KM-6;door=250<at<322;F.box(92,TF+(72 if door else 0),98,top,BRICK);
        if door:F.box(92,TF+72,98,top,RCC)
        if 236<at<338:F.box(0,TF,4.5,EAVE+70*KM-6.5,BRICK)
        if 108<at<372:   # triangle over the entrance
            zt=EAVE+4+(132-abs(at-240))*.52-1;y1=-70+(zt-EAVE)/KM;F.poly([(-90,zt),(y1,zt),(y1-6,zt-5),(-90,zt-5)],TILE,.25);F.box(-84,EAVE-22,-46,EAVE-6,MOLD,.2);F.box(-89,EAVE-6,-46,EAVE+1,MOLD,.2);F.box(-81,EAVE-20,-70,EAVE+1,RCC,.25);F.box(-52,EAVE-20,-46,EAVE+1,RCC,.25);F.box(-81,EAVE+1,-75,zt-5,BRICK)
        if 192<at<288:   # porch: arch, slab and front wall
            za=84+math.sqrt(max(0,900-(at-240)**2));F.box(-58,za,-49,157.9,BRICK);F.box(-49,za,0,za+5,RCC);F.box(-60.5,157.9,0,162.9,RCC);F.poly([(-58,118),(-58,125),(-59.6,126),(-59.6,131),(-61,132.5),(-61,136),(-58,136.5)],BRICK,.2)
        if 100<at<274:   # stair room
            F.box(192,352.5,300,357.5,RCC)
            for e,g in((192,-1),(300,1)):F.poly([(e,350),(e+g*4,350),(e+g*4,360),(e+g*6,362),(e+g*6,367),(e+g*10,371),(e+g*10,375),(e+g*14,379),(e+g*14,384),(e+g*10,386),(e,386)],MOLD,.25);a_,b_=sorted((e-g*5,e));F.box(a_,357.5,b_,386,RCC,.25)
            t=min(68,(297-at) if at>229 else 68,(at-77));P=[(178,ZS),(178+t,ZS+t*.8),(314-t,ZS+t*.8),(314,ZS)];F.poly(P+[(309,ZS),(314-t-2,ZS+t*.8-5),(178+t+2,ZS+t*.8-5),(183,ZS)],TILE,.25)
    else:
        roofedge(F,-48,-1);roofedge(F,528,1)
        if at>291 or at<162:balcony(F,0,-48,-1);balcony(F,480,528,1)
        if 192<at<300:
            F.box(91,352.5,112,357.5,RCC);F.box(212,352.5,283,357.5,RCC)
            for e,g in((91,-1),(283,1)):F.poly([(e,350),(e+g*4,350),(e+g*4,360),(e+g*6,362),(e+g*6,367),(e+g*10,371),(e+g*10,375),(e+g*14,379),(e+g*14,384),(e+g*10,386),(e,386)],MOLD,.25);a_,b_=sorted((e-g*5,e));F.box(a_,357.5,b_,386,RCC,.25)
            t=min(at-178,314-at);P=[(77,ZS),(77+t,ZS+t*.8),(297-t,ZS+t*.8),(297,ZS)];F.poly(P+[(292,ZS),(297-t-2,ZS+t*.8-5),(77+t+2,ZS+t*.8-5),(82,ZS)],TILE,.25)
        if stair:   # the lower flight of each floor is cut
            for z0 in(0,FF):
                P=[(222,z0)]
                for k in range(1,9):P+=[(222-10*(k-1),z0+7*k),(222-10*k,z0+7*k)]
                P+=[(142,z0+63),(100,z0+63),(100,z0+56.5),(145,z0+56.5)];b=[(x,z0+7*(222-x)/10-6.8) for x in(145,222)];P+=[(145,z0+max(47.1,0)),(222,z0-6.8)] if z0 else [(145,z0+47.1),(212.3,z0)]
                F.poly(P,RCC,.25)
def levels(s,xm,oy,L_,ends,k,w=40):
    """height marks between two drawings. ends: for each height how far the hairlines reach to the left and right"""
    last=-99
    for (z,t),(a,b) in zip(L_,ends):
        y=oy+z*k;ty=max(y,last+7.2);last=ty;s.pen(.09,SOFT,(1.6,1));s.line(a,y,xm-w/2+1,y);s.line(xm+w/2-1,y,b,y)
        if ty!=y:s.line(xm-w/2+1,y,xm-w/2+3,ty);s.line(xm+w/2-1,y,xm+w/2-3,ty)
        s.pen(.18);s.path([(xm-10.5,ty),(xm-8.9,ty+2.1),(xm-12.1,ty+2.1)],INK,False);s.text(xm-7.5,ty+.6,(ft(z) if z<0 else '\u00b1'+ft(0) if z==0 else '+'+ft(z)),2.9,'B');s.text(xm+w/2-3 if False else xm-7.5,ty-2.4,t,2.25,'R',c=MID);s.pen(.1)
LV=[(-30,'Ground outside'),(0,'Ground floor'),(FF,'Upper floor'),(TF,'Roof terrace'),(TF+43.8,'Roof railing'),(RIDGE,'Front ridge'),(TOPS,'Stair room ridge')]
