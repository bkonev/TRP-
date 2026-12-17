import csv,collections,subprocess,os,threading
from concurrent.futures import ThreadPoolExecutor
O=os.path.expanduser('~/trp-linux'); d=collections.defaultdict(dict)
for r in csv.reader(open(O+"/res2.csv")):
    if len(r)>5 and r[2]!="after2" and r[0]=="default": d[r[1]][r[2]]=(r[3],float(r[4]))
L=sorted(((v["after"][1]/max(v["before"][1],.01),f) for f,v in d.items() if len(v)==2 and v["before"][1]>.2),reverse=True)
F=[f for _,f in L[:14]]+['anzu/genbuf/genbuf/spec13.negated.trp','anzu/genbuf/genbuf/spec8.trp','anzu/genbuf/genbuf_c/spec_c_11.negated.trp','alaska/lift/lift_l/lift_l_15.trp']
B=[('before',O+'/trp_before'),('after',O+'/trp_after')]+[(v,O+'/rw/trp_'+v) for v in ('pool','pool_walk','pool_check','all')]
def run(x):
    f,(n,b)=x
    q=subprocess.Popen([b,'--time-limit','12',O+'/bench/snf/'+f[:-4]+'.snf'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,universal_newlines=True)
    k=threading.Timer(60,q.kill);k.start();o=q.stdout.read();_,_,ru=os.wait4(q.pid,0);k.cancel();q.returncode=0
    return (o.split('\n')[0] or 'KILLED')[:7],ru.ru_utime+ru.ru_stime
J=[(f,b) for f in F for b in B]
with ThreadPoolExecutor(4) as ex: R=list(ex.map(run,J))
print('%-50s'%'',*('%-15s'%b[0] for b in B))
for i,f in enumerate(F): print('%-50s'%f[-50:],*('%-7s %6.2f  '%R[6*i+j] for j in range(6)))
