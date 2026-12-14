# Explicit-state checks of IC3 frame lemma and core-based generalization (n-bit states).
import random, itertools
random.seed(1)
n=4; N=1<<n
def lit_true(st,l):  # l = (var, sign) sign True means positive
    v,s=l; return ((st>>v)&1)==(1 if s else 0)
def clause_sat(st,c): return any(lit_true(st,l) for l in c)
def cube_sat(st,b): return all(lit_true(st,l) for l in b)
def states(pred): return frozenset(x for x in range(N) if pred(x))
def rand_T(p=0.25):
    return {x: frozenset(y for y in range(N) if random.random()<p) for x in range(N)}
def post_ok(F,T,G):  # F /\ T |= G'
    return all(y in G for x in F for y in T[x])
def cl_set(c): return states(lambda x: clause_sat(x,c))
def rand_cube(k):
    vs=random.sample(range(n),k); return tuple((v,random.random()<.5) for v in vs)
def neg(b): return tuple((v,not s) for v,s in b)

# (A) core-based consecution: F /\ c /\ T /\ b_core' UNSAT  ==> F /\ c_g /\ T /\ c_g violated? 
viol=0; tests=0; nonmono_up=0; nonmono_down=0; init_fail=0
for it in range(20000):
    T=rand_T(random.choice([.1,.2,.35]))
    F=frozenset(x for x in range(N) if random.random()<.6)
    J=frozenset(x for x in F if random.random()<.4)
    b=rand_cube(random.randint(2,n)); c=neg(b)
    C=cl_set(c)
    if not post_ok(F&C,T,C): 
        # c not rel. inductive; check if some subclause is (non-monotone upward)
        for k in range(1,len(c)):
            for sub in itertools.combinations(c,k):
                S=cl_set(sub)
                if post_ok(F&S,T,S): nonmono_down+=1; break
            else: continue
            break
        continue
    for k in range(1,len(b)):
        for bg in itertools.combinations(b,k):
            cg=neg(bg); Cg=cl_set(cg)
            core_ok = post_ok(F&C,T,Cg)        # F /\ c /\ T /\ bg' UNSAT (assumption core on next literals)
            if core_ok:
                tests+=1
                if not post_ok(F&Cg,T,Cg): viol+=1
                if J and not J<=Cg: init_fail+=1
            elif not post_ok(F&Cg,T,Cg): nonmono_up+=0
            # MIC-style: subclause not inductive although c is:
            if not post_ok(F&Cg,T,Cg): nonmono_up+=1
print("core-generalized clauses tested:",tests,"consecution violations:",viol)
print("cases where core-reduced clause violates initiation J|=c_g:",init_fail)
print("c rel-inductive but some subclause not:",nonmono_up>0," c not rel-inductive but a subclause is:",nonmono_down>0)

# (B) frame lemma fuzz: frames as clause sets; ops = relative clause addition, pushing, new frontier
def fs(Fcls): # state set of clause set
    return frozenset(x for x in range(N) if all(clause_sat(x,c) for c in Fcls))
bad=0; certs=0; runs=0
for it in range(3000):
    T=rand_T(random.choice([.1,.2,.3]))
    P=rand_cube(1); Pset=states(lambda x: cube_sat(x,P))   # P = single literal (not ell)
    J=frozenset(x for x in Pset if random.random()<.3)
    if not J: continue
    frames=[None, set()]  # F0=J (explicit), F1 = P (clause set {P literal as clause})
    frames[1]={P}
    def S(i): return J if i==0 else fs(frames[i])
    if not post_ok(J,T,Pset): continue
    runs+=1
    for step in range(40):
        k=len(frames)-1
        op=random.random()
        if op<.6:
            i=random.randint(1,k); c=neg(rand_cube(random.randint(1,n)))
            C=cl_set(c)
            if J<=C and post_ok(S(i-1)&C,T,C):
                for j in range(1,i+1): frames[j].add(c)
        elif op<.85:
            i=random.randint(1,k-1) if k>=2 else None
            if i is None: continue
            for c in list(frames[i]):
                C=cl_set(c)
                if S(i)<=C and post_ok(S(i),T,C): frames[i+1].add(c)
        else:
            if post_ok(S(k),T,Pset): frames.append({P})
        k=len(frames)-1
        for i in range(k):
            if not (S(i)<=S(i+1) and post_ok(S(i),T,S(i+1)) and S(i)<=Pset): bad+=1
        if not S(k)<=Pset: bad+=1
        for i in range(1,k):
            if S(i)==S(i+1):
                K=S(i); certs+=1
                if not (J<=K and post_ok(K,T,K) and K<=Pset): bad+=1
print("frame runs:",runs,"invariant/certificate violations:",bad,"equal adjacent pairs checked:",certs)
