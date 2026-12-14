# Family: atoms c, a_i, b_i, f_i (i<m), l, w.  V: (~l | f_1..f_m), (~f_i|~a_i), (~f_i|~b_i), (l | w)  [aug1, D=bot]
# steps: c -> X(a_i|b_i), a_i -> X a_i, b_i -> X b_i, w -> X(l|w) [aug2]. init: c. GF l.
# Claim: K = AND_i(a_i|b_i) (m clauses) is a certificate for A=c; any cube-cover of the c-reachable region
# by cubes A_k with A_k & V within H_l needs >= 2^m cubes (so any native DNF loop has >= 2^m disjuncts).
import itertools, sys
m=int(sys.argv[1])
names=['c']+[f'a{i}' for i in range(m)]+[f'b{i}' for i in range(m)]+[f'f{i}' for i in range(m)]+['l','w']
n=len(names); I={v:k for k,v in enumerate(names)}
def g(x,v): return (x>>I[v])&1
def V(x):
    if g(x,'l') and not any(g(x,f'f{i}') for i in range(m)): return False
    for i in range(m):
        if g(x,f'f{i}') and (g(x,f'a{i}') or g(x,f'b{i}')): return False
    return bool(g(x,'l') or g(x,'w'))
W=[x for x in range(1<<n) if V(x)]; Wset=set(W)
def ok_step(x,y):
    for i in range(m):
        if g(x,'c') and not (g(y,f'a{i}') or g(y,f'b{i}')): return False
        if g(x,f'a{i}') and not g(y,f'a{i}'): return False
        if g(x,f'b{i}') and not g(y,f'b{i}'): return False
    if g(x,'w') and not (g(y,'l') or g(y,'w')): return False
    return True
succ={x:[y for y in W if ok_step(x,y)] for x in W}
# H_l : no positive path to an l-state
pred={y:[] for y in W}
for x in W:
    for y in succ[x]: pred[y].append(x)
canreach=set(); st=[]
for y in W:
    if g(y,'l'):
        for x in pred[y]:
            if x not in canreach: canreach.add(x); st.append(x)
while st:
    y=st.pop()
    for x in pred[y]:
        if x not in canreach: canreach.add(x); st.append(x)
H=Wset-canreach
K=lambda x: all(g(x,f'a{i}') or g(x,f'b{i}') for i in range(m))
src=[x for x in W if g(x,'c')]
print("m=",m," |W|=",len(W)," |H_l|=",len(H))
print("Entry(c):",all(K(y) for x in src for y in succ[x]),
      " Close:",all(K(y) for x in W if K(x) for y in succ[x]),
      " Avoid:",all(not g(x,'l') for x in W if K(x)),
      " c-states in H_l:",all(x in H for x in src), " K&V == H_l restricted to K:", set(x for x in W if K(x))<=H)
# special points: c=0, exactly one of a_i,b_i, f=0, l=0, w=1 ; all are successors of a c-state
special=[]
for ch in itertools.product([0,1],repeat=m):
    x=1<<I['w']
    for i,cb in enumerate(ch): x|=1<<I[(f'a{i}' if cb else f'b{i}')]
    special.append(x)
print("special points are V-states, successors of a c-state, in H_l:",
      all(s in Wset and s in H and any(s in succ[x] for x in src) for s in special))
# every cube (over all n vars) whose V-states lie in H_l covers at most one special point
worst=0; checked=0
for cube in itertools.product([0,1,2],repeat=n):  # 2 = absent
    cov=[s for s in special if all(cube[k]==2 or ((s>>k)&1)==cube[k] for k in range(n))]
    if len(cov)<2: continue
    # does this cube contain a V-state outside H_l?
    fixed=[(k,cube[k]) for k in range(n) if cube[k]!=2]
    free=[k for k in range(n) if cube[k]==2]
    base=sum(v<<k for k,v in fixed)
    inside=True
    for bits in range(1<<len(free)):
        x=base
        for j,k in enumerate(free):
            if (bits>>j)&1: x|=1<<k
        if x in Wset and x not in H: inside=False; break
    checked+=1
    if inside: worst=max(worst,len(cov))
print("cubes covering >=2 special points:",checked," max special points covered by an admissible cube:",worst if worst else "<=1")
