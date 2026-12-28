"""Measures the finished 3D model with a virtual tape: sends rays from wall to wall and floor to ceiling, and compares the result with the plan.
   Mac: /Applications/Blender.app/Contents/MacOS/Blender -b --python blender/measure.py     Linux: python3 blender/measure.py"""
import bpy,json,os,re
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));N=os.environ.get('PLAN','plan_10');P=json.load(open(R+f'/plans/{N}.json'));I=.0254
bpy.ops.wm.open_mainfile(filepath=R+f'/bungalow_{N}.blend');S=bpy.context.scene;D=bpy.context.evaluated_depsgraph_get()
WALL=('painted walls','cream walls','blush walls','stone wall tiles');FLOOR=('stone','chevron');CEIL=('ceiling',)
def ray(p,d,mats,far=700):   # distance in inches to the first face with one of these materials, passing through everything else
    o=Vector(p)*I;d=Vector(d);t=0
    for _ in range(3000):
        ok,h,n,i,ob,m=S.ray_cast(D,o,d,distance=far*I-t)
        if not ok:return None
        s=(h-o).length;t+=s;e=ob.evaluated_get(D).data;mt=ob.material_slots[e.polygons[i].material_index].name.split('.')[0].lower() if ob.material_slots else ''
        if not mats or any(k in mt for k in mats):return t/I
        o=h+d*1e-4;t+=1e-4
def feet(v):
    v=round(v*2)/2;f,i=divmod(v,12);return f"{int(f)}'-{i:g}\""
def inside(q,x,y):
    c=False
    for i in range(len(q)):
        (a,b),(d,e)=q[i],q[i-1]
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a:c=not c
    return c
if __name__=='__main__':
    names=sorted({m.name for m in bpy.data.materials});print('materials',[n for n in names if any(k in n.lower() for k in WALL+FLOOR+CEIL)])
    bad=0
    for k,r in P['rooms'].items():
        q=r['poly'];X=sorted({a[0] for a in q});Y=sorted({a[1] for a in q});z=P['floors'][r['f']];want=r.get('h') or P['ceilings'][r['f']]
        # the widest clear rectangle's middle is good enough for these rooms: try the middle of every cell and keep the largest
        best=max((( (X[i+1]-X[i])*(Y[j+1]-Y[j]),(X[i]+X[i+1])/2,(Y[j]+Y[j+1])/2) for i in range(len(X)-1) for j in range(len(Y)-1) if inside(q,(X[i]+X[i+1])/2,(Y[j]+Y[j+1])/2)));_,x,y=best
        x+=3.1;y+=2.3;h=want-9.5   # just under the ceiling moulding, over the furniture
        L=lambda d:ray((x,y,z+h),d,WALL);a=[L((1,0,0)),L((-1,0,0)),L((0,1,0)),L((0,-1,0))]
        def lim(axis):   # what the plan says at this point
            o=[];n=len(q)
            for i in range(n):
                (x0,y0),(x1,y1)=q[i],q[(i+1)%n]
                if i in r.get('open',[]):continue
                if axis=='x' and x0==x1 and min(y0,y1)<y<max(y0,y1):o.append(x0)
                if axis=='y' and y0==y1 and min(x0,x1)<x<max(x0,x1):o.append(y0)
            return o
        px,py=lim('x'),lim('y');ex=[min([v-x for v in px if v>x],default=None),min([x-v for v in px if v<x],default=None),min([v-y for v in py if v>y],default=None),min([y-v for v in py if v<y],default=None)]
        for gx,gy in((0,0),(20,14),(-24,18),(28,-20),(-30,-24),(44,30),(-50,34),(60,-30),(-70,-40)):
            if not inside(q,x+gx,y+gy):continue
            dn,up=ray((x+gx,y+gy,z+h-14),(0,0,-1),FLOOR),ray((x+gx,y+gy,z+h-14),(0,0,1),CEIL)
            if dn and up:break
        H=dn+up if dn and up else None
        off=[abs(m-e) for m,e in zip(a,ex) if m and e];w=max(off,default=0);he=abs(H-want) if H else None;good=w<.1 and he is not None and (he<.6 or k in('hall3','tank'));   # there the tape runs down the open stairs, or on to the tanks
        bad+=not good
        f=lambda m,n:feet(m+n) if m and n else 'open'
        print(f"{'ok ' if good else 'CHECK'} {r['label'][:34]:35} {f(a[0],a[1]):>10} x {f(a[2],a[3]):<10} high {feet(H) if H else '?':8} plan {r.get('size','')}  off {w:.2f} / {he if he is None else round(he,2)}")
    print('rooms that need a look:',bad)
    top=lambda x,y,z:z-ray((x,y,z),(0,0,-1),())   # height of whatever is under this point
    hi=lambda pts,z:max(top(x,y,z) for x,y in pts)
    row=lambda a,m,w:print(f"{'ok ' if abs(m-w)<.3 else 'CHECK'} {a:44} {m:6.1f} in  = {feet(m)}   meant {w}")
    if P['stairs'].get('shape'):   # Plan 10
        row('balcony railing above the balcony floor',hi([(60+i*.5,-44.6) for i in range(8)],250)-145,41.5);row('roof railing above the terrace',hi([(522.4+i*.2,350.3) for i in range(8)],380)-294,42)
        row('stair rail above the front edge of a step',hi([(137.2,241.6+i*.2) for i in range(10)],160)-16*5.84,41);row('upper stair rail above the front edge of a step',hi([(177,244.6+i*.2) for i in range(10)],320)-(220+6*148/22),41)
        row('water tank height',hi([(353,218)],375)-294-22,48.8);row('water tank width',46-ray((353,195.1,336),(0,1,0),('tank',))-ray((353,241.1,336),(0,-1,0),('tank',)),43.5)
        row('roof edge with its mouldings past the back wall',(700-453)-ray((240,700,313),(0,-1,0),()),63.6)
    else:
        row('balcony railing above the balcony floor',hi([(60+i*.5,-44.6) for i in range(8)],200)-125,41)
        row('roof railing above the terrace, rail',hi([(525,350+i) for i in range(10)],380)-252,43.8);row('roof railing above the terrace, corner post',hi([(525,498)],380)-252,47.2)
        row('stair rail above the middle of a step',hi([(187,243.2+i*.2) for i in range(12)],80)-28,40.6)
        row('water tank height',hi([(262.5,42)],332)-252-22,48.8)
        row('water tank width',46-ray((239.5,42,290),(1,0,0),('tank',))-ray((285.5,42,290),(-1,0,0),('tank',)),43.5)
        row('roof edge with its mouldings past the back wall',(700-453)-ray((240,700,245),(0,-1,0),()),60)
    row('garden wall above the ground',top(-220,-60,200)+30,59)
