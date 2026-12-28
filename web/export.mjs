// Shrinks the baked model for the browser: simplified meshes, packed numbers, two light sets.
import fs from 'fs';import {MeshoptSimplifier as MS} from 'three/examples/jsm/libs/meshopt_simplifier.module.js';import zlib from 'zlib';
await MS.ready;const D='out/',J=JSON.parse(fs.readFileSync(D+'scene.json')),f32=f=>{const b=fs.readFileSync(D+f);return new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))},u32=f=>{const b=fs.readFileSync(D+f);return new Uint32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};
const npy=f=>{const b=fs.readFileSync(D+f),h=b.readUInt16LE(8);return new Float32Array(b.buffer.slice(b.byteOffset+10+h,b.byteOffset+b.length))};
const V=f32('v.bin'),I=u32('i.bin'),L=[npy('lv0.npy'),npy('lv1.npy')],mats=J.mats,EA=1<<1;   // absolute error, in metres
const B=new Map(),tot={};let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
const HERO=new Set(['velvet','linen','sofa','ceramic','plaster','marble','a_armchair','a_loveseat','a_bust']);
for(const p of J.parts){const name=mats[p.m].n;if(name==='mirror')continue;const n=p.n,v0=p.v0;let idx=new Uint32Array(p.ni);for(let k=0;k<p.ni;k++)idx[k]=I[p.i0+k]-v0;
  if(idx.length&&(Math.min(...idx.slice(0,9))<0))for(let k=0;k<p.ni;k++)idx[k]+=v0;   // already local
  const pos=new Float32Array(n*3),nor=new Float32Array(n*3);for(let k=0;k<n;k++)for(let c=0;c<3;c++){pos[k*3+c]=V[(v0+k)*10+c];nor[k*3+c]=V[(v0+k)*10+3+c]}
  const leaf=name==='leaf'||name==='olive',far=J.groups[p.g]==='site';
  if(leaf){   // keep fewer, slightly larger leaves
    const par=Int32Array.from({length:n},(_,i)=>i),f=x=>{while(par[x]!==x)x=par[x]=par[par[x]];return x};for(let k=0;k<idx.length;k+=3){par[f(idx[k])]=f(idx[k+1]);par[f(idx[k+1])]=f(idx[k+2])}
    const keep=far?.24:.55,sc=far?1.95:1.32,st=new Map();for(let k=0;k<n;k++){const r=f(k);let s=st.get(r);if(!s)st.set(r,s={k:rnd()<keep,c:[0,0,0],n:0});for(let c=0;c<3;c++)s.c[c]+=pos[k*3+c];s.n++}
    for(let k=0;k<n;k++){const s=st.get(f(k));for(let c=0;c<3;c++){const m=s.c[c]/s.n;pos[k*3+c]=m+(pos[k*3+c]-m)*sc}}
    idx=Uint32Array.from([...Array(idx.length/3).keys()].filter(t=>st.get(f(idx[t*3])).k).flatMap(t=>[idx[t*3],idx[t*3+1],idx[t*3+2]]))}
  if(idx.length>36&&!mats[p.m].alpha){const at=new Float32Array(n*9);const lum=(s,k,c)=>Math.pow(Math.max(0,L[s][(v0+k)*3+c]),.45);
    const baked=V[v0*10+8]>=0;for(let k=0;k<n;k++){for(let c=0;c<3;c++)at[k*9+c]=nor[k*3+c];const a=baked?0:(lum(0,k,0)+lum(0,k,1)+lum(0,k,2))/3,b=baked?0:(lum(1,k,0)+lum(1,k,1)+lum(1,k,2))/3;at[k*9+3]=a;at[k*9+4]=b;at[k*9+5]=V[(v0+k)*10+6];at[k*9+6]=V[(v0+k)*10+7]}
    const E=(leaf?.006:name==='wood'?.12:name==='hedge'?.03:name==='iron'?.009:name==='cast'?.0018:name==='brass'?.002:far?.012:HERO.has(name)?.0016:.0013),wn=leaf?.002:.0035,wl=.014,[r]=MS.simplifyWithAttributes(idx,pos,3,at,9,[wn,wn,wn,wl,wl,.004,.004],null,0,E,['ErrorAbsolute',...[]]);idx=r}
  const key=p.g+'_'+p.m;let b=B.get(key);if(!b)B.set(key,b={g:p.g,m:p.m,p:[],n:[],uv:[],lm:[],l0:[],l1:[],i:[]});
  const map=new Int32Array(n).fill(-1);for(const i of idx){if(map[i]<0){map[i]=b.p.length/3;const q=(v0+i)*10;b.p.push(pos[i*3],pos[i*3+1],pos[i*3+2]);b.n.push(nor[i*3],nor[i*3+1],nor[i*3+2]);b.uv.push(V[q+6],V[q+7]);b.lm.push(V[q+8],V[q+9]);for(let c=0;c<3;c++){b.l0.push(L[0][(v0+i)*3+c]);b.l1.push(L[1][(v0+i)*3+c])}}b.i.push(map[i])}
  tot[name]=(tot[name]??0)+idx.length/3}
// numbers -> small integers, stored field by field as differences so they compress well
const LMAX=6,enc=x=>Math.round(255*Math.pow(Math.min(1,Math.max(0,x)/LMAX),1/2.4)),out=[],meta=[];let off=0;
const push=(ta)=>{const b=Buffer.from(ta.buffer,ta.byteOffset,ta.byteLength);out.push(b);const o=off;off+=b.length;const pad=(4-off%4)%4;if(pad){out.push(Buffer.alloc(pad));off+=pad}return o};
const split16=(a,st)=>{const n=a.length/st,r=new Uint8Array(a.length*2);let w=0;for(let c=0;c<st;c++){let p=0;const d=new Uint16Array(n);for(let k=0;k<n;k++){const x=a[k*st+c];let q=(x-p)<<16>>16;d[k]=(q<<1)^(q>>31);p=x}for(let k=0;k<n;k++)r[w++]=d[k]&255;for(let k=0;k<n;k++)r[w++]=d[k]>>8}return r};
const split8=(a,st)=>{const n=a.length/st,r=new Uint8Array(a.length);let w=0;for(let c=0;c<st;c++){let p=0;for(let k=0;k<n;k++){const x=a[k*st+c];r[w++]=(x-p)&255;p=x}}return r};
let T=0,N=0;for(const b of B.values()){const n=b.p.length/3;if(!n||!b.i.length)continue;const mm=(a,s)=>{const lo=Array(s).fill(1e9),hi=Array(s).fill(-1e9);for(let k=0;k<a.length;k++){lo[k%s]=Math.min(lo[k%s],a[k]);hi[k%s]=Math.max(hi[k%s],a[k])}return[lo,hi.map((h,c)=>Math.max(h-lo[c],1e-6))]};
  const[pl,ps]=mm(b.p,3),[ul,us]=mm(b.uv,2),q=(a,s,lo,sz)=>Uint16Array.from(a,(x,k)=>Math.round((x-lo[k%s])/sz[k%s]*65535));const ix=new Uint32Array(b.i.length);let last=0;for(let k=0;k<b.i.length;k++){const d=b.i[k]-last;ix[k]=d<0?-d*2-1:d*2;last=b.i[k]}
  const ib=new Uint8Array(ix.length*3);for(let k=0;k<ix.length;k++){ib[k]=ix[k]&255;ib[k+ix.length]=(ix[k]>>8)&255;ib[k+2*ix.length]=ix[k]>>16}
  const hasLm=b.lm.some((x,k)=>k%2===0&&x>=0),hasTex=!!mats[b.m].tex||mats[b.m].kind==='ribbed';const e={g:b.g,m:b.m,n,ni:b.i.length,pl,ps,ul,us,op:push(split16(q(b.p,3,pl,ps),3)),on:push(split8(Uint8Array.from(b.n,x=>Math.round(x*127)&255),3)),ol0:push(split8(Uint8Array.from(b.l0,enc),3)),ol1:push(split8(Uint8Array.from(b.l1,enc),3)),oi:push(ib)};if(hasTex)e.ou=push(split16(q(b.uv,2,ul,us),2));if(hasLm)e.olm=push(split16(Uint16Array.from(b.lm,x=>x<0?65535:Math.round(x*65000)),2));meta.push(e);T+=e.ni/3;N+=n}
const raw=Buffer.concat(out),gz=zlib.gzipSync(raw,{level:9});fs.writeFileSync('out/geo.bin.gz',gz);
fs.writeFileSync('out/meta.json',JSON.stringify({LMAX,size:raw.length,meshes:meta,mats:mats.map(m=>({...m})),groups:J.groups,rooms:J.rooms,items:J.items.map(i=>({...i,x:+i.x.toFixed(2),y:+i.y.toFixed(2),rot:Math.round(i.rot)})),mirrors:J.mirrors,pivots:J.pivots,walls:J.walls,leaves:J.leaves,apin:J.apin,solar:J.solar,roofStyle:J.roofStyle,roofStraight:J.roofStraight,plan:J.plan,stairs:J.stairs,floors:J.floors}));
console.log('meshes',meta.length,'tris',T,'verts',N,'raw',(raw.length/1e6).toFixed(1),'gz',(gz.length/1e6).toFixed(2));console.log(Object.entries(tot).sort((a,b)=>b[1]-a[1]).slice(0,22).map(x=>x.join(':')).join(' '));
