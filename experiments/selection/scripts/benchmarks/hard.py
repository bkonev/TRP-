# hard.py <share> <shares> <jobfile> <out> <workers> ; jobfile lines: mode<TAB>limit<TAB>problem
import csv,os,subprocess,sys,threading,re
from concurrent.futures import ThreadPoolExecutor
O=os.path.expanduser('~/trp-linux'); B=O+'/bench'
K,M=int(sys.argv[1]),int(sys.argv[2]); jobs=[l.rstrip('\n').split('\t') for l in open(sys.argv[3])][K::M]
out='%s_%d.csv'%(sys.argv[4],K); done=set()
if os.path.exists(out): done={tuple(r[:3]) for r in csv.reader(open(out))}
fh=open(out,'a',newline=''); w=csv.writer(fh); lock=threading.Lock()
KEYS=['initial-saturation-seconds','loop-search-seconds','rounds','loop-searches','successful-loop-searches','loop-iterations','max-loop-iterations','max-loop-clauses','loop-search-resolvents','total-resolvents','in-phase']
def run(j):
    mode,lim,p=j
    if tuple(j) in done: return
    tmp=f'/tmp/hard_{os.getpid()}_{threading.get_ident()}'
    a=[O+'/rw/trp_reuse','--profile','--time-limit',lim]
    if mode.startswith('model:'): a+=['--select=model','--select-model='+mode[6:]]
    elif mode!='none': a+=['--select='+mode]
    with open(tmp,'w') as f:
        q=subprocess.Popen(['nice','-n','5']+a+[B+'/snf/'+p[:-4]+'.snf'],stdout=f,stderr=subprocess.DEVNULL,
            preexec_fn=lambda:__import__('resource').setrlimit(__import__('resource').RLIMIT_AS,(6<<30,6<<30)))
        k=threading.Timer(int(lim)+120,q.kill); k.start(); _,st,ru=os.wait4(q.pid,0); k.cancel(); q.returncode=0
    t=open(tmp).read(); os.unlink(tmp); d=dict(re.findall(r'^Profile: (\S+) (\S+)',t,re.M))
    ans=(t.splitlines() or ['ERR'])[0].strip()+('' if st==0 else ' st%d'%st)
    with lock: w.writerow([mode,lim,p,ans,round(ru.ru_utime+ru.ru_stime,1),ru.ru_maxrss//1024]+[d.get(x,'') for x in KEYS]); fh.flush()
with ThreadPoolExecutor(int(sys.argv[5])) as ex:
    for f in [ex.submit(run,j) for j in jobs]: f.result()
print('ALL DONE',flush=True)
