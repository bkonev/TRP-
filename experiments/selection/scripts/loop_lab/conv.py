import sys
sys.path.insert(0,'/private/tmp/claude-501/s/237794622816/scratchpad'); import iface
def conv(snf,out,maxgoals=3):
    cl=iface.sm.parse_snf(snf); A,B=iface.iface(snf); As=set(A); names=[];S=set()
    for _,l in cl:
        for k,n,s in l:
            if n not in S:S.add(n);names.append(n)
    goals=[];L=[]
    for t,l in cl:
        if t=='eventuality':
            g=[(n,s) for k,n,s in l if k=='sometime'][0]
            if g not in goals: goals.append(g)
    for n,s in goals: names.append(('w_' if s else 'w_not_')+n)
    ix={n:i+1 for i,n in enumerate(names)}; e=lambda n,s: str(ix[n] if s else -ix[n])
    for t,l in cl:
        if t=='universal': L.append('u '+' '.join(e(n,s) for _,n,s in l)+' 0')
        elif t=='step': L.append('s '+' '.join(e(n,s) for k,n,s in l if k!='next')+' | '+' '.join(e(n,s) for k,n,s in l if k=='next')+' 0')
        elif t=='eventuality':
            g=[(n,s) for k,n,s in l if k=='sometime'][0]; w=('w_' if g[1] else 'w_not_')+g[0]
            L.append('u '+' '.join(e(n,s) for k,n,s in l if k!='sometime')+' '+e(*g)+' '+e(w,True)+' 0')
    for g in goals:
        w=('w_' if g[1] else 'w_not_')+g[0]; L.append('s '+e(w,False)+' | '+e(*g)+' '+e(w,True)+' 0')
    for g in goals[:maxgoals]: L.append('g '+e(*g))
    open(out,'w').write(str(len(names))+'\n'+' '.join('1' if n in As else '0' for n in names)+'\n'+'\n'.join(L)+'\n'); return len(names),len(As),len(goals)
if __name__=='__main__': print(conv(sys.argv[1],sys.argv[2]))
