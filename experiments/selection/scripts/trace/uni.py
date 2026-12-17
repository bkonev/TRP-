import sys,collections
from evan import load
def ana(fn):
    R=collections.Counter(); U=[]
    for s in load(fn):
        C=s['C']
        if not s['loop']: U=[C[i] for i in s['final'] if C[i] and all('@' not in l and '!' not in l for l in C[i])]; continue
        by=collections.defaultdict(list)
        for u in U: by[min(u)].append(u)
        def dead(i):
            n={l for l in C[i] if '@' not in l}
            return any(u<=n for l in n for u in by.get(l,()))
        memo={i:dead(i) for i in C}
        K=set(s['K']); kids=set()
        R['gen']+=len(s['gen']); R['kept']+=len(K); R['kept_dead']+=sum(memo[i] for i in K)
        R['base']+=len(s['base']); R['base_dead']+=sum(memo[i] for i in s['base'])
        R['gen_touching_dead']+=sum(memo[i] or any(memo[p] for p in s['par'][i]) for i in s['gen'])
        nf=[i for i in s['final'] if C[i] and not any('@' in l for l in C[i])]; R['nf']+=len(nf); R['nf_dead']+=sum(memo[i] for i in nf)
    return R
for fn in (sys.argv[1:] if __name__=="__main__" else []):
    r=ana(fn); p=lambda a,b:100*r[a]/max(1,r[b])
    print('%-26s gen %6d, of which involve a clause with impossible LHS %3.0f%% | kept %6d impossible %3.0f%% | base impossible %2.0f%% | next-false %5d impossible %3.0f%%'%(fn,r['gen'],p('gen_touching_dead','gen'),r['kept'],p('kept_dead','kept'),p('base_dead','base'),r['nf'],p('nf_dead','nf')))
