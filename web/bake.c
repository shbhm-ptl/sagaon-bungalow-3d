// Light baker and renderer for the coded house model. Embree 4, OpenMP.
#include <embree4/rtcore.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <omp.h>
typedef struct{float x,y,z;}v3;
static inline v3 V(float a,float b,float c){v3 r={a,b,c};return r;}
static inline v3 add(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline v3 sub(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline v3 mul(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);} static inline v3 mm(v3 a,v3 b){return V(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline v3 cross(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline v3 norm(v3 a){return mul(a,1.f/sqrtf(dot(a,a)+1e-20f));} static inline v3 lerp3(v3 a,v3 b,float t){return add(mul(a,1-t),mul(b,t));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float lum(v3 a){return .2126f*a.x+.7152f*a.y+.0722f*a.z;}
enum{OPAQUE,GLASS,RIBBED,MIRROR,CAP};
typedef struct{float c[3];float rough,metal,a,emit,tw,th;int tex,kind,ds;float avg[3];}Mat;
typedef struct{int w,h,n;unsigned char*m[14];int mw[14],mh[14];}Tex;
typedef struct{float p[3],r,c[3];int g,s;}Light;
static float*VB;static unsigned*IB;static unsigned char*TM,*TG;static int NV,NT,NG,AW,AH,NL;static Mat*MT;static Tex TX[128];static int NTX;static Light*LT;
static float*LA[2],*LVv[2];static float mixB=0;  // state 0 = finished house, 1 = floors apart, roof off
static RTCDevice dev;static RTCScene gs[16],top;static RTCGeometry inst[16];static unsigned*gt[16];static int gn[16],vis[16];static float XF[16][12],s2l[256];
static v3 SUND={.52f,.6f,.61f};static float SKYK=1;static float SUNK=4.2f;
void set_env(float x,float y,float z,float sun,float sky){SUND=norm(V(x,y,z));SUNK=sun;SKYK=sky;}
void init(float*v,int nv,unsigned*i,int nt,unsigned char*tm,unsigned char*tg,int ng,Mat*m,int aw,int ah,Light*l,int nl){
  VB=v;NV=nv;IB=i;NT=nt;TM=tm;TG=tg;NG=ng;MT=m;AW=aw;AH=ah;LT=l;NL=nl;for(int k=0;k<256;k++){float c=k/255.f;s2l[k]=c<=.04045f?c/12.92f:powf((c+.055f)/1.055f,2.4f);}
  for(int s=0;s<2;s++){LA[s]=calloc((size_t)aw*ah*3,4);LVv[s]=calloc((size_t)nv*3,4);}
  dev=rtcNewDevice("threads=2");for(int g=0;g<ng;g++){int n=0;for(int t=0;t<nt;t++)n+=tg[t]==g;gn[g]=n;gt[g]=malloc(4*(n+1));unsigned*ix=0;gs[g]=rtcNewScene(dev);rtcSetSceneBuildQuality(gs[g],RTC_BUILD_QUALITY_HIGH);
    RTCGeometry G=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,v,0,40,nv);ix=rtcSetNewGeometryBuffer(G,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,n);int k=0;for(int t=0;t<nt;t++)if(tg[t]==g){gt[g][k]=t;ix[k*3]=i[t*3];ix[k*3+1]=i[t*3+1];ix[k*3+2]=i[t*3+2];k++;}
    rtcCommitGeometry(G);rtcAttachGeometry(gs[g],G);rtcReleaseGeometry(G);rtcCommitScene(gs[g]);}
  top=rtcNewScene(dev);for(int g=0;g<ng;g++){inst[g]=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_INSTANCE);rtcSetGeometryInstancedScene(inst[g],gs[g]);rtcSetGeometryTimeStepCount(inst[g],1);rtcAttachGeometryByID(top,inst[g],g);vis[g]=1;}}
// 3x4 row-major transform per group
void set_xf(float*x,int*on){for(int g=0;g<NG;g++){memcpy(XF[g],x+g*12,48);rtcSetGeometryTransform(inst[g],0,RTC_FORMAT_FLOAT3X4_ROW_MAJOR,XF[g]);if(on[g])rtcEnableGeometry(inst[g]);else rtcDisableGeometry(inst[g]);vis[g]=on[g];rtcCommitGeometry(inst[g]);}rtcCommitScene(top);}
void add_tex(unsigned char*d,int w,int h){Tex*t=&TX[NTX++];t->w=w;t->h=h;int n=0;t->m[0]=d;t->mw[0]=w;t->mh[0]=h;while(w>1&&h>1&&n<12){int W=w/2,H=h/2;unsigned char*q=malloc(W*H*3),*s=t->m[n];for(int y=0;y<H;y++)for(int x=0;x<W;x++)for(int c=0;c<3;c++)q[(y*W+x)*3+c]=(s[(2*y*w+2*x)*3+c]+s[(2*y*w+2*x+1)*3+c]+s[((2*y+1)*w+2*x)*3+c]+s[((2*y+1)*w+2*x+1)*3+c]+2)/4;n++;t->m[n]=q;t->mw[n]=W;t->mh[n]=H;w=W;h=H;}t->n=n+1;}
static v3 tx1(Tex*t,int l,float u,float v){int w=t->mw[l],h=t->mh[l];u=u*w-.5f;v=(1-v)*h-.5f;float fu=floorf(u),fv=floorf(v);int x=(int)fu%w,y=(int)fv%h;if(x<0)x+=w;if(y<0)y+=h;float a=u-fu,b=v-fv;int X=x+1==w?0:x+1,Y=y+1==h?0:y+1;unsigned char*m=t->m[l],*p=m+(y*w+x)*3,*q=m+(y*w+X)*3,*r=m+(Y*w+x)*3,*s=m+(Y*w+X)*3;float o[3];for(int c=0;c<3;c++)o[c]=(s2l[p[c]]*(1-a)+s2l[q[c]]*a)*(1-b)+(s2l[r[c]]*(1-a)+s2l[s[c]]*a)*b;return V(o[0],o[1],o[2]);}
static v3 tex(Tex*t,float u,float v,float lod){u-=floorf(u);v-=floorf(v);lod=cl(lod,0,t->n-1.01f);int l=lod;float f=lod-l;v3 a=tx1(t,l,u,v);return f<.02f?a:lerp3(a,tx1(t,l+1,u,v),f);}
static inline unsigned hs(unsigned x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline float fr(float x){return x-floorf(x);}
typedef struct{v3 p,n,ng;float u,v,t;int m,back;v3 E;int tri,g;}Hit;
static v3 skyc(v3 d){float h=cl(d.y,-.1f,1);float t=powf(cl(1-h,0,1),4.f);v3 z=V(.40f,.60f,.92f),o=V(.98f,.98f,.96f);v3 c=lerp3(z,o,cl(t*.75f+.18f,0,1));float s=cl(dot(d,SUND),0,1);c=add(c,mul(V(1,.86f,.66f),.35f*powf(s,18.f)));return c;}
static v3 bakedAt(int s,int t,float b0,float b1,float b2){unsigned*i=IB+t*3;float*a=VB+i[0]*10,*b=VB+i[1]*10,*c=VB+i[2]*10;if(a[8]>=0){float x=(a[8]*b0+b[8]*b1+c[8]*b2)*AW-.5f,y=(a[9]*b0+b[9]*b1+c[9]*b2)*AH-.5f;int X=cl(floorf(x),0,AW-2),Y=cl(floorf(y),0,AH-2);float fx=cl(x-X,0,1),fy=cl(y-Y,0,1);float*L=LA[s]+((size_t)Y*AW+X)*3,*M=L+AW*3;v3 r;float*o=&r.x;for(int k=0;k<3;k++)o[k]=(L[k]*(1-fx)+L[3+k]*fx)*(1-fy)+(M[k]*(1-fx)+M[3+k]*fx)*fy;return r;}
  float*A=LVv[s]+i[0]*3,*B=LVv[s]+i[1]*3,*C=LVv[s]+i[2]*3;return V(A[0]*b0+B[0]*b1+C[0]*b2,A[1]*b0+B[1]*b1+C[1]*b2,A[2]*b0+B[2]*b1+C[2]*b2);}
static float MG[8]={-1,-1,-1,-1,-1,-1,-1,-1};void set_mixg(float*m,int n){for(int i=0;i<8;i++)MG[i]=i<n?m[i]:-1;}   // light blend per part of the house
static int isect(v3 o,v3 d,float tn,float tf,Hit*h,int st,int coh){struct RTCRayHit r;r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.tnear=tn;r.ray.tfar=tf;r.ray.mask=-1;r.ray.flags=0;r.ray.time=0;r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;
  struct RTCIntersectArguments a;rtcInitIntersectArguments(&a);a.flags=coh?RTC_RAY_QUERY_FLAG_COHERENT:RTC_RAY_QUERY_FLAG_INCOHERENT;rtcIntersect1(top,&r,&a);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return 0;
  int g=r.hit.instID[0],t=gt[g][r.hit.primID];float b1=r.hit.u,b2=r.hit.v,b0=1-b1-b2;unsigned*i=IB+t*3;float*A=VB+i[0]*10,*B=VB+i[1]*10,*C=VB+i[2]*10;float*X=XF[g];
  v3 n=V(A[3]*b0+B[3]*b1+C[3]*b2,A[4]*b0+B[4]*b1+C[4]*b2,A[5]*b0+B[5]*b1+C[5]*b2),e=cross(V(B[0]-A[0],B[1]-A[1],B[2]-A[2]),V(C[0]-A[0],C[1]-A[1],C[2]-A[2]));
  h->n=norm(V(X[0]*n.x+X[1]*n.y+X[2]*n.z,X[4]*n.x+X[5]*n.y+X[6]*n.z,X[8]*n.x+X[9]*n.y+X[10]*n.z));h->ng=norm(V(X[0]*e.x+X[1]*e.y+X[2]*e.z,X[4]*e.x+X[5]*e.y+X[6]*e.z,X[8]*e.x+X[9]*e.y+X[10]*e.z));
  h->t=r.ray.tfar;h->p=add(o,mul(d,h->t));h->u=A[6]*b0+B[6]*b1+C[6]*b2;h->v=A[7]*b0+B[7]*b1+C[7]*b2;h->m=TM[t];h->back=dot(h->ng,d)>0;h->tri=t;h->g=g;
  if(st<2)h->E=bakedAt(st,t,b0,b1,b2);else{float mb=MG[g]>=0?MG[g]:mixB;v3 a0=mb<1?bakedAt(0,t,b0,b1,b2):V(0,0,0),a1=mb>0?bakedAt(1,t,b0,b1,b2):V(0,0,0);h->E=lerp3(a0,a1,mb);}return 1;}
static int occ(v3 o,v3 d,float tn,float tf){struct RTCRay r;r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;r.tnear=tn;r.tfar=tf;r.mask=-1;r.flags=0;r.time=0;rtcOccluded1(top,&r,0);return r.tfar<0;}
static v3 shadow(v3 o,v3 d,float tf){if(!occ(o,d,.0015f,tf))return V(1,1,1);v3 T=V(1,1,1);float tn=.0015f;for(int k=0;k<10;k++){Hit h;if(!isect(o,d,tn,tf,&h,0,0))return T;Mat*m=MT+h.m;if(m->kind==GLASS)T=mul(T,.92f);else if(m->kind==RIBBED)T=mul(T,.62f);else if(m->emit>1)T=T;else return V(0,0,0);tn=h.t+.0008f;}return V(0,0,0);}
static void basis(v3 n,v3*t,v3*b){*t=norm(fabsf(n.y)<.9f?cross(V(0,1,0),n):cross(V(1,0,0),n));*b=cross(n,*t);}
static v3 gather(int st,v3 p,v3 n,int N,unsigned seed,float*bk){v3 t,b,S=V(0,0,0);basis(n,&t,&b);float r0=hs(seed)*2.3283064e-10f,r1=hs(seed+77)*2.3283064e-10f;int back=0;
  for(int i=0;i<N;i++){float u=fr(r0+(i+.5f)/N),w=fr(r1+i*.61803399f),r=sqrtf(u),a=6.2831853f*w;v3 d=add(add(mul(t,r*cosf(a)),mul(b,r*sinf(a))),mul(n,sqrtf(1-u)));v3 T=V(1,1,1);float tn=.0004f;
    for(int k=0;k<7;k++){Hit h;if(!isect(p,d,tn,1e9f,&h,st,0)){S=add(S,mm(T,mul(skyc(d),d.y>-.02f?SKYK:.0f)));break;}Mat*m=MT+h.m;if(m->kind==GLASS){T=mul(T,.93f);tn=h.t+.0005f;continue;}if(m->kind==RIBBED){S=add(S,mul(mm(T,mm(V(m->avg[0],m->avg[1],m->avg[2]),h.E)),.4f));T=mul(T,.6f);tn=h.t+.0005f;continue;}
      if(m->emit>1){break;}if(h.back&&!m->ds&&m->kind!=CAP){if(h.t<1.f)back++;break;}
      if(m->kind==MIRROR||m->metal>.5f){S=add(S,mul(mm(T,mm(V(m->avg[0],m->avg[1],m->avg[2]),h.E)),.8f));break;}
      v3 c=V(m->avg[0],m->avg[1],m->avg[2]);S=add(S,mm(T,add(mm(c,h.E),mul(c,m->emit*.6f))));break;}}
  *bk=(float)back/N;return mul(S,1.f/N);}
static v3 direct(int st,v3 p,v3 n,unsigned seed,int ns){v3 S=V(0,0,0);float c=dot(n,SUND);if(c>0){v3 t,b;basis(SUND,&t,&b);v3 A=V(0,0,0);float q=hs(seed)*2.3283064e-10f;for(int i=0;i<ns;i++){float r=.022f*sqrtf((i+.5f)/ns),a=6.2831853f*fr(q+i*.618034f);v3 d=norm(add(SUND,add(mul(t,r*cosf(a)),mul(b,r*sinf(a)))));A=add(A,shadow(p,d,1e9f));}S=mul(mm(A,V(1,.92f,.80f)),SUNK*c/ns);}
  for(int l=0;l<NL;l++){Light*L=LT+l;if(!vis[L->g]||(st==1))continue;float*X=XF[L->g];v3 q=V(X[0]*L->p[0]+X[1]*L->p[1]+X[2]*L->p[2]+X[3],X[4]*L->p[0]+X[5]*L->p[1]+X[6]*L->p[2]+X[7],X[8]*L->p[0]+X[9]*L->p[1]+X[10]*L->p[2]+X[11]);v3 d=sub(q,p);float d2=dot(d,d);if(d2>30)continue;float dl=sqrtf(d2);d=mul(d,1/dl);float k=dot(n,d);if(k<=0)continue;float I=L->s?.95f*powf(cl(d.y,0,1),1.6f)+.05f:1;float e=.31f*I*k/(d2+.03f);float wn=1-d2/30.f;e*=wn*wn;if(e*L->c[0]<.0012f)continue;
    v3 A=V(0,0,0);int m=d2<4?3:2;for(int i=0;i<m;i++){unsigned h=hs(seed*31+l*977+i*131);v3 j=V((h&1023)/511.5f-1,((h>>10)&1023)/511.5f-1,((h>>20)&1023)/511.5f-1);v3 e2=add(q,mul(j,L->r*.75f));v3 dd=sub(e2,p);float t=sqrtf(dot(dd,dd));A=add(A,shadow(p,mul(dd,1/t),t-L->r*1.4f));}S=add(S,mul(mm(A,V(L->c[0],L->c[1],L->c[2])),e/m));}return S;}
// charts: o(3) u(3) v(3) n(3) res rot ax ay aw ah g rect0 nrect  (floats)
void bake(int st,float*C,int nc,float*R,int np,int*rays,int nsun){size_t NA=(size_t)AW*AH;float*pos=malloc(NA*12),*D=calloc(NA*3,4),*I=calloc(NA*3,4),*DV=calloc((size_t)NV*3,4);signed char*val=calloc(NA,1);int*own=malloc(NA*4);unsigned char*gg=malloc(NA);float*nn=malloc(nc*12);char*vv=malloc(NV);int*vg=malloc(NV*4);for(int v=0;v<NV;v++)vg[v]=-1;
  for(int t=0;t<NT;t++)for(int k=0;k<3;k++)vg[IB[t*3+k]]=(MT[TM[t]].ds?256:0)|TG[t];for(size_t i=0;i<NA;i++)own[i]=-1;
  for(int c=0;c<nc;c++){float*q=C+c*21;int g=q[18];float*X=XF[g];nn[c*3]=X[0]*q[9]+X[1]*q[10]+X[2]*q[11];nn[c*3+1]=X[4]*q[9]+X[5]*q[10]+X[6]*q[11];nn[c*3+2]=X[8]*q[9]+X[9]*q[10]+X[10]*q[11];int r0=q[19],nr=q[20];float mu=0,mv=0;for(int r=0;r<nr;r++){mu=fmaxf(mu,R[(r0+r)*4+2]);mv=fmaxf(mv,R[(r0+r)*4+3]);}
    for(int y=0;y<(int)q[17];y++)for(int x=0;x<(int)q[16];x++){float a=x*q[12],b=y*q[12];if(q[13]>0){float s=a;a=b;b=s;}size_t i=(size_t)((int)q[15]+y)*AW+(int)q[14]+x;own[i]=c;float m=q[12]*.55f;int ok=0;float A=a,B=b;for(int r=0;r<nr&&!ok;r++){float*k=R+(r0+r)*4;if(a>=k[0]-m&&a<=k[2]+m&&b>=k[1]-m&&b<=k[3]+m){ok=1;A=a;B=b;float in=q[12]*.45f;if(a<in)A=in;if(a>mu-in)A=mu-in;if(b<in)B=in;if(b>mv-in)B=mv-in;}}
      v3 p=add(V(q[0],q[1],q[2]),add(mul(V(q[3],q[4],q[5]),A),mul(V(q[6],q[7],q[8]),B)));pos[i*3]=X[0]*p.x+X[1]*p.y+X[2]*p.z+X[3]+nn[c*3]*.0015f;pos[i*3+1]=X[4]*p.x+X[5]*p.y+X[6]*p.z+X[7]+nn[c*3+1]*.0015f;pos[i*3+2]=X[8]*p.x+X[9]*p.y+X[10]*p.z+X[11]+nn[c*3+2]*.0015f;gg[i]=g;val[i]=ok&&vis[g]?1:0;}}
  double t9=omp_get_wtime();printf("setup");fflush(stdout);float*L=LA[st],*LV=LVv[st];memset(L,0,NA*12);memset(LV,0,(size_t)NV*12);
  #pragma omp parallel for schedule(dynamic,4096)
  for(size_t i=0;i<NA;i++)if(val[i]>0){int c=own[i];v3 e=direct(st,V(pos[i*3],pos[i*3+1],pos[i*3+2]),V(nn[c*3],nn[c*3+1],nn[c*3+2]),i,nsun);D[i*3]=e.x;D[i*3+1]=e.y;D[i*3+2]=e.z;memcpy(L+i*3,&e,12);}
  printf("direct texels %.1f\n",omp_get_wtime()-t9);fflush(stdout);
  #define VP v3 p,n;{float*a=VB+v*10;float*X=XF[vg[v]&255];p=V(X[0]*a[0]+X[1]*a[1]+X[2]*a[2]+X[3],X[4]*a[0]+X[5]*a[1]+X[6]*a[2]+X[7],X[8]*a[0]+X[9]*a[1]+X[10]*a[2]+X[11]);n=norm(V(X[0]*a[3]+X[1]*a[4]+X[2]*a[5],X[4]*a[3]+X[5]*a[4]+X[6]*a[5],X[8]*a[3]+X[9]*a[4]+X[10]*a[5]));p=add(p,mul(n,.0012f));if((vg[v]&255)<2){float fy=a[1]>3.f?a[1]-3.2004f:a[1];if(fy>-.003f&&fy<.0125f)p.y+=.0128f-fy;}}
  #define SK (vg[v]<0||!vis[vg[v]&255]||VB[v*10+8]>=0)
  #pragma omp parallel for schedule(dynamic,2048)
  for(int v=0;v<NV;v++){vv[v]=1;if(SK)continue;VP;v3 e=direct(st,p,n,v*7+3,12);if(vg[v]&256){v3 f=direct(st,sub(p,mul(n,.0024f)),mul(n,-1),v*7+5,8);e=add(mul(e,.65f),mul(f,.35f));}DV[v*3]=e.x;DV[v*3+1]=e.y;DV[v*3+2]=e.z;memcpy(LV+v*3,&e,12);}
  printf("direct verts %.1f\n",omp_get_wtime()-t9);fflush(stdout);{float*T=malloc(NA*12);for(int l=0;l<2;l++){
      #pragma omp parallel for schedule(dynamic,16)
      for(int y=0;y<AH;y++)for(int x=0;x<AW;x++){size_t i=(size_t)y*AW+x;for(int k=0;k<3;k++)T[i*3+k]=D[i*3+k];if(val[i]<=0)continue;float w=0,o[3]={0,0,0};static const float K[2]={.5f,.25f};for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++){int X=x+b,Y=y+a;if(X<0||Y<0||X>=AW||Y>=AH)continue;size_t j=(size_t)Y*AW+X;if(val[j]<=0||own[j]!=own[i])continue;float q=K[abs(a)]*K[abs(b)];w+=q;for(int k=0;k<3;k++)o[k]+=q*D[j*3+k];}for(int k=0;k<3;k++)T[i*3+k]=o[k]/w;}
      memcpy(D,T,NA*12);}free(T);memcpy(L,D,NA*12);}
  float*tmp=malloc(NA*12),*tv=malloc((size_t)NV*12);
  for(int ps=0;ps<np;ps++){int N=rays[ps];double t0=omp_get_wtime();
    #pragma omp parallel for schedule(dynamic,2048)
    for(size_t i=0;i<NA;i++)if(val[i]!=0){int c=own[i];float b;v3 e=gather(st,V(pos[i*3],pos[i*3+1],pos[i*3+2]),V(nn[c*3],nn[c*3+1],nn[c*3+2]),N,i*3+ps*7919,&b);if(ps==0&&b>.12f)val[i]=-1;memcpy(I+i*3,&e,12);}
    #pragma omp parallel for schedule(dynamic,1024)
    for(int v=0;v<NV;v++){if(SK)continue;VP;float b,b2=0;int M=N*3/4<24?24:N*3/4;v3 e=gather(st,p,n,M,v*5+ps*104729,&b);if(vg[v]&256){v3 f=gather(st,sub(p,mul(n,.0024f)),mul(n,-1),M/2,v*5+ps*1299,&b2);e=add(mul(e,.6f),mul(f,.4f));}if(ps==0)vv[v]=b<=.34f;memcpy(tv+v*3,&e,12);}
    // smooth the bounced light only, inside each flat surface
    int lv=ps==np-1?4:3;for(int l=0;l<lv;l++){int s=1<<l;float sg=l==0?.5f:.28f;
      #pragma omp parallel for schedule(dynamic,16)
      for(int y=0;y<AH;y++)for(int x=0;x<AW;x++){size_t i=(size_t)y*AW+x;if(val[i]<=0){tmp[i*3]=I[i*3];tmp[i*3+1]=I[i*3+1];tmp[i*3+2]=I[i*3+2];continue;}static const float K[3]={.375f,.25f,.0625f};float w=0,o[3]={0,0,0},li=I[i*3]+I[i*3+1]+I[i*3+2]+1e-4f;for(int a=-2;a<=2;a++)for(int b=-2;b<=2;b++){int X=x+b*s,Y=y+a*s;if(X<0||Y<0||X>=AW||Y>=AH)continue;size_t j=(size_t)Y*AW+X;if(val[j]<=0||own[j]!=own[i])continue;float d=(I[j*3]+I[j*3+1]+I[j*3+2]-li)/(li*sg);float q=K[abs(a)]*K[abs(b)]*expf(-d*d);w+=q;for(int k=0;k<3;k++)o[k]+=q*I[j*3+k];}for(int k=0;k<3;k++)tmp[i*3+k]=o[k]/w;}
      memcpy(I,tmp,NA*12);}
    #pragma omp parallel for
    for(size_t i=0;i<NA;i++)for(int k=0;k<3;k++)L[i*3+k]=val[i]>0?D[i*3+k]+I[i*3+k]:0;
    // fill hidden texels from their neighbours
    {signed char*ok=malloc(NA);for(size_t i=0;i<NA;i++)ok[i]=val[i]>0;for(int it=0;it<14;it++){signed char*nx=malloc(NA);memcpy(nx,ok,NA);
      #pragma omp parallel for
      for(int y=0;y<AH;y++)for(int x=0;x<AW;x++){size_t i=(size_t)y*AW+x;if(ok[i])continue;float s[3]={0,0,0};int n=0;for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++){int X=x+b,Y=y+a;if(X<0||Y<0||X>=AW||Y>=AH)continue;size_t j=(size_t)Y*AW+X;if(!ok[j]||(own[i]>=0&&own[j]!=own[i]))continue;n++;for(int k=0;k<3;k++)s[k]+=L[j*3+k];}if(n){for(int k=0;k<3;k++)L[i*3+k]=s[k]/n;nx[i]=1;}}memcpy(ok,nx,NA);free(nx);}free(ok);}
    for(int v=0;v<NV;v++)if(!(SK))for(int k=0;k<3;k++)LV[v*3+k]=vv[v]?DV[v*3+k]+tv[v*3+k]:0;
    {char*ok=malloc(NV);memcpy(ok,vv,NV);float*ac=calloc((size_t)NV*4,4);for(int it=0;it<5;it++){memset(ac,0,(size_t)NV*16);for(int t=0;t<NT;t++){unsigned*q=IB+t*3;for(int a=0;a<3;a++)if(!ok[q[a]])for(int b=0;b<3;b++)if(b!=a&&ok[q[b]]){ac[q[a]*4+3]+=1;for(int k=0;k<3;k++)ac[q[a]*4+k]+=LV[q[b]*3+k];}}for(int v=0;v<NV;v++)if(!ok[v]&&ac[v*4+3]>0){for(int k=0;k<3;k++)LV[v*3+k]=ac[v*4+k]/ac[v*4+3];ok[v]=1;}}
      // light smoothing between neighbouring vertices
      for(int sm=0;sm<3;sm++){memset(ac,0,(size_t)NV*16);for(int t=0;t<NT;t++){unsigned*q=IB+t*3;for(int a=0;a<3;a++)for(int b=0;b<3;b++)if(b!=a){float*A=VB+q[a]*10+3,*B=VB+q[b]*10+3;float w=A[0]*B[0]+A[1]*B[1]+A[2]*B[2];w=w>.8f?(w-.8f)*5:0;ac[q[a]*4+3]+=w;for(int k=0;k<3;k++)ac[q[a]*4+k]+=w*LV[q[b]*3+k];}}for(int v=0;v<NV;v++)if(ac[v*4+3]>.01f)for(int k=0;k<3;k++)LV[v*3+k]=.55f*LV[v*3+k]+.45f*ac[v*4+k]/ac[v*4+3];}free(ac);free(ok);}
    printf("pass %d rays %d %.1fs\n",ps,N,omp_get_wtime()-t0);fflush(stdout);}
  free(pos);free(D);free(I);free(DV);free(val);free(own);free(gg);free(nn);free(vv);free(vg);free(tmp);free(tv);}
float*light_atlas(int s){return LA[s];}float*light_verts(int s){return LVv[s];}
// ------------------------------------------------------------------ camera
static float PIX,DIM=.4f,CAPL=.4f,HAZE=1,FMIN=.012f;static int INSIDE=1;void set_fmin(float f){FMIN=f;}
static int ADAPT=1;static float JIT=1;void set_jit(float j){JIT=j;}static float ADF;void set_adapt(int a){ADAPT=a;}
static float BGK=1.05f;static const float DOORZ=-.1143f;void set_bg(float f){BGK=f;}
static v3 bg(v3 d){return mul(skyc(d),BGK);}
static v3 shade(v3 ro,v3 rd,int depth,float dist,unsigned rs){v3 T=V(1,1,1),S=V(0,0,0);float tn=1e-4f;int thru=0;
  for(int k=0;k<14;k++){Hit h;int hit=isect(ro,rd,tn,1e9f,&h,2,depth==0);if(INSIDE&&fabsf(rd.z)>1e-5f){float pt_=(DOORZ-ro.z)/rd.z;if(pt_>1e-4f&&pt_<(hit?h.t:1e9f)){float px=ro.x+rd.x*pt_,py=ro.y+rd.y*pt_;if(px>5.334f&&px<6.858f&&py>-.02f&&py<2.14f)thru^=1;}}if(!hit)return add(S,mm(T,mul(bg(rd),thru?DIM:1)));Mat*m=MT+h.m;v3 n=h.back?mul(h.n,-1):h.n;if(dot(n,rd)>0)n=sub(n,mul(rd,1.02f*dot(n,rd)));n=norm(n);float cs=cl(-dot(n,rd),0,1),f5=powf(1-cs,5);v3 c=V(m->c[0],m->c[1],m->c[2]);
    if(m->kind==CAP)return add(S,mm(T,mul(c,CAPL)));if(m->emit>1)return add(S,mm(T,mul(c,m->emit*.42f)));
    if(m->kind==GLASS){float F=.04f+.96f*f5;if(depth<1){v3 r=sub(rd,mul(n,2*dot(rd,n)));v3 q=shade(add(h.p,mul(n,2e-4f)),r,depth+2,dist+h.t,rs+9);S=add(S,mm(T,mul(q,F*.8f)));}T=mul(T,(1-F)*(1-m->a*.35f));if(m->a>.2f)S=add(S,mm(T,mul(mm(c,h.E),.10f)));else if(!h.back||1)thru^=INSIDE;ro=add(h.p,mul(rd,2e-4f));dist+=h.t;continue;}
    if(m->kind==RIBBED){float u=h.u*1.7f;v3 t=norm(cross(V(0,1,0),h.ng));S=add(S,mm(T,mul(mm(c,h.E),.46f*(1+.16f*sinf(u*6.2831853f)))));T=mul(T,.5f);rd=norm(add(rd,mul(t,.34f*cosf(u*6.2831853f))));ro=add(h.p,mul(rd,3e-4f));dist+=h.t;continue;}
    if(m->kind==MIRROR){if(depth>2)return add(S,mm(T,mm(c,h.E)));T=mm(T,mul(c,.94f));rd=sub(rd,mul(n,2*dot(rd,n)));ro=add(h.p,mul(n,2e-4f));dist+=h.t;thru=0;continue;}
    if(m->tex>=0){Tex*t=TX+m->tex;float fp=(dist+h.t)*PIX/fmaxf(cs,.12f);v3 a=tex(t,h.u,h.v,log2f(fp/m->tw*t->w+1e-6f)-.35f);c=mm(c,a);}
    float dm=thru?DIM:1;v3 E=mul(h.E,dm);if(m->metal>.5f){v3 r=sub(rd,mul(n,2*dot(rd,n)));v3 q=E;if(depth<2){float j=m->rough*m->rough*1.6f*JIT;unsigned a=hs(rs*7+k);r=norm(add(r,V(j*((a&1023)/511.5f-1),j*(((a>>10)&1023)/511.5f-1),j*(((a>>20)&1023)/511.5f-1))));if(dot(r,h.ng)*(h.back?-1:1)>0)q=shade(add(h.p,mul(n,3e-4f)),r,depth+2,dist+h.t,rs+17);q=lerp3(q,E,.22f);}v3 F=add(c,mul(sub(V(1,1,1),c),f5*.8f));return add(S,mm(T,mm(F,q)));}
    v3 o=add(mm(c,E),mul(c,m->emit*.55f));float g=1-m->rough;if(g>.35f&&depth<2){float F=(.04f+.96f*f5*g)*cl((g-.3f)*2.f,0,1);if(F>FMIN){float k0=cl((F-FMIN)/(FMIN*.6f+1e-4f),0,1);v3 r=sub(rd,mul(n,2*dot(rd,n)));float j=m->rough*m->rough*.9f*JIT;unsigned a=hs(rs*13+k);r=norm(add(r,V(j*((a&1023)/511.5f-1),j*(((a>>10)&1023)/511.5f-1),j*(((a>>20)&1023)/511.5f-1))));if(dot(r,n)>.01f){v3 q=shade(add(h.p,mul(n,3e-4f)),r,depth+2,dist+h.t,rs+29);o=add(mul(o,1-F),mul(lerp3(E,q,k0),F*dm));}}else o=add(mul(o,1-F),mul(E,F));}
    else if(m->rough>.75f)o=add(o,mul(E,.05f*f5));
    float D=dist+h.t;if(HAZE>0&&D>38){float f=1-expf(-(D-38)*.011f*HAZE);o=lerp3(o,mul(V(.93f,.96f,.97f),dm*BGK),f);}
    return add(S,mm(T,o));}return S;}
// Khronos neutral curve: keeps the moodboard colours true
static v3 tone(v3 c,float ex){c=V(c.x*ex*.975f,c.y*ex,c.z*ex*1.06f);{float l=lum(c);c=lerp3(V(l,l,l),c,.86f);}float x=fminf(c.x,fminf(c.y,c.z)),o=x<.08f?x-6.25f*x*x:.04f;c=V(c.x-o,c.y-o,c.z-o);float p=fmaxf(c.x,fmaxf(c.y,c.z)),st=.8f-.04f;if(p<st)return c;float d=1-st,np=1-d*d/(p+d-st);c=mul(c,np/p);float g=1-1/(.15f*(p-np)+1);return lerp3(c,V(np,np,np),g);}
static inline unsigned char enc(float x,float dn){x=cl(x,0,1);x=x<=.0031308f?12.92f*x:1.055f*powf(x,1/2.4f)-.055f;return cl(x*255+dn,0,255);}
// cam: eye(3) target(3) up(3) fovy(deg) ; ortho: fovy<0 -> -height in metres
void render(float*cam,int w,int h,int spp,float expo,float mx,float dim,float capl,int inside,float haze,unsigned seed,unsigned char*out,float*mask,int mw,int mh,float*mb){mixB=mx;DIM=dim;CAPL=capl;INSIDE=inside;HAZE=haze;v3 e=V(cam[0],cam[1],cam[2]),f=norm(sub(V(cam[3],cam[4],cam[5]),e)),r=norm(cross(f,V(cam[6],cam[7],cam[8]))),u=cross(r,f);int ortho=cam[9]<0;float th=ortho?-cam[9]/2:tanf(cam[9]*.00872664626f);PIX=ortho?0:2*th/h;float op=2*th/h;
  float*B=calloc((size_t)w*h*3,4);int base=spp<=3?spp:(ADAPT?2:spp);
  for(int pass=0;pass<2;pass++){unsigned char*fl=0;if(pass){if(base==spp)break;fl=calloc(w*h,1);
      #pragma omp parallel for
      for(int y=0;y<h;y++)for(int x=0;x<w;x++){float*c=B+((size_t)y*w+x)*3;float m=0;for(int k=0;k<4;k++){int X=x+(k==0)-(k==1),Y=y+(k==2)-(k==3);if(X<0||Y<0||X>=w||Y>=h)continue;float*q=B+((size_t)Y*w+X)*3;for(int i=0;i<3;i++){float a=sqrtf(c[i]/base),b=sqrtf(q[i]/base);m=fmaxf(m,fabsf(a-b));}}fl[y*w+x]=m>.028f;}}
  #pragma omp parallel for schedule(dynamic,1) collapse(2)
  for(int ty=0;ty<(h+15)/16;ty++)for(int tx=0;tx<(w+31)/32;tx++)for(int y=ty*16;y<ty*16+16&&y<h;y++)for(int x=tx*32;x<tx*32+32&&x<w;x++){size_t I=(size_t)y*w+x;v3 S=V(0,0,0);unsigned hh=hs(I);int s0=pass?base:0,s1=pass?(fl[I]?spp:base):base;for(int s=s0;s<s1;s++){float jx=fr((s+.5f)*.7548776662f),jy=fr((s+.5f)*.5698402910f);float px=(x+.5f+(jx-.5f)*1.25f)/w*2-1,py=1-(y+.5f+(jy-.5f)*1.25f)/h*2;v3 o=e,d;if(ortho){o=add(e,add(mul(r,px*th*w/h),mul(u,py*th)));d=f;}else d=norm(add(f,add(mul(r,px*th*w/h),mul(u,py*th))));v3 c;
        if(mask){int X=(o.x-mb[0])/(mb[2]-mb[0])*mw,Y=(o.z-mb[1])/(mb[3]-mb[1])*mh;if(X>=0&&Y>=0&&X<mw&&Y<mh){float mv=mask[Y*mw+X];if(mv>.5f){S=add(S,V(.085f,.062f,.047f));continue;}if(mv>0)o.y=mv*10;}}
        c=shade(o,d,0,ortho?1.2f:0,hs(hh+s*7919));S=add(S,tone(c,expo));}
      float*b=B+I*3;b[0]+=S.x;b[1]+=S.y;b[2]+=S.z;if(pass||base==spp){float k=1.f/s1,dn=((hh>>8)&255)/255.f;unsigned char*q=out+I*3;for(int i=0;i<3;i++)q[i]=enc(b[i]*k,dn);}}
  if(fl){long n=0;for(int i=0;i<w*h;i++)n+=fl[i];ADF=(float)n/(w*h);free(fl);}}free(B);}
float adf(){return ADF;}
// clearance: nearest hit distance around a point, and first hit along a segment
float probe(float*p,float*d,float tmax){Hit h;if(!isect(V(p[0],p[1],p[2]),V(d[0],d[1],d[2]),0,tmax,&h,0,0))return -1;return h.t;}
int probem(float*p,float*d,float tmax){Hit h;if(!isect(V(p[0],p[1],p[2]),V(d[0],d[1],d[2]),0,tmax,&h,0,0))return -1;return h.m;}
