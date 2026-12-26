"""Loads the ready-made models listed in assets/manifest.json, all in the same form: joined, metres, z up, origin at the base.
   Run on its own it also writes the light copies used by the browser version (assets/web)."""
import bpy,json,os,sys,math,glob
from mathutils import Vector,Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.join(ROOT,'tools'));import polyhaven
MAN={k:v for k,v in json.load(open(ROOT+'/assets/manifest.json')).items() if k[0]!='_'};RES=os.environ.get('ASSET_RES','1k')
def load(k,res=None):
    m=MAN[k];f=polyhaven.model(m['src'],res or RES);old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f);new=[o for o in bpy.data.objects if o not in old];ob=sorted([o for o in new if o.type=='MESH'],key=lambda o:o.name)
    if 'island' in m:keep=ob[m['island']];ob=[keep]
    for o in ob:
        w=o.matrix_world.copy();o.parent=None;o.data=o.data.copy() if o.data.users>1 else o.data;o.data.transform(w);o.matrix_world=Matrix()
    bpy.ops.object.select_all(action='DESELECT')
    for o in ob:o.select_set(True)
    bpy.context.view_layer.objects.active=ob[0]
    if len(ob)>1:bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active
    for n in new:
        try:
            if n!=o:bpy.data.objects.remove(n)
        except ReferenceError:pass
    o.data.transform(Matrix.Rotation(math.radians(m.get('rz',0)),4,'Z')@Matrix.Scale(m.get('s',1),4));V=[v.co for v in o.data.vertices];lo=[min(v[i] for v in V) for i in range(3)];hi=[max(v[i] for v in V) for i in range(3)];org=m.get('origin','base')
    c=Vector(((lo[0]+hi[0])/2,lo[1] if org=='back' else (lo[1]+hi[1])/2,hi[2] if org=='top' else lo[2]));o.data.transform(Matrix.Translation(-c));o.name=o.data.name='asset_'+k;o['size_in']=[round((hi[i]-lo[i])/.0254,2) for i in range(3)];return o
if __name__=='__main__':
    os.makedirs(ROOT+'/assets/web',exist_ok=True);import numpy as np;info={}
    for k in (sys.argv[1:] or MAN):
        if k not in MAN:continue
        bpy.ops.wm.read_factory_settings(use_empty=True);o=load(k,'1k');me=o.data;n0=len(me.polygons);slots=[s.material for s in o.material_slots]
        d=o.modifiers.new('t','TRIANGULATE');r=MAN[k]['w']/max(1,n0)
        if r<1:d=o.modifiers.new('d','DECIMATE');d.ratio=r
        dg=bpy.context.evaluated_depsgraph_get();e=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg);e.calc_loop_triangles();uv=e.uv_layers.active.data;nl=e.corner_normals;parts=[]
        for si,mt in enumerate(slots):
            img=None;alpha=False;met=0;ro=.6
            for nd in mt.node_tree.nodes:
                if nd.type=='BSDF_PRINCIPLED':
                    s=nd.inputs['Base Color'];q=s.links[0].from_node if s.links else None
                    while q and q.type!='TEX_IMAGE':q=next((i.links[0].from_node for i in q.inputs if i.links),None)
                    img=q.image if q else None;alpha=bool(nd.inputs['Alpha'].links)
                    mi=nd.inputs['Metallic'];ri=nd.inputs['Roughness'];arm=None
                    if mi.links or ri.links:
                        q=(mi.links or ri.links)[0].from_node
                        while q and q.type!='TEX_IMAGE':q=next((i.links[0].from_node for i in q.inputs if i.links),None)
                        if q:a=np.empty(q.image.size[0]*q.image.size[1]*4,np.float32);q.image.pixels.foreach_get(a);a=a.reshape(-1,4);ro=float(a[:,1].mean());met=float(a[:,2].mean()) if mi.links else 0
            P=[];N=[];U=[];I=[];K={}
            for t in e.loop_triangles:
                if t.material_index!=si:continue
                for li in t.loops:
                    v=e.loops[li].vertex_index;u=uv[li].uv;n=nl[li].vector;kk=(v,round(u[0],3),round(u[1],3),round(n[0],1),round(n[1],1))
                    if kk not in K:K[kk]=len(P)//3;P+=[round(c/.0254,3) for c in e.vertices[v].co];N+=[round(c,2) for c in n];U+=[round(u[0],4),round(u[1],4)]
                    I.append(K[kk])
            if not I:continue
            nm=f'{k}_{si}' if len(slots)>1 else k
            if img:
                i2=img.copy();sz=512 if max(o['size_in'])>14 else 256;i2.scale(sz,sz);S=bpy.context.scene;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA' if alpha else 'RGB';S.view_settings.view_transform='Standard';i2.save_render(f'{ROOT}/assets/web/{nm}.png',scene=S)
            parts.append(dict(name=nm,tex=bool(img),alpha=alpha,metal=round(met,2),rough=round(ro,2),p=P,n=N,uv=U,i=I))
        json.dump(dict(size=list(o['size_in']),parts=parts),open(f'{ROOT}/assets/web/{k}.json','w'),separators=(',',':'));print(k,list(o['size_in']),[(p['name'],len(p['i'])//3,p['alpha'],p['metal'],p['rough']) for p in parts],flush=True)
