"""Thins a very heavy free tree model down to something a laptop can handle. Result: assets/trees.blend. Needs scipy."""
import bpy,sys,os,numpy as np
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,ROOT+'/tools');import polyhaven
def go(src,out,keep,grow,br,trunk):
    old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=polyhaven.model(src,'1k'));o=[x for x in bpy.data.objects if x not in old and x.type=='MESH'][0];o.data.transform(o.matrix_world);o.parent=None;o.matrix_world.identity();me=o.data;mats=[m for m in me.materials];me.calc_loop_triangles()
    nt=len(me.loop_triangles);T=np.empty(nt*3,np.int32);me.loop_triangles.foreach_get('vertices',T);T=T.reshape(-1,3);L=np.empty(nt*3,np.int32);me.loop_triangles.foreach_get('loops',L);M=np.empty(nt,np.int32);me.loop_triangles.foreach_get('material_index',M);V=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',V);V=V.reshape(-1,3);U=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',U);U=U.reshape(-1,2)[L].reshape(-1,3,2)
    res=[]
    for mi,m in enumerate(mats):
        t=T[M==mi];u=U[M==mi];kind='leaves' if 'leaves' in m.name else 'trunk' if 'trunk' in m.name else 'twigs'
        us,inv=np.unique(t,return_inverse=True);v=V[us].copy();t=inv.reshape(-1,3)
        # weld by position so loose pieces are found correctly
        key=np.round(v*2e4).astype(np.int64);_,w=np.unique(key,axis=0,return_inverse=True);w=w.ravel()
        if kind!='trunk':
            n=w.max()+1;tt=w[t];g=coo_matrix((np.ones(len(tt)*2),(np.r_[tt[:,0],tt[:,1]],np.r_[tt[:,1],tt[:,2]])),shape=(n,n));nc,lab=connected_components(g,directed=False);lab=lab[w];rng=np.random.default_rng(3);cnt=np.bincount(lab,minlength=nc)
            print(src,kind,'tris',len(t),'pieces',nc,'verts per piece',np.percentile(cnt,[5,50,95]),flush=True)
            if kind=='leaves':
                k=rng.random(nc)<keep;c=np.stack([np.bincount(lab,v[:,i],nc) for i in range(3)],1)/cnt[:,None];v=c[lab]+(v-c[lab])*grow;s=k[lab][t[:,0]]
            else:
                ext=np.zeros(nc);lo=np.full((nc,3),1e9);hi=np.full((nc,3),-1e9);np.minimum.at(lo,lab,v);np.maximum.at(hi,lab,v);ext=np.linalg.norm(hi-lo,axis=1);k=ext>np.quantile(ext,1-br[1]);s=k[lab][t[:,0]]
            t=t[s];u=u[s]
        us,inv=np.unique(t,return_inverse=True);v=v[us];t=inv.reshape(-1,3);nm=bpy.data.meshes.new(out+'_'+kind);nm.from_pydata(v.tolist(),[],t.tolist());uv=nm.uv_layers.new(name='uv');uv.data.foreach_set('uv',u.reshape(-1).astype(np.float32));nm.materials.append(m);ob=bpy.data.objects.new(nm.name,nm);bpy.context.scene.collection.objects.link(ob)
        r=dict(trunk=trunk,twigs=br[0]).get(kind,1)
        if r<1:
            wd=ob.modifiers.new('w','WELD');wd.merge_threshold=1e-4;d=ob.modifiers.new('d','DECIMATE');d.ratio=r
        dg=bpy.context.evaluated_depsgraph_get();e=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),depsgraph=dg);ob.modifiers.clear();ob.data=e;e.polygons.foreach_set('use_smooth',np.ones(len(e.polygons),bool));print('  ',kind,'->',len(e.polygons),flush=True);res.append(ob)
    bpy.data.objects.remove(o);bpy.ops.object.select_all(action='DESELECT')
    for r in res:r.select_set(True)
    bpy.context.view_layer.objects.active=res[0];bpy.ops.object.join();a=bpy.context.view_layer.objects.active;a.name=a.data.name=out;P=np.empty(len(a.data.vertices)*3,np.float32);a.data.vertices.foreach_get('co',P);P=P.reshape(-1,3);lo=P.min(0);hi=P.max(0);from mathutils import Matrix
    b=P[P[:,2]<lo[2]+.4];c=b.mean(0);a.data.transform(Matrix.Translation((-c[0],-c[1],-lo[2])));a['height']=float(hi[2]-lo[2]);print(out,'polys',len(a.data.polygons),'size m',(hi-lo).round(2),flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
go('jacaranda_tree','tree_big',.06,3.1,(.07,.45),.25);go('tree_small_02','tree_small',.05,3.8,(.12,.5),.35)
for i in bpy.data.images:
    if i.has_data:i.pack()
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/assets/trees.blend',compress=True);print(os.path.getsize(ROOT+'/assets/trees.blend')/1e6,'MB')
