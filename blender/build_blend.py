"""Builds bungalow_plan_10.blend (or PLAN=plan_a: bungalow_plan_a.blend) from the model files in out/ (made by model/scene.mjs).
   Mac:    /Applications/Blender.app/Contents/MacOS/Blender -b --python blender/build_blend.py
   Linux:  python3 blender/build_blend.py       (pip install bpy)"""
import bpy,json,os,sys,math,time
import numpy as np
from mathutils import Matrix,Vector
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path[:0]=[HERE,ROOT+'/tools'];import assets,polyhaven,looks
IN=.0254;OUT=os.environ.get('BLEND') or ROOT+'/bungalow_'+os.environ.get('PLAN','plan_10')+'.blend';t0=time.time();log=lambda *a:print(f'[{time.time()-t0:5.0f}s]',*a,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.name='Plan A'
J=json.load(open(ROOT+'/out/blender/scene.json'));V=np.fromfile(ROOT+'/out/blender/v.bin',np.float32).reshape(-1,10);I=np.fromfile(ROOT+'/out/blender/i.bin',np.uint32).reshape(-1,3).astype(np.int64)
P=np.stack([V[:,0],-V[:,2],V[:,1]],1);N=np.stack([V[:,3],-V[:,5],V[:,4]],1);UV=V[:,6:8]
# ---- collections
GN=dict(gf='Ground floor',ff='Upper floor',roof='Roof and stair hall',hang='Ceiling lights',site='Garden and street',doorL='Ground floor',doorR='Ground floor');C={}
def coll(*path):
    k=path
    if k in C:return C[k]
    c=bpy.data.collections.new(path[-1] if len(path)==1 else f'{path[-1]} ({path[0]})' if path[-1] in('Other',) else path[-1]);(coll(*path[:-1]) if len(path)>1 else S.collection).children.link(c);C[k]=c;return c
for g in('Ground floor','Upper floor','Roof and stair hall','Ceiling lights','Garden and street','Lights','Cameras'):coll(g)
# ---- meshes: one object per room and material
mats=J['mats'];M={};bins={}
label=lambda r:J['rooms'][r]['label'] if r in J['rooms'] else 'Walls and outside'
for p in J['parts']:
    if 'a' in p or 't' in p:continue                 # ready-made models and trees come in at full detail below
    g=J['groups'][p['g']];r=J['roomNames'][p['r']] if p['r']>=0 else '';bins.setdefault((g,r,p['m']),[]).append(p)
def mesh(name,parts,mt):
    vi=np.concatenate([np.arange(p['v0'],p['v0']+p['n']) for p in parts]);ti=np.concatenate([np.arange(p['i0']//3,(p['i0']+p['ni'])//3) for p in parts]);T=I[ti];mp=np.full(int(vi.max())+1,-1,np.int64);mp[vi]=np.arange(len(vi));T=mp[T];co=P[vi];no=N[vi];uv=UV[vi]
    a=co[T[:,1]]-co[T[:,0]];b=co[T[:,2]]-co[T[:,0]];cr=np.cross(a,b);ok=np.linalg.norm(cr,axis=1)>1e-12;T=T[ok]
    # weld points that share position, normal and uv
    key=np.c_[np.round(co*2e4),np.round(no*200),np.round(uv*2e3)].astype(np.int64);_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();T=inv[T];co=co[first];no=no[first];uv=uv[first]
    good=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]);T=T[good];m=bpy.data.meshes.new(name);n=len(T)
    m.vertices.add(len(co));m.vertices.foreach_set('co',co.astype(np.float32).ravel());m.loops.add(n*3);m.loops.foreach_set('vertex_index',T.astype(np.int32).ravel());m.polygons.add(n);m.polygons.foreach_set('loop_start',np.arange(0,n*3,3,dtype=np.int32));m.update(calc_edges=True)
    if mt.get('tex') or mt.get('kind')=='ribbed':m.uv_layers.new(name='UVMap').data.foreach_set('uv',uv[T.ravel()].astype(np.float32).ravel())
    m.polygons.foreach_set('use_smooth',np.ones(n,bool));l=np.linalg.norm(no,axis=1,keepdims=True)
    # dense shapes shade well without stored normals, and the file stays smaller
    if mt['n'] not in('olive','leaf','iron','hedge','wood','linen','throw','sofa','velvet','palm','agave'):m.normals_split_custom_set_from_vertices((no/np.maximum(l,1e-6)).tolist())
    m.materials.append(looks.get(mt,mats));m.validate();return m
for (g,r,mi),ps in bins.items():
    mt=mats[mi]
    if mt.get('kind')=='cap':continue
    o=bpy.data.objects.new(f"{label(r)} - {looks.NICE.get(mt['n'],mt['n'])}",mesh(mt['n'],ps,mt));coll(GN[g],label(r) if r else 'Walls and outside' if g!='site' else 'Ground').objects.link(o)
    if g.startswith('door'):
        q=J['pivots'][g];piv=Vector((q['p'][0],-q['p'][2],q['p'][1]));o.matrix_world=Matrix.Translation(piv)@Matrix.Rotation(math.radians(q['closed' if '--open' not in sys.argv else 'open']),4,'Z');o.name='Main door '+('left' if g=='doorL' else 'right')
log('meshes',len(bins))
# ---- ready-made models, one mesh shared by all copies
lib=bpy.data.collections.new('_library');DATA={}
K=Matrix.Scale(IN,4);KI=Matrix.Scale(1/IN,4)
def soft(k):   # pillows, duvet and throw from the cloth simulation, one mesh for all beds
    j=json.load(open(f'{ROOT}/assets/soft/{k}.json'));T=np.array(j['i']).reshape(-1,3);co=np.array(j['p'],np.float32).reshape(-1,3)*IN;uv=np.array(j['uv'],np.float32).reshape(-1,2)/10.7
    _,f,inv=np.unique(np.round(co*2e4).astype(int),axis=0,return_index=True,return_inverse=True);Q=inv.ravel()[T];m=bpy.data.meshes.new('cloth '+k);m.from_pydata(co[f].tolist(),[],Q.tolist());u=m.uv_layers.new(name='UVMap');u.data.foreach_set('uv',uv[T.ravel()].ravel());m.polygons.foreach_set('use_smooth',np.ones(len(T),bool));m.materials.append(None);return m
BY={m['n']:m for m in mats}
for p in J['placements']:
    c=p.get('cloth');key=('soft ' if c else '')+p['k']
    if key not in DATA:
        if c:DATA[key]=soft(p['k'])
        else:
            bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection;o=assets.load(p['k']);DATA[key]=o.data;looks.fix_asset(p['k'],o.data);bpy.data.objects.remove(o)
    e=p['m'];m=Matrix([[e[r+4*q] for q in range(4)] for r in range(4)]);o=bpy.data.objects.new(f"{label(p['room'])} - {p['k'].replace('_',' ')}",DATA[key]);o.matrix_world=K@m@KI;coll(GN[p['g']],label(p['room']) if p['room'] else 'Walls and outside' if p['g']!='site' else 'Ground').objects.link(o)
    if c:o.material_slots[0].link='OBJECT';o.material_slots[0].material=looks.get(BY[c],mats)
looks.shrink()
log('ready-made pieces',len(J['placements']),'kinds',len(DATA))
# ---- trees
with bpy.data.libraries.load(ROOT+'/assets/trees.blend') as (a,b):b.meshes=[m for m in a.meshes if m in('tree_big','tree_small')]
TR={m.name:m for m in b.meshes};looks.fix_trees(TR.values());looks.shrink();rng=np.random.default_rng(12)
for k,t in enumerate(J['trees']):
    m=TR['tree_big' if k%3 else 'tree_small'];z=max(v[2] for v in m.vertices[0:1] and [m.vertices[i].co for i in range(0,len(m.vertices),50)]);s=t['h']*IN/z*float(rng.uniform(.95,1.12));o=bpy.data.objects.new('Tree',m);o.location=(t['x']*IN,t['y']*IN,t.get('z',-30)*IN);o.rotation_euler[2]=float(rng.uniform(0,6.28));o.scale=(s,s,s);coll('Garden and street','Trees').objects.link(o)
looks.grass(S,coll('Garden and street','Ground'),J);looks.hedges(coll('Garden and street'),coll)
log('garden')
# ---- lamps
L={}
for k,l in enumerate(J['lights']):
    g=J['groups'][l['g']];x,y,z=l['p'][0],-l['p'][2],l['p'][1];down=l['s']==1;pw=max(l['c']);key=(down,round(pw,2),round(l['r'],3))
    if key not in L:
        d=bpy.data.lights.new(('Downlight' if down else 'Lamp')+f' {pw:.2f}','SPOT' if down else 'POINT');d.color=(1,.87,.73) if down else (1,.77,.54);d.energy=(26 if down else 9)*pw;d.shadow_soft_size=.035 if down else max(.02,l['r'])
        if down:d.spot_size=math.radians(112);d.spot_blend=.75
        L[key]=d
    o=bpy.data.objects.new(L[key].name,L[key]);o.location=(x,y,z-(.02 if down else 0));coll('Lights',{'gf':'Ground floor lights','ff':'Upper floor lights','hang':'Ceiling light sources','roof':'Roof lights'}.get(g,'Other lights')).objects.link(o)
looks.world(S,looks.sky_file());looks.cameras(S,coll('Cameras'),J);looks.settings(S)
for i in bpy.data.images:
    if i.source=='FILE' and not i.packed_file:
        try:i.pack()
        except RuntimeError as e:print('pack',i.name,e)
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True);log('saved',round(os.path.getsize(OUT)/1e6,1),'MB','objects',len(bpy.data.objects),'tris',sum(len(m.polygons) for m in bpy.data.meshes))
