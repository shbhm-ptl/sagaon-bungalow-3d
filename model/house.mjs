import fs from 'fs';
import {at,emit,box,loft,cyl,ball,tube,bar,plane,quad,quadTo,grid,light,item,cur,mirrors,wp,rnd,seed,noise} from './geo.mjs';
import {stairsLU} from './stairs.mjs';
export const PLAN=JSON.parse(fs.readFileSync(new URL('../plans/'+(process.env.PLAN??'plan_10')+'.json',import.meta.url)));
export const WALLS=PLAN.walls,ROOMS=PLAN.rooms,FZ=PLAN.floors,GR={gf:'gf',ff:'ff',tf:'roof'};
export const CHS=PLAN.ceilings??{gf:120,ff:120,tf:100},CH=CHS.gf,FF=FZ.ff,TF=FZ.tf,{door:DOOR,sill:SILL,head:HEAD,vent:VENT}=PLAN.heights??{door:84,sill:36,head:96,vent:66},GROUND=-30,APX=700,APZ=-(CH-GROUND);
// height of an opening: windows, 30 inch vents, sliding doors, and doors
const isVent=(w,o)=>w[0].startsWith('Duct')||(o[0]==='w'&&o[2]-o[1]===30&&o.length<4);
export const oz=(w,o)=>o.length>3?[o[3],o[4]]:isVent(w,o)?[VENT,HEAD]:o[0]==='w'?[SILL,HEAD]:o[0]==='sl'?[0,HEAD]:[0,DOOR];
for(const r of Object.values(ROOMS))r.h??=CHS[r.f];
const inP=(P,x,y)=>{let c=false;for(let i=0,j=P.length-1;i<P.length;j=i++){const[a,b]=P[i],[d,e]=P[j];if((b>y)!==(e>y)&&x<(d-a)*(y-b)/(e-b)+a)c=!c}return c};
export function polyRects(P,holes=[]){const X=[...new Set([...P.map(p=>p[0]),...holes.flatMap(h=>[h[0],h[2]])])].sort((a,b)=>a-b),Y=[...new Set([...P.map(p=>p[1]),...holes.flatMap(h=>[h[1],h[3]])])].sort((a,b)=>a-b),R=[];
  for(let j=0;j<Y.length-1;j++){let s=null;for(let i=0;i<X.length;i++){const ok=i<X.length-1&&(()=>{const x=(X[i]+X[i+1])/2,y=(Y[j]+Y[j+1])/2;return inP(P,x,y)&&!holes.some(h=>x>h[0]&&x<h[2]&&y>h[1]&&y<h[3])})();if(ok&&s===null)s=X[i];if(!ok&&s!==null){R.push([s,Y[j],X[i],Y[j+1]]);s=null}}}return R}
export const edges=P=>P.map((a,i)=>{const b=P[(i+1)%P.length],l=Math.hypot(b[0]-a[0],b[1]-a[1]),d=[(b[0]-a[0])/l,(b[1]-a[1])/l];return{a,b,l,d,n:[-d[1],d[0]]}});
export function edgeOps(f,e){const ax=e.d[0]!==0?'x':'y',at0=ax==='x'?e.a[1]:e.a[0],s=ax==='x'?e.a[0]:e.a[1],sg=ax==='x'?e.d[0]:e.d[1],out=[];
  for(const w of WALLS[f]){if(w[1]!==ax||(w[4]!==at0&&w[4]+w[5]!==at0))continue;for(const o of w[6]){let u=(o[1]-s)*sg,v=(o[2]-s)*sg;if(u>v)[u,v]=[v,u];if(v<=.01||u>=e.l-.01)continue;const[z0,z1]=oz(w,o);out.push({k:o[0],u,v,z0,z1,vent:isVent(w,o),w})}}return out.sort((a,b)=>a.u-b.u)}
function wallRects(l,h,ops){const R=[];let p=0;for(const o of ops){const u=Math.max(0,o.u),v=Math.min(l,o.v);if(u>p)R.push([p,0,u,h]);if(o.z0>0)R.push([u,0,v,o.z0]);if(o.z1<h)R.push([u,o.z1,v,h]);p=v}if(p<l)R.push([p,0,l,h]);return R}
const spans=(a,b,bl)=>{let o=[[a,b]];for(const[p,q]of bl)o=o.flatMap(([s,t])=>q<=s||p>=t?[[s,t]]:[[s,p],[q,t]].filter(k=>k[1]-k[0]>.4));return o};
// moulding along an edge; pr = [depth,height] points
function run(e,s,t,z,pr,mat,k0,k1){const P=(u,d,h)=>[e.a[0]+e.d[0]*u+e.n[0]*d,e.a[1]+e.d[1]*u+e.n[1]*d,z+h];
  for(let i=0;i<pr.length-1;i++){const[d0,h0]=pr[i],[d1,h1]=pr[i+1];quad(P(s+k0*d0,d0,h0),P(t-k1*d0,d0,h0),P(t-k1*d1,d1,h1),P(s+k0*d1,d1,h1),mat,9,{flip:true})}
  const capf=(u,sg)=>{for(let i=1;i<pr.length-1;i++){const a=P(u,...pr[0]),b=P(u,...pr[i]),c=P(u,...pr[i+1]);const n=[e.d[0]*sg,e.d[1]*sg,0];const p=sg>0?[...a,...b,...c]:[...a,...c,...b];emit(mat,p,[...n,...n,...n],[0,0,1,0,1,1],[0,1,2]);emit(mat,p,[...n,...n,...n],[0,0,1,0,1,1],[0,2,1])}};if(!k0)capf(s,-1);if(!k1)capf(t,1)}
// picture-frame moulding: rings of [inset,depth]
export function frame(e,u0,z0,u1,z1,pr,mat){const P=(u,h,d)=>[e.a[0]+e.d[0]*u+e.n[0]*d,e.a[1]+e.d[1]*u+e.n[1]*d,h];
  for(let i=0;i<pr.length-1;i++){const[s,d]=pr[i],[t,f]=pr[i+1];const A=[[u0+s,z0+s],[u1-s,z0+s],[u1-s,z1-s],[u0+s,z1-s]],B=[[u0+t,z0+t],[u1-t,z0+t],[u1-t,z1-t],[u0+t,z1-t]];for(let k=0;k<4;k++){const m=(k+1)%4;quad(P(...A[k],d),P(...A[m],d),P(...B[m],f),P(...B[k],f),mat,11,{flip:true})}}}
const BASE=[[0,0],[.9,0],[.9,4.6],[.55,5.4],[.45,5.9],[0,6]],RAIL=[[0,0],[.5,.2],[1.3,1],[1.3,1.7],[.6,2.2],[0,2.4]],CROWN=[[0,0],[.6,.2],[.9,1.6],[2.2,3.2],[3.9,4.6],[4.4,5.3],[4.4,6.4],[5.4,6.9],[5.4,7.4]],PANEL=[[0,0],[.15,.75],[.75,.95],[1.2,.4],[1.6,.55],[1.95,0]],CASE=[[0,0],[.1,1],[.9,1.15],[1.3,.8],[3.1,.7],[3.46,.7],[3.46,-.2]];   // stops just short of the opening, so no two faces lie in one plane

for(const[id,r]of Object.entries(ROOMS)){const z=FZ[r.f],h=r.h??CH;cur.g=GR[r.f];cur.room=id;r.z=z;const E=edges(r.poly),X=r.poly.map(p=>p[0]),Y=r.poly.map(p=>p[1]),x0=Math.min(...X),x1=Math.max(...X),y0=Math.min(...Y),y1=Math.max(...Y);
  const fl=r.floor??polyRects(r.poly);const toR=R=>R.map(([a,b,c,d])=>[a-x0,b-y0,c-x0,d-y0]);
  plane([x0,y0,z],[1,0,0],[0,1,0],x1-x0,y1-y0,toR(fl),[0,0,1],r.bath?'stone':r.f==='tf'?'stone':'chevron',.45);
  cur.g=r.f==='gf'?'ff':'roof';plane([x0,y0,z+h],[1,0,0],[0,1,0],x1-x0,y1-y0,toR(polyRects(r.poly,r.sky?[r.sky]:[])),[0,0,-1],'ceiling',1.3);cur.g=GR[r.f];
  const wm=r.bath?'wallstone':(r.wall??'paint'),tm='trim';
  E.forEach((e,i)=>{ if(r.open?.includes(i))return; const ops=edgeOps(r.f,e),bare=r.bare?.includes(i);   // bare = the stairs run along this wall: no skirting, rail or panels
    plane([e.a[0],e.a[1],z],[e.d[0],e.d[1],0],[0,0,1],e.l,h,wallRects(e.l,h,ops),[e.n[0],e.n[1],0],wm,.62);
    const pr=E[(i+E.length-1)%E.length],nx=E[(i+1)%E.length],turn=(p,q)=>p.d[0]*q.d[1]-p.d[1]*q.d[0]>0?1:-1,k0=r.open?.includes((i+E.length-1)%E.length)?0:turn(pr,e),k1=r.open?.includes((i+1)%E.length)?0:turn(e,nx);
    const block=[];
    const go=(prof,zz,bl)=>{for(const[s,t]of spans(0,e.l,bl))run(e,s,t,z+zz,prof,tm,s<.01?k0:0,t>e.l-.01?k1:0)};
    const doors=ops.filter(o=>o.z0===0).map(o=>[o.u-3.5,o.v+3.5]),wins=ops.filter(o=>o.z0>0).map(o=>[o.u-4,o.v+4]);
    if(!r.bath&&r.f!=='tf'&&!bare)go(BASE,0,[...doors,...block]);
    {const s=r.sky,H=[];if(s&&r.f!=='tf'&&e.d[1]===0&&(e.a[1]===s[1]||e.a[1]===s[3])){const u=[(s[0]-e.a[0])*e.d[0],(s[2]-e.a[0])*e.d[0]].sort((a,b)=>a-b);H.push(u)}go(CROWN,h-7.4,H)}   // no cornice where the ceiling is open for the stairs
    if(!r.bath&&!r.plain&&!bare&&!(id==='kitchen'&&(e.a[0]===471||(e.a[1]===444&&0)))){const kb=id==='kitchen'&&e.a[1]===444?[[0,132]]:[];go(RAIL,31,[...doors,...block,...kb]);
      const panels=(sp,za,zb,w)=>{for(const[s,t]of sp){const L=t-s;if(L<15)continue;const n=Math.max(1,Math.round(L/w)),g=5,pw=(L-g*(n+1))/n;for(let k=0;k<n;k++)frame(e,s+g+k*(pw+g),z+za,s+g+k*(pw+g)+pw,z+zb,PANEL,tm)}};
      panels(spans(0,e.l,[...doors,...block,...kb]),10,27,34);panels(spans(0,e.l,[...doors,...wins,...block,...kb]),38,h-11,34)}
    for(const o of ops){ if(o.z0===0){frame(e,o.u-3.5,z-9,o.v+3.5,z+o.z1+3.5,CASE,tm)}else if(!r.bath){frame(e,o.u-3.5,z+o.z0-3.5,o.v+3.5,z+o.z1+3.5,CASE,tm)}
      else frame(e,o.u-1.5,z+o.z0-1.5,o.v+1.5,z+o.z1+1.5,[[0,0],[0,.5],[1.5,.5],[1.5,-.2]],tm)}
  });
}
cur.room='';
// ---- reveals, windows and door leaves for every opening
for(const f of['gf','ff','tf'])for(const w of WALLS[f]){cur.g=GR[f];const z=FZ[f],[nm,ax,,,c,t,ops]=w;for(const o of ops){const[z0,z1]=oz(w,o),[k,a,b]=o,P=(u,v,h)=>ax==='x'?[u,v,z+h]:[v,u,z+h];
  const m='trim',lo=c,hi=c+t,rf=P((a+b)/2,(lo+hi)/2,(z0+z1)/2);quadTo(P(a,lo,z0),P(a,hi,z0),P(a,hi,z1),P(a,lo,z1),m,4,rf);quadTo(P(b,lo,z0),P(b,hi,z0),P(b,hi,z1),P(b,lo,z1),m,4,rf);quadTo(P(a,lo,z1),P(b,lo,z1),P(b,hi,z1),P(a,hi,z1),m,4,rf);
  if(z0>0)quadTo(P(a,lo,z0),P(b,lo,z0),P(b,hi,z0),P(a,hi,z0),m,4,rf);else quadTo(P(a,lo-.2,.05),P(b,lo-.2,.05),P(b,hi+.2,.05),P(a,hi+.2,.05),k==='main'||k==='sl'||f==='tf'?'marble':'walnut',3,rf);
  const B=(u0,u1,v0,v1,h0,h1,mt,op)=>ax==='x'?box(u0,v0,z+h0,u1,v1,z+h1,mt,op):box(v0,u0,z+h0,v1,u1,z+h1,mt,op);
  if(k==='sl'){const v=c+t/2,F=2.2,D=2.4,m=(a+b)/2;B(a,b,v-D,v+D,z1-F,z1,'black');B(a,b,v-D,v+D,z0,z0+.9,'black');B(a,a+F,v-D,v+D,z0+.9,z1-F,'black');B(b-F,b,v-D,v+D,z0+.9,z1-F,'black');   // two sliding panels
    for(const[p,q,y]of[[a+F,m+1.3,v-1.1],[m-1.3,b-F,v+1.1]]){B(p,p+2.6,y-.9,y+.9,z0+.9,z1-F,'black');B(q-2.6,q,y-.9,y+.9,z0+.9,z1-F,'black');B(p+2.6,q-2.6,y-.9,y+.9,z0+.9,z0+5,'black');B(p+2.6,q-2.6,y-.9,y+.9,z1-F-2.6,z1-F,'black');const c2=(p+q)/2;B(c2-.45,c2+.45,y-.45,y+.45,z0+5,z1-F-2.6,'black',{plain:1,t:12});for(const g of[36,66])B(p+2.6,q-2.6,y-.45,y+.45,g-.45,g+.45,'black',{plain:1,t:12});quad(P(p+2.6,y,z0+5),P(q-2.6,y,z0+5),P(q-2.6,y,z1-F-2.6),P(p+2.6,y,z1-F-2.6),'glass',40)}
    for(const s of[-1,1])B(m-.5,m+.5,v+s*2.2-.5,v+s*2.2+.5,33,45,'brass')}
  if(k==='w'){const v=c+t/2,F=2,D=1.3,n=isVent(w,o)?1:Math.round((b-a)/24),W=(b-a-F)/n;B(a,b,v-D,v+D,z0,z0+F,'black');B(a,b,v-D,v+D,z1-F,z1,'black');for(let i=0;i<=n;i++)B(a+i*W,a+i*W+F,v-D,v+D,z0+F,z1-F,'black');
    if(!isVent(w,o))for(const q of[1/3,2/3]){const h=z0+(z1-z0)*q;for(let i=0;i<n;i++)B(a+i*W+F,a+(i+1)*W,v-.45,v+.45,h-.45,h+.45,'black',{plain:1,t:12})}
    quad(P(a+F,v,z0+F),P(b-F,v,z0+F),P(b-F,v,z1-F),P(a+F,v,z1-F),'glass',40);
    if(!isVent(w,o)){const inside=(nm==='Front'||nm==='North')?hi:lo,s=(nm==='Front'||nm==='North')?1:-1;if(f!=='tf')B(a-4.5,b+4.5,inside-s*2,inside+s*2.6,z0-1,z0+.35,'trim',{r:.3,seg:2})}}
}}
// panelled door leaf, hinge at the origin, running along +x
export function leaf(w,h,mat='white',glazed=false){const T=.8;if(glazed){box(0,-T,1,4.5,T,h,mat);box(w-4.5,-T,1,w,T,h,mat);box(4.5,-T,h-5,w-4.5,T,h,mat);box(4.5,-T,1,w-4.5,T,30,mat);quad([4.5,0,30],[w-4.5,0,30],[w-4.5,0,h-5],[4.5,0,h-5],'glass',40);for(const q of[45,60])box(4.5,-.5,q-.5,w-4.5,.5,q+.5,mat);box(w/2-.5,-.5,30,w/2+.5,.5,h-5,mat)}else box(0,-T,.6,w,T,h,mat,{t:5,rot:true});
  for(const s of[1,-1]){const e={a:s>0?[0,T]:[w,-T],d:[s,0],n:[0,s]};for(const[a,b]of glazed?[[6,26]]:[[7,30],[37,h-7]])frame(e,5,a,w-5,b,[[0,0],[.3,.35],[1,.35],[1.6,-.25],[2.2,-.1],[2.2,0]],mat);
    cyl(w-3,s*(T+.2),34.5,37.5,.9,'brass',{n:12});tube([[w-3,s*(T+.3),36],[w-3,s*(T+2),36],[w-5,s*(T+2.3),36],[w-8,s*(T+2.3),36]],.32,'brass',{n:8,seg:12})}}
export const LEAVES=Object.entries(PLAN.doors).flatMap(([f,l])=>l.map(d=>[f,...d]));
for(const[f,x,y,r,w]of LEAVES){cur.g=GR[f];at(x,y,FZ[f],r,()=>leaf(w,DOOR-1.2,'white',false))}
cur.g='gf';at(338,448.5,0,180,()=>leaf(37,DOOR-1.2,'white',true));cur.g='roof';if(PLAN.stairs.shape){at(274,295.5,TF,180,()=>leaf(37,82.8,'white',true));at(331,295.5,TF,180,()=>leaf(37,82.8,'white'))}else at(278.5,227,TF,90,()=>leaf(37,DOOR-1.2,'white',true));   // back door and roof doors
cur.g='doorL';leaf(29.15,DOOR-1.2,'doorwood');cur.g='doorR';leaf(29.15,DOOR-1.2,'doorwood');
export const PIVOTS={doorL:{p:[210.8,4.5,0],closed:0,open:90},doorR:{p:[269.2,4.5,0],closed:180,open:90}};
cur.g='gf';box(210,2,0,210.7,8,DOOR,'black');box(269.3,2,0,270,8,DOOR,'black');box(210.7,2,DOOR-.9,269.3,8,DOOR,'black');
// ---- one U-shaped staircase, the same on every floor: 9 risers, landing, 9 risers (7 inch risers, 10 inch treads)
if(PLAN.stairs.shape)stairsLU(PLAN,{FF,TF,CHS});else{const[X0,X1]=PLAN.stairs.x,[Y0,Y1]=PLAN.stairs.y,XL=PLAN.stairs.landing[1],R=PLAN.stairs.riser,Ya=243,Yb=249,YM=246;
 const nose=(z0,x)=>z0+R+(X1-x)*.7,nose2=(z0,x)=>z0+63+R+(x-XL)*.7;   // line through the step edges of each flight
 const wallBox=(g,z0,z1)=>{cur.g=g;cur.room='';const h=z1-z0,win=g==='roof'?[[249-Y0,279-Y0,TF+30-z0,TF+84-z0]]:[];   // the three walls round the stairs
   plane([X0,Y0,z0],[1,0,0],[0,0,1],X1-X0,h,[[0,0,X1-X0,h]],[0,1,0],'paint',.8);plane([X1,Y1,z0],[-1,0,0],[0,0,1],X1-X0,h,[[0,0,X1-X0,h]],[0,-1,0],'paint',.8);
   plane([X0,Y1,z0],[0,-1,0],[0,0,1],Y1-Y0,h,[[0,0,Y1-Y0,h]],[1,0,0],'paint',.8)};
 wallBox('gf',0,FF-6);wallBox('ff',FF-6,TF-6);
 {cur.g='roof';const h=6;for(const[o,U,l,n]of[[[X0,Y0],[1,0,0],X1-X0,[0,1,0]],[[X1,Y1],[-1,0,0],X1-X0,[0,-1,0]],[[X0,Y1],[0,-1,0],Y1-Y0,[1,0,0]]])plane([...o,TF-6],U,[0,0,1],l,h,[[0,0,l,h]],n,'paint',1.2)}
 cur.g='gf';plane([X0,Ya+3,0],[1,0,0],[0,1,0],X1-X0,Y1-Ya-3,[[0,0,X1-X0,Y1-Ya-3]],[0,0,1],'chevron',.6);   // floor under the upper flight
 const SL=FF-CH;   // slab with floor finish
 const flight=(g,z0,low)=>{cur.g=g;cur.room=g==='gf'?'living':'lobby';
  for(let k=1;k<=9;k++){const x=X1-10*(k-1),z=z0+R*k;quad([x,Ya,z-R],[x,Y0,z-R],[x,Y0,z-1.1],[x,Ya,z-1.1],'trim',6,{flip:true});if(k<9)box(x-10,Y0,z-1.1,x+.9,Ya+.6,z,'walnut',{r:.35,seg:2,rot:true})}
  box(X0,Y0,z0+63-1.1,XL+.9,Y1,z0+63,'walnut',{r:.35,seg:2});quad([XL,YM,z0+54],[XL,Y1,z0+54],[XL,Y1,z0+61.9],[XL,YM,z0+61.9],'trim',6);
  for(let k=10;k<=18;k++){const x=XL+10*(k-10),z=z0+R*k;quad([x,Yb,z-R],[x,Y1,z-R],[x,Y1,z-1.1],[x,Yb,z-1.1],'trim',6,{flip:true});if(k<18)box(x-.9,Yb-.6,z-1.1,x+10,Y1,z,'walnut',{r:.35,seg:2,rot:true})}
  // sloped plaster under each flight and under the landing
  const sl=(ya,yb,f,a,b)=>quad([a,ya,f(a)],[a,yb,f(a)],[b,yb,f(b)],[b,ya,f(b)],'ceiling',7,{});
  const s1=x=>Math.max(z0-SL,nose(z0,x)-R-8.4),s2=x=>nose2(z0,x)-R-8.4;
  if(!low)sl(Y0,YM,s1,X1,XL);quad([X0,Y0,z0+54],[X0,Y1,z0+54],[XL,Y1,z0+54],[XL,Y0,z0+54],'ceiling',7);sl(YM,Y1,s2,XL,X1);quad([X1,YM,s2(X1)],[X1,Y1,s2(X1)],[X1,Y1,z0+CHS[g]],[X1,YM,z0+CHS[g]],'trim',6);if(!low)quad([X1,YM,z0-SL],[X1,Y0,z0-SL],[X1,Y0,z0],[X1,YM,z0],'trim',6);
  // white strings with black balusters and a walnut rail
  const st=(ya,yb,f,x0,x1,down)=>{for(let x=x0;x<x1;x+=10){const q=Math.min(x+10,x1),t=v=>f(v)+2.6,b=v=>down===null?Math.max(z0,0):f(v)-R-8.4;for(const[y,s]of[[ya,-1],[yb,1]])quad([x,y,b(x)],[q,y,b(q)],[q,y,t(q)],[x,y,t(x)],'trim',7,{flip:s>0});quad([x,ya,t(x)],[q,ya,t(q)],[q,yb,t(q)],[x,yb,t(x)],'trim',7)}
   const n=Math.round((x1-x0-8)/4.2);for(let i=0;i<=n;i++){const x=x0+4+(x1-x0-8)*i/n,y=(ya+yb)/2;box(x-.3,y-.3,f(x)+2.6,x+.3,y+.3,f(x)+34.9,'black',{plain:1,t:12})}
   const y=(ya+yb)/2;bar([x0,y,f(x0)+3.2],[x1,y,f(x1)+3.2],3.4,1.1,'walnut',{r:.35,seg:2});bar([x0-1,y,f(x0-1)+36.1],[x1+1,y,f(x1+1)+36.1],2.4,2,'walnut',{r:.8,seg:3})};
  st(Ya,YM,x=>nose(z0,x),XL,X1,low?null:1);st(YM,Yb,x=>nose2(z0,x),XL,X1,1);
  const post=(x,y,a,b)=>{box(x-2,y-2,a,x+2,y+2,b,'walnut',{r:.35,seg:2,rot:true});box(x-2.5,y-2.5,b,x+2.5,y+2.5,b+1,'walnut',{r:.3,seg:2});ball(x,y,b+2.4,1.9,'brass')};
  if(low)post(X1+1.4,YM,0,46);post(XL-1.4,YM,z0+61,z0+63+46);post(X1+1.4,YM,z0+118,z0+126+46)};
 flight('gf',0,true);flight('ff',FF,false);
 // floor edges and the railing where the stairs come out at the top
 {cur.g='roof';const y0=Y0,y1=YM-2,x=X1+1.4,n=Math.round((y1-y0)/4.2);for(let i=1;i<n;i++)box(x-.3,y0+(y1-y0)*i/n-.3,TF+2.2,x+.3,y0+(y1-y0)*i/n+.3,TF+39,'black',{plain:1,t:16});box(x-1.7,y0,TF,x+1.7,y1,TF+2.2,'trim',{r:.4,seg:2});bar([x,y0,TF+40],[x,y1,TF+40],2.4,2,'walnut',{r:.8,seg:3})}}
// ---- wall tops (seen when the roof is off)
for(const f of['gf','ff']){cur.g=f;cur.room='';const z=FZ[f]+CHS[f]-.06;for(const w of WALLS[f]){const[,ax,a,b,c,t]=w;const q=ax==='x'?[a,c,b,c+t]:[c,a,c+t,b];emit('cap',[q[0],q[1],z,q[2],q[1],z,q[2],q[3],z,q[0],q[3],z],[0,0,1,0,0,1,0,0,1,0,0,1],[0,0,1,0,1,1,0,1],[0,1,2,0,2,3])}}
// ---- outside: walls, balconies, roof, steps and garden
{const out=(g,o,U,l,n,z0,z1,ops,mt)=>{cur.g=g;plane([...o,z0],U,[0,0,1],l,z1-z0,wallRects(l,z1-z0,ops),n,mt,2.2)};
 for(const f of['gf','ff']){const z=f==='ff'?FF:0,zb=f==='ff'?CH:0,zt=z+CHS[f],S=[['Front',[0,0],[1,0,0],480,[0,-1,0]],['Rear',[0,453],[1,0,0],480,[0,1,0]],['North',[0,0],[0,1,0],453,[-1,0,0]],['South',[480,0],[0,1,0],453,[1,0,0]]];
  for(const[nm,o,U,l,n]of S){const ops=WALLS[f].filter(w=>w[0].startsWith(nm)&&!w[0].includes('/')&&(nm!=='Rear'||w[0]==='Rear')&&(nm!=='Front'||w[0]==='Front')).flatMap(w=>w[6].map(k=>{const[a,b]=oz(w,k);return{k:k[0],u:k[1],v:k[2],z0:a+z-zb,z1:b+z-zb}})).concat(nm==='South'&&PLAN.screen?[{k:'screen',u:179.5,v:273.5,z0:f==='ff'?0:6,z1:f==='ff'?TF-27-zb:CH}]:[]).sort((a,b)=>a.u-b.u);out(f,o,U,l,n,zb,zt,ops,f==='gf'?'ashlar':'groove');
   }}
}
