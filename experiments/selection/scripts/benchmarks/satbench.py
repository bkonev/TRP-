import csv,os,random,re,subprocess,sys,collections,threading
from concurrent.futures import ThreadPoolExecutor,as_completed
O=os.path.expanduser('~/trp-linux'); B=O+'/bench'; K,M=int(sys.argv[1]),int(sys.argv[2])
snf=lambda p:B+'/snf/'+p[:-4]+'.snf'
rows=list(csv.DictReader(open(B+'/sel_none.csv'))); S1=set()
for k in(0,1):
    for r in csv.reader(open(O+'/rw/wl_%d.csv'%k)): S1.add(r[0])
R=random.Random(21)
hard=sorted(r['file'] for r in rows if r['answer'] not in('SAT','UNSAT') and os.path.exists(snf(r['file'])) and os.path.getsize(snf(r['file']))<300000)
mid=sorted(r['file'] for r in rows if r['answer'] in('SAT','UNSAT') and float(r['seconds'] or 0)>=.02 and os.path.exists(snf(r['file'])))
J=[('sample',p) for p in sorted(S1)]+[('hard',p) for p in R.sample(hard,min(200,len(hard)))]+[('mid',p) for p in R.sample(mid,min(400,len(mid)))]
if K==0: print(len(S1),len(hard),len(mid),flush=True)
R.shuffle(J); J=J[K::M]; out=open(O+'/rw/sb_%d.csv'%K,'w',newline=''); w=csv.writer(out); lock=threading.Lock()
def job(a):
    g,p=a; o=['0','1','2','3']; random.Random(p).shuffle(o); rs=[]
    for m in o:
        try: t=subprocess.run([O+'/rw/trp_z','--profile','--time-limit','10',snf(p)],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=dict(os.environ,TRP_SATL=m),timeout=40).stdout.decode()
        except subprocess.TimeoutExpired: t='KILLED'
        f=lambda k:(re.findall(k+r' (\S+)',t) or [''])[0]
        rs.append([g,p,m,(t.splitlines() or ['ERR'])[0],(re.findall(r'Elapsed time ([\d.]+)',t) or [''])[0],f('loop-search-resolvents'),f('total-resolvents'),f('loop-iterations'),f('loop-searches'),f(' loop-clauses'),(re.findall(r'Satl: (.*)',t) or [''])[0]])
    with lock: w.writerows(rs); out.flush()
with ThreadPoolExecutor(6) as ex: list(ex.map(job,J))
print('ALL DONE',flush=True)
