"""Renders pictures from the saved .blend. Uses the Mac's graphics chip when there is one, otherwise the processor.
   blender -b bungalow_plan_a.blend --python blender/render.py -- --cam 10,12 --samples 512 --size 100
   python3 blender/render.py --cam all --samples 64 --size 50"""
import bpy,sys,os,time,math
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
arg=lambda k,d:A[A.index('--'+k)+1] if '--'+k in A else d
if not bpy.data.filepath:bpy.ops.wm.open_mainfile(filepath=arg('file',ROOT+'/bungalow_plan_a.blend'))
S=bpy.context.scene;c=S.cycles;dev='CPU'
try:
    p=bpy.context.preferences.addons['cycles'].preferences
    for k in('METAL','OPTIX','CUDA','HIP','ONEAPI'):
        try:p.compute_device_type=k
        except TypeError:continue
        p.get_devices();g=[d for d in p.devices if d.type==k]
        if g:
            for d in p.devices:d.use=d.type==k
            dev=k;break
except Exception as e:print('processor only:',e)
c.device='GPU' if dev!='CPU' else 'CPU';c.samples=int(arg('samples',512));S.render.resolution_percentage=int(arg('size',100));c.adaptive_threshold=float(arg('noise',.02));out=arg('out',ROOT+'/renders');os.makedirs(out,exist_ok=True);want=arg('cam','all').split(',')
print('rendering with',dev)
def show(cut):
    for l in bpy.context.view_layer.layer_collection.children:
        if l.name in('Upper floor','Roof and stair hall','Ceiling lights'):l.exclude=bool(cut) and (l.name!='Upper floor' or cut==2)
for o in sorted([o for o in S.objects if o.type=='CAMERA'],key=lambda o:o.name):
    if want!=['all'] and not any(o.name.startswith(w) for w in want):continue
    t=time.time();show({'50':1,'51':2}.get(o.name[:2],0));S.camera=o;S.view_settings.exposure=o.get('brightness',0)+float(arg('ev',0));S.render.filepath=f"{out}/{o.name.replace(',','').replace(' ','_')}.png";bpy.ops.render.render(write_still=True);print(o.name,round(time.time()-t),'s',flush=True)
show(False)
