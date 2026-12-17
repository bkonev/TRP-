# Resumable benchmark, one share of the formulas per machine: rwbench.py <share> <shares>
import csv,os,random,subprocess,sys,threading
from concurrent.futures import ThreadPoolExecutor,as_completed
O=os.path.expanduser('~/trp-linux'); B=O+'/bench'; W=12; K,M=int(sys.argv[1]),int(sys.argv[2])
snf=lambda p:B+'/snf/'+p[:-4]+'.snf'
T={r['file']:r['truth'] for r in csv.DictReader(open(B+'/truth.csv'))}
F=[r['file'] for r in csv.DictReader(open(B+'/sel_none.csv'))]
F=[k for k in sorted(F) if os.path.exists(snf(k))]; random.Random(5).shuffle(F); F=F[K::M]
V=[(e,b) for e in ('default','select') for b in ('before','pool_walk','all')]
exe={'before':O+'/trp_before','pool_walk':O+'/rw/trp_pool_walk','all':O+'/rw/trp_all'}
out=O+'/rw/res_%d.csv'%K; done=set()
if os.path.exists(out): done={r[1] for r in csv.reader(open(out)) if r[0]=='done'}
lock=threading.Lock(); fh=open(out,'a',newline=''); w=csv.writer(fh)
def run(e,b,p):
    tmp=f'/tmp/trpw_{os.getpid()}_{threading.get_ident()}'
    with open(tmp,'w') as f:
        q=subprocess.Popen([exe[b],'--time-limit',str(W)]+(['--select=largest'] if e=='select' else [])+[snf(p)],stdout=f,stderr=subprocess.DEVNULL)
        k=threading.Timer(60,lambda:os.kill(q.pid,9)); k.start(); _,st,ru=os.wait4(q.pid,0); k.cancel(); q.returncode=0
    a=(open(tmp).readline() or 'ERR').strip(); os.unlink(tmp)
    return {'Satisfiable':'SAT','Unsatisfiable':'UNSAT','Time limit reached':'TIMEOUT'}.get(a,a+' '+str(st)),ru.ru_utime+ru.ru_stime,ru.ru_maxrss
def job(p):
    o=V[:]; random.Random(p).shuffle(o); rows=[]
    for e,b in o:
        a,s,m=run(e,b,p); rows.append([e,p,b,a,round(s,3),m,T.get(p,'')])
    with lock: w.writerows(rows); w.writerow(['done',p]); fh.flush()
J=[p for p in F if p not in done]; print(len(J),'to do',flush=True)
with ThreadPoolExecutor(6) as ex:
    fs={ex.submit(job,p):p for p in J}
    for n,f in enumerate(as_completed(fs),1):
        if f.exception(): print('FAILED',fs[f],repr(f.exception()),flush=True)
        if n%100==0: print(n,flush=True)
print('ALL DONE',flush=True)
