import base64,json,subprocess,numpy as np,sys,io,os
from PIL import Image
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';b=lambda x,m:f'data:{m};base64,'+base64.b64encode(x).decode()
J=json.load(open(D+'out/meta.json'));LM=J['LMAX'];S=json.load(open(D+'out/scene.json'));AW,AH=S['atlas'];im={}
SZ=dict(chevron=1536,walnut=768,stone=1024,wallstone=1024,marble=1024,rug=1024,art=2048,grass=1024,paving=1024,ashlar=1024,rubble=1024,rooftile=768,asphalt=512)
for t in S['tex']:
    a=t.startswith('a_');i=Image.open(D+(f'assets/web/{t[2:]}.png' if a else f'assets/tex/{t}_color.jpg'));i=i if i.mode=='RGBA' else i.convert('RGB');sz=(512 if any(q in t for q in('bust','armchair','loveseat','plant','chandelier','fern')) else 256) if a else SZ.get(t,512);k=sz/max(i.size)
    if k<1:i=i.resize((max(1,round(i.width*k)),max(1,round(i.height*k))),Image.LANCZOS)
    o=io.BytesIO();i.save(o,'WEBP',quality=82 if a else 88,method=5);im[t]=b(o.getvalue(),'image/webp')
for s in(0,1):
    a=np.load(D+f'out/lm{s}.npy').reshape(AH,AW,3);a=np.clip(a/LM,0,1)**(1/2.4);a=(a*255).round().astype(np.uint8);o=io.BytesIO();Image.fromarray(a).save(o,'WEBP',lossless=True,quality=60,method=4);im[f'lm{s}']=b(o.getvalue(),'image/webp');print('light',s,len(o.getvalue())//1024,'KB')
f={}
for w,n in((400,'Regular'),(500,'Medium')):
    subprocess.run(['pyftsubset',f'/usr/share/fonts/truetype/google-fonts/Poppins-{n}.ttf','--unicodes=U+20-7E,U+2026,U+2019','--flavor=woff2',f'--output-file=/tmp/p{w}.woff2'],check=True);f[w]=b(open(f'/tmp/p{w}.woff2','rb').read(),'font/woff2')
subprocess.run([D+'node_modules/.bin/esbuild',D+'web/app.js','--bundle','--minify','--format=iife','--outfile=/tmp/app.min.js','--log-level=warning'],check=True)
h=open(D+'web/shell.html').read();app=open('/tmp/app.min.js').read().replace('</script','<\\/script')
for k,v in(('__F400__',f[400]),('__F500__',f[500]),('__GEO__',base64.b64encode(open(D+'out/geo.bin.gz','rb').read()).decode()),('__META__',json.dumps(J,separators=(',',':'))),('__IMG__',json.dumps(im)),('__APP__',app)):h=h.replace(k,v)
N=J['plan'].split(',')[0].replace(' ','_');open(D+f'out/Sagaon_Bungalow_{N}.html','w').write(h);print('html MB',len(h)/1e6)
