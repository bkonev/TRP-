import csv,collections,math,glob,os
d=collections.defaultdict(dict);T={};n=0;E=collections.Counter();bad=[]
for f in glob.glob(os.path.expanduser('~/trp-linux/rw/reuse_*.csv')):
    rows=list(csv.reader(open(f))); fin={r[1] for r in rows if r[0]=='done'}; n+=len(fin)
    for r in rows:
        if r[0]!='done' and len(r)==8 and r[1] in fin:
            d[r[0],r[1]][r[2]]=(r[3],float(r[4]),int(r[5]),r[7])
            if r[3] not in('SAT','UNSAT','TIMEOUT'): E[r[0],r[2],r[3]]+=1
            if r[3] in('SAT','UNSAT') and r[6] in('SAT','UNSAT') and r[3]!=r[6]: bad.append(r)
print('formulas',n,'disagree with Spot',bad,'errors',dict(E))
fin=lambda a:a[0] in('SAT','UNSAT'); ok=lambda a:fin(a) and a[1]<=10
fam=lambda f:'/'.join(f.split('/')[:2]) if f[:3] in('roz','ala','anz','sch') else f.split('/')[0]
for e in('default','select'):
    X=[(f,v['sel'],v['reuse']) for (x,f),v in d.items() if x==e]
    B=[x for x in X if fin(x[1]) and fin(x[2])]
    print('\n##',e,'solved',sum(ok(a) for _,a,b in X),'->',sum(ok(b) for _,a,b in X),'| both finish',len(B),'different output',[f for f,a,b in B if a[3]!=b[3]][:5],'| >13 s',sum(b[1]>13 for _,a,b in X))
    print(' gained',dict(collections.Counter(fam(f) for f,a,b in X if ok(b) and not ok(a))),'lost',[(f,a[1],b[1]) for f,a,b in X if ok(a) and not ok(b)])
    S=collections.defaultdict(list)
    for f,a,b in X:
        if ok(a) and ok(b): S[fam(f)].append((a[1],b[1])); S['ALL'].append((a[1],b[1]))
    for k,L in sorted(S.items(),key=lambda x:-sum(a for a,_ in x[1])):
        R=[math.log(max(b,.01)/max(a,.01)) for a,b in L if max(a,b)>=.1]
        if R: print('   %-22s n %4d  total %7.1f -> %7.1f s   ratio x%.3f over %d'%(k,len(L),sum(a for a,_ in L),sum(b for _,b in L),math.exp(sum(R)/len(R)),len(R)))
    m=[math.log(b[2]/a[2]) for f,a,b in X if ok(a) and ok(b)]; print('   mem x%.2f'%math.exp(sum(m)/max(1,len(m))))
