import csv,sys,collections,math,statistics as st
D=collections.defaultdict(dict)
for r in csv.reader(open(sys.argv[1])): D[r[0],r[1]][r[2]]=r
D={k:v for k,v in D.items() if len(v)==4}
ok=lambda r:r[3] in('Satisfiable','Unsatisfiable'); gm=lambda x: math.exp(st.mean(math.log(v) for v in x)) if x else float('nan')
print('formulas',len(D))
for g in('sample','mid','hard'):
    P=[v for k,v in D.items() if k[0]==g]; print(g,len(P),'solved',{m:sum(ok(v[m]) for v in P) for m in'0123'},'gained/lost vs ordered',{m:(sum(ok(v[m]) and not ok(v['0']) for v in P),sum(ok(v['0']) and not ok(v[m]) for v in P)) for m in'123'})
    for m in'123':
        Q=[v for v in P if ok(v[m]) and ok(v['0'])]
        print('  mode',m,'both',len(Q),'total res x%.2f'%gm([(int(v[m][6])+10)/(int(v['0'][6])+10) for v in Q]),'time x%.2f'%gm([(float(v[m][4])+.01)/(float(v['0'][4])+.01) for v in Q]),'fewer res',sum(int(v[m][6])<.95*int(v['0'][6]) for v in Q),'iterations differ',sum(v[m][7]!=v['0'][7] for v in Q),'loops differ',sum((v[m][8],v[m][9])!=(v['0'][8],v['0'][9]) for v in Q))
A=[v for v in D.values()]; print('answer conflicts',sum(len({r[3] for r in v.values() if ok(r)})>1 for v in A))
s=[list(map(float,v['2'][10].split())) for v in A if v['2'][10]]
print('loop searches',sum(x[0] for x in s),'all rhs satisfied',sum(x[2] for x in s),'formulas with any',sum(x[2]>0 for x in s),'dropped share %.1f%%'%(100*sum(x[4] for x in s)/sum(x[3] for x in s)))
