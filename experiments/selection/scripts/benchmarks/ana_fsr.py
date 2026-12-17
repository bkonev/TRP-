import csv,math,collections
L=lambda n:{r['file']:r for r in csv.DictReader(open('bench/'+n+'.csv'))}
D={n:L(n) for n in('fsr_base','fsr_main','fsr_loop','sel_none')}
ok=lambda r:r['answer'] in('SAT','UNSAT')
f=lambda r,k:float(r[k] or 0)
def cmp(a,b):
    A,B=D[a],D[b];ks=A.keys()&B.keys()
    print('\n==',a,'->',b)
    for nm,X,Y in(('gained',B,A),('lost',A,B)):
        g=[k for k in ks if ok(X[k]) and not ok(Y[k])]
        t=sorted(f(X[k],'seconds') for k in g)
        print(nm,len(g),'solved in <5s:',sum(x<5 for x in t),'<8s:',sum(x<8 for x in t),collections.Counter('/'.join(k.split('/')[:2]) for k in g).most_common(8))
        print('   other answers',collections.Counter(Y[k]['answer'] for k in g))
    for fam in sorted({A[k]['family'] for k in ks})+['ALL']:
        c=[k for k in ks if ok(A[k]) and ok(B[k]) and (fam=='ALL' or A[k]['family']==fam)]
        big=[k for k in c if max(f(A[k],'seconds'),f(B[k],'seconds'))>.1]
        gm=lambda key,s,S:math.exp(sum(math.log((f(B[k],key)+s)/(f(A[k],key)+s)) for k in S)/len(S)) if S else float('nan')
        print('%-9s common %d  time %.1f->%.1f | >0.1s: %d gm time x%.2f loopres x%.2f totres x%.2f'%(fam,len(c),sum(f(A[k],'seconds') for k in c),sum(f(B[k],'seconds') for k in c),len(big),gm('seconds',.01,big),gm('loop_search_resolvents',10,big),gm('total_resolvents',10,big)))
cmp('fsr_base','fsr_main');cmp('fsr_main','fsr_loop');cmp('sel_none','fsr_base')
