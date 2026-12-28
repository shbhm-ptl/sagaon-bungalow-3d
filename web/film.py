"""Films a walk through Plan 10 straight from the 3D page: 1280 x 720, 24 frames a second, about an hour on two processor cores.
  python3 web/film.py check          is the camera clear of walls and furniture?
  python3 web/film.py look 0 200 ..  draw just these frames, to /tmp/film/look
  python3 web/film.py run            film everything. Finished scenes are kept, so it can be stopped and started again
  python3 web/film.py join           put the scenes together with the room names -> renders/Sagaon Bungalow Plan 10 walkthrough.mp4
The page has to be built first (./run.sh web)."""
import sys,os,json,subprocess,base64,time,math
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';sys.path.insert(0,R+'blender');import walk
W,H,FPS=1280,720,24;TMP='/tmp/film/';os.makedirs(TMP+'look',exist_ok=True);P=json.load(open(R+'plans/plan_10.json'))
O=lambda *p:list(p)
# seconds, lens angle (up and down), points the camera glides through: eye x,y,z and the point looked at, in plan inches. n = name shown on screen
S=[
 dict(n='Outside',s=6.5,fov=38,p=O((-430,-700,62,225,70,178),(-120,-770,58,240,50,170),(170,-690,48,242,20,140))),
 dict(n='',s=6.5,fov=(38,40,54),p=O((170,-690,48,242,20,140),(232,-480,38,241,10,92),(240,-250,34,240,20,76),(240,-108,36,240,50,64),(240,-60,60,240,80,60))),
 dict(n='Living room',s=11,fov=54,p=O((240,-60,60,240,80,60),(241,6,62,222,110,58),(246,60,62,170,100,54),(252,112,62,100,96,50),(258,152,62,66,104,50),(263,186,62,54,160,54),(264,204,62,110,228,60))),
 dict(n='Kitchen and dining',s=9,fov=54,p=O((264,204,62,110,228,60),(263,232,62,236,330,56),(261,272,62,258,400,46),(264,314,62,320,425,43),(298,328,62,424,424,43),(332,332,62,446,404,45),(336,362,62,455,396,46))),
 dict(n='Bedroom 1',s=4.5,fov=54,p=O((168,322,62,46,392,40),(160,334,62,44,376,40),(150,344,62,40,356,40))),
 dict(n='Bedroom 2',s=4.5,fov=54,p=O((320,142,62,440,96,43),(332,128,62,460,78,42),(342,110,62,462,64,43))),
 dict(n='Bathroom 2',s=3,fov=62,p=O((351,169,62,424,212,46),(357,173,62,426,212,46))),
 dict(n='Up the stairs',s=10,fov=58,p=O((96,142,62,33,215,66),(54,158,62,33,250,80),(34,182,64,36,280,102),(33,214,83,62,291,122),(34,244,103,112,280,140),(42,264,103,166,268,160),(62,267,109,232,267,186),(110,267,138,282,267,206),(165,267,170,284,262,212),(216,267,200,280,246,210),(248,262,208,266,212,200))),
 dict(n='Bedroom 5',s=8.5,fov=54,p=O((248,262,208,266,212,200),(252,234,208,234,180,196),(243,204,208,204,164,192),(225,179,208,150,138,188),(198,170,208,92,108,186),(172,164,208,42,92,184),(154,150,208,30,84,182),(142,136,208,40,30,186))),
 dict(n='Walk-in closet 5',s=4.5,fov=60,p=O((166,46,208,240,38,188),(188,41,208,262,32,186),(212,38,207,279,34,184))),
 dict(n='Bathroom 5',s=3,fov=66,p=O((24,204,209,42,284,184),(25,211,209,42,287,182))),
 dict(n='Bedroom 4',s=4.5,fov=54,p=O((342,140,208,452,50,189),(346,124,208,458,54,188),(350,106,208,462,60,188))),
 dict(n='Bathroom 3',s=3,fov=62,p=O((300,241,209,420,268,190),(308,244,209,422,268,189))),
 dict(n='Bedroom 3',s=4.5,fov=54,p=O((303,392,208,425,326,190),(316,390,208,432,322,189),(330,384,208,442,318,189))),
 dict(n='Walk-in closet 3',s=3,fov=60,p=O((276,399,208,200,399,190),(264,399,208,200,399,188))),
 dict(n='Pooja',s=3.5,fov=(54,48),p=O((159,330,208,159,440,196),(159,351,207,159,440,194))),
 dict(n='Up to the roof',s=4.2,fov=58,p=O((256,226,208,180,218,228),(229,219,210,110,218,252),(178,218,244,80,222,280),(140,218,270,74,226,300))),
 dict(n='',s=4.8,fov=58,p=O((106,267,283,226,268,336),(126,267,284,236,268,340),(170,267,315,264,268,358),(214,267,345,268,276,358),(246,263,357,262,300,354))),
 dict(n='Roof terrace',s=7,fov=54,p=O((474,-18,356,250,150,346),(420,-24,356,245,160,347),(345,-8,356,238,170,347),(302,28,356,226,172,346))),
 dict(n='Solar panels and sunroof',s=5,fov=44,out=1,p=O((120,760,520,236,300,318),(330,760,530,246,290,314),(560,740,560,254,275,306))),
 dict(n='',s=9.5,fov=(44,38,36),out=1,p=O((560,740,560,254,275,306),(940,560,640,262,225,262),(1150,60,570,262,190,236),(1060,-600,290,260,110,200),(980,-760,90,258,78,178))),
]
CONT={1,2,3,8,20}   # these carry straight on from the scene before
def frames():
    walk.FPS=FPS;walk.CONT=set();o=[]
    for i,s in enumerate(S):s['k']=i
    walk.SHOTS=[dict(s,n=i,ev=0) for i,s in enumerate(S)];walk.CONT={i for i in CONT};F=walk.frames()
    for f in F:f['door']=0
    return F
def scenes(F):
    st=[i for i,f in enumerate(F) if f['cut']]+[len(F)];return [(a,b) for a,b in zip(st,st[1:])]
JS=r"""(()=>{const A=window.APP,T=A.T,IN=.0254,G=A.groups,cells=new Map();
// every mesh in pieces of about 3 metres, so the parts outside the picture are skipped
const cut=m=>{const g=m.geometry,ix=g.index?.array;if(!ix||ix.length<1500||m.isReflector)return;const P=g.attributes.position.array,B={};for(let i=0;i<ix.length;i+=3){const a=ix[i]*3,b=ix[i+1]*3,c=ix[i+2]*3,k=Math.floor((P[a]+P[b]+P[c])/9.6)+','+Math.floor((P[a+1]+P[b+1]+P[c+1])/9)+','+Math.floor((P[a+2]+P[b+2]+P[c+2])/9.6);(B[k]??=[]).push(ix[i],ix[i+1],ix[i+2])}
 for(const k in B){const h=new T.BufferGeometry();for(const n in g.attributes)h.setAttribute(n,g.attributes[n]);h.setIndex(new T.BufferAttribute(new Uint32Array(B[k]),1));const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(const v of B[k])for(let q=0;q<3;q++){const w=P[v*3+q];if(w<lo[q])lo[q]=w;if(w>hi[q])hi[q]=w}h.boundingSphere=new T.Sphere(new T.Vector3((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2),Math.hypot(hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2])/2+.01);const o=new T.Mesh(h,m.material);o.renderOrder=m.renderOrder;o.matrixAutoUpdate=false;o.name=m.name;m.parent.add(o)}m.parent.remove(m)};
const all=[];for(const k in G)G[k].traverse(o=>{if(o.isMesh)all.push(o)});all.forEach(cut);for(const k in G)G[k].traverse(o=>{if(o.isMesh&&!o.matrixAutoUpdate)o.updateMatrixWorld(true)});
A.R.setPixelRatio(1);A.R.setSize(1280,720,false);A.cam.aspect=16/9;let room='x',ex=null,prev=null,left=0;const mixer=Object.assign(document.createElement('canvas'),{width:1280,height:720}),pen=mixer.getContext('2d');const mix=(a,b,k)=>Math.exp(Math.log(a)*(1-k)+Math.log(b)*k),sm=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)};
window.shoot=(f,q)=>{const[x,y,z]=f.eye,fl=z>330?'tf':z>150&&!(f.sc===7||f.sc===2)?'ff':'gf';let id=null,out=1;
 if(!f.out){if(f.stair)id=z>300?'hall3':z>170?'lobby':'living';else id=A.roomAt(fl,x,y)??(f.sc>1&&f.sc<18&&!f.cut?room:null);/* inside a doorway: still the last room */if(id==='terrace')id=null;else if(f.sc<=2&&y<40){out=1-sm((y+150)/150);if(y>-130)id='living';else id=null}else out=id?0:1}
 if(id!==room){if(!f.cut&&room!=='x'){prev=room;left=14}else left=0;room=id;A.useRoom(id??'terrace')}else if(f.cut)left=0;
 const want=Math.log(id?A.GAIN[id]*(f.sc===7?1.22:1):(f.sc<=2&&y>-175?A.GAIN.living:.31));if(f.cut||ex===null||f.sc<=1)ex=want;else ex+=(want-ex)*.09;
 const E=f.sc<=2&&y<40?mix(A.GAIN.living,.31,out):out===1?.31:Math.exp(ex);A.U.mix.value=0;A.U.dim.value=mix(.42,1,out);A.U.bg.value=mix(1.05,2.6,out);A.U.haze.value=1;
 const c=A.cam;c.fov=f.fov;c.near=(out===1&&!id)||(f.sc<=1&&y<-30)?.25:.06;c.position.set(x*IN,z*IN,-y*IN);c.up.set(0,1,0);c.lookAt(f.look[0]*IN,f.look[2]*IN,-f.look[1]*IN);c.updateProjectionMatrix();A.sky.position.copy(c.position);A.R.toneMappingExposure=E;
 // a change of room changes the reflections, so blend the two over half a second instead of jumping
 if(left>0){A.useRoom(prev??'terrace');A.R.toneMappingExposure=E;A.R.render(A.scene,c);pen.globalAlpha=1;pen.drawImage(A.R.domElement,0,0);A.useRoom(room??'terrace');A.R.toneMappingExposure=E;A.R.render(A.scene,c);pen.globalAlpha=1-left/15;pen.drawImage(A.R.domElement,0,0);left--;return q?mixer.toDataURL('image/jpeg',q).slice(23):0}
 A.R.render(A.scene,c);return q?A.R.domElement.toDataURL('image/jpeg',q).slice(23):0};
A.U.haze.value=1;return all.length})()"""
def page():
    a=open(R+'web/app.js').read();k='APP:{enter';assert a.count(k)==1;a=a.replace(k,'APP:{T,groups,useRoom,GAIN,roomAt,sky,enter');open(R+'web/.film.js','w').write(a)
    b=lambda i,o:subprocess.run([R+'node_modules/.bin/esbuild',i,'--bundle','--minify','--format=iife','--outfile='+o,'--log-level=error'],check=True);b(R+'web/.film.js',TMP+'film.min.js');b(R+'web/app.js',TMP+'app.min.js');os.remove(R+'web/.film.js')
    h=open(R+'out/Sagaon_Bungalow_Plan_10.html').read();x,y=[open(TMP+n).read().replace('</script','<\\/script') for n in('app.min.js','film.min.js')];assert h.count(x)==1,'build the page again first (./run.sh web)';open(TMP+'film.html','w').write(h.replace(x,y))
def browser(p):
    b=p.chromium.launch(executable_path=next((c for c in('/usr/bin/google-chrome','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome') if os.path.exists(c)),None),args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'] if sys.platform=='linux' else ['--ignore-gpu-blocklist'])
    g=b.new_context(viewport={'width':W,'height':H+66},device_scale_factor=1).new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:400],flush=True));g.add_init_script('window.TEST=1');g.goto('file://'+TMP+'film.html');g.wait_for_function('document.body.dataset.ready',timeout=300000);g.wait_for_timeout(500)
    g.evaluate("APP.enter('living')");g.wait_for_function("document.body.classList.contains('in')&&!document.querySelector('#veil').classList.contains('on')",timeout=200000);g.evaluate(JS);return b,g
def spec(f):return dict(eye=f['eye'],look=f['look'],fov=f['fov'],cut=bool(f['cut']),sc=f['shot'],stair=f['shot'] in(7,16,17),out=f['shot'] in(18,19,20))
def shot(g,f,q=.92):return base64.b64decode(g.evaluate('([f,q])=>shoot(f,q)',[spec(f),q]))
if __name__=='__main__':
    cmd=sys.argv[1] if len(sys.argv)>1 else 'run';F=frames();Z=scenes(F)
    if cmd=='check':
        from playwright.sync_api import sync_playwright
        print('frames',len(F),'seconds',round(len(F)/FPS,1),'scenes',len(Z));page()
        with sync_playwright() as p:
            b,g=browser(p);nav={k:bytes(v) for k,v in g.evaluate('Object.fromEntries(Object.entries(APP.NAV).map(([k,v])=>[k,[...v]]))').items()};b.close()
        for i,f in enumerate(F):
            x,y,z=f['eye'];s=f['shot']
            if s in(0,1,7,16,17,19,20) or (s==2 and y<8):continue
            fl='gf' if z<100 else 'ff' if z<250 else 'tf';c=nav[fl][int(y//3)*200+int((x+60)//3)]
            if c:f['bad']=1
            if c and not F[i-1].get('bad'):print('too close: frame',i,S[s]['n'],[round(v) for v in f['eye']])
        v=max((math.dist(a['eye'],b['eye'])*FPS*.0254,b['shot'],i) for i,(a,b) in enumerate(zip(F,F[1:])) if not b['cut'] and b['shot'] not in(0,1,19,20));print('fastest indoors m/s',round(v[0],2),S[v[1]]['n'],v[2])
    elif cmd=='look':
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b,g=browser(p);shot(g,F[0]);n=[int(v) for v in sys.argv[2:]] or [int(a+(b-a)*k) for a,b in Z for k in(.02,.5,.97)]
            for i in n:
                t=time.time();f=dict(F[i],cut=1);d=shot(g,f);open(TMP+f'look/{i:04d}.jpg','wb').write(d);print(i,S[f['shot']]['n'],round(time.time()-t,2),flush=True)
            b.close()
    elif cmd=='run':
        from playwright.sync_api import sync_playwright
        only=[int(v) for v in sys.argv[2:]];t0=time.time();done=0
        with sync_playwright() as p:
            b,g=browser(p);shot(g,F[0])
            for k,(a,c) in enumerate(Z):
                o=TMP+f'scene_{k:02d}.mp4'
                if (only and k not in only) or os.path.exists(o):continue
                e=subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-vf','scale=in_range=pc:out_range=tv,format=yuv420p','-c:v','libx264','-crf','14','-preset','veryfast','-r',str(FPS),TMP+f'part_{k:02d}.mp4'],stdin=subprocess.PIPE)
                for i in range(a,c):e.stdin.write(shot(g,F[i]));done+=1
                e.stdin.close()
                if e.wait()==0:os.replace(TMP+f'part_{k:02d}.mp4',o)
                print('scene',k,S[F[a]['shot']]['n'],'frames',c-a,'per frame',round((time.time()-t0)/done,2),flush=True)
            b.close()
    elif cmd=='join':
        os.makedirs(R+'renders',exist_ok=True);T=len(F)/FPS;ts=lambda t:f'{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}'
        ev=[];nm={r['label']:r.get('size','') for r in P['rooms'].values()};nm['Kitchen and dining']=P['rooms']['kitchen'].get('size','')
        for k,s in enumerate(S):
            ix=[i for i,f in enumerate(F) if f['shot']==k];a,b=ix[0]/FPS,(ix[-1]+1)/FPS
            if k==0:t1,t2,a=f"Bungalow at Sagaon",f"{P['name']}, version {P['version']}",.8
            elif k==20:t1,t2,a,b='Bungalow at Sagaon','Bhiwandi, Thane district',T-6,T
            elif s['n']:t1,t2=s['n'],nm.get(s['n'],'');a+=.25 if k not in CONT else 1.2
            else:continue
            big=k in(0,20);z=(700,250) if big else (470,190) if t2 else (400,140)   # a soft shadow behind the words, so they read on white too
            ev.append(f"Dialogue: 0,{ts(a)},{ts(min(b-.15,a+(5 if big else 3.4)))},A,,0,0,0,,{{\\an7\\pos(-60,{780-z[1]})\\fad(350,350)\\bord0\\shad0\\blur45\\1c&H101418&\\1a&H5C&\\p1}}m 0 0 l {z[0]} 0 {z[0]} {z[1]} 0 {z[1]}")
            ev.append(f"Dialogue: 1,{ts(a)},{ts(min(b-.15,a+(5 if big else 3.4)))},{'B' if big else 'A'},,0,0,0,,{{\\fad(350,350)}}{t1}"+(f"\\N{{\\rS}}{t2}" if t2 else ''))
        st=lambda n,f,z:f'Style: {n},{f},{z},&H00FFFFFF,&H00FFFFFF,&H5A000000,&H5A000000,0,0,0,0,100,100,0,0,1,0,1,1,48,48,40,1'
        open(TMP+'names.ass','w').write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1280\nPlayResY: 720\nScaledBorderAndShadow: yes\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n'+st('A','Poppins Medium',38)+'\n'+st('B','Poppins Medium',54)+'\n'+st('S','Poppins',27)+'\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n'+'\n'.join(ev)+'\n')
        open(TMP+'list.txt','w').write(''.join(f"file '{TMP}scene_{k:02d}.mp4'\n" for k in range(len(Z))));out=R+'renders/Sagaon Bungalow Plan 10 walkthrough.mp4'
        subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',TMP+'list.txt','-vf',f'ass={TMP}names.ass,fade=t=in:st=0:d=0.6,fade=t=out:st={T-.9:.2f}:d=0.9','-c:v','libx264','-crf','22','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',out],check=True);print(out,round(os.path.getsize(out)/1e6,1),'MB',round(T,1),'s')
