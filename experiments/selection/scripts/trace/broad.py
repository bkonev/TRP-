import csv,random,subprocess,os,collections,statistics as st,math
from concurrent.futures import ProcessPoolExecutor
import evsum,audit
from evan import load
L=lambda n:{r['file']:r for r in csv.DictReader(open('bench/'+n+'.csv'))}
a,b=L('sel_none'),L('sel_largest'); f=lambda r,k:float(r[k] or 0); ok=lambda r:r['answer'] in('SAT','UNSAT')
G=collections.defaultdict(list)
for k in a:
    if k in b and ok(a[k]) and ok(b[k]) and 'rozier/pattern' not in k and f(a[k],'snf_bytes')<40000 and 100<f(a[k],'loop_search_resolvents')+f(b[k],'loop_search_resolvents')<60000 and f(a[k],'total_resolvents')<60000 and f(b[k],'total_resolvents')<60000: G[a[k]['family']+('/'+a[k]['subfamily'] if a[k]['family'] in('alaska','anzu','rozier') else '')].append(k)
rng=random.Random(3); S=[(g,k) for g,v in sorted(G.items()) for k in rng.sample(sorted(v),min(40,len(v)))]
def job(t):
    g,k=t; out={}
    for m in('none','largest'):
        p='ev/b_'+k.replace('/','_')+m
        subprocess.run(['instr4/bin/trp++','--time-limit','60','--select='+m,'bench/snf/'+k[:-4]+'.snf'],env={**os.environ,'TRP_EVLOG':p},stdout=subprocess.DEVNULL)
        R=collections.Counter(evsum.w(p)); A=collections.Counter(); seen=set()
        for s in load(p):
            if not s['loop']: A['main_final']=len(s['final']); continue
            C=s['C']; new=set(); st0=set(s['init'])
            for i in s['gen']:
                x=frozenset(C[q] for q in s['par'][i]); R['rep']+=x in seen; new.add(x); R['react']+=bool(set(s['par'][i])&st0)
            seen|=new
            if len(s['K'])*len(C)<1e6: A.update({q:v for q,v in audit.audit(s).items() if q in('missed_fwd','kept','ssr_clauses')})
        out[m]=(R,A); os.unlink(p)
    return g,k,out
if __name__=='__main__':
    print(len(S),'problems',collections.Counter(g for g,_ in S),flush=True)
    S.sort(key=lambda t:-f(b[t[1]],'total_resolvents'))
    with ProcessPoolExecutor(8) as ex: res=list(ex.map(job,S))
    import pickle; pickle.dump(res,open('ev/broad.pkl','wb'))
    for g in sorted({r[0] for r in res})+['ALL']:
        Q=[r for r in res if g in(r[0],'ALL')]; print('\n%s n=%d'%(g,len(Q)))
        for m in('none','largest'):
            R=collections.Counter();A=collections.Counter()
            for q in Q: R.update(q[2][m][0]);A.update(q[2][m][1])
            d=lambda x,y:100*x/max(1,y)
            print('  %-8s main %7d loop %8d | reacts with start %6d | derived-derived %3.0f%% of gen (%3.0f%% of them kept) | deleted at birth %3.0f%% | kept %7d useful %3.0f%% | repeated inf. %3.0f%% | nf gen %6d final %6d | missed fwd %d/%d shortenable %3.0f%%'%(m,R['main_gen'],R['gen'],R['react'],d(R['dd_gen'],R['gen']),d(R['dd_kept'],R['dd_gen']),d(R['dead_I']+R['dead_A']+R['dead_P'],R['gen']),R['kept'],d(R['useful'],R['kept']),d(R['rep'],R['gen']),R['nf_gen'],R['nf_final'],A['missed_fwd'],A['kept'],d(A['ssr_clauses'],A['kept'])))
