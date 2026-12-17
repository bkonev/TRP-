import sys,collections
from evan import load
def w(fn):
    R=collections.Counter()
    for s in load(fn):
        if not s['loop']: R['main_gen']+=len(s['gen']); continue
        B=set(s['base']); C=s['C']; K=set(s['K']); nf=lambda i:bool(C[i]) and not any('@' in l for l in C[i])
        R['iters']+=1; R['gen']+=len(s['gen']); R['taut']+=s['taut']; R['kept']+=len(K); R['base']+=len(B)
        for i in s['gen']:
            nb=sum(p in B for p in s['par'][i]); R['dd_gen' if nb==0 else 'bd_gen']+=1
            if i in K: R['dd_kept' if nb==0 else 'bd_kept']+=1
            if nf(i): R['nf_gen']+=1
        for i,v in s['F'].items(): R['dead_'+v[0]]+=1
        R['backsub']+=len(s['D']); R['nf_final']+=sum(nf(i) for i in s['final'])
        # ancestors of the final next-false clauses
        need=set(i for i in s['final'] if nf(i)); st=list(need)
        while st:
            for p in s['par'].get(st.pop(),()):
                if p not in need: need.add(p); st.append(p)
        R['useful']+=sum(i in K for i in need)
        sh=s['sel']; R['kept_stuck']+=0
        par={p for i in s['gen'] for p in s['par'][i]}; R['kept_no_child']+=sum(i not in par and not nf(i) for i in K)
    return R
if __name__=='__main__':
    fs=sys.argv[1:]; Rs=[w(f) for f in fs]; print('%-14s'%''+''.join('%16s'%f.split('/')[-1][:-4] for f in fs))
    for k in ('main_gen','iters','base','gen','dead_I','dead_A','dead_P','kept','useful','kept_no_child','backsub','bd_gen','bd_kept','dd_gen','dd_kept','nf_gen','nf_final','taut'): print('%-14s'%k+''.join('%16d'%r[k] for r in Rs))
