import csv,sys,collections,math,os
O=sys.argv[1]; D=collections.defaultdict(dict)
for n in('res.csv','res2.csv','res3.csv'):
    p=O+'/lslab/'+n
    if not os.path.exists(p): continue
    for r in csv.DictReader(open(p)):
        t=r['result'].split(); D[r['group'],r['file']][r['order']+' '+r['sel']]=(t[0] if t else 'x',dict(zip(t[1::2],t[2::2])) if len(t)>3 else {})
V=[]; [V.append(v) for d in D.values() for v in d if v not in V]; base=sys.argv[2]; fin=lambda x:x[0] in('ok','unsat-base')
D={k:d for k,d in D.items() if all(v in d for v in V)}; print('formulas',len(D),' baseline:',base)
gm=lambda xs: math.exp(sum(map(math.log,xs))/len(xs)) if xs else float('nan')
for v in sorted(V,key=lambda v:-sum(fin(d[v]) for d in D.values())):
    q=[(d[v][1],d[base][1]) for d in D.values() if d[v][0]=='ok' and d[base][0]=='ok']; f=lambda n:gm([(float(a[n])+10)/(float(b[n])+10) for a,b in q]); tm=gm([(float(a['base_s'])+float(a['iter_s'])+.01)/(float(b['base_s'])+float(b['iter_s'])+.01) for a,b in q])
    print('%-16s finished %3d | +%2d -%2d vs baseline | base-res x%.2f  loop-res x%.2f  time x%.2f'%(v,sum(fin(d[v]) for d in D.values()),sum(fin(d[v]) and not fin(d[base]) for d in D.values()),sum(fin(d[base]) and not fin(d[v]) for d in D.values()),f('base_gen'),f('iter_gen'),tm))
