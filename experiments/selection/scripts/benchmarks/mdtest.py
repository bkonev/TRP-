import csv,sys,os,re,random,subprocess,collections,heapq
from concurrent.futures import ThreadPoolExecutor
B,O=sys.argv[1:3]; sys.path.insert(0,O); import iface
trp=O+'/instr/bin/trp++'; L=lambda p:{r['file']:r for r in csv.DictReader(open(p))}; N=L(B+'/sel_none.csv'); T={r['file']:r['truth'] for r in csv.DictReader(open(B+'/truth.csv'))}
ok=lambda r:r['answer'] in('SAT','UNSAT'); rng=random.Random(23)
sz=lambda p: os.path.exists(B+'/snf/'+p[:-4]+'.snf') and os.path.getsize(B+'/snf/'+p[:-4]+'.snf')<1500000
def mdorder(snf):
    cl=iface.sm.parse_snf(snf); seen=[];S=set();C=[]
    for t,l in cl:
        for k,n,s in l:
            if n not in S:S.add(n);seen.append(n)
        if t=='universal':C.append({n for _,n,_ in l})
        elif t=='step':C.append({n for k,n,_ in l if k=='next'})
        elif t=='eventuality':
            g=[(n,s) for k,n,s in l if k=='sometime'][0]; w=('w_' if g[1] else 'w_not_')+g[0]
            if w not in S:S.add(w);seen.append(w)
            C+= [{n for _,n,_ in l}|{w},{g[0],w}]
    ix={n:i for i,n in enumerate(seen)}; adj=[set() for _ in seen]
    for c in C:
        c=[ix[n] for n in c]
        for a in c: adj[a].update(b for b in c if b!=a)
    h=[(len(a),i) for i,a in enumerate(adj)]; heapq.heapify(h); done=[False]*len(seen); out=[]; fill=0
    while h:
        d,v=heapq.heappop(h)
        if done[v] or d!=len(adj[v]): continue
        done[v]=True; out.append(seen[v]); nb=list(adj[v])
        for a in nb:
            adj[a].discard(v)
            if fill<3000000: adj[a].update(b for b in nb if b!=a); fill+=len(nb)
            heapq.heappush(h,(len(adj[a]),a))
    return out[::-1]   # first eliminated = largest = last
G=collections.defaultdict(list)
for p,r in N.items():
    if sz(p) and r['family'] in('alaska','anzu','forobots','rozier','schuppan','trp'): G[(r['family']+'/'+r['subfamily']) if r['family'] in('alaska','anzu','rozier') else r['family'],ok(r)].append(p)
S=[]
for (g,s),ps in sorted(G.items()): S+= [(g,p) for p in rng.sample(sorted(ps),min(len(ps),120 if g.startswith(('anzu','alaska/lift')) else 80 if g=='rozier/formulas' else 30))]
def job(t):
    g,p=t; snf=B+'/snf/'+p[:-4]+'.snf'; f=O+'/iftest/'+p.replace('/','_')+'.md'; open(f,'w').write('\n'.join(mdorder(snf))+'\n'); res=[g,p]
    for c in('first','md'):
        e=dict(os.environ)
        if c=='md': e['TRP_PREORDER']=f
        r=subprocess.run([trp,'--time-limit','10','--profile',snf],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,env=e); a=(r.stdout.splitlines() or ['ERR'])[0]
        x={'SAT':'Satisfiable','UNSAT':'Unsatisfiable'}.get(T.get(p))
        if a in('Satisfiable','Unsatisfiable') and x and a!=x: print('DISAGREE',p,c,a,flush=True)
        m=re.search(r'Elapsed time ([\d.]+)',r.stdout); res+=[a in('Satisfiable','Unsatisfiable'),float(m.group(1)) if m else 10.0]
    return res
with ThreadPoolExecutor(6) as ex: R=list(ex.map(job,S))
csv.writer(open(O+'/mdtest.csv','w',newline='')).writerows(R)
print('%-18s %4s %7s %5s %9s %9s | time on both-solved first/md'%('family','n','first','md','md only','first only'))
for g in sorted({r[0] for r in R})+['ALL']:
    Q=[r for r in R if g in(r[0],'ALL')]; b=[r for r in Q if r[2] and r[4]]
    print('%-18s %4d %7d %5d %9d %9d | %.1f / %.1f'%(g,len(Q),sum(r[2] for r in Q),sum(r[4] for r in Q),sum(r[4] and not r[2] for r in Q),sum(r[2] and not r[4] for r in Q),sum(r[3] for r in b),sum(r[5] for r in b)))
