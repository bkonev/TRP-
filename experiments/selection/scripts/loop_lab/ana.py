import csv,sys,collections,statistics as st,math
O=sys.argv[1]; D=collections.defaultdict(dict)
for r in csv.DictReader(open(O+'/lslab/res.csv')):
    t=r['result'].split(); d=dict(zip(t[1::2],t[2::2])) if len(t)>3 else {}
    D[r['group'],r['solved'],r['file']][r['order']+' '+r['sel']]=(t[0] if t else 'x',d)
V=[v for v in next(iter(D.values()))] if D else []; V=['first none','first negL','first negS','first rare','first posL','first polarity','md none','md negL','md posL','md polarity','iface none','iface layered','mdI none','mdI layered']
fin=lambda x:x[0] in('ok','unsat-base')
D={k:v for k,v in D.items() if len(v)>=14}; print('formulas',len(D))
gm=lambda xs: math.exp(sum(map(math.log,xs))/len(xs)) if xs else float('nan')
print('%-15s %5s %7s %7s | vs first-none on formulas both finish (geometric mean of per-formula ratio): base-res iter-res total-time'%('version','done','baseTO','loopTO'))
for v in V:
    R=[(k,d[v],d['first none']) for k,d in D.items()]
    q=[(a[1],b[1]) for k,a,b in R if a[0]=='ok' and b[0]=='ok']
    f=lambda n:gm([(float(a[n])+10)/(float(b[n])+10) for a,b in q])
    tm=gm([(float(a['base_s'])+float(a['iter_s'])+.01)/(float(b['base_s'])+float(b['iter_s'])+.01) for a,b in q])
    print('%-15s %5d %7d %7d |  %6.2f  %6.2f  %6.2f'%(v,sum(fin(x[1]) for x in R),sum(x[1][0]=='base-timeout' for x in R),sum(x[1][0]=='loop-timeout' for x in R),f('base_gen'),f('iter_gen'),tm))
gs=sorted({k[0] for k in D}); sel=['first none','first negL','first posL','first polarity','md none','md posL','md polarity','iface none']
print('\nfinished by family'); print('%-18s %4s '%('family','n')+' '.join('%14s'%s for s in sel))
for g in gs:
    K=[k for k in D if k[0]==g]; print('%-18s %4d '%(g,len(K))+' '.join('%14d'%sum(fin(D[k][s]) for k in K) for s in sel))
