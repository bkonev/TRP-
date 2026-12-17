import sys,subprocess,re
trp,B=sys.argv[1:3]
for f in sys.argv[3:]:
    print(f.split('/')[-1])
    for m in ('none','largest','smallest'):
        r=subprocess.run([trp,'--select='+m,'--time-limit','60',B+'/snf/'+f[:-4]+'.snf'],capture_output=True,text=True)
        T={};n=0
        for l in r.stderr.splitlines():
            if l.startswith('LS '):
                n+=1; t=l.split()[1:]
                for k,v in zip(t[::2],t[1::2]): T[k]=T.get(k,0)+int(v)
        if not n: print(' ',m,'no LS lines',r.stdout[:80],r.stderr[:80]); continue
        print('  %-8s iters %3d | per iteration: generated %7.0f, of which next-false %6.1f; distinct next-false kept %5.1f (each generated %.1fx); still with next literals %.1f%%'%(m,n,T['gen']/n,T['genempty']/n,T['emptynext']/n,T['genempty']/max(1,T['emptynext']),100*(1-T['genempty']/max(1,T['gen']))))
