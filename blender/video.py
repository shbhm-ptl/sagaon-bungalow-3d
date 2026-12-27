"""Renders the 2-minute walkthrough, one picture per frame, into renders/video. It can be stopped at any time (Ctrl+C):
finished frames are kept and the next run carries on. Up to three computers can share the work:
   ./run.sh video mac     two of every five frames
   ./run.sh video work    another two of every five
   ./run.sh video mini    the fifth one
   ./run.sh video         every frame, in order
A computer that finishes its share goes on with the frames of the others, so one missing computer is no problem.
Extra settings: --samples 96 --noise .03 --size 100 --only 0,500,1200 (just these frames) --from 0 --to 2880 --out folder"""
import bpy,sys,os,time,math
from mathutils import Matrix,Vector
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE);import walk
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:];arg=lambda k,d:A[A.index('--'+k)+1] if '--'+k in A else d
who=A[0] if A and not A[0].startswith('--') else 'all'
SHARE=dict(mac=(0,3),work=(1,4),mini=(2,))   # which of every five frames
if who!='all' and who not in SHARE:sys.exit('Use: ./run.sh video mac   or   ./run.sh video work   or   ./run.sh video mini   or   ./run.sh video')
OUT=os.path.abspath(arg('out',ROOT+'/renders/video'));os.makedirs(OUT,exist_ok=True)
if os.path.getsize(ROOT+'/bungalow_plan_a.blend')<1e6:sys.exit('bungalow_plan_a.blend is not fully downloaded. Get the project again with git clone.')
bpy.ops.wm.open_mainfile(filepath=ROOT+'/bungalow_plan_a.blend')
S=bpy.context.scene;c=S.cycles;r=S.render;dev='CPU';name=''
try:
    p=bpy.context.preferences.addons['cycles'].preferences
    for k in('METAL','OPTIX','CUDA','HIP','ONEAPI'):
        try:p.compute_device_type=k
        except TypeError:continue
        p.get_devices();g=[d for d in p.devices if d.type==k]
        if g:
            for d in p.devices:d.use=d.type==k
            dev=k;name=g[0].name;break
except Exception as e:print('no graphics chip found:',e)
c.device='GPU' if dev!='CPU' else 'CPU';c.samples=int(arg('samples',96));c.adaptive_threshold=float(arg('noise',.03));c.adaptive_min_samples=24
if hasattr(c,'denoising_use_gpu'):c.denoising_use_gpu=dev!='CPU'
r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=int(arg('size',100));r.fps=walk.FPS;r.use_persistent_data=True;r.use_file_extension=False
r.image_settings.file_format='JPEG';r.image_settings.quality=97;r.use_motion_blur=True;r.motion_blur_shutter=.45
F=walk.frames();N=len(F);I=.0254;cam=bpy.data.objects.new('Walk camera',bpy.data.cameras.new('Walk camera'));S.collection.objects.link(cam);S.camera=cam;cam.data.clip_start=.03;cam.data.clip_end=500;cam.data.sensor_width=36;cam.rotation_mode='QUATERNION'
doors=[(o,o.location.copy(),a,90) for n,a in(('Main door left',0),('Main door right',180)) for o in bpy.data.objects if o.name.startswith(n)]   # the wood and the brass handles
def pose(f):
    e=Vector(f['eye'])*I;d=Vector(f['look'])*I-e;return e,d.to_track_quat('-Z','Y')
def near(i,k):   # the frame before or after, kept inside the same shot so a cut is never blurred
    j=i+k
    if j<0 or j>=N or F[max(i,j)]['cut']:return None
    return pose(F[j])
def key(i):
    cam.animation_data_clear();p,q=pose(F[i]);b,a=near(i,-1),near(i,1)
    if not b and a:b=(p*2-a[0],q@(a[1].inverted()@q))
    if not a and b:a=(p*2-b[0],q@(b[1].inverted()@q))
    for fr,(P,Q) in((i-1,b),(i,(p,q)),(i+1,a)):
        if Q.dot(q)<0:Q=-Q
        cam.location=P;cam.rotation_quaternion=Q;cam.keyframe_insert('location',frame=fr);cam.keyframe_insert('rotation_quaternion',frame=fr)
    try:   # straight lines between the three keys
        act=cam.animation_data.action;cur=act.layers[0].strips[0].channelbag(cam.animation_data.action_slot).fcurves if hasattr(act,'layers') and act.layers else act.fcurves
        for u in cur:
            for k in u.keyframe_points:k.interpolation='LINEAR'
    except Exception:pass
def setup(i):
    f=F[i];key(i);cam.data.angle=math.radians(f['fov']);S.view_settings.exposure=f['ev'];c.seed=i*7+1+int(arg('seed',0))
    for o,l,a,b in doors:
        x=math.radians(a+(b-a)*f['door'])
        if abs(o.rotation_euler.z-x)>1e-6:o.matrix_world=Matrix.Translation(l)@Matrix.Rotation(x,4,'Z')
    S.frame_set(i)
path=lambda i:f'{OUT}/f{i:05d}.jpg'
if '--only' in A:todo=[int(x) for x in arg('only','').split(',')]
else:
    a,b=int(arg('from',0)),min(N,int(arg('to',N)));al=list(range(a,b));of=lambda k:[i for i in al if i%5 in SHARE[k]]
    if who=='all':todo=al;share=len(al)
    else:   # own share first, then the others' frames: the two laptops take the Mini's from opposite ends, and each other's from the back
        rest=dict(mac=of('mini')+of('work')[::-1],work=of('mini')[::-1]+of('mac')[::-1],mini=(of('mac')+of('work'))[::-1])[who];todo=of(who)+rest;share=len(of(who))
left=[i for i in todo if not os.path.exists(path(i)) or '--only' in A];first=set(todo[:share]) if '--only' not in A else set(todo);print(f"\nUsing {name or 'the processor'} ({dev}). {len(todo)-len(left)} of {len(todo)} frames are already done.\n>>> Getting ready. The first frame can take a few minutes, the rest are faster. Press Ctrl+C to stop, run the same line to carry on.",flush=True)
T=[];log=open(OUT+f'/progress_{who}.txt','a')
clock=lambda s:f'{int(s//3600)} h {int(s%3600//60)} min' if s>=3600 else f'{int(s//60)} min'
for i in left:
    if os.path.exists(path(i)) and '--only' not in A:continue   # the other computer's frame arrived meanwhile
    t=time.time();setup(i);r.filepath=f'{OUT}/part_{who}.jpg';bpy.ops.render.render(write_still=True);os.replace(r.filepath,path(i));T.append(time.time()-t)
    own=[k for k in first if not os.path.exists(path(k))];m=sorted(T[-40:]);m=sum(T[-40:])/len(T[-40:]) if len(T)>1 else T[0]
    msg=f"frame {i} done in {T[-1]:.0f} s, average {m:.0f} s. "+(f"This computer's share: {len(own)} frames left, about {clock(len(own)*m)}." if own else f"This computer's share is finished, now doing the others' frames ({sum(not os.path.exists(path(k)) for k in todo)} left if they stopped). If they are finished too, press Ctrl+C.");print('>>> '+msg,flush=True);log.write(time.strftime('%Y-%m-%d %H:%M ')+msg+'\n');log.flush()
print('\n>>> All done.' if '--only' not in A else 'done')
