"""Brute-force check of goal-directed loop search (TRP_PDR_hybrid_proofs.tex, Section 6).

Usage:  python3 -I relev_bf.py SEED COUNT [MUTANT]

States are bit vectors over the original propositions plus one waiting
proposition w per distinct goal literal; sets of states are Python ints
used as bit masks.  For each random problem the script
  * tests the relevance theorem directly on every database it meets, and
  * decides the problem with the frame-based loop search, with the classical
    pair of loop conclusions and with the single clause ~w | l | ~A, each
    with and without keeping frames between searches, and compares the
    answer with an independent generalised Buechi emptiness check.
MUTANT deliberately breaks one step, to show the checks can fail:
  core   drop one step clause from every core
  norel  classical mode: take sources only from the eventuality clauses
  now    conclude ~A | l instead of the single clause (drops ~w)
  early  return the frames before they reach a fixpoint
  nostep classical mode: drop the step conclusion
Prints the answer counts and the statistics; FAIL/WRONG lines must not
appear without a mutant.
"""
import random,sys,collections
SEED,COUNT=int(sys.argv[1]),int(sys.argv[2]); MUT=sys.argv[3] if len(sys.argv)>3 else ''
rng=random.Random(SEED); ST=collections.Counter()
class Wrong(Exception): pass
def bits(m):
    while m:
        b=m&-m; yield b.bit_length()-1; m^=b
def gen():
    z=rng.random()
    if z<.35: return gen_graph()
    if z<.7: return gen_lab()
    n=rng.choice([2,3,3,3,4]); m=rng.choice([1,2,2,3]) if n<4 else rng.choice([1,2])
    lit=lambda:(rng.randrange(n),rng.random()<.5)
    cl=lambda a,b:tuple({lit() for _ in range(rng.randint(a,b))})
    return n,[cl(1,3) for _ in range(rng.choice([0,0,1,1,2]))],[cl(1,2) for _ in range(rng.choice([0,0,1,1,2]))],\
      [(cl(0,2),cl(1,2)) for _ in range(rng.randint(1,9))],[(cl(0,2),lit()) for _ in range(m)]
def gen_graph():
    """random graph on up to 2^n states: exact successor sets, goals and triggers on single states"""
    n=rng.choice([2,2,2,3]); k=rng.randint(3,1<<n); X=range(1<<n)
    notat=lambda x:tuple((i,not(x>>i&1)) for i in range(n)); at=lambda x:tuple((i,bool(x>>i&1)) for i in range(n))
    V=[notat(x) for x in X if x>=k]; S=[]; d=rng.uniform(.25,.7)
    for x in range(k):
        for y in range(k):
            if rng.random()>d: S.append((at(x),notat(y)))
    I=[notat(x) for x in range(1,k) if rng.random()<.8]
    m=rng.choice([1,2,2,3]) if n==2 else rng.choice([1,2]); E=[]
    for _ in range(m):
        l=(rng.randrange(n),rng.random()<.5)
        D=() if rng.random()<.3 else notat(rng.randrange(k))
        E.append((D,l))
    return n,V,I,S,E
def lab(k,edges,init,ev):
    """graph on k<=4 states; event = (set of trigger states, set of goal states), the goal gets its own proposition"""
    m=len(ev); n=2+m; notat=lambda x:tuple((i,not(x>>i&1)) for i in range(2)); at=lambda x:tuple((i,bool(x>>i&1)) for i in range(2))
    V=[notat(x) for x in range(k,4)]; E=[]
    for j,(trig,goal) in enumerate(ev):
        for x in range(k): V.append(notat(x)+((2+j,x in goal),))
        ds=sorted(trig)
        for x in ds: E.append((notat(x),(2+j,True)))
    return n,V,[notat(x) for x in range(k) if x not in init],[(at(x),notat(y)) for x in range(k) for y in range(k) if (x,y) not in edges],E
def gen_lab():
    k=rng.choice([3,3,4]); d=rng.uniform(.25,.7); X=range(k)
    ss=lambda q:{x for x in X if rng.random()<q} or {rng.randrange(k)}
    return lab(k,{(x,y) for x in X for y in X if rng.random()<d},{0},[(ss(.4),ss(.3)) for _ in range(2)])
def masks(N):
    full=(1<<(1<<N))-1
    L={(i,s):sum(1<<x for x in range(1<<N) if bool(x>>i&1)==s) for i in range(N) for s in(True,False)}
    cla=lambda c:__import__('functools').reduce(lambda a,l:a|L[l],c,0)
    cub=lambda c:__import__('functools').reduce(lambda a,l:a&L[l],c,full)
    return full,L,cla,cub
def truth(P):
    """independent: generalised Buechi check with deterministic pending bits"""
    n,V,I,S,E=P; holds=lambda x,c:any(bool(x>>i&1)==s for i,s in c); allh=lambda x,c:all(bool(x>>i&1)==s for i,s in c)
    G=[x for x in range(1<<n) if all(holds(x,c) for c in V)]
    nx={x:[y for y in G if all(holds(y,q) for p,q in S if allh(x,p))] for x in G}
    def upd(x,pb): return tuple((b or not holds(x,D)) and not holds(x,(l,)) for b,(D,l) in zip(pb,E))
    init=[(x,upd(x,(False,)*len(E))) for x in G if all(holds(x,c) for c in I)]
    seen=set(init); st=list(init); adj={}
    while st:
        u=st.pop(); adj[u]=[(y,upd(y,u[1])) for y in nx[u[0]]]
        for v in adj[u]:
            if v not in seen: seen.add(v); st.append(v)
    reach={}
    for u in seen:
        r=set(); st=list(adj[u])
        while st:
            v=st.pop()
            if v not in r: r.add(v); st+=adj[v]
        reach[u]=r
    for u in seen:
        if u in reach[u]:
            comp=[v for v in reach[u] if u in reach[v]]
            if all(any(not v[1][e] for v in comp) for e in range(len(E))): return True
    return False
class DB:
    def __init__(s,P):
        n,V,I,S,E=P; s.goals=sorted({l for _,l in E}); s.N=n+len(s.goals); s.full,s.L,cla,cub=masks(s.N); L=s.L
        s.w={g:n+i for i,g in enumerate(s.goals)}; s.E=E; s.D=[cla(D) for D,_ in E]
        s.V=s.full
        for c in V: s.V&=cla(c)
        s.I=s.full
        for c in I: s.I&=cla(c)
        s.steps=[(tuple(p),cub(p),cla(q)) for p,q in S]
        for k,(D,l) in enumerate(E): s.V&=s.D[k]|L[l]|L[s.w[l],True]
        for g in s.goals: W=(s.w[g],True); s.steps.append(((W,),L[W],L[g]|L[W]))
        s.cub=cub
    def succ(s,x):
        r=s.V
        for _,pm,q in s.steps:
            if pm>>x&1: r&=q
        return r
    def prune(s):
        while True:
            d=sum(1<<x for x in bits(s.V) if not s.succ(x))
            if not d: return
            s.V&=~d
    def bfs(s,g):
        """H_0=all, H_{i+1}=states all of whose successors are in H_i and falsify g"""
        sc=[s.succ(x) for x in range(1<<s.N)]; H=[s.full]
        while True:
            ok=H[-1]&~s.L[g]; nw=sum(1<<x for x in range(1<<s.N) if not sc[x]&~ok); H.append(nw)
            if nw==H[-2]: return H
    def parts(s,g,H):
        """the two parts of 'some conclusion of loop H is not already entailed'"""
        bad=H&~s.L[g]&s.V
        u=any(bad&~s.D[k] for k,(D,l) in enumerate(s.E) if l==g)
        p=any(s.succ(x)&bad for x in bits(s.V&s.L[s.w[g],True]))
        return u,p
    def conclude(s,g,cube,how):
        A=s.cub(cube); W=(s.w[g],True)
        if MUT=='nostep':
            for k,(D,l) in enumerate(s.E):
                if l==g: s.V&=s.D[k]|s.L[g]|~A&s.full
            return
        if MUT=='now': s.V&=~(A&~s.L[g])
        elif how=='single': s.V&=~(A&s.L[W]&~s.L[g])
        else:
            for k,(D,l) in enumerate(s.E):
                if l==g: s.V&=s.D[k]|s.L[g]|~A&s.full
            s.steps.append(((W,),s.L[W],(~A&s.full)|s.L[g]))
class Lazy:
    """PDR-style frames for one goal; frame i = states not yet excluded from 'reaches g within i steps'"""
    def __init__(s,db,g): s.db,s.g=db,g; s.F=[None]; s.good=0
    def allowed(s,i):  # frame i as a mask; frame 0 is false
        if i==0: return 0
        m=s.db.full
        for j in range(i,len(s.F)):
            for c in s.F[j]: m&=~s.db.cub(c)
        return m
    def core(s,x,i):
        db=s.db; tgt=db.V&(db.L[s.g]|s.allowed(i-1)); act=[t for t in db.steps if t[1]>>x&1]; rng.shuffle(act)
        def un(M):
            r=tgt
            for t in M: r&=t[2]
            return not r
        if not un(act): return None
        for t in list(act):
            if un([u for u in act if u is not t]): act=[u for u in act if u is not t]
        if MUT=='core' and act: act=act[1:]
        return frozenset(l for t in act for l in t[0])
    def holds_at(s,c,i):
        return all(not s.db.succ(x)&(s.db.L[s.g]|s.allowed(i-1)) for x in bits(s.db.cub(c)&s.db.V))
    def block(s,x,i):
        """True: x excluded at level i; False: x reaches g"""
        while True:
            while len(s.F)<=i: s.F.append(set())
            if not s.allowed(i)>>x&1: return True
            c=s.core(x,i)
            if c is not None: s.F[i].add(c); ST['learned']+=1; continue
            t=s.db.succ(x)&(s.db.L[s.g]|s.allowed(i-1))
            hit=t&s.db.L[s.g]
            if hit: s.good|=1<<x; return False
            y=rng.choice(list(bits(t)))
            if not s.block(y,i-1): s.good|=1<<x; return False
    def loop(s,x):
        for k in range(1,(1<<s.db.N)+3):
            if not s.block(x,k): return None
            while len(s.F)<=k+1: s.F.append(set())
            for i in range(1,k+1):
                for c in list(s.F[i]):
                    if s.holds_at(c,i+1): s.F[i].discard(c); s.F[i+1].add(c)
            if MUT=='early': return [c for j in range(1,len(s.F)) for c in s.F[j]]
            V=s.db.V; ex=lambda i:V&~s.allowed(i)   # a_i: states of W excluded at level i
            for i in range(1,k+1):
                if ex(i)==ex(i+1):
                    if s.F[i]: raise Wrong('equal levels but level not pushed')
                    if not ex(i+1)>>x&1: raise Wrong('source not excluded at a fixpoint')
                    ST['fixpoint level']+=i
                    return [c for j in range(i+1,len(s.F)) for c in s.F[j]]
                if not s.F[i]: raise Wrong('empty level but unequal levels')
        raise Wrong('no fixpoint')
def check_claim(db,g,H):
    rel=db.V&db.L[db.w[g],True]&~db.L[g]&H; u,p=db.parts(g,H); ST['claim checks']+=1
    if H: ST['loop exists']+=1
    if not rel:
        if H&db.V: ST['loop exists, nothing relevant']+=1
        if u or p: raise Wrong('claim: nothing relevant but a conclusion is new')
    else:
        ST['relevant state exists']+=1
        serial=all(db.succ(x) for x in bits(db.V))
        if not(u or p):
            ST['relevant but classical conclusions add nothing, '+('serial' if serial else 'dead ends')]+=1
            if serial: raise Wrong('claim: serial database, relevant state, but no classical conclusion is new')
    return rel,u,p
def decide(P,how,reuse):
    db=DB(P); LZ={}
    while True:
        db.prune()
        if not db.I&db.V: return False
        ch=False
        for g in db.goals:
            H=db.bfs(g); rel,u,p=check_claim(db,g,H[-1])
            lz=LZ.get(g) if reuse else None
            if lz is None: lz=LZ[g]=Lazy(db,g)
            lz.good=0
            if reuse:
                for i in range(1,len(lz.F)):
                    for c in lz.F[i]:
                        ST['reused clauses']+=1
                        if db.cub(c)&db.V&~H[min(i,len(H)-1)]: raise Wrong('reused frame clause is invalid')
            W=db.L[db.w[g],True]
            while True:
                if how=='single': src=db.V&W&~db.L[g]
                else:
                    src=0; nl=db.V&~db.L[g]
                    for k,(D,l) in enumerate(db.E):
                        if l==g: src|=nl&~db.D[k]
                    if MUT not in('norel','nostep'):
                        for x in bits(db.V&W): src|=db.succ(x)&nl
                src&=~lz.good
                if not src: break
                x=rng.choice(list(bits(src))); ST['sources']+=1
                cubes=lz.loop(x)
                if cubes is None:
                    if not MUT and H[-1]>>x&1: raise Wrong('state in a loop reported harmless')
                    continue
                cs=[c for c in cubes if db.cub(c)>>x&1]
                if not cs: raise Wrong('source not covered')
                if not MUT and any(db.cub(c)&db.V&~db.bfs(g)[-1] for c in cubes): raise Wrong('not a loop')
                ST['loops used']+=1
                db.conclude(g,cs[0],how); ch=True
                H=db.bfs(g); lz.good=0
        if not ch: return True
R=collections.Counter()
for it in range(COUNT):
    P=lab(3,{(0,1),(0,2),(1,0),(1,1),(2,2)},{0},[({0},{1}),({0,2},{2})]) if it==0 else gen(); t=truth(P); R['SAT' if t else 'UNSAT']+=1
    for how in('classical','single'):
        for reuse in(False,True):
            try: a=decide(P,how,reuse)
            except Wrong as e: R['FAIL '+str(e)]+=1; R.setdefault('x',0); (R['FAIL '+str(e)]==1) and print('EXAMPLE',how,reuse,str(e),P); continue
            if a!=t: k='WRONG %s reuse=%s says %s'%(how,reuse,'SAT' if a else 'UNSAT'); R[k]+=1; R[k]==1 and print('EXAMPLE',k,P)
            else: R['right']+=1
print(dict(R)); print(dict(ST))
