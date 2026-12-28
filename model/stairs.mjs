// Stairs of Plan 10. Ground to upper floor: the engineer's L, 6 steps along the left wall, a corner landing, 17 steps along the back wall.
// Upper floor to roof: a U in the same place, 11 risers, landing, 11 risers. The space under the first staircase is closed.
import {at,box,ball,bar,quad,plane,cur} from './geo.mjs';
export function stairsLU(PLAN,{FF,TF,CHS}){const A=PLAN.stairs.first,B=PLAN.stairs.second,[X0,Y0,X1,Y1]=PLAN.stairs.void,SB=CHS.gf,RB=FF+CHS.ff,R1=FF/A.risers,R2=(TF-FF)/B.risers,T=A.tread,W1=A.x[1]-A.x[0],W2=B.front[1]-B.front[0],[n1,n2]=A.treads,zl=R1*(n1+1),m=B.risers/2,zm=FF+R2*m,XE=A.x[1]+n2*T,op={r:.35,seg:2,rot:true};
  const wall=(g,o,U,l,z0,z1,n)=>{cur.g=g;plane([...o,z0],U,[0,0,1],l,z1-z0,[[0,0,l,z1-z0]],n,'paint',.8)};cur.room='';
  // walls of the stairwell between the rooms, and the edges of both slabs
  for(const[g,a,b]of[['ff',SB,RB],['roof',RB,TF]]){wall(g,[X1,Y1],[-1,0,0],X1-X0,a,b,[0,-1,0]);wall(g,[X0,Y1],[0,-1,0],Y1-Y0,a,b,[1,0,0]);wall(g,[X0,Y0],[1,0,0],200.5-X0,a,b,[0,1,0])}
  wall('ff',[200.5,Y0],[1,0,0],X1-200.5,SB,FF,[0,1,0]);wall('roof',[200.5,Y0],[1,0,0],X1-200.5,RB,TF,[0,1,0]);
  cur.g='ff';quad([X1,Y0,SB],[X1,Y1,SB],[X1,Y1,FF],[X1,Y0,FF],'trim',6);cur.g='roof';quad([X1,Y0,RB],[X1,Y1,RB],[X1,Y1,TF],[X1,Y0,TF],'trim',6);
  // one straight flight in its own frame: x = walking direction, y = 0 at the open side. n treads and the last riser on to the landing. toFloor: the edge of the slab is the last riser
  const flight=(x,y,rot,z,n,W,R,o={})=>at(x,y,z,rot,()=>{const L=n*T,nose=u=>R+u*R/T,sof=u=>Math.max(o.flat??-99,u*R/T-8.4);
    for(let k=1;k<=n+1;k++){const u=T*(k-1),h=R*k;if(k<=n||!o.toFloor)quad([u,W,h-R],[u,0,h-R],[u,0,h-1.1],[u,W,h-1.1],'trim',6);if(k<=n)box(u-.9,-.4,h-1.1,u+T,W,h,'walnut',op)}
    if(!o.closed)for(let u=0;u<L;u+=T)quad([u,0,sof(u)],[u,W,sof(u)],[u+T,W,sof(u+T)],[u+T,0,sof(u+T)],'ceiling',7);
    const side=(a,b,u0,u1,down)=>{const t=u=>nose(u)+2.6;for(let u=u0;u<u1;u+=T){const q=Math.min(u+T,u1),d=v=>down??sof(v)-.3;for(const[v,s]of[[a,-1],[b,1]])quad([u,v,d(u)],[q,v,d(q)],[q,v,t(q)],[u,v,t(u)],'trim',7,{flip:s>0});quad([u,a,t(u)],[q,a,t(q)],[q,b,t(q)],[u,b,t(u)],'trim',7);if(down===undefined)quad([u,a,d(u)],[u,b,d(u)],[q,b,d(q)],[q,a,d(q)],'trim',7)}
      const y=(a+b)/2,c=Math.max(1,Math.round((u1-u0-7)/4.2));for(let i=0;i<=c;i++){const u=u0+3.5+(u1-u0-7)*i/c;box(u-.3,y-.3,nose(u)+2.6,u+.3,y+.3,nose(u)+38.8,'black',{plain:1,t:12})}
      bar([u0,y,nose(u0)+3.2],[u1,y,nose(u1)+3.2],3.4,1.1,'walnut',{r:.35,seg:2});bar([u0,y,nose(u0)+40],[u1,y,nose(u1)+40],2.4,2,'walnut',{r:.8,seg:3})};
    side(-2,1,0,L,o.closed?-z:undefined);if(o.wallside)side(W-1,W+2,0,o.wallside,o.flat)});
  const post=(x,y,a,b)=>{box(x-2,y-2,a,x+2,y+2,b,'walnut',op);box(x-2.5,y-2.5,b,x+2.5,y+2.5,b+1,'walnut',{r:.3,seg:2});ball(x,y,b+2.4,1.9,'brass')};
  cur.g='gf';cur.room='living';flight(A.x[1],A.y[0],90,0,n1,W1,R1,{closed:1});box(A.x[0],A.y[1],zl-1.1,A.x[1],Y1,zl,'walnut',op);flight(A.x[1],A.y[1],0,zl,n2,W1,R1,{closed:1,toFloor:1});
  box(A.x[1]+2,A.y[1]-3,0,XE,A.y[1]-2,6,'trim',{r:.3,seg:2,t:9});box(A.x[1]+2,A.y[0],0,A.x[1]+3,A.y[1]-3,6,'trim',{r:.3,seg:2,t:9});   // skirting
  post(A.x[1]+.5,A.y[0]-1.4,0,51);post(A.x[1]+.5,A.y[1]-.5,0,zl+53);post(XE+1.6,A.y[1]-.5,FF,FF+51);
  cur.g='ff';cur.room='lobby';flight(B.x[1],B.front[1],180,FF,m-1,W2,R2,{flat:SB-FF,wallside:X1-200.5});box(B.landing[0],Y0,zm-1.1,B.landing[1],Y1,zm,'walnut',{r:.35,seg:2});quad([X0,Y0,zm-9],[X0,Y1,zm-9],[B.landing[1],Y1,zm-9],[B.landing[1],Y0,zm-9],'ceiling',7);
  quad([B.landing[1],B.front[1]-1,zm-9],[B.landing[1],B.back[0]+1,zm-9],[B.landing[1],B.back[0]+1,zm-1],[B.landing[1],B.front[1]-1,zm-1],'trim',6);flight(B.x[0],B.back[0],0,zm,m-1,W2,R2,{toFloor:1});
  post(B.x[1]+1.6,Y0-.5,FF,FF+51);{const x=B.landing[1]-1.4,y=(B.front[1]+B.back[0])/2;box(x-2,y-4.5,zm-10,x+2,y+4.5,zm+53,'walnut',op);box(x-2.5,y-5,zm+53,x+2.5,y+5,zm+54,'walnut',{r:.3,seg:2})}cur.g='roof';cur.room='hall3';post(B.x[1]+1.6,B.back[0]-.5,TF,TF+51);
  // railing on the roof level along the open side of the stairs
  const y0=Y0,y1=B.back[0]-2.5,x=X1+1.6,c=Math.round((y1-y0)/4.2);for(let i=1;i<c;i++)box(x-.3,y0+(y1-y0)*i/c-.3,TF+2.2,x+.3,y0+(y1-y0)*i/c+.3,TF+39,'black',{plain:1,t:16});box(x-1.7,y0,TF,x+1.7,y1,TF+2.2,'trim',{r:.4,seg:2});bar([x,y0,TF+40],[x,y1,TF+40],2.4,2,'walnut',{r:.8,seg:3});cur.room='';
  return{XE,zl,zm,R1,R2}}
