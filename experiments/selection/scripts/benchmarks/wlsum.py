import csv,sys,collections,statistics as st,math
D=collections.defaultdict(dict); C={}
for f in sys.argv[1:]:
    for r in csv.reader(open(f)):
        if len(r)<8: continue
        ok=r[2] in('Satisfiable','Unsatisfiable')
        D[r[0]][r[1]]=(ok,int(r[3] or 0),int(r[4] or 0),r[2]); C[r[0],r[1]]=(r[6],r[7])
def fam(p):
    a=p.split('/'); return 'forobots' if a[0]=='forobots' else 'trp' if a[0]=='trp' else '/'.join(a[:2])
F=collections.defaultdict(list)
for p in D:
    if len(D[p])==75 and D[p]['none'][0]: F[fam(p)].append(p)
gm=lambda x: math.exp(st.mean(math.log(v) for v in x)) if x else float('nan')
bad=[(p,k) for p in D for k,v in D[p].items() if v[0] and D[p]['none'][0] and v[3]!=D[p]['none'][3]]
print('answer disagreements',bad[:3],'complete',sum(map(len,F.values())),'of',len(D))
def rat(p,k,i): # i=1 loop, 2 total; timeouts are lower bounds
    return (D[p][k][i]+10)/(D[p]['none'][i]+10)
names=['largest','smallest']
def grp(p,pre): return [k for k in D[p] if k.startswith(pre)]
fams=sorted(F)+['ALL(fam-mean)']
for i,t in((1,'LOOP resolvents'),(2,'TOTAL resolvents')):
    print('\n==',t,'ratio to ordered; geometric means')
    print('%-18s %4s %7s %7s | %7s %7s | %7s %7s | %6s %6s %6s %6s | best-any beats ordered'%('family','n','largest','smallst','rnd-med','rnd-bst','mod-med','mod-bst','p10','p25','p50','p75'))
    acc=[]
    for f in sorted(F):
        P=F[f]; row=[gm([rat(p,k,i) for p in P]) for k in names]
        for pre in('rand','model'):
            row+=[gm([st.median(rat(p,k,i) for k in grp(p,pre)) for p in P]),
                  gm([min([rat(p,k,i) for k in grp(p,pre) if D[p][k][0]] or [99]) for p in P])]
        for q in(10,25,50,75): row.append(gm([st.median(rat(p,k,i) for k in grp(p,'part%d_'%q)) for p in P]))
        bb=sum(min([rat(p,k,i) for k in D[p] if k!='none' and D[p][k][0]] or [99])<.95 for p in P)
        half=sum(min([rat(p,k,i) for k in D[p] if k!='none' and D[p][k][0]] or [99])<.5 for p in P)
        acc.append(row); print('%-18s %4d %7.2f %7.2f | %7.2f %7.2f | %7.2f %7.2f | %6.2f %6.2f %6.2f %6.2f | %d (<half: %d)'%((f,len(P))+tuple(row)+(bb,half)))
    print('%-18s %4s %7.2f %7.2f | %7.2f %7.2f | %7.2f %7.2f | %6.2f %6.2f %6.2f %6.2f'%(('family mean','')+tuple(gm([a[j] for a in acc]) for j in range(10))))
print('\nkinds of clause built (largest): share with no negative / maximal is negative / one negative, max positive / >=2 negatives, max positive')
for f in sorted(F):
    for m in(0,1):
        v=[[int(x) for x in C[p,'largest'][m].split()] for p in F[f] if C[p,'largest'][m]]
        sh=[st.mean(a[j]/a[4] for a in v if a[4]) for j in range(4)] if any(a[4] for a in v) else []
        print('%-18s %s'%(f,'main' if m==0 else 'loop'),' '.join('%5.1f%%'%(100*x) for x in sh))
print('timeouts: ',{k:sum(not D[p][k][0] for p in D if k in D[p]) for k in('none','largest','smallest')}, 'rand',sum(not v[0] for p in D for k,v in D[p].items() if k.startswith('rand')),'model',sum(not v[0] for p in D for k,v in D[p].items() if k.startswith('model')))
