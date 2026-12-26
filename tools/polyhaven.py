"""Download free (CC0) models, materials and skies from polyhaven.com.
   python3 tools/polyhaven.py model <id> [1k|2k]      -> assets/cache/models/<id>/
   python3 tools/polyhaven.py texture <id> [1k|2k]    -> assets/cache/textures/<id>/{diff,nor,rough}.jpg
   python3 tools/polyhaven.py hdri <id> [2k|4k]       -> assets/cache/hdri/<id>.hdr
Already downloaded files are kept."""
import json,sys,os,urllib.request,concurrent.futures as cf
ROOT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets','cache')
try:import ssl,certifi;CTX=ssl.create_default_context();CTX.load_verify_locations(certifi.where())   # Blender on a Mac needs its own certificate list
except Exception:CTX=None
UA={'User-Agent':'sagaon-bungalow-3d (personal house model)'}
def get(url,path=None,tries=3):
    if path and os.path.exists(path) and os.path.getsize(path)>0:return path
    for k in range(tries):
        try:
            d=urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=120,context=CTX).read()
            if path is None:return d
            os.makedirs(os.path.dirname(path),exist_ok=True)
            with open(path+'.part','wb') as f:f.write(d)
            os.replace(path+'.part',path);return path
        except Exception:
            if k==tries-1:raise
def files(i):
    p=os.path.join(ROOT,'index',i+'.json');get(f'https://api.polyhaven.com/files/{i}',p);return json.load(open(p))
def model(i,res='1k'):
    g=files(i)['gltf'];res=res if res in g else sorted(g)[0];g=g[res]['gltf'];d=os.path.join(ROOT,'models',i+'_'+res);main=os.path.join(d,os.path.basename(g['url']))
    for k,v in g.get('include',{}).items():get(v['url'],os.path.join(d,k))
    get(g['url'],main);return main
def texture(i,res='2k'):
    f=files(i);out={}
    for name,keys in dict(diff=['Diffuse','diffuse','col_01','coll1','Color'],nor=['nor_gl'],rough=['Rough','rough'],arm=['arm'],disp=['Displacement'],trans=['Translucent']).items():
        k=next((k for k in keys if k in f),None)
        if not k or (name in('arm','disp','trans')):continue
        r=f[k].get(res) or f[k][sorted(f[k])[0]];e='jpg' if 'jpg' in r else sorted(r)[0];out[name]=get(r[e]['url'],os.path.join(ROOT,'textures',i+'_'+res,name+'.'+e))
    return out
def hdri(i,res='4k'):
    f=files(i)['hdri'];r=f.get(res) or f[sorted(f)[0]];e='hdr' if 'hdr' in r else 'exr';return get(r[e]['url'],os.path.join(ROOT,'hdri',f'{i}_{res}.{e}'))
if __name__=='__main__':
    kind,*ids=sys.argv[1:];res=[a for a in ids if a[0].isdigit() and a.endswith('k')];ids=[a for a in ids if a not in res]
    def one(i):
        try:return i,globals()[kind](i,*res[:1])
        except Exception as e:return i,'ERR '+repr(e)[:160]
    with cf.ThreadPoolExecutor(4) as ex:
        for i,r in ex.map(one,ids):print(i,r if isinstance(r,str) and r.startswith('ERR') else 'ok')
