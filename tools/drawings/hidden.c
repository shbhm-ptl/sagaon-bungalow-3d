// Hidden line removal for the drawings. Fills a depth map with all triangles of the model as seen straight from one side,
// then keeps the parts of each edge that nothing stands in front of. Also makes the soft colour and the 45 degree shadow.
#include <math.h>
#include <stdlib.h>
#include <string.h>
static inline float mn(float a,float b){return a<b?a:b;} static inline float mx(float a,float b){return a>b?a:b;}
// tri: nt*9 floats (u,v,d)*3 in inches, d grows away from the eye. Buffers are W*H, r pixels per inch, origin u0,v0 (bottom left)
void fill(const float*t,long nt,const int*m,float u0,float v0,float r,int W,int H,float near_,float*Z,int*M,int*T){
  for(long i=0;i<(long)W*H;i++){Z[i]=1e9f;if(M)M[i]=-1;if(T)T[i]=-1;}
  for(long k=0;k<nt;k++){const float*q=t+9*k;float x0=(q[0]-u0)*r,y0=(q[1]-v0)*r,x1=(q[3]-u0)*r,y1=(q[4]-v0)*r,x2=(q[6]-u0)*r,y2=(q[7]-v0)*r;
    float A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(A)<1e-9f)continue;
    int a=(int)ceilf(mx(0,mn(x0,mn(x1,x2))-.5f)),b=(int)floorf(mn(W-1,mx(x0,mx(x1,x2))-.5f)),c=(int)ceilf(mx(0,mn(y0,mn(y1,y2))-.5f)),d=(int)floorf(mn(H-1,mx(y0,mx(y1,y2))-.5f));
    for(int y=c;y<=d;y++){float py=y+.5f;for(int x=a;x<=b;x++){float px=x+.5f,w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))/A,w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))/A,w2=1-w0-w1;if(w0<-1e-5f||w1<-1e-5f||w2<-1e-5f)continue;
      float z=w0*q[2]+w1*q[5]+w2*q[8];if(z<near_)continue;long i=(long)y*W+x;if(z<Z[i]){Z[i]=z;if(M)M[i]=m[k];if(T)T[i]=(int)k;}}}}}
// seg: ns*6 floats. Writes visible pieces as u,v,u,v and the index of the edge. Returns how many.
long visible(const float*s,long ns,float u0,float v0,float r,int W,int H,float near_,const float*Z,float bias,float*out,int*idx,long cap){long n=0;
  for(long k=0;k<ns;k++){const float*q=s+6*k;float du=q[3]-q[0],dv=q[4]-q[1],dd=q[5]-q[2],L=sqrtf(du*du+dv*dv);if(L<.02f)continue;int m=(int)ceilf(L*r*1.0f);if(m<1)m=1;int on=0;float st=0;
    for(int i=0;i<=m;i++){float a=(i<m?(i+.5f)/m:2.f);int v=0;if(i<m){float u=q[0]+du*a,w=q[1]+dv*a,z=q[2]+dd*a;if(z>=near_-.02f){int x=(int)floorf((u-u0)*r),y=(int)floorf((w-v0)*r);
          // visible when any pixel around it is not covered by something nearer
          for(int j=-1;j<=1&&!v;j++)for(int h=-1;h<=1;h++){int X=x+h,Y=y+j;if(X<0||Y<0||X>=W||Y>=H||Z[(long)Y*W+X]>=z-bias){v=1;break;}}}}
      if(v&&!on){on=1;st=(float)i/m;}else if(!v&&on){on=0;float e=(float)i/m;if((e-st)*L>.12f||m<=2){if(n>=cap)return n;out[4*n]=q[0]+du*st;out[4*n+1]=q[1]+dv*st;out[4*n+2]=q[0]+du*e;out[4*n+3]=q[1]+dv*e;idx[n++]=(int)k;}}}}
  return n;}
// light from the upper left, over the shoulder: shadow as long as the depth. Second depth map along the light.
void shadow(const float*t,long nt,float u0,float v0,float r,int W,int H,float near_,const float*Z,unsigned char*S){
  float dmin=near_,dmax=near_+900;float a0=u0-dmax,b0=v0+dmin;float rs=r*.75f;int A=(int)((W/r+(dmax-dmin))*rs)+2,B=(int)((H/r+(dmax-dmin))*rs)+2;float*Q=malloc(sizeof(float)*(size_t)A*B);
  float*g=malloc(sizeof(float)*9*nt);for(long k=0;k<nt;k++)for(int j=0;j<3;j++){const float*q=t+9*k+3*j;g[9*k+3*j]=q[0]-q[2];g[9*k+3*j+1]=q[1]+q[2];g[9*k+3*j+2]=q[2];}
  fill(g,nt,0,a0,b0,rs,A,B,near_,Q,0,0);free(g);
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){long i=(long)y*W+x;S[i]=0;float z=Z[i];if(z>1e8f)continue;float u=u0+(x+.5f)/r,v=v0+(y+.5f)/r;int a=(int)((u-z-a0)*rs),b=(int)((v+z-b0)*rs);int c=0;for(int j=-1;j<=1;j++)for(int h=-1;h<=1;h++){int X=a+h,Y=b+j;if(X>=0&&Y>=0&&X<A&&Y<B&&Q[(long)Y*A+X]<z-1.1f)c++;}S[i]=(unsigned char)(c*255/9);}
  free(Q);}
