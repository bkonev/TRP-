import sys,subprocess,tempfile,os,collections,re
from concurrent.futures import ThreadPoolExecutor
from evan import load
fn,problem,opts=sys.argv[1],sys.argv[2],sys.argv[3:]
o=subprocess.run(['instr4/bin/trp++',*opts,'--show-input',problem],capture_output=True,text=True).stdout
m=re.search(r'order\((.*?)\)\.',o,re.S); rank={a.strip():i for i,a in enumerate(m.group(1).split(','))}
SS=load(fn)
for s in SS:
    for i in sorted(s['C']):
        for l in sorted(s['C'][i]):
            a=l.strip('-@')
            if a not in rank: rank[a]=len(rank)
var=lambda l:l.lstrip('-'); key=lambda l:('@' in l,rank[l.strip('-@')],l.startswith('-'))
T=tempfile.mkdtemp(dir='ev')
def sat(cls,tag):
    vs={};out=[]
    for c in cls:
        out.append(' '.join(str((-1 if l.startswith('-') else 1)*vs.setdefault(var(l),len(vs)+1)) for l in c)+' 0')
    p=f'{T}/{tag}.cnf'; open(p,'w').write(f'p cnf {len(vs)} {len(out)}\n'+'\n'.join(out)+'\n')
    r=subprocess.run(['cadical','-q','-n',p],capture_output=True).returncode; os.unlink(p); return r==10
neg=lambda l:l[1:] if l.startswith('-') else '-'+l
tot=collections.Counter(); jobs=[]
if not opts:
    allc=[(x,i) for x in SS for i in x['C'] if x['C'][i]]; bad=sum(max(x['C'][i],key=key)!=x['sel'][i] for x,i in allc); print('order check: maximal literal agrees with TRP++ on',len(allc)-bad,'of',len(allc))
for n,s in enumerate(SS):
    if not s['loop']: continue
    C=s['C']; nf=lambda i:bool(C[i]) and not any('@' in l for l in C[i])
    F=sorted(s['final'],key=lambda i:sorted(map(key,C[i]),reverse=True)); K=set(s['K'])
    for pos,i in enumerate(F):
        if i in K: jobs.append((n,i,[C[j] for j in F[:pos] if C[j]!=C[i]],[C[j] for j in F if j!=i],C[i],nf(i)))
lim=int(os.environ.get('LIM','3000'))
import random; random.Random(1).shuffle(jobs); jobs=jobs[:lim]
def go(j):
    n,i,small,rest,c,isnf=j; nc=[[neg(l)] for l in c]
    a=not sat(small+nc,f's{n}_{i}'); return isnf,a,a or not sat(rest+nc,f'r{n}_{i}')
with ThreadPoolExecutor(8) as ex:
    for isnf,a,b in ex.map(go,jobs): tot['checked']+=1; tot['implied_by_smaller']+=a; tot['implied_by_others']+=b; tot['nf']+=isnf; tot['nf_implied_by_smaller']+=isnf and a
print(fn,dict(tot)); os.rmdir(T)
