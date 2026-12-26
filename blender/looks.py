"""How everything looks: materials, sky, cameras, garden and render settings."""
import bpy,os,math,json
import numpy as np
from mathutils import Vector,Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));IN=.0254
NICE=dict(paint='painted walls',trim='white mouldings',chevron='walnut chevron floor',walnut='walnut',stone='stone floor',wallstone='stone wall tiles',marble='marble',brass='brass',black='black metal',sofa='sofa',velvet='velvet',boucle='boucle',linen='bed linen',throw='olive throw',curtain='curtains',rug='rug',cabinet='cabinets',ceramic='ceramic',ribbed='ribbed glass',glass='glass',mirror='mirror',ashlar='grey block stone',groove='cream grooved wall',cast='cream stone trim',rubble='garden wall stone',iron='black ironwork',rooftile='roof tiles',spot='downlights',glow='lamp globes',shade='lamp shades',leaf='leaves',olive='small leaves',cream='cream walls',blush='blush walls',ceiling='ceiling',hedge='hedge',asphalt='road',grass='lawn',paving='paving',step='steps',bronze='bronze frames',doorwood='wooden door')
lin=lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
hexl=lambda h:tuple(lin(int(h[i:i+2],16)/255) for i in(1,3,5))
def img(n,cs=True):
    f=f'{ROOT}/assets/tex/{n}.jpg'
    if not os.path.exists(f):return None
    i=bpy.data.images.load(f,check_existing=True);i.colorspace_settings.name='sRGB' if cs else 'Non-Color';return i
class T:   # small helper for building shader nodes
    def __init__(s,m):m.use_nodes=True;s.t=m.node_tree;s.t.nodes.clear();s.o=s.n('OutputMaterial')
    def n(s,k,**p):
        q=s.t.nodes.new('ShaderNode'+k);ins=p.pop('i',{})
        for a,v in p.items():setattr(q,a,v)
        for a,v in ins.items():
            if hasattr(v,'is_output'):s.t.links.new(v,q.inputs[a])
            else:q.inputs[a].default_value=v
        return q
    def l(s,a,b):s.t.links.new(a,b)
SHEEN={'sofa':.35,'velvet':.9,'boucle':.5,'linen':.25,'throw':.4,'blushfab':.5,'brownfab':.5,'taupefab':.4,'curtain':.25,'rug':.4,'towel':.5,'cloth1':.3,'cloth2':.3,'cloth3':.3}
BUMP=dict(chevron=.55,walnut=.35,oak=.35,doorwood=.4,stone=.5,wallstone=.5,marble=0,rug=1.0,ashlar=1.0,groove=1.0,rubble=1.0,paving=.8,step=.6,rooftile=1.0,asphalt=1.0,grass=1.0,hedge=1.0,wood=.6,bark=1.0)
GAIN=dict(weave=1.12,herring=1.12,velvet=1.12,boucle=1.12,towel=1.12);CACHE={}
def get(mt,all_):
    n=mt['n']
    if n in CACHE:return CACHE[n]
    m=bpy.data.materials.new(NICE.get(n,n).capitalize());CACHE[n]=m;t=T(m);c=hexl(mt['c']);kind=mt.get('kind');rough=mt.get('rough',.6);m.diffuse_color=(*c,1)
    if kind in('glass','ribbed'):
        lp=t.n('LightPath');tr=t.n('BsdfTransparent',i={'Color':(.93,.96,.95,1) if kind=='glass' else (.80,.80,.77,1)})
        if kind=='glass':
            fr=t.n('LayerWeight',i={'Blend':.12});gl=t.n('BsdfGlossy',i={'Color':(1,1,1,1),'Roughness':.0 if mt.get('a',.1)<.2 else .02});k=t.n('Math',operation='MULTIPLY_ADD',i={0:fr.outputs['Fresnel'],1:.75,2:.02 if mt.get('a',.1)<.2 else .06});a=t.n('MixShader',i={0:k.outputs[0],1:tr.outputs[0],2:gl.outputs[0]})
            if mt.get('a',.1)>.2:e=t.n('BsdfTranslucent',i={'Color':(1,.95,.86,1)});a=t.n('MixShader',i={0:.10,1:a.outputs[0],2:e.outputs[0]})
        else:
            tc=t.n('TexCoord');w=t.n('TexWave',wave_type='BANDS',bands_direction='X',wave_profile='SIN',i={'Scale':.42,'Vector':tc.outputs['UV']});b=t.n('Bump',i={'Strength':.8,'Distance':.004,'Height':w.outputs[1]});g=t.n('BsdfPrincipled',i={'Base Color':(.9,.89,.86,1),'Roughness':.12,'Transmission Weight':1.0,'IOR':1.45,'Normal':b.outputs[0]});tl=t.n('BsdfTranslucent',i={'Color':(.9,.88,.84,1)});a=t.n('MixShader',i={0:.22,1:g.outputs[0],2:tl.outputs[0]})
        sh=t.n('MixShader',i={0:lp.outputs['Is Shadow Ray'],1:a.outputs[0],2:tr.outputs[0]});df=t.n('MixShader',i={0:lp.outputs['Is Diffuse Ray'],1:sh.outputs[0],2:tr.outputs[0]});t.l(df.outputs[0],t.o.inputs[0]);return m
    if mt.get('emit',0)>1:
        e=t.n('Emission',i={'Color':(*(hexl('#FFD9A8') if n!='spot' else hexl('#FFE6C8')),1),'Strength':{'spot':12,'glow':7,'flame':30,'lampwarm':4}.get(n,6)});t.l(e.outputs[0],t.o.inputs[0]);return m
    b=t.n('BsdfPrincipled');t.l(b.outputs[0],t.o.inputs[0]);I=b.inputs;I['Roughness'].default_value=rough;I['Metallic'].default_value=mt.get('metal',0);I['Base Color'].default_value=(*c,1)
    tx=mt.get('tex')
    if n in('chevron','walnut','doorwood'):c=tuple(x*k for x,k in zip(c,(.62,.55,.50)))      # deep walnut, as on the moodboard
    if n=='oak':c=tuple(x*k for x,k in zip(c,(.8,.74,.66)))
    if tx:
        uv=t.n('TexCoord').outputs['UV'];g=GAIN.get(tx,1);ci=t.n('TexImage',image=img(tx+'_color'),i={'Vector':uv});col=ci.outputs[0]
        if any(abs(x-1)>.01 for x in c) or g!=1:col=t.n('Mix',data_type='RGBA',blend_type='MULTIPLY',i={0:1.0,6:col,7:(*[x*g for x in c],1)}).outputs[2]
        t.l(col,I['Base Color']);ri=img(tx+'_rough',False);ni=img(tx+'_normal',False)
        if ri:
            r=t.n('TexImage',image=ri,i={'Vector':uv}).outputs[0]
            if n in('chevron','walnut','doorwood','oak'):r=t.n('Math',operation='ADD',i={0:r,1:0}).outputs[0]
            t.l(r,I['Roughness'])
        if ni and BUMP.get(n,.8)>0:t.l(t.n('NormalMap',i={'Strength':BUMP.get(n,.8),'Color':t.n('TexImage',image=ni,i={'Vector':uv}).outputs[0]}).outputs[0],I['Normal'])
        if n in('chevron','walnut','doorwood'):I['Coat Weight'].default_value=.22;I['Coat Roughness'].default_value=.12
        if n in('marble','stone','wallstone'):I['Coat Weight'].default_value=.35 if n=='marble' else .12;I['Coat Roughness'].default_value=.05
    if n in SHEEN:
        I['Sheen Weight'].default_value=SHEEN[n]*.5;I['Sheen Roughness'].default_value=.4;I['Sheen Tint'].default_value=(1,.97,.93,1)
        if n=='curtain':tl=t.n('BsdfTranslucent');t.l(I['Base Color'].links[0].from_socket,tl.inputs[0]);mx=t.n('MixShader',i={0:.28,1:b.outputs[0],2:tl.outputs[0]});t.l(mx.outputs[0],t.o.inputs[0])
    if n in('paint','ceiling','trim','blush','cream','taupe','flute','cast','render','garden','plaster','plinth','roof','white','cabinet'):   # fine plaster and paint texture
        ob=t.n('TexCoord').outputs['Object'];st={'cast':.55,'garden':.6,'plaster':.4,'trim':.05,'white':.04,'cabinet':.04,'flute':.05}.get(n,.16);ns=t.n('TexNoise',i={'Vector':ob,'Scale':260 if n not in('cast','garden') else 120,'Detail':4});bp=t.n('Bump',i={'Strength':st,'Distance':.0012,'Height':ns.outputs[0]});t.l(bp.outputs[0],I['Normal'])
        big=t.n('TexNoise',i={'Vector':ob,'Scale':1.4 if n not in('cast','garden') else .9,'Detail':6});v={'cast':.10,'garden':.12}.get(n,.025);mr=t.n('MapRange',i={0:big.outputs[0],1:.3,2:.7,3:1-v,4:1+v*.4});mx=t.n('Mix',data_type='RGBA',blend_type='MULTIPLY',i={0:1.0,6:(*c,1),7:mr.outputs[0]});t.l(mx.outputs[2],I['Base Color'])
        if n in('trim','white','cabinet'):I['Roughness'].default_value=.36
    if n=='brass':I['Base Color'].default_value=(.78,.55,.27,1);I['Roughness'].default_value=.22
    if n in('black','iron'):I['Roughness'].default_value=.38;I['Coat Weight'].default_value=.1
    if n=='mirror':I['Metallic'].default_value=1;I['Roughness'].default_value=0;I['Base Color'].default_value=(.93,.93,.93,1)
    if n=='ceramic':I['Coat Weight'].default_value=.6;I['Coat Roughness'].default_value=.03
    if n=='screen':I['Roughness'].default_value=.06;I['Coat Weight'].default_value=.5
    if n in('leaf','olive','palm','agave'):tl=t.n('BsdfTranslucent',i={'Color':(c[0]*1.3,c[1]*1.4,c[2]*.9,1)});mx=t.n('MixShader',i={0:.35,1:b.outputs[0],2:tl.outputs[0]});t.l(mx.outputs[0],t.o.inputs[0]);I['Roughness'].default_value=.45
    if n=='shade':tl=t.n('BsdfTranslucent',i={'Color':(1,.86,.68,1)});e=t.n('Emission',i={'Color':(1,.72,.44,1),'Strength':.7});a=t.n('MixShader',i={0:.5,1:b.outputs[0],2:tl.outputs[0]});ad=t.n('AddShader',i={0:a.outputs[0],1:e.outputs[0]});t.l(ad.outputs[0],t.o.inputs[0])
    if n=='bronze':I['Metallic'].default_value=.35
    return m
def bsdf(m):return next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m and m.node_tree else None
def recolor(m,h=.5,s=1,v=1,tint=None):
    b=bsdf(m);q=b.inputs['Base Color'];t=m.node_tree
    if not q.links:return
    src=q.links[0].from_socket;n=t.nodes.new('ShaderNodeHueSaturation');n.inputs['Hue'].default_value=h;n.inputs['Saturation'].default_value=s;n.inputs['Value'].default_value=v;t.links.new(src,n.inputs['Color']);o=n.outputs[0]
    if tint:x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;t.links.new(o,x.inputs[6]);x.inputs[7].default_value=(*tint,1);o=x.outputs[2]
    t.links.new(o,q)
def leafy(m,f=.35,v=1.):   # let light shine through leaves
    t=m.node_tree;b=bsdf(m);o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');a=b.inputs['Alpha'].links[0].from_socket if b.inputs['Alpha'].links else None;c=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
    if a:t.links.remove(b.inputs['Alpha'].links[0]);b.inputs['Alpha'].default_value=1
    b.inputs['Metallic'].default_value=0
    for l in list(b.inputs['Metallic'].links):t.links.remove(l)
    tl=t.nodes.new('ShaderNodeBsdfTranslucent')
    if c:g=t.nodes.new('ShaderNodeHueSaturation');g.inputs['Saturation'].default_value=1.1;g.inputs['Value'].default_value=1.5*v;t.links.new(c,g.inputs['Color']);t.links.new(g.outputs[0],tl.inputs[0])
    x=t.nodes.new('ShaderNodeMixShader');x.inputs[0].default_value=f;t.links.new(b.outputs[0],x.inputs[1]);t.links.new(tl.outputs[0],x.inputs[2]);r=x.outputs[0]
    if a:tr=t.nodes.new('ShaderNodeBsdfTransparent');y=t.nodes.new('ShaderNodeMixShader');t.links.new(a,y.inputs[0]);t.links.new(tr.outputs[0],y.inputs[1]);t.links.new(r,y.inputs[2]);r=y.outputs[0]
    t.links.new(r,o.inputs[0])
def fix_asset(k,me):
    ms=[m for m in me.materials if m]
    if k in('plant_tall','plant_leafy'):
        for m in ms:
            if 'leaves' in m.name.lower() or 'leaf' in m.name.lower() or bsdf(m).inputs['Alpha'].links:leafy(m,.3)
            else:recolor(m,s=.35,v=1.25)          # clay pot toned down to warm stone
    if k.startswith('fern'):[leafy(m,.4) for m in ms]
    if k=='bust':[recolor(m,s=.4,v=1.15) for m in ms]
    if k=='chandelier':
        for m in ms:
            b=bsdf(m);recolor(m,s=.75,v=1.1,tint=(1.12,1.0,.88))
            if 'bulb' in m.name.lower() or 'light' in m.name.lower():b.inputs['Emission Color'].default_value=(1,.75,.45,1);b.inputs['Emission Strength'].default_value=8
KEEP=('bust','ArmChair','Sofa_01','potted_plant_01','potted_plant_02','Chandelier')
def shrink():   # smaller pictures for the small ready-made pieces, so the file fits on GitHub
    import tempfile
    d=tempfile.mkdtemp()
    for i in list(bpy.data.images):
        if i.source!='FILE' or not i.has_data and not i.size[0] or '/assets/tex/' in i.filepath.replace(os.sep,'/'):continue
        w,h=i.size;big=any(k in i.name for k in KEEP);alpha=i.channels==4 and i.file_format=='PNG' and i.depth==32;n=1024 if big and 'diff' in i.name else 512
        if max(w,h)>n:i.scale(max(1,w*n//max(w,h)),max(1,h*n//max(w,h)))
        f=os.path.join(d,bpy.path.clean_name(i.name)+('.png' if alpha else '.jpg'));cs=i.colorspace_settings.name;i.file_format='PNG' if alpha else 'JPEG';i.filepath_raw=f;i.save(filepath=f,quality=86)
        if i.packed_file:i.unpack(method='REMOVE')
        i.filepath=f;i.reload();i.pack();i.colorspace_settings.name=cs
def fix_trees(me):
    done=set()
    for m in me:
        for x in m.materials:
            if x.name in done:continue
            done.add(x.name)
            if 'jacaranda' in x.name:   # its colour depends on point data that was dropped when thinning
                t=x.node_tree;q=next((n for n in t.nodes if n.type=='TEX_IMAGE' and n.image and 'diff' in n.image.name),None)
                if q:t.links.new(q.outputs[0],bsdf(x).inputs['Base Color'])
            if 'leaves' in x.name:recolor(x,h=.495,s=.95,v=1.15);leafy(x,.4)
# ---- garden: real grass blades near the house and leaves on the hedges, scattered by geometry nodes so the file stays small
def rv(n,k,v):next(i for i in n.inputs if i.name==k and i.enabled).default_value=v
ro=lambda n:next(o for o in n.outputs if o.enabled)
def scatter(ob,insts,density,smin,smax,seed,mat_only=None,normal_align=False,keep=True,dist=None):
    g=bpy.data.node_groups.new('Scatter '+ob.name,'GeometryNodeTree');g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=g.nodes.new;L=g.links.new;i=N('NodeGroupInput');o=N('NodeGroupOutput')
    d=N('GeometryNodeDistributePointsOnFaces');d.inputs['Density'].default_value=density;d.inputs['Seed'].default_value=seed;c=N('GeometryNodeCollectionInfo');c.inputs['Collection'].default_value=insts;c.inputs['Separate Children'].default_value=True;c.inputs['Reset Children'].default_value=True
    p=N('GeometryNodeInstanceOnPoints');p.inputs['Pick Instance'].default_value=True;L(i.outputs[0],d.inputs['Mesh']);L(d.outputs['Points'],p.inputs['Points']);L(c.outputs[0],p.inputs['Instance'])
    r=N('FunctionNodeRandomValue');r.data_type='FLOAT_VECTOR';rv(r,'Min',(-.18,-.18,0) if not normal_align else (0,0,0));rv(r,'Max',(.18,.18,6.283) if not normal_align else (6.28,6.28,6.28));e=N('FunctionNodeEulerToRotation');L(ro(r),e.inputs[0]);L(e.outputs[0],p.inputs['Rotation'])
    s=N('FunctionNodeRandomValue');rv(s,'Min',smin);rv(s,'Max',smax);L(ro(s),p.inputs['Scale']);j=N('GeometryNodeJoinGeometry')
    if keep:L(i.outputs[0],j.inputs[0])
    L(p.outputs[0],j.inputs[0]);L(j.outputs[0],o.inputs[0]);m=ob.modifiers.new('Scatter','NODES');m.node_group=g;return m
def hidden(name):
    c=bpy.data.collections.new(name);return c
def grass(S,col,J):
    import polyhaven
    old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=polyhaven.model('grass_medium_01','1k'));new=[o for o in bpy.data.objects if o not in old];lib=hidden('Grass clumps');k=0
    for o in sorted([o for o in new if o.type=='MESH'],key=lambda o:len(o.data.polygons)):
        n=len(o.data.polygons)
        if 150<n<1700 and k<7:
            w=o.matrix_world.copy();w.translation=(0,0,0);d=o.data;d.transform(w);q=bpy.data.objects.new('Grass clump',d);lib.objects.link(q);k+=1
    ms={m for q in lib.objects for m in q.data.materials}
    for m in ms:recolor(m,h=.49,s=1.0,v=1.05);leafy(m,.35)
    for o in new:bpy.data.objects.remove(o)
    print('grass clumps',k,[len(q.data.polygons) for q in lib.objects]);bpy.data.collections['Garden and street'].children.link(lib);lib.hide_render=False;excl.append(lib)
    G=-30*IN;R=[(-150,-150,-66,640),(546,-150,606,640),(-66,-150,189,-66),(309,-150,546,-66),(-66,519,546,640),(189,-106,309,-66)]
    bad=lambda a:a
    for k,(a,b,c,d) in enumerate(R):
        me=bpy.data.meshes.new('Lawn');me.from_pydata([(a*IN,b*IN,G+.002),(c*IN,b*IN,G+.002),(c*IN,d*IN,G+.002),(a*IN,d*IN,G+.002)],[],[(0,1,2,3)]) if k<5 else me
        if k<5:o=bpy.data.objects.new('Lawn grass',me);col.objects.link(o);scatter(o,lib,70,.35,.75,k,keep=False)
excl=[]
def hedges(site,coll):
    lib=hidden('Hedge leaves');rng=np.random.default_rng(4);m=bpy.data.materials.new('Hedge leaf');t=T(m);ri=t.n('ObjectInfo');cr=t.n('ValToRGB',i={0:ri.outputs['Random']});e=cr.color_ramp.elements;e[0].color=(.035,.085,.018,1);e[1].color=(.12,.21,.045,1);b=t.n('BsdfPrincipled',i={'Base Color':cr.outputs[0],'Roughness':.42});tl=t.n('BsdfTranslucent',i={'Color':cr.outputs[0]});x=t.n('MixShader',i={0:.3,1:b.outputs[0],2:tl.outputs[0]});t.l(x.outputs[0],t.o.inputs[0])
    for k in range(4):   # small sprigs of eleven leaves
        V=[];F=[]
        for i in range(11):
            a=rng.uniform(0,6.28);el=rng.uniform(-.6,1.2);d=np.array([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]);s=np.cross(d,[0,0,1]);s/=np.linalg.norm(s)+1e-6;u=np.cross(s,d);p=d*rng.uniform(.004,.03);l=rng.uniform(.026,.042);w=l*.27;n=len(V)
            V+=[p,p+d*l*.45+s*w+u*.003,p+d*l+u*-.004,p+d*l*.45-s*w+u*.003,p+d*l*.5-u*.002];F+=[(n,n+1,n+4),(n+1,n+2,n+4),(n+2,n+3,n+4),(n+3,n,n+4)]
        me=bpy.data.meshes.new('Sprig');me.from_pydata([tuple(v) for v in V],[],F);me.materials.append(m);me.polygons.foreach_set('use_smooth',[True]*len(F));lib.objects.link(bpy.data.objects.new('Sprig',me))
    site.children.link(lib);excl.append(lib)
    for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('- hedge')]:scatter(o,lib,700 if 'Garden' in ' '.join(c.name for c in o.users_collection) or 1 else 500,.8,1.5,5,normal_align=True)
def sky_file(name='kloofendal_48d_partly_cloudy_puresky'):   # smaller copy of the sky, kept with the project
    f=f'{ROOT}/assets/sky_{name}.exr'
    if not os.path.exists(f):
        import polyhaven
        i=bpy.data.images.load(polyhaven.hdri(name,'4k'));r=bpy.context.scene.render.image_settings;r.file_format='OPEN_EXR';r.color_mode='RGB';r.color_depth='16';r.exr_codec='DWAA';i.colorspace_settings.name='Linear Rec.709';i.save_render(f,scene=bpy.context.scene);bpy.data.images.remove(i)
    return f
def world(S,hdr):
    w=bpy.data.worlds.new('Sky');S.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();i=bpy.data.images.load(hdr);i.colorspace_settings.name='Linear Rec.709'
    W,H=i.size;a=np.empty(W*H*4,np.float32);i.pixels.foreach_get(a);l=a.reshape(H,W,4)[...,:3].mean(2);y,x=np.unravel_index(np.argmax(l),l.shape);az=(x+.5)/W;el=((y+.5)/H-.5)*180   # find the sun in the picture
    cur=-(az-.5)*2*math.pi;want=math.atan2(-.72,.50);rot=cur-want        # turn the sky so the sun stands in front of the house, to the right
    c=t.nodes.new('ShaderNodeTexCoord');m=t.nodes.new('ShaderNodeMapping');m.inputs['Rotation'].default_value=(0,0,rot);e=t.nodes.new('ShaderNodeTexEnvironment');e.image=i;b=t.nodes.new('ShaderNodeBackground');o=t.nodes.new('ShaderNodeOutputWorld');b.inputs[1].default_value=1.0
    for p,q in((c.outputs['Generated'],m.inputs['Vector']),(m.outputs[0],e.inputs[0]),(e.outputs[0],b.inputs[0]),(b.outputs[0],o.inputs[0])):t.links.new(p,q)
    w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=4096;print('sun in sky picture: az',round(az,3),'height',round(el,1),'max',l.max());S['sun_height']=el
# name, eye, target (plan inches), lens angle, brightness (stops), floor
VIEW=[('01 Outside, front corner',(985,-720,44),(262,50,142),45,-.1),('02 Outside, front',(240,-1010,70),(240,0,150),42,-.1),('03 Outside, from above',(1010,-640,640),(262,190,140),36,-.1),('04 Outside, back corner',(1010,1010,520),(262,250,140),34,.3),
('10 Living room',(262,190,60),(70,62,40),74,1.85),('11 Living room, TV wall',(28,40,60),(230,220,44),74,1.85),('12 Kitchen',(306,326,61),(446,428,44),70,1.85),('13 Dining area',(214,312,60),(300,412,40),72,1.85),('14 Bedroom 1',(160,316,60),(50,400,36),74,1.85),('15 Bedroom 2',(324,138,60),(452,48,38),74,1.75),('16 Toilet, ground floor',(347,167,60),(420,214,38),86,1.1),('17 Powder room',(352,286,60),(414,234,38),86,1.1),('18 Storage',(84,214,60),(30,286,42),80,1.5),('19 Stairs',(270,244,58),(142,240,70),66,2.0),
('20 Upper hall',(262,160,188),(238,330,172),76,1.9),('21 New bedroom',(186,186,188),(40,60,160),74,1.7),('22 New bedroom, closet side',(20,176,188),(196,50,164),74,1.7),('23 Walk-in closet, new bedroom',(168,38,184),(282,43,162),64,1.3),('24 Walk-in closet, front right bedroom',(318,121,184),(204,115,162),56,1.3),('25 Bath, new bedroom',(36,254,187),(93,222,164),84,1.1),('26 Front right bedroom',(341,144,187),(452,48,162),74,1.7),('27 Back right bedroom',(446,430,187),(352,268,164),76,1.75),('28 Master toilet',(312,356,187),(214,430,160),80,1.1),('29 Pooja',(159,346,186),(159,440,172),70,1.3),('30 Store',(98,306,187),(30,440,166),78,1.6),('31 Toilet, front right bedroom',(347,167,187),(420,214,164),86,1.1),
('40 Open roof',(470,40,316),(190,250,286),64,.1),('41 Stair hall inside',(268,284,312),(130,214,270),76,1.9)]
def cameras(S,col,J):
    for n,e,t,f,ev in VIEW:
        c=bpy.data.cameras.new(n);c.lens_unit='FOV';c.angle=math.radians(f);c.clip_start=.03;c.clip_end=2000;c.dof.use_dof=False;o=bpy.data.objects.new(n,c);o.location=[v*IN for v in e];d=Vector([(b-a)*IN for a,b in zip(e,t)]);o.rotation_euler=d.to_track_quat('-Z','Y').to_euler();o['brightness']=ev;col.objects.link(o)
        if n[:2]=='01':S.camera=o
    c=bpy.data.cameras.new('cut');c.lens_unit='FOV';c.angle=math.radians(40);c.clip_end=2000;o=bpy.data.objects.new('50 From above, roof off',c);o.location=(240*IN,-420*IN,1130*IN);o.rotation_euler=(Vector((240*IN,190*IN,126*IN))-o.location).to_track_quat('-Z','Y').to_euler();o['brightness']=.3;col.objects.link(o)
    q=o.copy();q.data=o.data;q.name='51 From above, ground floor';q.location.z-=126*IN;col.objects.link(q)
def settings(S):
    S.render.engine='CYCLES';c=S.cycles;c.samples=512;c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=12;c.diffuse_bounces=6;c.glossy_bounces=5;c.transmission_bounces=8;c.transparent_max_bounces=24;c.sample_clamp_indirect=6;c.caustics_reflective=False;c.caustics_refractive=False;c.blur_glossy=.6;c.use_light_tree=True;c.preview_samples=48;c.use_preview_denoising=True
    r=S.render;r.resolution_x=1920;r.resolution_y=1080;r.use_persistent_data=True;r.image_settings.file_format='PNG';S.view_settings.view_transform='AgX'
    try:S.view_settings.look='AgX - Medium High Contrast'
    except TypeError:pass
    S.unit_settings.system='IMPERIAL';S.unit_settings.length_unit='FEET';S.frame_end=1
    vl=bpy.context.view_layer
    def walk(l):
        if l.collection in excl:l.exclude=False;l.hide_viewport=False
        for k in l.children:walk(k)
    walk(vl.layer_collection)
    for l in excl:
        for o in l.objects:o.location=(0,0,-60)   # originals stay out of sight
    S['about']='Bungalow, Sagaon. Plan A. Choose a camera in the Cameras collection, press Ctrl+Numpad 0, then F12.'
