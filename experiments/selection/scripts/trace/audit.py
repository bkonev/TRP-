# Independent replay of every saturation in a log, with bit sets. Literal-set subsumption is checked from scratch.
import sys,collections
from evan import load
neg=lambda l:l[1:] if l.startswith('-') else '-'+l
def audit(s):
    C=s['C']; ids=sorted(C); bit={i:1<<k for k,i in enumerate(ids)}; lits=sorted({l for c in C.values() for l in c}|{neg(l) for c in C.values() for l in c})
    occ={l:0 for l in lits}; live=0; nf=0; R=collections.Counter()
    isnf=lambda i:bool(C[i]) and not any('@' in l for l in C[i])
    def add(i):
        nonlocal live,nf
        live|=bit[i]
        if isnf(i): nf|=bit[i]
        for l in C[i]: occ[l]|=bit[i]
    def subs(L):
        o=0
        for l in lits:
            if l not in L: o|=occ[l]
        return live&~o
    for i in s['base']+s['init']: add(i)
    for k,t in s['ev']:
        i=int(t[0])
        if k=='K':
            L=set(C[i]); h=subs(L)
            if h:
                R['missed_fwd']+=1; R['missed_fwd_by_nextfalse']+=bool(h&nf)
            n=0; go=True
            while go:
                go=False
                # clauses with at most one literal outside L, that one being the complement of a literal of L
                once=twice=0
                for l in lits:
                    if l not in L: twice|=once&occ[l]; once|=occ[l]
                cand=once&~twice&live
                for l in sorted(L,reverse=True):
                    if ('@' in l or not s['loop']) and occ[neg(l)]&cand&~occ[l]: L.discard(l); n+=1; go=True; break
            if n: R['ssr_clauses']+=1; R['ssr_lits']+=n
            R['kept']+=1; add(i)
        elif k in 'DX': live&=~bit[i]
        elif k=='F': R['bad_claim']+=not(C[int(t[2])]<=C[i])
    live=0
    for i in s['final']: live|=bit[i]
    for i in s['final']:
        h=subs(C[i])&~bit[i]
        if h: R['final_subsumed']+=1; R['final_subsumed_by_nextfalse']+=bool(h&nf)
    R['final']=len(s['final']); R['gen']=len(s['gen']); R['nf']=sum(isnf(i) for i in s['final'])
    return R
if __name__=='__main__':
    for fn in sys.argv[1:]:
        M=collections.Counter();Lp=collections.Counter()
        for s in load(fn): (Lp if s['loop'] else M).update(audit(s))
        print(fn); print('   main',dict(M)); print('   loop',dict(Lp))
