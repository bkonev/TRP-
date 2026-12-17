// Loop-search lab. Input: n; per var: iface flag; then clauses "u lits 0", "s now... | next... 0", goals "g lit". lits: +-(v+1)
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <map>
#include <queue>
#include <set>
#include <sstream>
#include <string>
#include <vector>
using namespace std; typedef vector<int> V; typedef uint64_t u64;
struct C{V nx,nw;u64 sx,sw;bool uni,alive,inact;int born;};
static int n;static vector<int> rk,ifc,pol,occ; static string sel,flags; static deque<C>* poolp; 
static u64 sig(const V&a){u64 s=0;for(int l:a)s|=1ull<<((l*2654435761u)>>26);return s;}
static bool incl(const V&a,const V&b){return includes(b.begin(),b.end(),a.begin(),a.end());}
static int mx(const V&a){int b=a[0];for(int l:a)if(rk[l>>1]>rk[b>>1])b=l;return b;}
static int elig(const V&a){ // literal resolved upon; lit=2v+neg
  if(sel=="none")return mx(a); int b=-1;
  for(int l:a){bool neg=l&1;int v=l>>1;bool cand;
    if(sel=="posL"||sel=="posS")cand=!neg; else if(sel=="rnd")cand=(((v*2654435761u)>>13)&1)!=(unsigned)neg; else if(sel=="polarity")cand=(neg?!pol[v]:pol[v]); else if(sel=="layered")cand=neg&&!ifc[v]; else cand=neg;
    if(!cand)continue; if(b<0){b=l;continue;}
    if(sel=="negS"||sel=="posS"){if(rk[v]<rk[b>>1])b=l;} else if(sel=="rare"){int x=occ[l^1],y=occ[b^1];if(x<y||(x==y&&rk[v]>rk[b>>1]))b=l;} else if(rk[v]>rk[b>>1])b=l;}
  return b<0?mx(a):b;}
static chrono::steady_clock::time_point T0;static double lim; static double el(){return chrono::duration<double>(chrono::steady_clock::now()-T0).count();}
static long ssrc=0; struct St{long gen=0,back=0,nf=0;};
struct E{ deque<C> pool; vector<vector<int>> occX,res; vector<int> trailKill; vector<V> out; vector<V> uniNow; bool loop=false; bool timeout=false,empty=false;
  E():occX(2*n),res(2*n){}
  bool fwd(const C&c){ // subsumed by active
    for(int l:c.nx)for(int i:occX[l]){C&d=pool[i];if(!d.alive)continue;if(d.nx.size()<=c.nx.size()&&!(d.sx&~c.sx)&&!(d.sw&~c.sw)&&incl(d.nx,c.nx)&&incl(d.nw,c.nw))return true;}
    if(!loop&&!c.uni)for(auto&u:uniNow)if(u.size()<=c.nw.size()&&incl(u,c.nw))return true;
    return false;}
  void back(const C&c){int b=c.nx[0];for(int l:c.nx)if(occX[l].size()<occX[b].size())b=l; for(int i:occX[b]){C&d=pool[i];if(!d.alive)continue;if(d.nx.size()>=c.nx.size()&&!(c.sx&~d.sx)&&!(c.sw&~d.sw)&&incl(c.nx,d.nx)&&incl(c.nw,d.nw)){d.alive=false;if(loop)trailKill.push_back(i);}}
    if(!loop&&c.uni)for(auto&d:pool)if(d.alive&&!d.uni&&d.nw.size()>=c.nx.size()&&incl(c.nx,d.nw))d.alive=false;}
  bool addOut(const V&a){for(auto&o:out)if(o.size()<=a.size()&&incl(o,a))return false;out.erase(remove_if(out.begin(),out.end(),[&](const V&o){return incl(a,o);}),out.end());out.push_back(a);return true;}
  void sat(vector<C> init,St&st){ static const bool bucket=flags.find('b')!=string::npos; auto cmp=[](const C*a,const C*b){ if(bucket){int x=a->nx.empty()?1<<30:rk[mx(a->nx)>>1],y=b->nx.empty()?1<<30:rk[mx(b->nx)>>1]; if(x!=y)return x<y;} size_t x=a->nx.size()+a->nw.size(),y=b->nx.size()+b->nw.size();return x!=y?x>y:a->born>b->born;}; priority_queue<C*,vector<C*>,decltype(cmp)> q(cmp); int seq=0; deque<C> hold;
    auto push=[&](C c){c.sx=sig(c.nx);c.sw=sig(c.nw);c.born=seq++;c.alive=true;hold.push_back(move(c));q.push(&hold.back());};
    for(auto&c:init)push(c);
    while(!q.empty()){ if((seq&63)==0&&el()>lim){timeout=true;return;} C c=*q.top();{C*p=q.top();q.pop();V().swap(p->nx);V().swap(p->nw);}
      if(c.nx.empty()){ if(loop){if(c.nw.empty()){empty=true;return;}addOut(c.nw);continue;} if(c.nw.empty()){empty=true;return;} C u;u.nx=c.nw;u.uni=true;push(u);continue;}
      if(fwd(c))continue; static const bool ssr=flags.find('s')!=string::npos; if(ssr){bool ch=false,again=true;while(again&&!c.nx.empty()){again=false;for(size_t i=0;i<c.nx.size()&&!again;++i){int l=c.nx[i];V rest=c.nx;rest[i]=l^1;sort(rest.begin(),rest.end());u64 sr=sig(rest);for(int di:occX[l^1]){C&d=pool[di];if(!d.alive||(c.uni&&!d.uni))continue;if(d.nx.size()<=rest.size()&&!(d.sx&~sr)&&!(d.sw&~c.sw)&&incl(d.nx,rest)&&incl(d.nw,c.nw)){c.nx.erase(c.nx.begin()+i);c.sx=sig(c.nx);again=ch=true;++ssrc;break;}}}} if(ch){push(c);continue;}} if(c.uni&&!loop)uniNow.push_back(c.nx); back(c); int id=pool.size();pool.push_back(c);for(int l:c.nx)occX[l].push_back(id); int e=elig(c.nx);res[e].push_back(id);
      auto&P=res[e^1]; for(size_t k=0;k<P.size();++k){C&d=pool[P[k]];if(!d.alive)continue; if(el()>lim){timeout=true;return;} C r; set_union(c.nx.begin(),c.nx.end(),d.nx.begin(),d.nx.end(),back_inserter(r.nx)); bool eD=binary_search(d.nx.begin(),d.nx.end(),e),eC=binary_search(c.nx.begin(),c.nx.end(),e^1); (void)eD;(void)eC; r.nx.erase(remove_if(r.nx.begin(),r.nx.end(),[&](int l){return (l>>1)==(e>>1);}),r.nx.end());
        set_union(c.nw.begin(),c.nw.end(),d.nw.begin(),d.nw.end(),back_inserter(r.nw)); r.uni=c.uni&&d.uni; ++st.gen; bool t=false;for(size_t i=1;i<r.nx.size();++i)if((r.nx[i]^1)==r.nx[i-1])t=true;for(size_t i=1;i<r.nw.size();++i)if((r.nw[i]^1)==r.nw[i-1])t=true;
        for(int l:r.nx)if(rk[l>>1]>rk[e>>1]){++st.back;break;} if(r.nx.empty())++st.nf; if(!t)push(r);} } }
  void undo(size_t k){for(size_t i=pool.size();i-->k;){for(int l:pool[i].nx)occX[l].pop_back();res[elig(pool[i].nx)].pop_back();pool.pop_back();}for(int i:trailKill)pool[i].alive=true;trailKill.clear();}
};
int main(int argc,char**argv){ ifstream in(argv[1]); string ord=argv[2];sel=argv[3];lim=atof(argv[4]);flags=argc>5?argv[5]:""; in>>n;ifc.resize(n);for(auto&x:ifc)in>>x; vector<C> init;V goals;string line;getline(in,line); auto L=[](int x){return x>0?2*(x-1):2*(-x-1)+1;};
  while(getline(in,line)){istringstream s(line);string k,t;s>>k;if(k=="g"){int x;s>>x;goals.push_back(L(x));continue;} C c;c.uni=k=="u";bool nx=c.uni;while(s>>t){if(t=="|"){nx=true;continue;}int x=atoi(t.c_str());if(!x)break;(nx?c.nx:c.nw).push_back(L(x));} for(V*a:{&c.nx,&c.nw}){sort(a->begin(),a->end());a->erase(unique(a->begin(),a->end()),a->end());} bool tt=false;for(size_t i=1;i<c.nx.size();++i)if((c.nx[i]^1)==c.nx[i-1])tt=true; if(!tt)init.push_back(c);}
  pol.assign(n,0);occ.assign(2*n,0);{vector<int> b(n,0);for(auto&c:init)for(int l:c.nx){b[l>>1]+=(l&1)?-1:1;occ[l]++;}for(int v=0;v<n;++v)pol[v]=b[v]>0;}
  rk.assign(n,0); if(ord=="first")for(int v=0;v<n;++v)rk[v]=v; else if(ord=="iface"){int r=0;for(int v=0;v<n;++v)if(ifc[v])rk[v]=r++;for(int v=0;v<n;++v)if(!ifc[v])rk[v]=r++;}
  else if(ord=="occ"||ord=="mdv"){ // occ: static pos*neg; mdv: min-diversity by simulated bucket elimination (next parts only, capped)
    vector<set<V>> by(n); set<V> live; for(auto&c:init)if(c.nx.size())live.insert(c.nx); vector<vector<V>> oc(2*n); auto addc=[&](const V&c){for(int l:c)oc[l].push_back(c);}; for(auto&c:live)addc(c);
    auto P=[&](int v){return (long)oc[2*v].size()*(long)oc[2*v+1].size();}; set<pair<long,int>> q; vector<long> k(n); for(int v=0;v<n;++v){k[v]=P(v);q.insert({k[v],v});} int r=n-1; auto t0=chrono::steady_clock::now(); bool sim=ord=="mdv"; long work=0;
    while(!q.empty()){int v=q.begin()->second;q.erase(q.begin());rk[v]=r--; if(!sim)continue; if(k[v]>200000||work>400000||chrono::duration<double>(chrono::steady_clock::now()-t0).count()>2){sim=false;continue;}
      vector<V> A=oc[2*v],Bb=oc[2*v+1]; set<int> touched; auto rem=[&](const V&c){live.erase(c);for(int l:c){auto&x=oc[l];auto it=find(x.begin(),x.end(),c);if(it!=x.end()){*it=x.back();x.pop_back();}touched.insert(l>>1);}}; for(auto&c:A)rem(c);for(auto&c:Bb)rem(c);
      for(auto&a:A)for(auto&b:Bb){++work;V z;set_union(a.begin(),a.end(),b.begin(),b.end(),back_inserter(z));z.erase(remove_if(z.begin(),z.end(),[&](int l){return (l>>1)==v;}),z.end());bool t=z.empty();for(size_t i=1;i<z.size();++i)if((z[i]^1)==z[i-1])t=true;if(t||live.count(z))continue;bool sb=false;for(int l:z){for(auto&d:oc[l])if(d.size()<=z.size()&&incl(d,z)){sb=true;break;}if(sb)break;}if(sb)continue;live.insert(z);addc(z);for(int l:z)touched.insert(l>>1);}
      for(int u:touched)if(u!=v&&q.count({k[u],u})){q.erase({k[u],u});k[u]=P(u);q.insert({k[u],u});}} }
  else{ // greedy min-degree elimination; first eliminated = largest; "mdI": interface atoms last
    vector<set<int>> adj(n);for(auto&c:init)for(int a:c.nx)for(int b:c.nx)if((a>>1)!=(b>>1))adj[a>>1].insert(b>>1); set<pair<pair<int,int>,int>> q;auto key=[&](int v){return make_pair(make_pair((ord=="mdI"&&ifc[v])?1:0,(int)adj[v].size()),v);};for(int v=0;v<n;++v)q.insert(key(v)); int r=n-1;long fill=0;
    while(!q.empty()){int v=q.begin()->second;q.erase(q.begin());rk[v]=r--;V nb(adj[v].begin(),adj[v].end());for(int a:nb){q.erase(key(a));adj[a].erase(v);if(fill<3000000)for(int b:nb)if(b!=a){adj[a].insert(b);++fill;}q.insert(key(a));}adj[v].clear();} }
  T0=chrono::steady_clock::now(); E e;St sb,si;e.sat(init,sb);double tb=el(); long iters=0,persist=0,hs=0;u64 h=1469598103934665603ull;int done=0; const char*stt="ok"; string fin;
  if(e.timeout)stt="base-timeout";else if(e.empty)stt="unsat-base";
  else for(int l:goals){ vector<V> H{V()};bool stop=false;while(!stop){++iters;vector<C> lc;for(auto&D:H){C c;c.nx=D;c.nx.push_back(l);sort(c.nx.begin(),c.nx.end());c.nx.erase(unique(c.nx.begin(),c.nx.end()),c.nx.end());c.uni=false;bool t=false;for(size_t i=1;i<c.nx.size();++i)if((c.nx[i]^1)==c.nx[i-1])t=true;if(!t)lc.push_back(c);} e.loop=true;e.out.clear();e.empty=false;size_t k=e.pool.size();e.sat(lc,si);e.undo(k);e.loop=false;if(e.timeout){stt="loop-timeout";break;} if(e.empty){h=h*31+7;break;} auto O=e.out;sort(O.begin(),O.end());for(auto&D:O){hs++;for(int x:D)h=(h^(u64)x)*1099511628211ull;h*=31;if(find(H.begin(),H.end(),D)!=H.end())persist++;} if(O.empty())break; bool all=true;for(auto&D:H){bool f=false;for(auto&d:O)if(incl(d,D)){f=true;break;}if(!f){all=false;break;}} H=O;if(all)stop=true;} if(argc>6&&!e.timeout){fin+="FINAL ";if(e.empty)fin+="LOOPALL";else if(e.out.empty())fin+="NONE";else for(auto&D:H){for(int x:D)fin+=to_string((x&1)?-(x/2+1):(x/2+1))+" ";fin+=";";}fin+="\n";} if(e.timeout)break;++done;}
  size_t live=0;for(auto&c:e.pool)live+=c.alive; printf("%s base_gen %ld base_s %.3f base_size %zu goals %d iters %ld iter_gen %ld iter_s %.3f back %ld nf %ld out %ld persist %ld hash %llx\n",stt,sb.gen,tb,live,done,iters,si.gen,el()-tb,si.back,si.nf,hs,persist,(unsigned long long)h);fputs(fin.c_str(),stdout);}
