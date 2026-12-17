import csv,glob,os
D={}
for f in glob.glob(os.path.expanduser('~/trp-linux/rw/hB_?.csv')):
    for r in csv.reader(open(f)): D.setdefault(r[2],{})[r[0]]=r
J=[l.split('\t') for l in open(os.path.expanduser('~/trp-linux/rw/jobsB.txt'))]
print('runs done',sum(len(v) for v in D.values()),'of',len(J),'pairs done',sum(len(v)==2 for v in D.values()))
ok=lambda r:r[3] in('Satisfiable','Unsatisfiable')
for p,v in sorted(D.items()):
    f=lambda m:(v[m][3][:7]+' '+v[m][4]+' '+v[m][5]+'MB') if m in v else 'running'
    print('%-62s %-32s %-32s'%(p,f('none'),f('largest')))
P=[v for v in D.values() if len(v)==2]
H=[v for v in P if not(ok(v['none']) and float(v['none'][4])<=600)]
for n,S in(('all pairs',P),('ordered >600s or unsolved',H)):
    a=[(ok(v['none']),ok(v['largest'])) for v in S]
    print(n,len(S),'both',a.count((True,True)),'only ordered',a.count((True,False)),'only largest',a.count((False,True)),'neither',a.count((False,False)))
print('disagree',[p for p,v in D.items() if len(v)==2 and ok(v['none']) and ok(v['largest']) and v['none'][3]!=v['largest'][3]])
