import csv,os,random,subprocess,re,math,statistics as st
O=os.path.expanduser('~/trp-linux'); rows=list(csv.DictReader(open(O+'/bench/sel_none.csv')))
snf=lambda p:O+'/bench/snf/'+p[:-4]+'.snf'
F=sorted(r['file'] for r in rows if r['answer'] in('SAT','UNSAT') and .3<=float(r['seconds'] or 0)<=3 and os.path.exists(snf(r['file'])))
by={}
for p in F: by.setdefault('/'.join(p.split('/')[:2]),[]).append(p)
R=random.Random(4); P=[p for k in sorted(by) for p in R.sample(by[k],min(3,len(by[k])))]
def run(v,p):
    q=subprocess.Popen(['taskset','-c','3','perf','stat','-x,','-e','instructions:u,cycles:u,cache-misses:u',O+'/rw/trp_ov_'+v,snf(p)],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    out,err=q.communicate(); e=err.decode(); g=lambda k:float(([l.split(',')[0] for l in e.splitlines() if k in l] or ['nan'])[0])
    t=[l for l in out.decode().splitlines() if not l.startswith('Elapsed')]
    return g('instructions'),g('cycles'),g('cache-misses'),t
def rss(v,p): 
    q=subprocess.Popen([O+'/rw/trp_ov_'+v,snf(p)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); return os.wait4(q.pid,0)[2].ru_maxrss
X=[];same=0
for p in P:
    a={v:[] for v in('packed','without')}
    for i in range(3):
        for v in (('packed','without') if i%2 else ('without','packed')): a[v].append(run(v,p))
    same+=a['packed'][0][3]==a['without'][0][3]
    m=lambda v,k:min(x[k] for x in a[v]); X.append((p,m('packed',0)/m('without',0),m('packed',1)/m('without',1),rss('packed',p)/rss('without',p),rss('packed',p)))
gm=lambda x:math.exp(st.mean(math.log(v) for v in x))
print(len(P),'formulas, identical output',same)
for n,k in(('instructions',1),('cycles',2),('peak memory',3)): v=sorted(x[k] for x in X); print(n,'packed/without: mean %.4f  min %.4f  max %.4f'%(gm(v),v[0],v[-1]))
b=sorted(X,key=lambda x:-x[4])[:6]; print([(x[0],round(x[3],3),x[4]//1024) for x in b])
