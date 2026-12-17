"""Loop-search lab: clauses (labels, pos, neg) as bitmasks over next atoms. Independent of TRP++."""
import random,sys,itertools,collections
def hi(x): return x.bit_length()-1
def rules(nA,n,rngI):
    A=(1<<nA)-1; B=((1<<n)-1)&~A
    mx=lambda p,q:(hi(p|q), (p>>hi(p|q))&1)
    def ordered(p,q): return mx(p,q)
    def largest(p,q): return (hi(q),0) if q else mx(p,q)
    def smallest(p,q): return (hi(q&-q),0) if q else mx(p,q)
    def layered(p,q):
        if (p|q)&B and q&B: return (hi(q&B),0)
        return mx(p,q)
    def semantic(p,q):
        t=(p&rngI)|(q&~rngI)
        return (hi(t),(p>>hi(t))&1) if t else mx(p,q)
    return dict(ordered=ordered,largest=largest,smallest=smallest,semantic=semantic,layered=layered)
def sub(a,b): return not(a[0]&~b[0] or a[1]&~b[1] or a[2]&~b[2])
def saturate(active,new,rule,st,B):
    passive=sorted(new,key=lambda c:-bin(c[1]|c[2]).count('1')); idx=collections.defaultdict(set)
    act=set(active)
    for c in act:
        if c[1]|c[2]: idx[rule(c[1],c[2])].add(c)
    while passive:
        c=passive.pop()
        if any(sub(a,c) for a in act): continue
        for a in [a for a in act if sub(c,a)]:
            act.discard(a)
            if a[1]|a[2]: idx[rule(a[1],a[2])].discard(a)
        act.add(c)
        if not(c[1]|c[2]): continue
        e=rule(c[1],c[2]); idx[e].add(c); bit=1<<e[0]
        for d in list(idx[(e[0],1-e[1])]):
            r=(c[0]|d[0],(c[1]|d[1]) if 0 else ((c[1]&~bit if e[1] else c[1])|(d[1] if e[1] else d[1]&~bit)),((c[2] if e[1] else c[2]&~bit)|(d[2]&~bit if e[1] else d[2])))
            st['gen']+=1
            if (r[1]|r[2])>>(e[0]+1): st['back']+=1
            if (r[1]|r[2])&B: st['touchB']+=1
            if not(r[1]|r[2]): st['nf']+=1
            if r[1]&r[2]: continue
            passive.append(r)
        passive.sort(key=lambda c:-bin(c[1]|c[2]).count('1'))
    return act
def brute(steps,bg,n):
    """minimal label sets K with Q_K & bg unsatisfiable"""
    ok=[]
    sat=lambda m,c: (m&c[1]) or (~m&c[2])
    for m in range(1<<n):
        if all(sat(m,c) for c in bg): ok.append(sum(1<<i for i,c in enumerate(steps) if sat(m,c)))
    good=[]
    for k in sorted(range(1<<len(steps)),key=lambda x:bin(x).count('1')):
        if any(g&~k==0 for g in good): continue
        if not any(k&~o==0 for o in ok): good.append(k)
    return set(good)
def rcl(rng,atoms,kmax):
    k=rng.randint(1,min(kmax,len(atoms))); p=q=0
    for a in rng.sample(atoms,k):
        if rng.random()<.5: p|=1<<a
        else: q|=1<<a
    return p,q
if __name__=='__main__':
    T=int(sys.argv[1]); rng=random.Random(5); tot=collections.defaultdict(collections.Counter); mism=0; layerviol=0
    for t in range(T):
        n=rng.randint(4,8); nA=rng.randint(1,n-1); B=((1<<n)-1)&~((1<<nA)-1)
        uni=[(0,)+rcl(rng,range(n),3) for _ in range(rng.randint(1,n+2))]
        steps=[(1<<i,)+rcl(rng,range(n),2) for i in range(rng.randint(2,7))]
        loop=[(0,)+rcl(rng,range(nA),3) for _ in range(rng.randint(1,3))]
        truth=brute(steps,uni+loop,n)
        for name,rule in rules(nA,n,rng.getrandbits(n)).items():
            s0=collections.Counter(); base=saturate([],uni+steps,rule,s0,B)
            s1=collections.Counter(); fin=saturate(base,loop,rule,s1,B)
            out={c[0] for c in fin if not(c[1]|c[2])}
            if out!=truth: mism+=1
            if name in('ordered','layered') and s1['touchB']: layerviol+=1
            tot[name].update({'base':s0['gen'],'iter':s1['gen'],'back':s1['back'],'B':s1['touchB'],'nf':s1['nf'],'out':len(out)})
    print(T,'instances; outputs differing from brute-force MUSes:',mism,'; runs where ordered/layered touched a non-interface atom:',layerviol)
    for k,c in tot.items(): print('%-9s base resolvents %7d | per-iteration resolvents %7d  next-false generated %6d  distinct %6d  larger atom back %4.1f%%  contain other atoms %4.1f%%'%(k,c['base'],c['iter'],c['nf'],c['out'],100*c['back']/max(1,c['iter']),100*c['B']/max(1,c['iter'])))
