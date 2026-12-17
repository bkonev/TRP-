import csv,sys,re,subprocess,random,statistics as st
from concurrent.futures import ThreadPoolExecutor
B,O=sys.argv[1:3]; trp=O+'/trp_sel2'
R={m:{r['file']:r for r in csv.DictReader(open(f'{B}/sel_{m}.csv'))} for m in('none','largest')}
ok=lambda r:r['answer'] in('SAT','UNSAT')
truth={r['file']:r['truth'] for r in csv.DictReader(open(B+'/truth.csv'))}
rng=random.Random(7)
def pick(c,n): c=sorted(c); return rng.sample(c,min(n,len(c)))
N=R['none'];L=R['largest']
G={'alaska: only largest solves':pick([p for p in N if N[p]['family']=='alaska' and ok(L[p]) and not ok(N[p])],25),
 'rozier: only none solves':pick([p for p in N if N[p]['family']=='rozier' and ok(N[p]) and not ok(L[p])],25),
 'rozier: both solve':pick([p for p in N if N[p]['subfamily']=='formulas' and ok(N[p]) and ok(L[p]) and float(N[p]['total_resolvents'] or 0)>5000],25),
 'anzu: only none solves':pick([p for p in N if N[p]['family']=='anzu' and ok(N[p]) and not ok(L[p])],25)}
KW={'and','or','always','next','sometime','not','order'}
def run(p):
    snf=B+'/snf/'+p[:-4]+'.snf'; seen=[];s=set()
    for t in re.findall(r'[A-Za-z_]\w*',open(snf).read()):
        if t not in KW and t not in s: s.add(t); seen.append(t)
    of=O+'/ordtest/'+p.replace('/','_')+'.ord'; open(of,'w').write('order('+', '.join(reversed(seen))+').\n')
    out={}
    for name,opt in (('none',[]),('largest',['--select=largest']),('reversed order',['-o',of]),):
        r=subprocess.run([trp,'--time-limit','10','--profile']+opt+[snf],capture_output=True,text=True)
        a=(r.stdout.splitlines() or ['ERR '+r.stderr[:60]])[0]; m=re.search(r'total-resolvents (\d+)',r.stdout)
        out[name]=(a,int(m.group(1)) if m else -1)
        exp={'SAT':'Satisfiable','UNSAT':'Unsatisfiable'}.get(truth.get(p))
        if a in('Satisfiable','Unsatisfiable') and exp and a!=exp: print('DISAGREE',p,name,a,exp)
    return out
with ThreadPoolExecutor(2) as ex:
    for g,ps in G.items():
        res=list(ex.map(run,ps)); print(g,'n=%d'%len(ps))
        for c in ('none','largest','reversed order'):
            so=[r[c] for r in res if r[c][0] in('Satisfiable','Unsatisfiable')]; bad=[r[c][0] for r in res if 'limit' not in r[c][0] and r[c][0] not in('Satisfiable','Unsatisfiable')]
            print('   %-15s solved %2d  median resolvents of solved %s %s'%(c,len(so),st.median(x[1] for x in so) if so else '-',bad[:2]),flush=True)
