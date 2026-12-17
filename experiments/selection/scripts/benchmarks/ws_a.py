import subprocess,random,csv,os,sys,collections,re
from concurrent.futures import ThreadPoolExecutor
B="../bench/snf/"; P=[r[0] for r in csv.reader(open("wl_0.csv")) if r[1]=="none"]+[r[0] for r in csv.reader(open("wl_1.csv")) if r[1]=="none"]
M=[("none",["--select=none"],"0"),("largest",["--select=largest"],"0"),("smallest",["--select=smallest"],"0"),("random",["--select=random"],"0"),("satl2",[],"2"),("satl3",[],"3")]
def job(a):
    p,(n,o,s)=a; f=B+p[:-4]+".snf"
    q=subprocess.Popen(["timeout","30","stdbuf","-oL","./trp_z"]+o+[f],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=dict(os.environ,TRP_CHK="1",TRP_SATL=s)); last=""
    for l in q.stdout:
        l=l.decode()
        if "CHK" in l and l.rstrip().count(" ")>=14: last=l
    g=re.findall(r"(\w+) (\d+)",last); d={k:int(v) for k,v in g}; return n,d
R=collections.defaultdict(list)
with ThreadPoolExecutor(7) as ex:
    for n,d in ex.map(job,[(p,m) for p in P[0::2] for m in M]): R[n].append(d)
for n in R: print(n,"formulas",len(R[n]),"iterations",sum(d.get("iterations",0) for d in R[n]),"WRONG clauses",sum(d.get("WRONG",0) for d in R[n]),"in formulas",sum(d.get("WRONG",0)>0 for d in R[n]),"missed iterations",sum(d.get("missed",0) for d in R[n]),"in",sum(d.get("missed",0)>0 for d in R[n]),"found",sum(d.get("found",0) for d in R[n]))
