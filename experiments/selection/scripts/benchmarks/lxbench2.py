# Resumable before/after benchmark: one line per run, flushed at once.
import csv,os,random,subprocess,sys,threading,traceback
from concurrent.futures import ThreadPoolExecutor,as_completed
O=os.path.expanduser('~/trp-linux'); B=O+'/bench'; W=12
snf=lambda p:B+'/snf/'+p[:-4]+'.snf'
N={r['file']:r for r in csv.DictReader(open(B+'/sel_none.csv'))}; T={r['file']:r['truth'] for r in csv.DictReader(open(B+'/truth.csv'))}
F=[k for k in sorted(N) if os.path.exists(snf(k))]; random.Random(5).shuffle(F)
C={'default':[('before',[]),('after',[])],'select':[('before',['--select=largest']),('after',['--select=largest'])]}
out=O+'/res2.csv'; done=set()
if os.path.exists(out): done={(r[0],r[1]) for r in csv.reader(open(out)) if len(r)==6 and r[2]=='after2'}
lock=threading.Lock(); fh=open(out,'a',newline=''); w=csv.writer(fh)
def run(b,opts,p,tag):
    tmp=f'/tmp/trpb_{os.getpid()}_{threading.get_ident()}'
    with open(tmp,'w') as f:
        q=subprocess.Popen([O+'/trp_'+b,'--time-limit',str(W),*opts,snf(p)],stdout=f,stderr=subprocess.DEVNULL)
        k=threading.Timer(60,lambda:os.kill(q.pid,9)); k.start(); _,st,ru=os.wait4(q.pid,0); k.cancel(); q.returncode=0
    a=(open(tmp).readline() or 'ERR').strip(); os.unlink(tmp)
    return {'Satisfiable':'SAT','Unsatisfiable':'UNSAT','Time limit reached':'TIMEOUT'}.get(a,a+' '+str(st)),ru.ru_utime+ru.ru_stime
def job(x):
    e,p=x; o=list(C[e]); random.Random(p).shuffle(o); rows=[]
    for b,opts in o:
        a,s=run(b,opts,p,e); rows.append([e,p,b,a,round(s,3),T.get(p,'')])
    with lock:
        w.writerows(rows); w.writerow([e,p,'after2','','','']); fh.flush()
for e in ('default','select'):
    J=[(e,p) for p in F if (e,p) not in done]; print(e,len(J),'to do',flush=True)
    with ThreadPoolExecutor(4) as ex:
        fs={ex.submit(job,x):x for x in J}
        for n,f in enumerate(as_completed(fs),1):
            if f.exception(): print('FAILED',fs[f],repr(f.exception()),flush=True)
            if n%200==0: print(e,n,flush=True)
print('ALL DONE',flush=True)
