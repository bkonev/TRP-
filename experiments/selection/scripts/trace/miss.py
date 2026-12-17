import pickle,subprocess,os,collections,sys
from evan import load
from audit import neg
res=pickle.load(open('ev/broad.pkl','rb'))
T=sorted(((r[2][m][1]['missed_fwd'],r[1],m) for r in res for m in('none','largest')),reverse=True)
print([(n,k.split('/')[-1],m) for n,k,m in T[:8]])
tot=collections.Counter(); shown=0
for n,k,m in T[:60]:
    if not n: break
    p='ev/m.log'; subprocess.run(['instr4/bin/trp++','--time-limit','60','--select='+m,'bench/snf/'+k[:-4]+'.snf'],env={**os.environ,'TRP_EVLOG':p},stdout=subprocess.DEVNULL)
    for s in load(p):
        if not s['loop'] or not s['K'] or len(s['K'])*len(s['C'])>1e6: continue
        C=s['C'];ids=sorted(C);bit={i:1<<q for q,i in enumerate(ids)};back={q:i for q,i in enumerate(ids)};occ=collections.defaultdict(int);live=0;act=0
        lits={l for c in C.values() for l in c}
        nfq=lambda i:not any('@' in l for l in C[i])
        batch={}; # sibling = same picked parent: K events contiguous
        chi=collections.Counter(q for i in s['gen'] for q in s['par'][i]); run=set()
        def add(i):
            global live
            live|=bit[i]
            for l in C[i]: occ[l]|=bit[i]
        live=0
        for i in s['base']+s['init']: add(i)
        for e,t in s['ev']:
            i=int(t[0])
            if e!='K': run=set() if e in 'A' else run
            if e in 'KA':
                o=0
                for l in lits:
                    if l not in C[i]: o|=occ[l]
                h=live&~o&~bit[i]
                if h:
                    q=back[h.bit_length()-1] ; hs=[back[b] for b in range(h.bit_length()) if h>>b&1]
                    if e=='K':
                        tot['kept though subsumed']+=1
                        tot['  by sibling next-false' if any(x in run and nfq(x) for x in hs) else '  by sibling other' if any(x in run for x in hs) else '  by older next-false' if any(nfq(x) for x in hs) else '  by older other']+=1
                        if shown<3 and not any(x in run for x in hs): shown+=1; print(k,m,sorted(C[i]),'BY',[sorted(C[x]) for x in hs[:2]])
                    else: tot['activated though subsumed']+=1; tot['  resolvents it took part in']+=chi[i]
            if e=='K': add(i); run.add(i)
            elif e in 'DX': live&=~bit[i]
        tot['gen']+=len(s['gen'])
print(dict(tot))
