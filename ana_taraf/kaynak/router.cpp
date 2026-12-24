// 45 derece kafes yonlendirici. Donus yalniz +-45 (ic aci 135), her donusten sonra en az LMIN duz gidis (merdiven olmaz).
#include <bits/stdc++.h>
using namespace std;
const double G=0.1; int NX,NY; const double CLR=0.18, VR=0.25, HR=0.15; double LMIN=1.0;
const int DX[8]={1,1,0,-1,-1,-1,0,1}, DY[8]={0,1,1,1,0,-1,-1,-1};
struct Pad{int net,lay;double x0,y0,x1,y1,cx,cy;int circ;int smd;};
struct Seg{int net,lay;double x0,y0,x1,y1,w;int rq;};
struct Via{int net;double x,y;int rq;};
struct Keep{int lay,kind;vector<double>p;int net=-1;vector<pair<double,double>>poly;}; // 0 circle, 1 rect
struct Req{int net,type,a,b;double w,wn,nr;int lays;int zone;double pr;int fails=0;bool done=false;};
vector<Pad>P;vector<Seg>S;vector<Via>V;vector<Keep>K;vector<Req>Q;vector<vector<pair<double,double>>>Z;
vector<pair<double,double>> OUT;
struct PathV{vector<array<double,3>> v; vector<int> narrow;}; vector<vector<array<double,4>>> pathOf; // x,y,layer,viaflag
double sd2(double px,double py,double x0,double y0,double x1,double y1){double dx=x1-x0,dy=y1-y0,l=dx*dx+dy*dy,t=l?max(0.,min(1.,((px-x0)*dx+(py-y0)*dy)/l)):0;double a=px-x0-t*dx,b=py-y0-t*dy;return a*a+b*b;}
bool inpoly(const vector<pair<double,double>>&p,double x,double y){bool c=false;for(size_t i=0,j=p.size()-1;i<p.size();j=i++)if((p[i].second>y)!=(p[j].second>y)&&x<(p[j].first-p[i].first)*(y-p[i].second)/(p[j].second-p[i].second)+p[i].first)c=!c;return c;}
double pdist(const vector<pair<double,double>>&p,double x,double y){double d=1e9;for(size_t i=0,j=p.size()-1;i<p.size();j=i++)d=min(d,sd2(x,y,p[j].first,p[j].second,p[i].first,p[i].second));return sqrt(d);}
typedef vector<uint8_t> M;
inline int id(int x,int y){return y*NX+x;}
template<class F>void ras(double x0,double y0,double x1,double y1,F f){int a=max(0,(int)ceil(x0/G)),b=min(NX-1,(int)floor(x1/G)),c=max(0,(int)ceil(y0/G)),d=min(NY-1,(int)floor(y1/G));for(int y=c;y<=d;y++)for(int x=a;x<=b;x++)f(x,y,x*G,y*G);}
void padBlk(M&m,const Pad&p,double r,uint8_t v){ if(p.circ){double R=(p.x1-p.x0)/2+r;ras(p.cx-R,p.cy-R,p.cx+R,p.cy+R,[&](int x,int y,double X,double Y){if((X-p.cx)*(X-p.cx)+(Y-p.cy)*(Y-p.cy)<R*R-1e-9)m[id(x,y)]|=v;});return;}
 ras(p.x0-r,p.y0-r,p.x1+r,p.y1+r,[&](int x,int y,double X,double Y){double dx=max({p.x0-X,0.,X-p.x1}),dy=max({p.y0-Y,0.,Y-p.y1});if(dx*dx+dy*dy<r*r-1e-9)m[id(x,y)]|=v;});}
void segBlk(M&m,const Seg&s,double r,uint8_t v){r+=s.w/2;ras(min(s.x0,s.x1)-r,min(s.y0,s.y1)-r,max(s.x0,s.x1)+r,max(s.y0,s.y1)+r,[&](int x,int y,double X,double Y){if(sd2(X,Y,s.x0,s.y0,s.x1,s.y1)<r*r-1e-9)m[id(x,y)]|=v;});}
void cir(M&m,double cx,double cy,double R,uint8_t v){ras(cx-R,cy-R,cx+R,cy+R,[&](int x,int y,double X,double Y){if((X-cx)*(X-cx)+(Y-cy)*(Y-cy)<R*R-1e-9)m[id(x,y)]|=v;});}
M baseT[2]; // kenar/yasak: ayri yaricapta hesaplanir
// bit1 sert engel, bit2 yumusak (sokulebilir iz)
void traceMap(M&m,int lay,int net,double w,int rq){ m.assign(NX*NY,0); double r=w/2+CLR;
 static vector<float> ed; if(ed.empty()){ed.resize(NX*NY);for(int y=0;y<NY;y++)for(int x=0;x<NX;x++)ed[id(x,y)]=inpoly(OUT,x*G,y*G)?pdist(OUT,x*G,y*G):-1;}
 for(int i=0;i<NX*NY;i++)if(ed[i]<0.3+w/2)m[i]|=1;
 for(auto&k:K)if(k.lay&(1<<lay)){if(k.kind==0)cir(m,k.p[0],k.p[1],k.p[2]+w/2,1);else if(k.kind==2){if(k.net!=net){double q=w/2+0.2;ras(k.p[0]-q,k.p[1]-q,k.p[2]+q,k.p[3]+q,[&](int x,int y,double X,double Y){if(!(m[id(x,y)]&1)&&(inpoly(k.poly,X,Y)||pdist(k.poly,X,Y)<q-1e-9))m[id(x,y)]|=1;});}}else{Pad p{-1,3,k.p[0],k.p[1],k.p[2],k.p[3],0,0,0,0};padBlk(m,p,w/2+1e-6,1);}}
 for(auto&p:P)if((p.lay&(1<<lay))&&p.net!=net)padBlk(m,p,r,1);
 for(auto&s:S)if(s.lay==lay){if(s.net!=net)segBlk(m,s,r,s.rq<0?1:2);else segBlk(m,s,w/2+0.05,4);}
 for(auto&v:V){if(v.net!=net)cir(m,v.x,v.y,VR+r,v.rq<0?1:2);} }
void viaMap(M&m,int net){ m.assign(NX*NY,0); M t; double r=VR+CLR;
 for(int l=0;l<2;l++){traceMap(t,l,net,2*VR,0);for(int i=0;i<NX*NY;i++)m[i]|=t[i]&3;}
 for(auto&p:P)padBlk(m,p,p.net==net?VR+0.06:VR+CLR,1);
 for(auto&v:V)cir(m,v.x,v.y,2*HR+0.26,v.rq<0||v.net==net?1:2);
 for(auto&s:S)if(s.net==net)segBlk(m,s,VR+0.05,1); }
vector<float> hist[2];
struct Node{float f,g;uint32_t s;bool operator<(const Node&o)const{return f>o.f;}};
// dugum yonleri: ayni ped/via'dan cikan izler arasi en az 90 derece
map<tuple<int,int,int>,vector<pair<int,int>>> nodeDirs; // (x,y,lay)->(dir,rq)
int angd(int a,int b){int d=abs(a-b)%8;return min(d,8-d);}
bool dirOK(int x,int y,int l,int d,int rq){auto it=nodeDirs.find({x,y,l});if(it==nodeDirs.end())return true;for(auto&e:it->second)if(e.second!=rq&&angd(e.first,d)<2)return false;return true;}
bool route(int qi,bool soft){ Req&q=Q[qi]; const Pad&A=P[q.a]; int n=NX*NY; static M T[2],N[2],VM; static vector<float> g; static vector<uint32_t> par; static vector<int> stamp; static int ep=0; 
 for(int l=0;l<2;l++){traceMap(T[l],l,q.net,q.w,qi);traceMap(N[l],l,q.net,q.wn,qi);} viaMap(VM,q.net);
 uint8_t hard=1; int ax=lround(A.cx/G),ay=lround(A.cy/G); int bx=-1,by=-1; const Pad*B=nullptr; if(q.type==0){B=&P[q.b];bx=lround(B->cx/G);by=lround(B->cy/G);}
 float TURN=3.0,VIAC=13; double mx=(q.type==1&&P[q.a].lay==3?28:5)+0.35*(B?hypot(A.cx-B->cx,A.cy-B->cy):0)+min(q.fails,12)*0.5; double bx0=min(A.cx,B?B->cx:A.cx)-mx,bx1=max(A.cx,B?B->cx:A.cx)+mx,by0=min(A.cy,B?B->cy:A.cy)-mx,by1=max(A.cy,B?B->cy:A.cy)+mx; 
 auto inPad=[&](const Pad&p,double X,double Y,double r){return X>=p.x0-r&&X<=p.x1+r&&Y>=p.y0-r&&Y<=p.y1+r;};
 auto pass=[&](int x,int y,int l,float&c)->bool{ if(x<0||y<0||x>=NX||y>=NY)return false; int i=id(x,y); double X=x*G,Y=y*G; c=0; if(X<bx0||X>bx1||Y<by0||Y>by1)return false;
   uint8_t t=T[l][i]; double da=hypot(X-A.cx,Y-A.cy),db=B?hypot(X-B->cx,Y-B->cy):1e9; 
   if((da<q.nr||db<q.nr)&&((t&1)||(t&2)))t=N[l][i];
   if(t&1)return false;
   if(t&4){ if(!(inPad(A,X,Y,q.w/2)||(B&&inPad(*B,X,Y,q.w/2))))return false; }
   if(t&2){ if(!soft)return false; c=0.6f+hist[l][i]; }
   return true;};
 auto zoneOK=[&](int x,int y){return q.zone<0||(inpoly(Z[q.zone],x*G,y*G)&&pdist(Z[q.zone],x*G,y*G)>0.45);};
 if(g.empty()){g.resize((size_t)n*16);par.resize((size_t)n*16);stamp.assign((size_t)n*16,0);} ep++; priority_queue<Node>pq;
 auto h=[&](int x,int y){if(!B)return 0.f;int a=abs(x-bx),b=abs(y-by);return (float)(1.15*G*(max(a,b)+0.4142*min(a,b)));};
 auto st=[&](int x,int y,int l,int d){return (uint32_t)((id(x,y)*2+l)*8+d);};
 int k0[2]={(int)ceil(0.30/G),(int)ceil(0.30/G/1.4142)},k1[2]={(int)ceil((q.fails>14?0.7:LMIN)/G-1e-6),(int)ceil((q.fails>14?0.7:LMIN)/G/1.4142-1e-6)};
 auto adv=[&](int x,int y,int l,int d,int k,float&c)->bool{c=0;float e;double sl=(d&1)?G*1.41421356:G;for(int i=1;i<=k;i++){if(!pass(x+DX[d]*i,y+DY[d]*i,l,e))return false;c+=sl*(1+e*12);}return true;};
 auto push=[&](int x,int y,int l,int d,float ng,uint32_t p){uint32_t s=st(x,y,l,d);if(stamp[s]!=ep||ng<g[s]-1e-6){stamp[s]=ep;g[s]=ng;par[s]=p;pq.push({ng+h(x,y),ng,s});}};
 float c; for(int l=0;l<2;l++)if((A.lay>>l&1)&&(q.lays>>l&1))for(int d=0;d<8;d++)if(dirOK(ax,ay,l,d,qi)&&adv(ax,ay,l,d,k0[d&1],c))push(ax+DX[d]*k0[d&1],ay+DY[d]*k0[d&1],l,d,c,0x80000000u|(l*8+d));
 uint32_t goal=0xffffffff; double tolx=0.051,toly=0.051; if(B){tolx=max(0.051,min(0.45,(B->x1-B->x0)/2-q.w/2-0.03));toly=max(0.051,min(0.45,(B->y1-B->y0)/2-q.w/2-0.03));}
 while(!pq.empty()){Node t=pq.top();pq.pop();if(t.g>g[t.s]+1e-6)continue;int d=t.s&7,l=t.s>>3&1,i=t.s>>4,x=i%NX,y=i/NX;
  if(B&&abs(x*G-B->cx)<=tolx&&abs(y*G-B->cy)<=toly&&(B->lay>>l&1)&&dirOK(bx,by,l,(d+4)&7,qi)){goal=t.s;break;}
  if(!B){ uint8_t v=VM[i]; if(!(v&1)&&(soft||!(v&2))&&zoneOK(x,y)){goal=t.s;break;} }
  if(adv(x,y,l,d,1,c))push(x+DX[d],y+DY[d],l,d,t.g+c,t.s);
  for(int s=-1;s<=1;s+=2){int e=(d+s+8)&7;int k=k1[e&1];if(adv(x,y,l,e,k,c))push(x+DX[e]*k,y+DY[e]*k,l,e,t.g+c+TURN,t.s);}
  if(B&&q.lays==3){uint8_t v=VM[i];if(!(v&1)&&(soft||!(v&2))){int o=1-l;for(int e=0;e<8;e++){int k=k1[e&1];if(adv(x,y,o,e,k,c))push(x+DX[e]*k,y+DY[e]*k,o,e,t.g+c+VIAC+((v&2)?3:0),t.s);}}}
 }
 if(goal==0xffffffff)return false;
 // geri izle -> kose noktalari
 vector<array<int,4>> pts; uint32_t s=goal; vector<uint32_t> ch; while(!(s&0x80000000u&&s!=0xffffffff)){ch.push_back(s);s=par[s];}
 reverse(ch.begin(),ch.end()); vector<array<double,4>> out; int l0=ch[0]>>3&1; out.push_back({(double)ax*G,(double)ay*G,(double)l0,0});
 for(size_t i=0;i+1<ch.size();i++){int d=ch[i]&7,l=ch[i]>>3&1,e=ch[i+1]&7,m=ch[i+1]>>3&1,k=ch[i]>>4;if(m!=l)out.push_back({(k%NX)*G,(k/NX)*G,(double)m,1});else if(d!=e)out.push_back({(k%NX)*G,(k/NX)*G,(double)l,0});}
 {int k=goal>>4;out.push_back({(k%NX)*G,(k/NX)*G,(double)(goal>>3&1),B?0.:2.});}
 // sokulecekler
 set<int> rip; auto chk=[&](double x0,double y0,double x1,double y1,int l){double L=hypot(x1-x0,y1-y0);int m=max(1,(int)(L/0.05));for(int j=0;j<=m;j++){double X=x0+(x1-x0)*j/m,Y=y0+(y1-y0)*j/m;double da=hypot(X-A.cx,Y-A.cy),db=B?hypot(X-B->cx,Y-B->cy):1e9;double w=(da<q.nr||db<q.nr)?q.wn:q.w;
   for(auto&s:S)if(s.lay==l&&s.net!=q.net&&s.rq>=0&&!rip.count(s.rq)){double r=w/2+s.w/2+CLR-1e-4;if(sd2(X,Y,s.x0,s.y0,s.x1,s.y1)<r*r)rip.insert(s.rq);}
   for(auto&v:V)if(v.net!=q.net&&v.rq>=0){double r=w/2+VR+CLR-1e-4;if((X-v.x)*(X-v.x)+(Y-v.y)*(Y-v.y)<r*r)rip.insert(v.rq);}}};
 auto chv=[&](double X,double Y){for(auto&s:S)if(s.net!=q.net&&s.rq>=0){double r=VR+s.w/2+CLR-1e-4;if(sd2(X,Y,s.x0,s.y0,s.x1,s.y1)<r*r)rip.insert(s.rq);}for(auto&v:V)if(v.net!=q.net&&v.rq>=0){double r=2*VR+CLR-1e-4;if((X-v.x)*(X-v.x)+(Y-v.y)*(Y-v.y)<r*r)rip.insert(v.rq);}};
 if(soft){for(size_t i=0;i+1<out.size();i++){int l=(int)out[i][2];chk(out[i][0],out[i][1],out[i+1][0],out[i+1][1],l);} for(auto&o:out)if(o[3]>0)chv(o[0],o[1]);
  for(int r:rip){Q[r].done=false;Q[r].fails++;for(auto&s:S)if(s.rq==r){Pad p{-1,3,min(s.x0,s.x1),min(s.y0,s.y1),max(s.x0,s.x1),max(s.y0,s.y1),0,0,0,0};(void)p;Seg z=s;double R=z.w/2+0.2;ras(min(z.x0,z.x1)-R,min(z.y0,z.y1)-R,max(z.x0,z.x1)+R,max(z.y0,z.y1)+R,[&](int x,int y,double X,double Y){if(sd2(X,Y,z.x0,z.y0,z.x1,z.y1)<R*R)hist[z.lay][id(x,y)]+=0.35f;});}
   S.erase(remove_if(S.begin(),S.end(),[&](Seg&s){return s.rq==r;}),S.end());V.erase(remove_if(V.begin(),V.end(),[&](Via&s){return s.rq==r;}),V.end());for(auto&kv:nodeDirs)kv.second.erase(remove_if(kv.second.begin(),kv.second.end(),[&](pair<int,int>&e){return e.second==r;}),kv.second.end());}}
 // yaz
 traceMap(T[0],0,q.net,q.w,qi);traceMap(T[1],1,q.net,q.w,qi);
 for(size_t i=0;i+1<out.size();i++){int l=(int)out[i][2];double x0=out[i][0],y0=out[i][1],x1=out[i+1][0],y1=out[i+1][1];double L=max(fabs(x1-x0),fabs(y1-y0));int m=lround(L/G);int sx=x1>x0?1:x1<x0?-1:0,sy=y1>y0?1:y1<y0?-1:0;
   // dar kisim: uclardan itibaren genis haritada engelli hucreler
   int cx=lround(x0/G),cy=lround(y0/G);int first=0,last=m; if(q.wn<q.w-1e-9){ vector<char> bad(m+1);for(int j=0;j<=m;j++)bad[j]=(T[l][id(cx+sx*j,cy+sy*j)]&3)!=0; 
     int bl=0,bs=0,cs=-1;for(int j=0;j<=m+1;j++){if(j<=m&&!bad[j]){if(cs<0)cs=j;}else{if(cs>=0&&j-1-cs>bl){bl=j-1-cs;bs=cs;}cs=-1;}} if(bl*G>=0.4){first=bs;last=bs+bl;}else{first=last=m;} }
   auto em=[&](int a,int b,double w){if(b>a)S.push_back({q.net,l,x0+sx*a*G,y0+sy*a*G,x0+sx*b*G,y0+sy*b*G,w,qi});};
   if(q.wn<q.w-1e-9){em(0,first,q.wn);em(first,last,q.w);em(last,m,q.wn);}else em(0,m,q.w);
   int d=0;for(int e=0;e<8;e++)if(DX[e]==sx&&DY[e]==sy)d=e; if(i==0||out[i][3]>0)nodeDirs[{cx,cy,l}].push_back({d,qi}); if(i+2==out.size()&&B)nodeDirs[{bx,by,l}].push_back({(d+4)&7,qi}); else if(i+2==out.size()||out[i+1][3]>0)nodeDirs[{(int)lround(x1/G),(int)lround(y1/G),l}].push_back({(d+4)&7,qi}); }
 for(auto&o:out)if(o[3]>0)V.push_back({q.net,o[0],o[1],qi});
 pathOf[qi]=out; q.done=true; if(rip.size()){fprintf(stderr,"  %d: %zu iz sokuldu\n",qi,rip.size());} return true;}
int main(int c,char**v){ ifstream f(v[1]);string k;double W,H;while(f>>k){
 if(k=="size"){f>>W>>H;NX=lround(W/G)+1;NY=lround(H/G)+1;}
 else if(k=="out"){int n;f>>n;while(n--){double a,b;f>>a>>b;OUT.push_back({a,b});}}
 else if(k=="zone"){int n;f>>n;vector<pair<double,double>>z;while(n--){double a,b;f>>a>>b;z.push_back({a,b});}Z.push_back(z);}
 else if(k=="pad"){Pad p;f>>p.net>>p.lay>>p.x0>>p.y0>>p.x1>>p.y1>>p.cx>>p.cy>>p.circ>>p.smd;P.push_back(p);}
 else if(k=="keepc"){Keep q;q.kind=0;q.p.resize(3);f>>q.lay>>q.p[0]>>q.p[1]>>q.p[2];K.push_back(q);}
 else if(k=="keepr"){Keep q;q.kind=1;q.p.resize(4);f>>q.lay>>q.p[0]>>q.p[1]>>q.p[2]>>q.p[3];K.push_back(q);}
 else if(k=="keepn"){Keep q;q.kind=2;int n;f>>q.lay>>q.net>>n;double a,b,x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;while(n--){f>>a>>b;q.poly.push_back({a,b});x0=min(x0,a);x1=max(x1,a);y0=min(y0,b);y1=max(y1,b);}q.p={x0,y0,x1,y1};K.push_back(q);}
 else if(k=="seg"){Seg s;f>>s.net>>s.lay>>s.x0>>s.y0>>s.x1>>s.y1>>s.w;s.rq=-1;S.push_back(s);}
 else if(k=="via"){Via s;f>>s.net>>s.x>>s.y;s.rq=-1;V.push_back(s);}
 else if(k=="req"){Req q;f>>q.net>>q.type>>q.a>>q.b>>q.w>>q.wn>>q.nr>>q.lays>>q.zone>>q.pr;Q.push_back(q);} }
 pathOf.resize(Q.size()); for(int l=0;l<2;l++)hist[l].assign(NX*NY,0);
 vector<int> hardfail; auto t0=chrono::steady_clock::now(); int maxit=c>3?atoi(v[3]):900; int it=0;
 for(;it<maxit;it++){int b=-1;double bp=1e18;for(int i=0;i<(int)Q.size();i++)if(!Q[i].done&&Q[i].fails<90){double p=Q[i].pr;if(p<bp){bp=p;b=i;}} if(b<0)break;
  if(it%50==0)fprintf(stderr,"it %d t %.0f kalan %d\n",it,chrono::duration<double>(chrono::steady_clock::now()-t0).count(),(int)count_if(Q.begin(),Q.end(),[](Req&q){return !q.done;}));
  if(!route(b,true)){fprintf(stderr,"BASARISIZ req %d net %d\n",b,Q[b].net);if(Q[b].fails<15)Q[b].fails=15;else Q[b].fails=1000;} }
 int imp=0; auto cost=[&](int i){double L=0;int k=0;auto&p=pathOf[i];for(size_t j=0;j+1<p.size();j++)L+=hypot(p[j+1][0]-p[j][0],p[j+1][1]-p[j][1]);for(auto&o:p)k+=o[3]==1?13:0;double sh=0;for(size_t j=1;j+2<p.size();j++)if(hypot(p[j+1][0]-p[j][0],p[j+1][1]-p[j][1])<0.95)sh+=3;return L+3.0*(p.size()-2)+k+sh;};
 for(int ps=0;ps<2;ps++)for(int i=0;i<(int)Q.size();i++)if(Q[i].done){{auto&p=pathOf[i];int nv=0;for(auto&o:p)nv+=o[3]==1;if(!nv&&p.size()<=3)continue;} auto s0=S;auto v0=V;auto n0=nodeDirs;auto p0=pathOf[i];double c0=cost(i);Q[i].fails=0;
   S.erase(remove_if(S.begin(),S.end(),[&](Seg&s){return s.rq==i;}),S.end());V.erase(remove_if(V.begin(),V.end(),[&](Via&s){return s.rq==i;}),V.end());for(auto&kv:nodeDirs)kv.second.erase(remove_if(kv.second.begin(),kv.second.end(),[&](pair<int,int>&e){return e.second==i;}),kv.second.end());
   if(route(i,false)&&cost(i)<c0-1e-6){imp++;}else{S=s0;V=v0;nodeDirs=n0;pathOf[i]=p0;Q[i].done=true;} }
 fprintf(stderr,"iyilestirilen %d\n",imp);
 int bad=0;for(auto&q:Q)bad+=!q.done; fprintf(stderr,"it %d, eksik %d, sure %.1f s\n",it,bad,chrono::duration<double>(chrono::steady_clock::now()-t0).count());
 ofstream o(v[2]);o.precision(10);for(int i=0;i<(int)Q.size();i++){if(!Q[i].done){o<<"fail "<<i<<"\n";continue;}o<<"path "<<i<<" "<<pathOf[i].size();for(auto&p:pathOf[i])o<<" "<<p[0]<<" "<<p[1]<<" "<<p[2]<<" "<<p[3];o<<"\n";}
 for(auto&s:S)if(s.rq>=0)o<<"seg "<<s.rq<<" "<<s.lay<<" "<<s.x0<<" "<<s.y0<<" "<<s.x1<<" "<<s.y1<<" "<<s.w<<"\n";
 for(auto&w:V)if(w.rq>=0)o<<"via "<<w.rq<<" "<<w.x<<" "<<w.y<<"\n"; }
