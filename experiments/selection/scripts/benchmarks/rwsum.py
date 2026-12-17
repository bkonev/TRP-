import csv,collections,math,glob,os
d=collections.defaultdict(dict);T={};n=0;E=collections.Counter();bad=[]
for f in glob.glob(os.path.expanduser('~/trp-linux/rw/res_*.csv')):
    rows=list(csv.reader(open(f))); fin={r[1] for r in rows if r[0]=='done'}; n+=len(fin)
    for r in rows:
        if r[0]!='done' and len(r)==7 and r[1] in fin:
            d[r[0],r[1]][r[2]]=(r[3],float(r[4]),int(r[5]));T[r[1]]=r[6]
            if r[3] not in('SAT','UNSAT','TIMEOUT'): E[r[0],r[2],r[3]]+=1
            if r[3] in('SAT','UNSAT') and r[6] in('SAT','UNSAT') and r[3]!=r[6]: bad.append(r)
print('formulas',n,'disagree with Spot',bad,'errors',dict(E))
ok=lambda a:a[0] in('SAT','UNSAT') and a[1]<=10
V=('before','pool_walk','all')
for e in('default','select'):
    X=[(f,v) for (x,f),v in d.items() if x==e]
    print('\n##',e,'solved',{b:sum(ok(v[b]) for _,v in X) for b in V},'> 13 s',{b:sum(v[b][1]>13 for _,v in X) for b in V})
    for a,b in(('before','pool_walk'),('pool_walk','all'),('before','all')):
        g=[f for f,v in X if ok(v[b]) and not ok(v[a])];l=[f for f,v in X if ok(v[a]) and not ok(v[b])]
        R=[math.log(max(v[b][1],.01)/max(v[a][1],.01)) for f,v in X if ok(v[a]) and ok(v[b]) and max(v[a][1],v[b][1])>=.1]
        tot=[sum(v[q][1] for f,v in X if ok(v[a]) and ok(v[b])) for q in(a,b)]
        mem=[math.log(v[b][2]/v[a][2]) for f,v in X if ok(v[a]) and ok(v[b])]
        fam=lambda L:dict(collections.Counter('/'.join(f.split('/')[:2]) if f[:3] in('roz','ala','anz') else f.split('/')[0] for f in L))
        print(f'{a} -> {b}: gained {len(g)} lost {len(l)} time x{math.exp(sum(R)/max(len(R),1)):.3f} ({len(R)}) total {tot[0]:.0f}->{tot[1]:.0f}s mem x{math.exp(sum(mem)/max(len(mem),1)):.2f}\n   gained {fam(g)}\n   lost {fam(l)}')
