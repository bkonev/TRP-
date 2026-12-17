"""Independent brute-force check of the frame search (TRP_PDR_hybrid_proofs.tex, Section 6),
written separately from relev_bf.py.  Usage: python3 -I frames.py FIRST_SEED END_SEED
Checks (Inv), Block/Loop against the explicit region H and levels, the bound on k,
and agreement of the two stopping tests, while databases grow with frames kept.
Prints [searches that found every relevant state harmless, certificates]; any line
starting with "seed" reports a failure."""
import random, itertools, sys
# literals: (var, sign) ; state: tuple of bools
N = 4  # var0 = l (goal, positive), var1 = w
L, Wv = 0, 1
STATES = list(itertools.product([False, True], repeat=N))

def sat_lit(s, lit): return s[lit[0]] == lit[1]
def sat_clause(s, C): return any(sat_lit(s, x) for x in C)
def sat_cube(s, a): return all(sat_lit(s, x) for x in a)

def rand_clause(rng, k):
    vs = rng.sample(range(N), k)
    return frozenset((v, rng.random() < 0.5) for v in vs)

class DB:
    def __init__(s, univ, steps):
        s.univ = list(univ); s.steps = list(steps)
        s.W = [u for u in STATES if all(sat_clause(u, D) for D in s.univ)]
        s.Wset = set(s.W)
        s.post = {}
        for u in STATES:
            if u not in s.Wset: s.post[u] = []; continue
            act = [c for c in s.steps if not sat_clause(u, c[0])]
            s.post[u] = [t for t in s.W if all(sat_clause(t, c[1]) for c in act)]
        # H: gfp
        Z = set(s.W)
        while True:
            Z2 = {u for u in s.W if all((t in Z and not t[L]) for t in s.post[u])}
            if Z2 == Z: break
            Z = Z2
        s.H = Z
        s.Rel = [u for u in s.W if u[Wv] and not u[L]]

class Frames:
    def __init__(s): s.F = {}
    def al(s, i, st):
        if i == 0: return False
        return not any(sat_cube(st, a) for j, cs in s.F.items() if j >= i for a in cs)
    def ex(s, db, i): return frozenset(u for u in db.W if not s.al(i, u))
    def maxlev(s): return max([j for j in s.F if s.F[j]] + [0])

def check_inv(fr, db):
    for j, cs in fr.F.items():
        for a in cs:
            for u in db.W:
                if sat_cube(u, a):
                    for t in db.post[u]:
                        if t[L] or fr.al(j - 1, t): return False
    return True

class Search:
    def __init__(s, db, fr, rng, pushmode):
        s.db, s.fr, s.rng, s.pushmode = db, fr, rng, pushmode
    def core(s, x, i):
        db, fr = s.db, s.fr
        act = [c for c in db.steps if not sat_clause(x, c[0])]
        def unsat(M):
            for t in db.W:
                if all(sat_clause(t, c[1]) for c in M) and (t[L] or fr.al(i - 1, t)):
                    return False
            return True
        assert unsat(act)
        M = list(act); s.rng.shuffle(M)
        for c in list(M):
            M2 = [d for d in M if d is not c]
            if unsat(M2): M = M2
        a = frozenset()
        for c in M:
            a = a | frozenset((v, not b) for (v, b) in c[0])  # P = not now
        return a
    def block(s, x, i):
        db, fr = s.db, s.fr
        while True:
            if not fr.al(i, x): return 'blocked'
            cand = [t for t in db.post[x] if t[L] or fr.al(i - 1, t)]
            if not cand:
                a = s.core(x, i)
                assert sat_cube(x, a)
                fr.F.setdefault(i, []).append(a)
            else:
                t = s.rng.choice(cand)
                if t[L]: return 'reaches'
                assert i >= 2
                if s.block(t, i - 1) == 'reaches': return 'reaches'
    def pushtest(s, a, i):
        db, fr = s.db, s.fr
        pool = db.W if s.pushmode == 'W' else STATES
        for u in pool:
            if sat_cube(u, a):
                post = db.post[u] if u in db.Wset else None
                if post is None:
                    # all-states test: treat T without V_A(x): successors = W states satisfying active steps
                    act = [c for c in db.steps if not sat_clause(u, c[0])]
                    post = [t for t in db.W if all(sat_clause(t, c[1]) for c in act)]
                for t in post:
                    if t[L] or fr.al(i, t): return False
        return True
    def loop(s, x):
        db, fr = s.db, s.fr
        k = 0
        while True:
            k += 1
            if k > len(db.W) + 1: raise Exception('k bound')
            if s.block(x, k) == 'reaches': return ('reaches', k)
            for i in range(1, k + 1):
                cs = fr.F.get(i, [])
                keep = []
                for a in cs:
                    if s.pushtest(a, i): fr.F.setdefault(i + 1, []).append(a)
                    else: keep.append(a)
                fr.F[i] = keep
            assert check_inv(fr, db)
            for i in range(1, k + 1):
                sem = fr.ex(db, i) == fr.ex(db, i + 1)
                syn = not fr.F.get(i)
                if syn and not sem: raise Exception('syn but not sem')
                if sem and not syn and s.pushmode == 'W': raise Exception('sem not syn (exact W push)')
            for i in range(1, k + 1):
                if fr.ex(db, i) == fr.ex(db, i + 1):
                    for j, cs in fr.F.items():
                        if j >= i + 1:
                            for a in cs:
                                if sat_cube(x, a): return ('cert', a)
                    raise Exception('no cube with x')

def run(seed):
    rng = random.Random(seed)
    univ = [rand_clause(rng, rng.randint(1, 3)) for _ in range(rng.randint(0, 2))]
    steps = [(rand_clause(rng, rng.randint(0, 2)), (frozenset([(L, False)]) | rand_clause(rng, rng.randint(0, 1))) if rng.random() < 0.6 else rand_clause(rng, rng.randint(1, 2))) for _ in range(rng.randint(1, 6))]
    steps.append((frozenset([(Wv, False)]), frozenset([(L, True), (Wv, True)])))  # aug S
    univ.append(frozenset([(L, True), (Wv, True)] + ([(2, True)] if rng.random() < .5 else [])))  # aug U
    fr = Frames()
    pushmode = rng.choice(['W', 'all'])
    stats = [0, 0]
    for rnd in range(6):
        db = DB(univ, steps)
        if not check_inv(fr, db): raise Exception('inv broken by growth')
        S = Search(db, fr, rng, pushmode)
        cert = None
        for x in db.Rel:
            r = S.loop(x)
            if r[0] == 'reaches':
                if x in db.H: raise Exception('reaches but in H')
            else:
                a = r[1]
                if x not in db.H: raise Exception('cert but x not in H')
                if not all(u in db.H for u in db.W if sat_cube(u, a)): raise Exception('not cert')
                cert = (x, a); break
        if cert is None:
            # check relevance(1)
            stats[0] += 1
            break
        x, a = cert
        single = frozenset([(Wv, False), (L, True)] + [(v, not b) for (v, b) in a])
        assert not sat_clause(x, single)
        stats[1] += 1
        univ.append(single)
        if rng.random() < 0.5:
            steps.append((rand_clause(rng, rng.randint(0, 2)), rand_clause(rng, rng.randint(1, 2))))
        if not DB(univ, steps).W: break
    return stats

tot = [0, 0]
for seed in range(int(sys.argv[1]), int(sys.argv[2])):
    try:
        st = run(seed)
        tot[0] += st[0]; tot[1] += st[1]
    except Exception as e:
        print('seed', seed, 'ERR', e);
print(tot)
