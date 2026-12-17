import csv,sys,re,subprocess,random,os,statistics as st,collections
from concurrent.futures import ThreadPoolExecutor
B,O=sys.argv[1:3]; sys.path.insert(0,O); import iface
trp=O+'/instr/bin/trp++'; L=lambda p:{r['file']:r for r in csv.DictReader(open(p))}
N=L(B+'/sel_none.csv');G1=L(B+'/sel_largest.csv'); ok=lambda r:r['answer'] in('SAT','UNSAT'); T={r['file']:r['truth'] for r in csv.DictReader(open(B+'/truth.csv'))}
rng=random.Random(7); pick=lambda c,n: rng.sample(sorted(c),min(n,len(c)))
small=lambda p: os.path.exists(B+'/snf/'+p[:-4]+'.snf') and os.path.getsize(B+'/snf/'+p[:-4]+'.snf')<3e6
G={'alaska: only largest solved':pick([p for p in N if N[p]['family']=='alaska' and ok(G1[p]) and not ok(N[p])],25),
 'rozier: only none solved':pick([p for p in N if N[p]['family']=='rozier' and ok(N[p]) and not ok(G1[p])],25),
 'rozier: both solved':pick([p for p in N if N[p]['subfamily']=='formulas' and ok(N[p]) and ok(G1[p]) and float(N[p]['total_resolvents'] or 0)>5000],25),
 'anzu: only none solved':pick([p for p in N if N[p]['family']=='anzu' and ok(N[p]) and not ok(G1[p])],25),
 'unsolved by both':pick([p for p in N if small(p) and not ok(N[p]) and not ok(G1[p])],40)}
CF=[('none',0,0),('largest',0,1),('interface-first',1,0),('layered',1,1)]
def run(p):
    snf=B+'/snf/'+p[:-4]+'.snf'; b=O+'/iftest/'+p.replace('/','_'); A,R=iface.iface(snf)
    open(b+'.A','w').write('\n'.join(A)+'\n'); open(b+'.pre','w').write('\n'.join(A+R)+'\n'); out={'share':len(A)/max(1,len(A)+len(R))}
    for name,o,s in CF:
        e=dict(os.environ)
        if o: e['TRP_PREORDER']=b+'.pre'
        if o and s: e['TRP_LAYER']=b+'.A'
        r=subprocess.run([trp,'--time-limit','10','--profile']+(['--select=largest'] if s else [])+[snf],capture_output=True,text=True,env=e)
        a=(r.stdout.splitlines() or ['ERR'])[0]; g=lambda k:float((re.search(r'Profile: '+k+r' ([\d.]+)',r.stdout) or [0,0])[1])
        gen=sum(int(x) for x in re.findall(r' gen (\d+)',r.stderr)); it=r.stderr.count('LS base')
        exp={'SAT':'Satisfiable','UNSAT':'Unsatisfiable'}.get(T.get(p))
        if a in('Satisfiable','Unsatisfiable') and exp and a!=exp: print('DISAGREE',p,name,a,flush=True)
        out[name]=(a in('Satisfiable','Unsatisfiable'),gen/max(1,it),it,g('initial-saturation-seconds'),g('total-resolvents'),int(g('in-phase')),a)
    return out
with ThreadPoolExecutor(4) as ex:
    for g,ps in G.items():
        res=list(ex.map(run,ps)); print('%s  n=%d  interface atoms: median %.0f%% of all'%(g,len(ps),100*st.median(r['share'] for r in res)))
        for c,_,_ in CF:
            R=[r[c] for r in res]; q=[x for x in R if x[2]]; ph=collections.Counter(x[5] for x in R if not x[0])
            print('   %-16s solved %2d | resolvents per BFS iteration, median %8.0f (reached loop search: %2d) | initial saturation median %.2fs | stuck in phase %s'%(c,sum(x[0] for x in R),st.median(x[1] for x in q) if q else float('nan'),len(q),st.median(x[3] for x in R),dict(ph)),flush=True)
