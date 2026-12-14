# Section 6 worked example, explicit-state check.
import itertools
def run(conditional):
    names=['a','b','r','s','l','w']+(['p'] if conditional else [])
    idx={v:i for i,v in enumerate(names)}
    St=[dict(zip(names,bits)) for bits in itertools.product([0,1],repeat=len(names))]
    D = (lambda x: not x['p']) if conditional else (lambda x: False)   # D_e
    def V(x): return ((not x['r']) or (not x['s']) or (not x['l'])) and (D(x) or x['l'] or x['w'])
    steps=[(lambda x:x['a'],lambda y:y['r']),(lambda x:x['b'],lambda y:y['s']),
           (lambda x:x['r'] and x['s'],lambda y:y['r']),(lambda x:x['r'] and x['s'],lambda y:y['s']),
           (lambda x:x['w'],lambda y:y['l'] or y['w'])]
    def T(x,y): return V(x) and V(y) and all((not P(x)) or Q(y) for P,Q in steps)
    succ={i:[j for j,y in enumerate(St) if T(St[i],y)] for i in range(len(St))}
    K=lambda x: x['r'] and x['s']; A=lambda x: x['a'] and x['b']
    entry=all(K(St[j]) for i,x in enumerate(St) if A(x) for j in succ[i])
    close=all(K(St[j]) for i,x in enumerate(St) if K(x) for j in succ[i])
    avoid=all(not x['l'] for x in St if V(x) and K(x))
    entry_rs=all(K(St[j]) for i,x in enumerate(St) if K(x) for j in succ[i])
    # K states have successors?
    kser=all(succ[i] for i,x in enumerate(St) if V(x) and K(x))
    print(f"conditional={conditional}: Entry(a&b)={entry} Close={close} Avoid={avoid} Entry(r&s)={entry_rs} K-states-serial={kser}")
    # original problem (no augmentation var): does a fair infinite path from init exist?
    names0=[v for v in names if v!='w']
    S0=[dict(zip(names0,bits)) for bits in itertools.product([0,1],repeat=len(names0))]
    def V0(x): return (not x['r']) or (not x['s']) or (not x['l'])
    def T0(x,y): return V0(x) and V0(y) and all((not P(x)) or Q(y) for P,Q in steps[:4])
    # product with pending bit for G(d -> F l): pend' = (pend or d') and not l'  ; accept when not pend
    d = (lambda x: x['p']) if conditional else (lambda x: True)
    nodes=[(i,pb) for i in range(len(S0)) for pb in (0,1)]
    def pend(x,prev): return int((prev or d(x)) and not x['l'])
    E={(i,pb):[(j,pend(S0[j],pb)) for j in range(len(S0)) if T0(S0[i],S0[j])] for (i,pb) in nodes}
    init=[(i,pend(S0[i],0)) for i,x in enumerate(S0) if x['a'] and x['b'] and V0(x)]
    # reachable
    R=set(init); st=list(init)
    while st:
        u=st.pop()
        for v in E[u]:
            if v not in R: R.add(v); st.append(v)
    # exists accepting lasso: accepting node u in R that lies on a cycle
    def reach_from(u):
        seen=set(); st=[u]
        while st:
            x=st.pop()
            for v in E[x]:
                if v not in seen: seen.add(v); st.append(v)
        return seen
    sat=any(u[1]==0 and u in reach_from(u) for u in R)
    print(f"   original problem satisfiable: {sat}")
    if conditional:
        # model with a&b at time 0 exists (so G(~a|~b) not entailed) -- shown by sat with init a&b
        print("   (init requires a&b, so a satisfying model refutes entailment of G(~a|~b))")
run(False); run(True)
