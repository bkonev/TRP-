import csv,os,random,subprocess,collections,math,sys,threading
from concurrent.futures import ThreadPoolExecutor
O='/private/tmp/claude-501/s/237794622816/scratchpad'; B=O+'/bench'; sys.path.insert(0,O); import iface
L=lambda n:{r['file']:r for r in csv.DictReader(open(f'{B}/{n}.csv'))}
okr=lambda r:r['answer'] in('SAT','UNSAT'); T={r['file']:r['truth'] for r in csv.DictReader(open(B+'/truth.csv'))}
snf=lambda p:B+'/snf/'+p[:-4]+'.snf'
def occ_order(path):
    cl=iface.sm.parse_snf(path); names=[];S=set();goals=[];C=[]
    for _,l in cl:
        for k,n,s in l:
            if n not in S:S.add(n);names.append(n)
    for t,l in cl:
        if t=='eventuality':
            g=[(n,s) for k,n,s in l if k=='sometime'][0]
            if g not in goals: goals.append(g)
    W=lambda g:('w_' if g[1] else 'w_not_')+g[0]
    for g in goals:
        if W(g) not in S: S.add(W(g)); names.append(W(g))
    for t,l in cl:
        if t=='universal': C.append(frozenset((n,s) for _,n,s in l))
        elif t=='step': C.append(frozenset((n,s) for k,n,s in l if k=='next'))
        elif t=='eventuality':
            g=[(n,s) for k,n,s in l if k=='sometime'][0]
            C.append(frozenset([(n,s) for k,n,s in l if k!='sometime']+[g,(W(g),True)]))
    for g in goals: C.append(frozenset([g,(W(g),True)]))
    C={c for c in C if c and not any((n,not s) in c for n,s in c)}
    o=collections.Counter(x for c in C for x in c); ix={n:i for i,n in enumerate(names)}
    elim=sorted(names,key=lambda n:(o[n,True]*o[n,False],ix[n]))
    return elim[::-1]      # eliminated first = largest = last
def run(cmd,env,tmp):
    with open(tmp,'w') as f:
        p=subprocess.Popen(cmd,stdout=f,stderr=subprocess.DEVNULL,env={**os.environ,**env})
        kill=threading.Timer(60,p.kill); kill.start(); _,st,ru=os.wait4(p.pid,0); kill.cancel(); p.returncode=0
    a=(open(tmp).readline() or 'ERR').strip(); os.unlink(tmp)
    return {'Satisfiable':'SAT','Unsatisfiable':'UNSAT'}.get(a,a), ru.ru_utime+ru.ru_stime
def experiment(name,files,configs,wall,out):
    def job(t):
        g,p=t; res=[]; order=list(configs); random.Random(p).shuffle(order)
        for rep in range(1):
            for c in order:
                trp,opts,env=configs[c]; env=dict(env)
                if env.get('TRP_PREORDER')=='occ':
                    f=f'{O}/iftest/'+p.replace('/','_')+'.occ'; open(f,'w').write('\n'.join(occ_order(snf(p)))+'\n'); env['TRP_PREORDER']=f
                a,s=run([trp,'--time-limit',str(wall),*opts,snf(p)],env,f'{O}/iftest/'+p.replace('/','_')+'.'+c+'.out')
                if a in('SAT','UNSAT') and T.get(p) in('SAT','UNSAT') and a!=T[p]: print('DISAGREE',p,c,a,flush=True)
                res.append([g,p,c,a,round(s,3)])
        return res
    w=csv.writer(open(out,'w',newline='')); w.writerow(['group','file','config','answer','cpu']); R=collections.defaultdict(dict)
    with ThreadPoolExecutor(6) as ex:
        for rows in ex.map(job,files):
            w.writerows(rows)
            for g,p,c,a,s in rows: R[g,p][c]=(a in('SAT','UNSAT'),s)
    cs=list(configs); b=cs[0]; print('\n####',name,len(files),'formulas; solved = within 10 s of processor time')
    for g in sorted({k[0] for k in R})+['ALL']:
        Q=[v for k,v in R.items() if g in(k[0],'ALL')]; sv=lambda x:x[0] and x[1]<=10
        line=f'{g:18s} n {len(Q):4d}'
        for c in cs:
            both=[(v[c][1],v[b][1]) for v in Q if v[c][0] and v[b][0]]
            gm=math.exp(sum(math.log((x+.01)/(y+.01)) for x,y in both)/len(both)) if both else float('nan')
            line+=f' | {c}: {sum(sv(v[c]) for v in Q)} +{sum(sv(v[c]) and not sv(v[b]) for v in Q)} -{sum(sv(v[b]) and not sv(v[c]) for v in Q)} x{gm:.2f}'
        print(line,flush=True)
if len(sys.argv)>1 and sys.argv[1]=="test":
    print(occ_order(sys.argv[2])[:12]); print(run([O+"/instr/bin/trp++","--time-limit","5",sys.argv[2]],{},O+"/t.out")); sys.exit()
D=[L(n) for n in('fsr_base','fsr_main','fsr_loop')]
gr=lambda r:(r['family']+'/'+r['subfamily']) if r['family'] in('alaska','anzu','rozier') else r['family']
c2=O+'/instr2/bin/trp++'
big=lambda k:not os.path.exists(snf(k)) or os.path.getsize(snf(k))>30e6
F=[(gr(D[0][k]),k) for k in sorted(D[0]) if not big(k)]; random.Random(5).shuffle(F)
print('left out (no SNF or over 30 MB):',sum(big(k) for k in D[0]),'of which solved by base:',sum(big(k) and okr(D[0][k]) for k in D[0]),flush=True)
sample={r[1] for r in csv.reader(open(O+'/mdtest.csv')) if r}
F=[(g+('' if k in sample else ' new'),k) for g,k in F]
experiment('full set; " new" = not in the 791 sample',F,{'first':(c2,[],{}),'occ':(c2,[],{'TRP_PREORDER':'occ'}),'occfsr':(c2,['--FSR'],{'TRP_PREORDER':'occ'})},12,O+'/final_full.csv')
