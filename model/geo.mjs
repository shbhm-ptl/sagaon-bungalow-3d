// Geometry kernel. Everything is in plan inches: x = south, y = east (rear), z = up.
import * as THREE from 'three';import fs from 'fs';
export const parts=[], charts=[], lights=[], items=[], mirrors=[];
const DRAW=process.env.FOR==='drawing',TS=process.env.FOR==='blender'||DRAW?1e4:1;   // drawings: sharp edges, so every one becomes a clean line
//    // the browser version needs flat parts cut into small pieces to hold its baked light, Blender does not
let M=new THREE.Matrix4(); const S=[]; export const cur={g:'gf',room:''};
const v3=(a)=>new THREE.Vector3(a[0],a[1],a[2]);
export function at(x,y,z,rz,fn,rx=0,ry=0,s=1){ S.push(M.clone());
  const m=new THREE.Matrix4().makeTranslation(x,y,z).multiply(new THREE.Matrix4().makeRotationZ(rz*Math.PI/180));
  if(rx) m.multiply(new THREE.Matrix4().makeRotationX(rx*Math.PI/180)); if(ry) m.multiply(new THREE.Matrix4().makeRotationY(ry*Math.PI/180));
  if(s!==1) m.multiply(new THREE.Matrix4().makeScale(s,s,s)); M=M.clone().multiply(m); fn(); M=S.pop(); }
export const wp=(x,y,z)=>{const v=new THREE.Vector3(x,y,z).applyMatrix4(M);return[v.x,v.y,v.z]};
export function emit(mat,p,n,uv,idx){ const N=new THREE.Matrix3().getNormalMatrix(M),a=new THREE.Vector3(),P=new Array(p.length),Q=new Array(p.length);
  for(let i=0;i<p.length;i+=3){a.set(p[i],p[i+1],p[i+2]).applyMatrix4(M);P[i]=a.x;P[i+1]=a.y;P[i+2]=a.z;a.set(n[i],n[i+1],n[i+2]).applyMatrix3(N).normalize();Q[i]=a.x;Q[i+1]=a.y;Q[i+2]=a.z;}
  parts.push({mat,g:cur.g,w:cur.w,room:cur.room,p:P,n:Q,uv,i:idx,...(cur.tree?{tree:1}:{})}); }
let sd=12345; export const rnd=()=>{sd=(sd*1103515245+12345)%2147483648;return sd/2147483648}; export const seed=s=>{sd=s};
const boxuv=(x,y,z,nx,ny,nz,rot)=>{const ax=Math.abs(nx),ay=Math.abs(ny),az=Math.abs(nz);let u,v;if(az>=ax&&az>=ay){u=x;v=y}else if(ax>=ay){u=y;v=z}else{u=x;v=z}return rot?[v,u]:[u,v]};
// smooth value noise
const h3=(x,y,z)=>{let n=(x*374761393+y*668265263+z*1274126177)|0;n=Math.imul(n^(n>>>13),1274126177);return((n^(n>>>16))>>>0)/4294967295};
export const noise=(x,y,z=0)=>{const X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z);let r=0;const f=t=>t*t*(3-2*t),u=f(x-X),v=f(y-Y),w=f(z-Z);
  for(let i=0;i<8;i++){const a=i&1,b=(i>>1)&1,c=i>>2;r+=h3(X+a,Y+b,Z+c)*(a?u:1-u)*(b?v:1-v)*(c?w:1-w);}return r*2-1};
// ---- rounded, subdivided box
export function box(x0,y0,z0,x1,y1,z1,mat,o={}){
  if(DRAW&&!o.disp)o={...o,plain:1};
  if(x1<x0)[x0,x1]=[x1,x0];if(y1<y0)[y0,y1]=[y1,y0];if(z1<z0)[z0,z1]=[z1,z0];
  const c=[(x0+x1)/2,(y0+y1)/2,(z0+z1)/2],h=[(x1-x0)/2,(y1-y0)/2,(z1-z0)/2],mn=Math.min(...h);
  const r=Math.min(o.r??0.14,mn*0.98),seg=o.seg??(r>0.6?3:1),t=(o.t??7)*(o.disp?1:TS),L=h.map(H=>{const a=[];for(let k=seg;k>=0;k--)a.push(-H+r-r*Math.tan(k/seg*Math.PI/4));const n=Math.max(1,Math.ceil((2*H-2*r)/t));for(let k=1;k<=n;k++)a.push(-H+r+(2*H-2*r)*k/n);for(let k=1;k<=seg;k++)a.push(H-r+r*Math.tan(k/seg*Math.PI/4));return a});
  const p=[],n=[],uv=[],ix=[];
  if(o.plain)for(let k=0;k<3;k++){const m=Math.max(1,Math.ceil(2*h[k]/t));L[k]=Array.from({length:m+1},(_,i)=>-h[k]+2*h[k]*i/m)}
  for(const [A,B,C] of[[0,1,2],[1,2,0],[2,0,1]])for(const s of[-1,1]){ if(o.skip&&o.skip.includes((s>0?'+':'-')+'xyz'[C]))continue;
    const base=p.length/3,U=L[A],V=L[B];
    if(o.plain){for(const v of V)for(const u of U){const q=[0,0,0];q[A]=c[A]+u;q[B]=c[B]+v;q[C]=c[C]+s*h[C];const e=[0,0,0];e[C]=s;p.push(...q);n.push(...e);uv.push(...boxuv(...q,...e,o.rot))}}else
    for(const v of V)for(const u of U){const q=[0,0,0];q[A]=u;q[B]=v;q[C]=s*h[C];const d=[0,0,0];let l=0;for(let k=0;k<3;k++){const m=h[k]-r,i=Math.max(-m,Math.min(m,q[k]));d[k]=q[k]-i;l+=d[k]*d[k];q[k]=i}l=Math.sqrt(l);
      let P=[0,1,2].map(k=>c[k]+q[k]+d[k]/l*r),N=d.map(k=>k/l); if(o.disp)P=o.disp(P,N); p.push(...P);n.push(...N);const e=[0,0,0];e[C]=1;uv.push(...boxuv(P[0],P[1],P[2],e[0],e[1],e[2],o.rot));}
    const W=U.length;for(let j=0;j<V.length-1;j++)for(let i=0;i<W-1;i++){const a=base+j*W+i,b=a+1,d=a+W,e=d+1;s>0?ix.push(a,b,e,a,e,d):ix.push(a,e,b,a,d,e);}
  }
  if(o.disp)renorm(p,n,ix,o.soft?0.5:0); emit(mat,p,n,uv,ix);
}
// recompute normals after displacement, joining equal positions
export function renorm(p,n,ix){const m=new Map(),id=[],A=[];for(let i=0;i<p.length;i+=3){const k=Math.round(p[i]*200)+'_'+Math.round(p[i+1]*200)+'_'+Math.round(p[i+2]*200);let j=m.get(k);if(j===undefined){j=A.length;A.push([0,0,0]);m.set(k,j)}id.push(j)}
  for(let t=0;t<ix.length;t+=3){const[a,b,c]=[ix[t]*3,ix[t+1]*3,ix[t+2]*3],u=[p[b]-p[a],p[b+1]-p[a+1],p[b+2]-p[a+2]],v=[p[c]-p[a],p[c+1]-p[a+1],p[c+2]-p[a+2]],q=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];for(const w of[a,b,c]){const r=A[id[w/3]];r[0]+=q[0];r[1]+=q[1];r[2]+=q[2]}}
  for(let i=0;i<id.length;i++){const r=A[id[i]],l=Math.hypot(...r)||1;n[i*3]=r[0]/l;n[i*3+1]=r[1]/l;n[i*3+2]=r[2]/l}}
// ---- parametric grid
export function grid(nu,nv,f,mat,o={}){const p=[],n=[],uv=[],ix=[];for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const q=f(i/nu,j/nv);p.push(q[0],q[1],q[2]);n.push(0,0,1);uv.push(...(o.uv?o.uv(i/nu,j/nv,q):[q[3]??i/nu*10,q[4]??j/nv*10]))}
  for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,b=a+1,d=a+nu+1,e=d+1;o.flip?ix.push(a,e,b,a,d,e):ix.push(a,b,e,a,e,d)}
  renorm(p,n,ix);emit(mat,p,n,uv,ix)}
// ---- loft of superellipse rings [z,rx,ry,p=2,cx=0,cy=0]; a repeated ring makes a hard edge
export function loft(R,mat,o={}){const N=o.n??32;const ring=(r,k)=>{const a=k/N*Math.PI*2,e=2/(r[3]??2),c=Math.cos(a),s=Math.sin(a);const f=o.flute?1+o.flute[1]*(Math.abs(Math.cos(a*o.flute[0]/2))-.6)/Math.max(r[1],.01):1;return[(r[4]??0)+r[1]*f*Math.sign(c)*Math.pow(Math.abs(c),e),(r[5]??0)+r[2]*f*Math.sign(s)*Math.pow(Math.abs(s),e),r[0]]};
  const st=[[R[0]]];for(let i=1;i<R.length;i++){const a=R[i-1],b=R[i];if(a.length===b.length&&a.every((v,k)=>v===b[k]))st.push([b]);else st[st.length-1].push(b)}
  for(const s of st){if(s.length<2)continue;let q=[s[0]];for(let i=1;i<s.length;i++){const d=Math.abs(s[i][0]-s[i-1][0]),k=Math.max(1,Math.ceil(d/((o.t??6)*TS)));for(let j=1;j<=k;j++)q.push(s[i].map((v,m)=>{const a=s[i-1][m]??(m==3?2:0);return a+(v-a)*j/k}))}
    let L=0;const len=[0];for(let i=1;i<q.length;i++){L+=Math.hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1]);len.push(L)}
    grid(N,q.length-1,(u,v)=>{const j=Math.round(v*(q.length-1));return ring(q[j],Math.round(u*N)%N)},mat,{uv:(u,v)=>{const j=Math.round(v*(q.length-1)),a=u*Math.PI*2*Math.max(...q.map(k=>k[1]));return o.rot?[len[j],a]:[a,len[j]]}})}
  const cap=(r,up)=>{const p=[r[4]??0,r[5]??0,r[0]],n=[0,0,up?1:-1],uv=[p[0],p[1]],ix=[];const K=TS>1?1:4;for(let m=1;m<=K;m++)for(let k=0;k<N;k++){const q=ring(r,k),t=m/K;const x=p[0]+(q[0]-p[0])*t,y=p[1]+(q[1]-p[1])*t;p.push(x,y,r[0]);n.push(0,0,up?1:-1);uv.push(x,y)}
    for(let k=0;k<N;k++){const a=1+k,b=1+(k+1)%N;up?ix.push(0,a,b):ix.push(0,b,a);for(let m=1;m<K;m++){const c=1+(m-1)*N+k,d=1+(m-1)*N+(k+1)%N,e=c+N,f=d+N;up?ix.push(c,e,f,c,f,d):ix.push(c,f,e,c,d,f)}}emit(mat,p,n,uv,ix)};
  if(o.bot!==false)cap(R[0],false);if(o.top!==false)cap(R[R.length-1],true)}
export const cyl=(x,y,z0,z1,r,mat,o={})=>loft([[z0,r,r,2,x,y],[z1,r,r,2,x,y]],mat,{n:o.n??20,...o});
export function ball(x,y,z,r,mat,n=20){const R=[];for(let i=0;i<=n/2;i++){const a=-Math.PI/2+Math.PI*i/(n/2);R.push([z+r*Math.sin(a),Math.max(r*Math.cos(a),.001),Math.max(r*Math.cos(a),.001),2,x,y])}loft(R,mat,{n,top:false,bot:false,t:99})}
export function tube(pts,r,mat,o={}){const c=o.sharp?null:new THREE.CatmullRomCurve3(pts.map(v3));const path=c??(()=>{const q=new THREE.CurvePath();for(let i=1;i<pts.length;i++)q.add(new THREE.LineCurve3(v3(pts[i-1]),v3(pts[i])));return q})();
  const g=new THREE.TubeGeometry(path,(o.seg??Math.max(2,pts.length*5))*(DRAW&&!o.sharp?2:1),r,DRAW?14:o.n??8,o.closed??false);emit(mat,[...g.attributes.position.array],[...g.attributes.normal.array],[...g.attributes.uv.array].map((v,i)=>v*(i%2?r*6:20)),[...g.index.array]);if(DRAW&&!o.closed&&!o.nocap){const q=g.attributes.position.array,m=15,t=q.length/3-m;for(const[a,s]of[[0,-1],[t,1]]){const c=[0,1,2].map(k=>{let v=0;for(let i=0;i<14;i++)v+=q[(a+i)*3+k];return v/14}),p=[...c],ix=[];for(let i=0;i<m;i++)p.push(q[(a+i)*3],q[(a+i)*3+1],q[(a+i)*3+2]);const e=[0,1,2].map(k=>(q[(t+(a?0:-t+m))*3+k]-q[(a?t-m:0)*3+k])*s),l=Math.hypot(...e)||1;for(let i=1;i<m;i++)ix.push(0,i,i+1);emit(mat,p,Array.from({length:m+1},()=>e.map(v=>v/l)).flat(),new Array((m+1)*2).fill(0),ix)}}
  if(!DRAW&&!o.closed&&!o.nocap)for(const q of[pts[0],pts[pts.length-1]])ball(q[0],q[1],q[2],r*.999,mat,8)}
// straight bar between two points with a rectangular section
export function bar(a,b,w,h,mat,o={}){const A=v3(a),B=v3(b),d=B.clone().sub(A),l=d.length();const rz=Math.atan2(d.y,d.x)*180/Math.PI,ry=-Math.asin(d.z/l)*180/Math.PI;at(a[0],a[1],a[2],rz,()=>box(0,-w/2,-h/2,l,w/2,h/2,mat,o),0,ry)}
// ---- implicit surface (surface nets)
export function sdf(f,b,h,mat){const nx=Math.ceil((b[3]-b[0])/h)+1,ny=Math.ceil((b[4]-b[1])/h)+1,nz=Math.ceil((b[5]-b[2])/h)+1,D=new Float32Array(nx*ny*nz),id=(i,j,k)=>i+nx*(j+ny*k);
  for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)D[id(i,j,k)]=f(b[0]+i*h,b[1]+j*h,b[2]+k*h);
  const vi=new Int32Array(nx*ny*nz).fill(-1),p=[],n=[];const E=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
  for(let k=0;k<nz-1;k++)for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){const d=[];for(let c=0;c<8;c++)d.push(D[id(i+(c&1),j+((c>>1)&1),k+(c>>2))]);let m=0;for(let c=0;c<8;c++)if(d[c]<0)m++;if(m===0||m===8)continue;let s=[0,0,0],q=0;for(const[a,c]of E)if((d[a]<0)!==(d[c]<0)){const t=d[a]/(d[a]-d[c]);s[0]+=(a&1)+t*((c&1)-(a&1));s[1]+=((a>>1)&1)+t*(((c>>1)&1)-((a>>1)&1));s[2]+=(a>>2)+t*((c>>2)-(a>>2));q++}
    let P=[b[0]+(i+s[0]/q)*h,b[1]+(j+s[1]/q)*h,b[2]+(k+s[2]/q)*h],e=h*.25,gr;for(let it=0;it<2;it++){const v=f(...P);gr=[f(P[0]+e,P[1],P[2])-f(P[0]-e,P[1],P[2]),f(P[0],P[1]+e,P[2])-f(P[0],P[1]-e,P[2]),f(P[0],P[1],P[2]+e)-f(P[0],P[1],P[2]-e)];const l=Math.hypot(...gr)||1;gr=gr.map(x=>x/l);const st=Math.max(-h*.4,Math.min(h*.4,v));P=P.map((x,c)=>x-gr[c]*st)}
    vi[id(i,j,k)]=p.length/3;p.push(...P);n.push(...gr)}
  const T=[];const Q=(a,b2,c,d,fl)=>{if(a<0||b2<0||c<0||d<0)return;fl?T.push(a,b2,c,a,c,d):T.push(a,c,b2,a,d,c)};
  for(let k=1;k<nz-1;k++)for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){const v=D[id(i,j,k)]<0;if(v!==(D[id(i+1,j,k)]<0))Q(vi[id(i,j-1,k-1)],vi[id(i,j,k-1)],vi[id(i,j,k)],vi[id(i,j-1,k)],v);if(v!==(D[id(i,j+1,k)]<0))Q(vi[id(i-1,j,k-1)],vi[id(i,j,k-1)],vi[id(i,j,k)],vi[id(i-1,j,k)],!v);if(v!==(D[id(i,j,k+1)]<0))Q(vi[id(i-1,j-1,k)],vi[id(i,j-1,k)],vi[id(i,j,k)],vi[id(i-1,j,k)],v)}
  // split by dominant axis for texture coordinates
  const mp=new Map(),P=[],N=[],U=[],I=[];for(let t=0;t<T.length;t+=3){let a=[0,0,0];for(let c=0;c<3;c++)for(let d=0;d<3;d++)a[d]+=Math.abs(n[T[t+c]*3+d]);const ax=a.indexOf(Math.max(...a));for(let c=0;c<3;c++){const w=T[t+c],key=w*3+ax;let q=mp.get(key);if(q===undefined){q=P.length/3;mp.set(key,q);const x=p[w*3],y=p[w*3+1],z=p[w*3+2];P.push(x,y,z);N.push(n[w*3],n[w*3+1],n[w*3+2]);U.push(ax===0?y:x,ax===2?y:z)}I.push(q)}}
  emit(mat,P,N,U,I)}
export const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25};
export const smax=(a,b,k)=>-smin(-a,-b,k);
export const ell=(x,y,z,a,b,c)=>{const k0=Math.hypot(x/a,y/b,z/c),k1=Math.hypot(x/(a*a),y/(b*b),z/(c*c));return k1<1e-9?-Math.min(a,b,c):k0*(k0-1)/k1};
export const cap=(x,y,z,a,b,r)=>{const d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],q=[x-a[0],y-a[1],z-a[2]],t=Math.max(0,Math.min(1,(q[0]*d[0]+q[1]*d[1]+q[2]*d[2])/(d[0]*d[0]+d[1]*d[1]+d[2]*d[2])));return Math.hypot(q[0]-d[0]*t,q[1]-d[1]*t,q[2]-d[2]*t)-r};
// ---- flat, light-mapped surface. rects in (u,v) inches; one chart for the whole plane
export function plane(o,U,V,w,h,rects,nrm,mat,res,opt={}){const c={o:wp(...o),U,V,w,h,rects,n:nrm,res,g:cur.g,level:cur.w};c.id=charts.length;charts.push(c);const p=[],n=[],uv=[],lm=[],ix=[];
  const cr=[U[1]*V[2]-U[2]*V[1],U[2]*V[0]-U[0]*V[2],U[0]*V[1]-U[1]*V[0]],f=cr[0]*nrm[0]+cr[1]*nrm[1]+cr[2]*nrm[2]>0;
  for(const pg of opt.polys??[]){const k=p.length/3;for(const[s,t]of pg){const q=[0,1,2].map(i=>c.o[i]+U[i]*s+V[i]*t);p.push(...q);n.push(...nrm);uv.push(...boxuv(...q,...nrm));lm.push(s,t)}for(let i=1;i<pg.length-1;i++)f?ix.push(k,k+i,k+i+1):ix.push(k,k+i+1,k+i)}
  if(!opt.polys)for(const[a,b,d,e]of rects){const k=p.length/3;for(const[s,t]of[[a,b],[d,b],[d,e],[a,e]]){const q=[0,1,2].map(i=>c.o[i]+U[i]*s+V[i]*t);p.push(...q);n.push(...nrm);const g=opt.uv?opt.uv(q):boxuv(...q,...nrm);uv.push(...g);lm.push(s,t)}f?ix.push(k,k+1,k+2,k,k+2,k+3):ix.push(k,k+2,k+1,k,k+3,k+2)}
  parts.push({mat,g:cur.g,w:cur.w,room:cur.room,p,n,uv,i:ix,chart:c.id,lm})}
// ---- small quad patch, vertex lit
export function quad(a,b,c,d,mat,t=5,o={}){const l1=Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2]),l2=Math.hypot(d[0]-a[0],d[1]-a[1],d[2]-a[2]);t*=TS;grid(Math.max(1,Math.ceil(l1/t)),Math.max(1,Math.ceil(l2/t)),(u,v)=>{const q=[0,1,2].map(i=>(a[i]*(1-u)+b[i]*u)*(1-v)+(d[i]*(1-u)+c[i]*u)*v);return[...q,u*l1,v*l2]},mat,o)}
// quad that always faces the reference point
export function quadTo(a,b,c,d,mat,t,ref){const u=[0,1,2].map(i=>b[i]-a[i]),v=[0,1,2].map(i=>d[i]-a[i]),n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],m=[0,1,2].map(i=>ref[i]-(a[i]+c[i])/2);quad(a,b,c,d,mat,t,{flip:n[0]*m[0]+n[1]*m[1]+n[2]*m[2]<0})}
export function light(x,y,z,r,rgb,on=1){const w=wp(x,y,z);lights.push({w:cur.w,p:w,r,s:rgb[1]>.8?1:0,c:rgb.map(v=>v*on),g:cur.g})}
export function item(type,w,d,o={}){const c=wp(0,0,0),f=wp(0,1,0);items.push({type,x:c[0],y:c[1],rot:Math.atan2(-(f[0]-c[0]),f[1]-c[1])*180/Math.PI,w,d,floor:cur.g.startsWith('ff')?'ff':'gf',room:cur.room,...o})}

// ---- ready-made models (assets/manifest.json). The browser version uses the light copy, Blender puts the full model in the same place.
export const placements=[],assetMats={};const _a={},A=u=>new URL('../assets/'+u,import.meta.url);
export const assetSize=k=>(_a[k]??=JSON.parse(fs.readFileSync(A(`web/${k}.json`)))).size;
export function asset(k,x=0,y=0,z=0,rot=0,s=1){const d=(assetSize(k),_a[k]);at(x,y,z,rot,()=>{const id=placements.length;placements.push({k,w:cur.w,m:M.toArray(),g:cur.g,room:cur.room});
  for(const p of d.parts){const nm='a_'+p.name;assetMats[nm]??={c:'#ffffff',rough:p.rough,metal:p.metal===p.rough||p.metal<.9?0:1,...(p.tex?{tex:nm,tile:[1,1]}:{}),...(p.alpha?{alpha:1,ds:1}:{})};emit(nm,p.p,p.n,p.uv,p.i);parts[parts.length-1].asset=id}},0,0,s)}
// ---- pillows, duvet and throw from the cloth simulation (assets/soft)
export function cloth(k,mat){const d=_a['s_'+k]??=JSON.parse(fs.readFileSync(A(`soft/${k}.json`)));const id=placements.length;placements.push({k,cloth:mat,m:M.toArray(),g:cur.g,room:cur.room});emit(mat,d.p,d.n,d.uv,d.i);parts[parts.length-1].asset=id}
