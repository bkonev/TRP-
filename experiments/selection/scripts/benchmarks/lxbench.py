import csv,os,random,subprocess,collections,math,sys,threading
from concurrent.futures import ThreadPoolExecutor
O=os.path.expanduser('~/trp-linux'); B=O+'/bench'; 
L=lambda n:{r['file']:r for r in csv.DictReader(open(f'{B}/{n}.csv'))}
okr=lambda r:r['answer'] in('SAT','UNSAT'); T={r['file']:r['truth'] for r in csv.DictReader(open(B+'/truth.csv'))}
snf=lambda p:B+'/snf/'+p[:-4]+'.snf'
def run(cmd,env,tmp):
    with open(tmp,'w') as f:
        p=subprocess.Popen(cmd,stdout=f,stderr=subprocess.DEVNULL,env={**os.environ,**env})
        kill=threading.Timer(60,p.kill); kill.start(); _,st,ru=os.wait4(p.pid,0); kill.cancel(); p.returncode=0
    a=(open(tmp).readline() or 'ERR').strip(); os.unlink(tmp)
    return {'Satisfiable':'SAT','Unsatisfiable':'UNSAT'}.get(a,a), ru.ru_utime+ru.ru_stime
def experiment(name,files,configs,wall,out):
    os.makedirs(O+'/iftest',exist_ok=True)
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
    with ThreadPoolExecutor(4) as ex:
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
gr=lambda r:(r['family']+'/'+r['subfamily']) if r['family'] in('alaska','anzu','rozier') else r['family']
N=L('sel_none'); F=[(gr(N[k]),k) for k in sorted(N) if os.path.exists(snf(k))]; random.Random(5).shuffle(F)
if len(sys.argv)>1: F=F[:int(sys.argv[1])]
b,a=O+'/trp_before',O+'/trp_after'
experiment('default rule, before and after the loop-search check',F,{'before':(b,[],{}),'after':(a,[],{})},12,O+'/res_default.csv')
experiment('selection, before and after',F,{'before':(b,['--select=largest'],{}),'after':(a,['--select=largest'],{})},12,O+'/res_select.csv')
