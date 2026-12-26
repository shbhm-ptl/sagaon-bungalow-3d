"""Pillows, duvet and throw made with Blender's cloth simulation. Run once; the result is kept in assets/soft/*.json (inches).
   blender -b --python blender/soft_goods.py      or      python3 blender/soft_goods.py"""
import bpy,bmesh,json,os,math,random
from mathutils import Vector,noise
IN=.0254;OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets','soft');os.makedirs(OUT,exist_ok=True)
S=None
def reset():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.frame_start=1
def obj(n,bm):
    m=bpy.data.meshes.new(n);bm.to_mesh(m);bm.free();o=bpy.data.objects.new(n,m);S.collection.objects.link(o);return o
def slab(w,d,t,nx,ny,round_=.0):   # closed thin bag, uv = flat position in inches
    bm=bmesh.new();uv=bm.loops.layers.uv.new('uv');V={}
    for s in(0,1):
        for j in range(ny+1):
            for i in range(nx+1):
                rim=i in(0,nx) or j in(0,ny)
                if s and rim:V[1,i,j]=V[0,i,j];continue
                x=(i/nx-.5)*w;y=(j/ny-.5)*d
                V[s,i,j]=bm.verts.new((x*IN,y*IN,0 if rim else (t if s else -t)*IN))
    for s in(0,1):
        for j in range(ny):
            for i in range(nx):
                q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];q=q if s else q[::-1];f=bm.faces.new([V[s,a,b] for a,b in q])
                for l,(a,b) in zip(f.loops,q):l[uv].uv=(a/nx*w,b/ny*d)
    return bm
def sheet(w,d,nx,ny):   # single layer of cloth
    bm=bmesh.new();uv=bm.loops.layers.uv.new('uv');V=[[bm.verts.new(((i/nx-.5)*w*IN,(j/ny-.5)*d*IN,0)) for i in range(nx+1)] for j in range(ny+1)]
    for j in range(ny):
        for i in range(nx):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];f=bm.faces.new([V[b][a] for a,b in q])
            for l,(a,b) in zip(f.loops,q):l[uv].uv=(a/nx*w,b/ny*d)
    return bm
def cloth(o,mass=.3,stiff=15,bend=.5,pressure=0,frames=60,grav=1,shrink=0,selfc=False,q=8,air=1,dist=.004):
    m=o.modifiers.new('c','CLOTH');c=m.settings;c.quality=q;c.mass=mass;c.tension_stiffness=c.compression_stiffness=stiff;c.shear_stiffness=stiff*.5;c.bending_stiffness=bend;c.air_damping=air
    c.tension_damping=c.compression_damping=8;c.bending_damping=.6;c.effector_weights.gravity=grav;c.shrink_min=shrink
    if pressure:c.use_pressure=True;c.uniform_pressure_force=pressure
    m.collision_settings.collision_quality=4;m.collision_settings.distance_min=dist;m.collision_settings.use_self_collision=selfc;m.collision_settings.self_distance_min=dist
    m.point_cache.frame_end=frames;S.frame_end=frames
    for f in range(1,frames+1):S.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e,depsgraph=dg);o.modifiers.clear();o.data=me;return o
def collider(o,th=.004,fr=20):
    o.modifiers.new('k','COLLISION');k=o.collision;k.thickness_outer=th;k.cloth_friction=fr;k.damping=.9
def finish(o,name,sub=1,relief=0,dec=None,swapz=False):
    if sub:o.modifiers.new('s','SUBSURF').levels=sub
    if dec:m=o.modifiers.new('d','DECIMATE');m.ratio=dec
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg);me.calc_loop_triangles()
    uv=me.uv_layers[0].data;P=[];N=[];U=[];I=[];K={}
    for t in me.loop_triangles:
        for li in t.loops:
            v=me.loops[li].vertex_index;u=uv[li].uv;k=(v,round(u[0],2),round(u[1],2))
            if k not in K:K[k]=len(P)//3;P+=[round(c/IN,3) for c in me.vertices[v].co];N+=[round(c,3) for c in me.vertices[v].normal];U+=[round(u[0],2),round(u[1],2)]
            I.append(K[k])
    json.dump(dict(p=P,n=N,uv=U,i=I),open(f'{OUT}/{name}.json','w'),separators=(',',':'));xs=[P[i::3] for i in range(3)];print(name,'tris',len(I)//3,'size',[round(max(a)-min(a),1) for a in xs],flush=True)
def pillow(name,w,h,p,seed,nx=34):
    reset();ny=max(12,round(nx*h/w));o=obj(name,slab(w*1.07,h*1.07,.5,nx,ny));random.seed(seed)
    for v in o.data.vertices:v.co.z+=noise.noise(Vector((v.co.x*9+seed,v.co.y*9,seed)))*.004
    cloth(o,.25,18,.12,p,46,0,.0,q=6,air=3);finish(o,name,1,dec=.32)
if __name__=='__main__':
    if 'beds' not in __import__('sys').argv:
     pillow('pillow_bed',28,19,5.2,3);pillow('pillow_bed2',28,19,4.4,8);pillow('pillow_square',18,18,6.2,5);pillow('pillow_long',22,11,7.5,9)
    # duvet over a 72 x 78 inch mattress, with a throw across the foot
    def box(x0,y0,z0,x1,y1,z1,r=1.6):
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);
        for v in bm.verts:v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))*IN
        bmesh.ops.bevel(bm,geom=bm.edges[:],offset=r*IN,segments=4,profile=.5,affect='EDGES');return bm
    reset();b=obj('mattress',box(-35.4,3,4,35.4,77.2,20.6,2.4));collider(b,.006,30);h=obj('frame',box(-37,0,4,37,78.6,12.6));collider(h,.006,30)
    d=obj('duvet',slab(98,66,.7,86,58));random.seed(2)
    for v in d.data.vertices:v.co.x+=noise.noise(Vector((v.co.y*3,1,2)))*.012;v.co.z+=(24.2)*IN+noise.noise(Vector((v.co.x*3.4,v.co.y*3.4,7)))*.03;v.co.y+=(24+33)*IN
    cloth(d,.3,9,.04,.95,100,1,-.055,q=7,air=1.2,dist=.005);
    me=d.data;N=[v.normal.copy() for v in me.vertices]   # puff the duvet up a little, unevenly
    for v,n in zip(me.vertices,N):v.co+=n*IN*(1.0+.45*noise.noise(Vector((v.co.x*3.2,v.co.y*3.2,3)))+.22*noise.noise(Vector((v.co.x*9,v.co.y*9,5))))*(1 if v.co.z>12*IN else .5)
    zt=max(v.co.z for v in d.data.vertices if v.co.y>48*IN and v.co.y<68*IN and abs(v.co.x)<30*IN)/IN;print('duvet top',round(zt,2));zt+=.15;px=obj('proxy',box(-40.4,30,2,40.4,80,zt+.1,3.8));collider(px,.004,12)
    t=obj('throw',sheet(106,24,106,26))
    for v in t.data.vertices:v.co.y+=(57)*IN+noise.noise(Vector((v.co.x*2.0,3,1)))*.03;v.co.z+=(zt+1.2)*IN+abs(noise.noise(Vector((v.co.x*4,v.co.y*4,4))))*.03
    cloth(t,.25,12,.12,0,80,1,-.02,q=9,air=1.4,dist=.004);m=t.modifiers.new('sol','SOLIDIFY');m.thickness=.3*IN;m.offset=1;finish(t,'throw',1,dec=.4)
    d.modifiers.clear();finish(d,'duvet',1,dec=.45)
    if 'preview' in __import__('sys').argv:
        for n in('mattress','frame','duvet','throw'):pass
        cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(cam);cam.location=(2.1,3.4,1.9);cam.rotation_euler=(Vector((0,1.1,.4))-cam.location).to_track_quat('-Z','Y').to_euler();S.camera=cam
        w=bpy.data.worlds.new('w');S.world=w;l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));l.data.energy=3;l.rotation_euler=(1.0,.5,.3);S.collection.objects.link(l)
        px.hide_render=True
        for i,(o,c) in enumerate([(d,(.8,.78,.74)),(t,(.25,.26,.2)),(b,(.7,.6,.5)),(h,(.5,.4,.3))]):
            m=bpy.data.materials.new('m');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1);o.data.materials.clear();o.data.materials.append(m);[setattr(p,'use_smooth',True) for p in o.data.polygons]
        S.render.engine='CYCLES';S.cycles.samples=16;S.cycles.use_denoising=True;S.render.resolution_x=760;S.render.resolution_y=480;S.render.filepath='/tmp/look/bed.png';bpy.ops.render.render(write_still=True)
