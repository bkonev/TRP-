import sys; sys.argv=['x','wl_0.csv','wl_1.csv']
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('wlsum.py').read())
P=[p for p in D]; n=len(P)
for i,t in((1,'loop'),(2,'total')):
    for name,pre in(('largest',['largest']),('best negative pick',['rand','largest','smallest']),('best assignment',['model'])):
        b=[min([rat(p,k,i) for x in pre for k in grp(p,x) if D[p][k][0]] or [99]) for p in P]
        print(t,name,'better >5%%: %d  within 5%%: %d  worse: %d | half or less: %d | geomean %.2f'%(sum(x<.95 for x in b),sum(.95<=x<=1.05 for x in b),sum(x>1.05 for x in b),sum(x<=.5 for x in b),gm(b)))
    for q in(10,30,50):
        fm=[gm([st.median(rat(p,k,i) for k in grp(p,'model%d_'%q)) for p in F[f]]) for f in F]; print(t,'assign density',q,'typical %.2f'%gm(fm))
    share=[st.mean(rat(p,k,i)<.95 for k in grp(p,'model')) for p in P]; print(t,'share of random assignments better than ordered %.1f%%'%(100*st.mean(share)))
    share=[st.mean(rat(p,k,i)<.95 for k in grp(p,'rand')) for p in P]; print(t,'share of random neg picks better %.1f%%'%(100*st.mean(share)))
# spread: worst/best negative pick vs spread of assignments
for pre in('rand','model'):
    print(pre,'typical best/median loop ratio %.2f'%gm([min(rat(p,k,1) for k in grp(p,pre))/st.median(rat(p,k,1) for k in grp(p,pre)) for p in P]))
v=[[int(x) for x in C[p,'largest'][1].split()] for p in P]; v=[a for a in v if a[4]]
print('loop clauses where selection differs from ordered %.0f%%, of which single negative %.0f%% (mean over formulas)'%(100*st.mean((a[2]+a[3])/a[4] for a in v),100*st.mean(a[2]/(a[2]+a[3]) for a in v if a[2]+a[3])))
