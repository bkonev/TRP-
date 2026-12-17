import sys,collections
from evan import load
for fn in sys.argv[1:]:
    seen=set();R=collections.Counter();seenK=set()
    for s in load(fn):
        if not s['loop']: continue
        C=s['C'];new=set();newK=set();K=set(s['K'])
        for i in s['gen']:
            a=frozenset(C[p] for p in s['par'][i]); R['gen']+=1; R['rep']+=a in seen; new.add(a)
            if i in K: R['kept']+=1; R['keptrep']+=C[i] in seenK; newK.add(C[i])
        seen|=new;seenK|=newK
    print('%-28s resolvents %6d, same inference already made in an earlier saturation %6d (%.0f%%); kept %6d, same clause kept earlier %6d (%.0f%%)'%(fn,R['gen'],R['rep'],100*R['rep']/max(1,R['gen']),R['kept'],R['keptrep'],100*R['keptrep']/max(1,R['kept'])))
