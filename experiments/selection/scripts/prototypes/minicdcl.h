// Small CDCL solver, experiment only. Variables 0..n-1, literal = 2v + (negative?1:0)
#ifndef MINICDCL_H
#define MINICDCL_H
#include <vector>
#include <algorithm>
struct MiniCdcl {
  typedef std::vector<int> Cl;
  std::vector<Cl> cls; std::vector<std::vector<int> > watch; std::vector<signed char> val, phase, model; std::vector<int> level, reason, trail, lim; std::vector<double> act; std::vector<char> seen;
  size_t qhead=0; double inc=1; bool ok=true; unsigned long calls=0, conflicts=0;
  int newVar(){ int v=val.size(); val.push_back(-1); phase.push_back(0); level.push_back(0); reason.push_back(-1); act.push_back(0); seen.push_back(0); watch.resize(2*v+2); return v; }
  int value(int l) const { return val[l>>1]<0?-1:(val[l>>1]^(l&1)); }
  void enq(int l,int r){ val[l>>1]=!(l&1); level[l>>1]=lim.size(); reason[l>>1]=r; trail.push_back(l); }
  void cancel(int d){ if((int)lim.size()<=d) return; while((int)trail.size()>lim[d]){ int l=trail.back(); trail.pop_back(); phase[l>>1]=val[l>>1]; val[l>>1]=-1; } lim.resize(d); qhead=trail.size(); }
  bool add(Cl c){ if(!ok) return false; cancel(0); std::sort(c.begin(),c.end()); Cl d; for(size_t i=0;i<c.size();++i){ if(i+1<c.size() && c[i+1]==(c[i]^1) && !(c[i]&1)) return true; if(value(c[i])==1) return true; if(value(c[i])==0) continue; if(d.empty()||d.back()!=c[i]) d.push_back(c[i]); }
    if(d.empty()) return ok=false; if(d.size()==1){ enq(d[0],-1); return ok=(prop()<0); } attach(d); return true; }
  int attach(const Cl& d){ cls.push_back(d); watch[d[0]].push_back(cls.size()-1); watch[d[1]].push_back(cls.size()-1); return cls.size()-1; }
  int prop(){ while(qhead<trail.size()){ int f=trail[qhead++]^1; std::vector<int>& w=watch[f]; size_t j=0; for(size_t i=0;i<w.size();++i){ int ci=w[i]; Cl& c=cls[ci]; if(c[0]==f) std::swap(c[0],c[1]); if(value(c[0])==1){ w[j++]=ci; continue; } bool mv=false; for(size_t k=2;k<c.size();++k) if(value(c[k])!=0){ std::swap(c[1],c[k]); watch[c[1]].push_back(ci); mv=true; break; } if(mv) continue; w[j++]=ci; if(value(c[0])==0){ for(++i;i<w.size();++i) w[j++]=w[i]; w.resize(j); return ci; } enq(c[0],ci); } w.resize(j); } return -1; }
  void bump(int v){ if((act[v]+=inc)>1e100){ for(double& a:act) a*=1e-100; inc*=1e-100; } }
  bool solve(const Cl& as){ ++calls; if(!ok) return false; cancel(0); for(;;){ int cf=prop(); if(cf>=0){ ++conflicts; if(lim.empty()) return ok=false;
        Cl lr(1,0); int cnt=0,p=-1; size_t idx=trail.size(); int c=cf; std::vector<int> cl; do{ for(int q:cls[c]) if(q!=p && !seen[q>>1] && level[q>>1]>0){ seen[q>>1]=1; cl.push_back(q>>1); bump(q>>1); if(level[q>>1]==(int)lim.size()) ++cnt; else lr.push_back(q); } while(!seen[trail[--idx]>>1]); p=trail[idx]; c=reason[p>>1]; seen[p>>1]=0; --cnt; } while(cnt>0); lr[0]=p^1; for(int v:cl) seen[v]=0; inc*=1.05;
        int bt=0; for(size_t i=1;i<lr.size();++i) if(level[lr[i]>>1]>bt){ bt=level[lr[i]>>1]; std::swap(lr[1],lr[i]); } cancel(bt); if(lr.size()==1) enq(lr[0],-1); else enq(lr[0],attach(lr)); continue; }
      int d=-1; while(lim.size()<as.size()){ int a=as[lim.size()]; if(value(a)==1) lim.push_back(trail.size()); else if(value(a)==0){ cancel(0); return false; } else { d=a; break; } }
      if(d<0){ int b=-1; for(size_t v=0;v<val.size();++v) if(val[v]<0 && (b<0||act[v]>act[b])) b=v; if(b<0){ model=val; cancel(0); return true; } d=2*b+(phase[b]?0:1); }
      lim.push_back(trail.size()); enq(d,-1); } }
};
#endif
