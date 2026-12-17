import csv,os,random,re,subprocess,sys,collections,threading,hashlib
from concurrent.futures import ThreadPoolExecutor,as_completed
O=os.path.expanduser('~/trp-linux'); B=O+'/bench'; K,M=int(sys.argv[1]),int(sys.argv[2]); L=10
snf=lambda p:B+'/snf/'+p[:-4]+'.snf'
N={r['file']:r for r in csv.DictReader(open(B+'/sel_none.csv'))}
G={r['file']:r for r in csv.DictReader(open(B+'/sel_largest.csv'))}
fam=collections.defaultdict(list)
for p,r in sorted(N.items()):
    g=G.get(p)
    if not g or r['answer'] not in('SAT','UNSAT') or g['answer'] not in('SAT','UNSAT'): continue
    if '' in (r['total_resolvents'],r['loop_search_resolvents'],g['total_resolvents'],g['loop_search_resolvents']): continue
    t,l=int(r['total_resolvents']),int(r['loop_search_resolvents'])
    gt,gl=int(g['total_resolvents']),int(g['loop_search_resolvents'])
    if max(t,gt)<1000 or max(t,gt)>300000 or max(l/max(t,1),gl/max(gt,1))<.5 or not os.path.exists(snf(p)): continue
    fam['/'.join(p.split('/')[:2])].append(p)
R=random.Random(11); P=[]
for k in sorted(fam): P+=R.sample(fam[k],min(10,len(fam[k])))
if K==0: print({k:len(v) for k,v in fam.items()},len(P),flush=True)
P=P[K::M]
KW=set('and or not always next sometime order true false until unless'.split())
out=O+'/rw/wl_%d.csv'%K; fh=open(out,'w',newline=''); w=csv.writer(fh); lock=threading.Lock()
def run(p,name,args,env={}):
    e=dict(os.environ,**env)
    try: t=subprocess.run([O+'/rw/trp_x','--profile','--time-limit',str(L)]+args+[snf(p)],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=e,timeout=30).stdout.decode()
    except subprocess.TimeoutExpired: t='KILLED'
    a=(t.splitlines() or ['ERR'])[0]; g=lambda k:(re.findall(k+r' (\S+)',t) or [''])[0]
    return [p,name,a,g('loop-search-resolvents'),g('total-resolvents'),g('loop-search-seconds'),(re.findall(r'Count0: (.*)',t) or [''])[0],(re.findall(r'Count1: (.*)',t) or [''])[0]]
def job(p,name,args,env):
    r=run(p,name,args,env)
    with lock: w.writerow(r); fh.flush()
J=[]
for p in P:
    names=sorted(set(re.findall(r'[A-Za-z_]\w*',open(snf(p)).read()))-KW)
    J+=[(p,'none',['--select=none'],{}),(p,'largest',['--select=largest'],{}),(p,'smallest',['--select=smallest'],{})]
    for s in range(30): J.append((p,'rand%d'%s,['--select=random','--select-seed=%d'%(s+1)],{}))
    for s in range(30):
        q=R.random() if s%3 else .5
        rr=random.Random(hashlib.md5(('%s%d'%(p,s)).encode()).hexdigest()); q=[.1,.3,.5][s%3]
        f='/tmp/wlm_%d_%s_%d'%(K,hashlib.md5(p.encode()).hexdigest()[:8],s); open(f,'w').write('\n'.join(n for n in names if rr.random()<q)+'\n')
        J.append((p,'model%d_%d'%(int(q*100),s),['--select=model','--select-model='+f],{}))
    for P0 in (10,25,50,75):
        for s in (1,2,3): J.append((p,'part%d_%d'%(P0,s),['--select=largest','--select-seed=%d'%s],{'TRP_SELP':str(P0)}))
R2=random.Random(3); R2.shuffle(J); print(len(P),'formulas',len(J),'runs',flush=True)
with ThreadPoolExecutor(7) as ex:
    fs=[ex.submit(job,*j) for j in J]
    for f in as_completed(fs): f.result()
print('ALL DONE',flush=True)
