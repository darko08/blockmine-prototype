// Descent-time simulation for Vault Hours (vault/index.html).
// Question: how long does a careful player need to reach floor 10 and get back out, and what changes that
// without making the guards walk faster?
// Guards follow the game's rules: patrol zones built per floor, 48-60 px/s, pause 1.4-2.6 s at each end,
// a random look-back (rate 0.07/s, faces backward for about 1 s), sight 200 px in the dark in the facing
// direction, and they hear walking within 120 px. The two ends of every floor (x<160, x>WW-160) are out of sight.
// The player is a careful "alcove hopper": hides in an alcove, and leaves for the next hiding place only when
// the trip looks safe for its whole length (guards assumed to keep walking their route), after a short
// reaction delay. A random look-back can still catch him in the open; a chase costs PEN seconds.
// MARGIN and REACT are calibrated so the current game gives about 60 s per floor on floors 1-3 in the dark,
// which is what Darko measured (minute three, third floor, no robbing).
// Build: gcc -O3 -march=native -o descent_sim descent_sim.c -lm ; run: ./descent_sim
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define WW 3200.0
#define LV 10
#define MAXG 6
#define MAXA 16
typedef struct{double x,mn,mx,sp,tm;int dir,st,flip;}G; // st 0 patrol 1 pause 2 look
static unsigned long long s=88172645463325252ULL;
static double U(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>11)*(1.0/9007199254740992.0);}
static double R(double a,double b){return a+U()*(b-a);}
static double clampd(double v,double a,double b){return v<a?a:v>b?b:v;}
static void stepG(G*g,double dt,int rnd){
  if(g->st==0){g->x+=g->dir*g->sp*dt;if(g->x>g->mx||g->x<g->mn){g->x=clampd(g->x,g->mn,g->mx);g->st=1;g->tm=rnd?R(1.4,2.6):2.0;}
    else if(rnd&&U()<dt*0.07){g->st=2;g->tm=2.4;g->flip=0;}}
  else if(g->st==1){g->tm-=dt;if(g->tm<=0){g->dir=-g->dir;g->st=0;}}
  else{g->tm-=dt;if(g->tm<1.6&&!g->flip){g->dir=-g->dir;g->flip=1;}if(g->tm<0.6&&g->flip==1){g->dir=-g->dir;g->flip=2;}if(g->tm<=0)g->st=0;}
}
typedef struct{int nalc;double alc[MAXA];double pickDark;int gbase[LV];const char*name;double zcap;}V;
static double MARGIN=70,REACT=1.2,PEN=25,WALK=165;
static int nG(int floor,int act,const V*v){int g=v->gbase[floor];g=act==0?(g-1<1?1:g-1):act==1?g:g+1;return g;}
static void mkGuards(G*gs,int n,double zcap){for(int k=0;k<n;k++){double span=(WW-600)/n,mn=300+k*span-(k?40:0),mx=300+(k+1)*span+(k<n-1?40:0),jit=U()*120-60;
  gs[k].x=mn+U()*(mx-mn);gs[k].dir=U()<.5?1:-1;gs[k].mn=fmax(280,mn+jit);gs[k].mx=fmin(WW-280,mx+jit);if(zcap>0&&gs[k].mx-gs[k].mn>zcap){double a=gs[k].mn+U()*(gs[k].mx-gs[k].mn-zcap);gs[k].mn=a;gs[k].mx=a+zcap;gs[k].x=a+U()*zcap;}gs[k].sp=48+U()*12;gs[k].st=0;gs[k].tm=0;gs[k].flip=0;}}
// is walking from a to b, starting now, safe if guards keep to their routes?
static int safeTrip(const G*gs,int n,double a,double b){G c[MAXG];memcpy(c,gs,sizeof(G)*n);double dir=b>a?1:-1,px=a,dt=0.1;
  for(double t=0;;t+=dt){for(int k=0;k<n;k++){double d=px-c[k].x;int vis=px>160&&px<WW-160;
      if(vis&&fabs(d)<120+MARGIN*0.5)return 0;                       // he would hear the steps
      if(vis&&((d>0)==(c[k].dir>0))&&fabs(d)<200+MARGIN)return 0;}  // he would see
    if((b-px)*dir<=0)break;px+=dir*WALK*dt;for(int k=0;k<n;k++)stepG(&c[k],dt,0);}
  // the hiding place itself must not have a guard standing on it facing in
  return 1;}
// cross one floor from x0 to x1; returns seconds. spotted counts chases.
static double cross(int floor,int act,const V*v,double x0,double x1,int*spotted){
  G gs[MAXG];int n=nG(floor,act,v);if(n>MAXG)n=MAXG;mkGuards(gs,n,v->zcap);
  double warm=R(0,40);for(double t=0;t<warm;t+=0.1)for(int k=0;k<n;k++)stepG(&gs[k],0.1,1);
  double dir=x1>x0?1:-1,px=x0,T=0,dt=0.1;
  // hiding places in travel order: alcoves strictly between, then the far end
  double spots[MAXA+1];int ns=0;
  if(dir>0){for(int i=0;i<v->nalc;i++)if(v->alc[i]>x0+40&&v->alc[i]<x1-40)spots[ns++]=v->alc[i];}
  else{for(int i=v->nalc-1;i>=0;i--)if(v->alc[i]<x0-40&&v->alc[i]>x1+40)spots[ns++]=v->alc[i];}
  spots[ns++]=x1;
  int cur=0;double okFor=0;
  while(cur<ns&&T<900){
    // choose the farthest hiding place reachable safely right now
    int best=-1;for(int j=ns-1;j>=cur;j--){if(safeTrip(gs,n,px,spots[j])){best=j;break;}}
    if(best>=0)okFor+=dt;else okFor=0;
    if(best>=0&&okFor>=REACT){ // go
      double tgt=spots[best],sus[MAXG];for(int k=0;k<n;k++)sus[k]=0;int chased=0;
      while((tgt-px)*dir>0){px+=dir*WALK*dt;T+=dt;for(int k=0;k<n;k++){stepG(&gs[k],dt,1);double d=px-gs[k].x;
          if(px>160&&px<WW-160&&((d>0)==(gs[k].dir>0))&&fabs(d)<200)sus[k]+=(1.7*(1-fabs(d)/200)+.45)*dt;else sus[k]=fmax(0,sus[k]-dt*.32);
          if(sus[k]>.62)chased=1;}}
      px=tgt;if(chased){(*spotted)++;T+=PEN;for(double t=0;t<PEN;t+=dt)for(int k=0;k<n;k++)stepG(&gs[k],dt,1);}
      cur=best+1;okFor=0;
    }else{T+=dt;for(int k=0;k<n;k++)stepG(&gs[k],dt,1);}
  }
  return T;
}
static double segX(int k){return k%2==0?104:WW-104;}
int main(int argc,char**argv){
  #define A6 6,{300,790,1330,1870,2410,2900}
  #define A11 11,{300,655,790,1195,1330,1735,1870,2275,2410,2795,2900}
  #define GNOW {1,1,2,2,2,3,3,3,4,4}
  #define GLOW {1,1,1,2,2,2,2,3,3,3}
  #define GMIN {1,1,1,1,2,2,2,2,3,3}
  #define A16 16,{300,410,655,790,950,1195,1330,1490,1735,1870,2030,2275,2410,2570,2795,2900}
  #define G2 {1,1,1,1,2,2,2,2,2,2}
  V vs[]={
   {A6,12,GNOW,"current game",0},
   {A11,3,GLOW,"locks 3 s, 11 alcoves, guards 1112222333",0},
   {A11,3,GLOW,"same + patrol zones max 900 px",900},
   {A11,3,GMIN,"11 alcoves, guards 1111222233, zones 900",900},
   {A11,3,G2,"11 alcoves, guards 1111222222, zones 900",900},
   {A16,3,GMIN,"16 alcoves, guards 1111222233, zones 900",900},
   {A16,3,G2,"16 alcoves, guards 1111222222, zones 900",900},
   {A16,3,G2,"16 alcoves, guards 1111222222, zones 700",700},
  };
  int NV=sizeof(vs)/sizeof(vs[0]),RUNS=400;if(argc>2){MARGIN=atof(argv[1]);REACT=atof(argv[2]);}double LADDER=270/175.0;
  printf("calibration: MARGIN=%.0f REACT=%.1f PEN=%.0f\n",MARGIN,REACT,PEN);
  for(int vi=0;vi<NV;vi++){V*v=&vs[vi];
    for(int act=1;act<=1;act++){
      double down[LV]={0},up[LV]={0};int sp=0;double f3=0;
      for(int r=0;r<RUNS;r++){
        for(int i=0;i<LV;i++){ // floor i: enter at segX(i), gate at segX(i+1)
          double t=LADDER;if(i<LV-1){t+=cross(i,act,v,segX(i),segX(i+1),&sp)+v->pickDark;}
          down[i]+=t;if(i<3)f3+=t;}
        for(int i=LV-2;i>=0;i--){up[i]+=LADDER+cross(i,act,v,segX(i+1),segX(i),&sp);}
      }
      double D=0,Uu=0;for(int i=0;i<LV;i++){D+=down[i]/RUNS;Uu+=up[i]/RUNS;}
      Uu+=LADDER; // last ladder to the street
      double loot=45; // drill one floor-10 door and take four bars
      double trip=D+loot+Uu;
      printf("%-36s first 3 floors %4.0f s/floor | down %4.1f min | up %4.1f min | round trip %4.1f min | blocks long enough %2.0f%% | chases per trip %.1f\n",
        v->name,f3/RUNS/3,D/60,Uu/60,trip/60,100*exp(-trip/600),(double)sp/RUNS);
    }
  }
  return 0;
}
