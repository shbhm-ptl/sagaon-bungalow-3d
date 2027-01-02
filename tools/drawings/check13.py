"""Checks Plans 13 to 15: areas, furniture against walls, doors and each other, every room reachable, bathrooms against the family's rules, windows, bathrooms above the kitchen."""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import plans13 as Q
from shapely.geometry import Polygon,box,Point;from shapely.ops import unary_union
wr=lambda q:box(q[2],q[4],q[3],q[4]+q[5]) if q[1]=='x' else box(q[4],q[2],q[4]+q[5],q[3])
def opening(q,o,e=0):return box(o[1],q[4]-e,o[2],q[4]+q[5]+e) if q[1]=='x' else box(q[4]-e,o[1],q[4]+q[5]+e,o[2])
def rc(i):
    a=math.radians(i['rot']);c,s=math.cos(a),math.sin(a);o=0 if i['type'] in('bedside','stool','coffee','rug','table8','plant','counter') else i['d']/2;cx,cy=i['x']-s*o,i['y']+c*o
    wx=abs(c)*i['w']/2+abs(s)*i['d']/2;hy=abs(s)*i['w']/2+abs(c)*i['d']/2;return box(cx-wx,cy-hy,cx+wx,cy+hy)
def areas(p):
    I=Polygon(p.inside());o={}
    for f in('gf','ff'):o[f]=I.area/144-(box(*p.void).area/144 if f=='ff' and p.void else 0)
    a,b=p.G['rec'];out=unary_union([box(0,0,a,p.H),box(a,48,b,p.H),box(b,0,p.G['mid']-9,p.H),box(p.G['mid']-9,p.G['F'],p.W,p.H)]);o['built']=out.area/144;return o
def check(p):
    bad=[];I=Polygon(p.inside())
    for f in('gf','ff'):
        W=[(q,wr(q)) for q in p.walls[f]];holes=unary_union([opening(q,o) for q,_ in W for o in q[6] if o[0]!='w']);WU=unary_union([g for _,g in W]);R={k:Polygon(q) for k,(n,q,o) in p.R[f].items()};st=box(*p.stair['box']);solid=WU.difference(holes)
        for k,g in R.items():
            if g.intersection(WU).area>1:bad.append((f,'room in wall',k,round(g.intersection(WU).area)))
            if g.difference(I).area>1:bad.append((f,'room outside',k))
            for j,h in R.items():
                if k<j and g.intersection(h).area>1:bad.append((f,'rooms overlap',k,j))
        left=I.difference(unary_union(list(R.values())+[WU,st]+([box(*p.void)] if f=='ff' and p.void else [])))
        for g in(left.geoms if hasattr(left,'geoms') else [left]):
            if g.buffer(-4).area>100:bad.append((f,'nothing here',[round(v) for v in g.bounds],round(g.area/144,1)))
        its=[i for i in p.items if i['floor']==f and i['type'] not in('rug','mirror','screen')]
        for n,i in enumerate(its):
            a=rc(i)
            for j in its[n+1:]:
                if {i['type'],j['type']} in({'counter','sink'},{'counter','hob'},{'counter'},{'chair','table8'}):continue
                v=a.intersection(rc(j)).area
                if v>12:bad.append((f,'overlap',i['type'],j['type'],[round(v) for v in a.bounds],[round(v) for v in rc(j).bounds]))
            if a.intersection(solid).area>6:bad.append((f,'in wall',i['type'],[round(v) for v in a.bounds]))
            if f=='ff' and p.void and a.intersection(box(*p.void)).area>5:bad.append((f,'in the opening',i['type']))
            if a.intersection(st).area>20 and i['type']!='shelf':bad.append((f,'on the stairs',i['type'],[round(v) for v in a.bounds]))
            for q,_ in W:
                for o in q[6]:
                    if o[0]!='w' and a.intersection(opening(q,o,16)).area>30:bad.append((f,'in front of',o[0],q[0],i['type'],[round(v) for v in a.bounds]))
            for x,y,an,cl,wi in p.doors[f]:
                d=((cl-an+180)%360)-180;S=Polygon([(x,y)]+[(x+wi*math.cos(math.radians(an+d*t/12)),y+wi*math.sin(math.radians(an+d*t/12))) for t in range(13)])
                if a.intersection(S).area>8:bad.append((f,'door swing',i['type'],[round(v) for v in a.bounds],[round(v) for v in S.bounds]))
        dl=p.doors[f]
        # every room reachable on foot with 20 inches to spare
        free=I.difference(solid).difference(unary_union([rc(i) for i in its if i['type'] not in('chair','stool')]) if its else Point(0,0))
        if f=='ff' and p.void:free=free.difference(box(*p.void))
        free=free.difference(box(*p.stair['box'])).buffer(-10);parts=list(free.geoms) if hasattr(free,'geoms') else [free];main=max(parts,key=lambda g:g.area)
        for k,g in R.items():
            if st.contains(g.buffer(-5)):continue
            if g.intersection(main).area<60:bad.append((f,'cannot be reached',k,round(g.intersection(main).area)))
        ext=[opening(q,o) for q,_ in W for o in q[6] if q[0].startswith('E ') and o[0] in('w','main','sl','D2')]+[opening(q,o) for q,_ in W for o in q[6] if 0]
        for k,g in R.items():
            n=sum(g.buffer(4 if False else 9.5,join_style=2).intersects(e.buffer(-.5)) for e in ext)
            if not n and not k.startswith(('closet','store','hall','lob','pantry')):bad.append((f,'no window',k))
        for k in R:
            if k=='pooja':
                for j,h in R.items():
                    if p.R[f][j][2].get('bath') and R[k].buffer(10,join_style=2).intersection(h).area>1:bad.append((f,'pooja next to',j))
    K=[Polygon(q) for k,(n,q,o) in p.R['gf'].items() if o.get('k') or k=='pooja' or k=='pantry']
    for k,(n,q,o) in p.R['ff'].items():
        if o.get('bath'):
            for g in K:
                if Polygon(q).intersection(g).area>1:bad.append(('ff','bathroom above kitchen, dining or pooja',k))
    return bad
if __name__=='__main__':
    for fn in Q.PLANS:
        p=fn();a=areas(p);print(f"\nPlan {p.no}  {p.W/12:.1f} x {(p.H-p.G['F'])/12:.1f} ft  carpet ground {a['gf']:.0f}  upper {a['ff']:.0f}  built-up per floor {a['built']:.0f}");b=check(p);print('problems',len(b));[print('  ',x) for x in b]
