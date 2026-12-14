"""Randomised soundness check of the TRP++/PDR note's Section 3 calculus.

For random small SNF problems we compute, exactly, the set of augmented
states / edges / initial states occurring in the canonical expansions
(eq. canonical: w_l(t) <-> ~l(t) & F l from t) of ALL original models.
We then run random derivations using Dead, Native-Loop (with arbitrary
generalised source cubes A over AP+, including w-literals, checked
against T_V of the *current* database, which contains earlier loop
conclusions), Recurrence-Loop, and resolution, and check every derived
clause is true on all canonical states/edges/initial states.

Mutated (deliberately wrong) rules are also run to check the checker
can detect unsoundness.
"""
import random, sys, itertools

def lit_true(lit, x):
    v, pos = lit
    return bool((x >> v) & 1) == pos

def clause_true(cl, x):
    return any(lit_true(l, x) for l in cl)

def cube_true(cu, x):
    return all(lit_true(l, x) for l in cu)

class Problem:
    def __init__(self, rng, n, mode):
        self.n = n
        # goals: literals over AP
        ng = rng.choice([1, 1, 2])
        goals = []
        while len(goals) < ng:
            g = (rng.randrange(n), rng.random() < 0.5)
            if g not in goals and (g[0], not g[1]) not in goals:
                goals.append(g)
        self.goals = goals
        self.g = len(goals)
        self.N = n + self.g
        self.wvar = {goals[i]: n + i for i in range(self.g)}
        def rclause(k, nv):
            vs = rng.sample(range(nv), min(k, nv))
            return tuple(sorted((v, rng.random() < 0.5) for v in vs))
        # eventualities: (D clause over AP, goal literal)
        ne = rng.choice([1, 2, 2, 3])
        self.events = []
        for _ in range(ne):
            gl = rng.choice(goals)
            k = rng.choice([0, 1, 1, 2])
            D = rclause(k, n) if k else ()
            self.events.append((D, gl))
        self.init = [rclause(rng.choice([1, 2]), n) for _ in range(rng.choice([0, 1, 2]))]
        self.univ = [rclause(rng.choice([1, 2, 3]), n) for _ in range(rng.choice([0, 1, 2]))]
        # step clauses as two-state clauses: ~P | Q'
        self.steps = []
        for _ in range(rng.choice([1, 2, 3, 4])):
            kp = rng.choice([0, 1, 1, 2])
            P = rclause(kp, n) if kp else ()
            Q = rclause(rng.choice([1, 1, 2]), n)
            cl = tuple(sorted([(v, not s) for (v, s) in P] + [(v + self.N, s) for (v, s) in Q]))
            self.steps.append(cl)
        self.mode = mode

    # ---------- canonical expansions of all original models ----------
    def canonical_sets(self):
        n, N = self.n, self.N
        E = self.events
        goals = self.goals
        S = 1 << n
        okU = [all(clause_true(c, s) for c in self.univ) for s in range(S)]
        def step_ok(s, t):
            xy = s | (t << N)
            return all(clause_true(c, xy) for c in self.steps)
        def d_true(e, s):
            D, _ = E[e]
            return not clause_true(D, s) if D else True
        nodes = []
        idx = {}
        for s in range(S):
            if not okU[s]:
                continue
            for p in range(1 << len(E)):
                for c in range(1 << self.g):
                    idx[(s, p, c)] = len(nodes)
                    nodes.append((s, p, c))
        succ = [[] for _ in nodes]
        for i, (s, p, c) in enumerate(nodes):
            for t in range(S):
                if not okU[t] or not step_ok(s, t):
                    continue
                p2 = 0
                for e, (D, gl) in enumerate(E):
                    if (((p >> e) & 1) or d_true(e, t)) and not lit_true(gl, t):
                        p2 |= 1 << e
                # promise bits
                choices = [[]]
                ok = True
                for gi, gl in enumerate(goals):
                    cb = (c >> gi) & 1
                    lt = lit_true(gl, t)
                    if cb == 0:
                        if lt:
                            ok = False; break
                        opts = [0]
                    else:
                        opts = [0, 1] if lt else [1]
                    choices = [ch + [o] for ch in choices for o in opts]
                if not ok:
                    continue
                for ch in choices:
                    c2 = sum(b << gi for gi, b in enumerate(ch))
                    succ[i].append(idx[(t, p2, c2)])
        M = len(nodes)
        # acceptance sets
        acc = []
        for e in range(len(E)):
            acc.append(set(i for i, (s, p, c) in enumerate(nodes) if not (p >> e) & 1))
        for gi, gl in enumerate(goals):
            acc.append(set(i for i, (s, p, c) in enumerate(nodes) if not (c >> gi) & 1 or lit_true(gl, s)))
        # SCCs (iterative Tarjan)
        sys.setrecursionlimit(10000)
        index = [None] * M; low = [0] * M; onst = [False] * M; st = []; comps = []
        counter = [0]
        def strong(v):
            index[v] = low[v] = counter[0]; counter[0] += 1
            st.append(v); onst[v] = True
            for w in succ[v]:
                if index[w] is None:
                    strong(w); low[v] = min(low[v], low[w])
                elif onst[w]:
                    low[v] = min(low[v], index[w])
            if low[v] == index[v]:
                comp = []
                while True:
                    w = st.pop(); onst[w] = False; comp.append(w)
                    if w == v: break
                comps.append(comp)
        for v in range(M):
            if index[v] is None:
                strong(v)
        fair = set()
        for comp in comps:
            cs = set(comp)
            cyclic = len(comp) > 1 or comp[0] in succ[comp[0]]
            if cyclic and all(cs & a for a in acc):
                fair |= cs
        pred = [[] for _ in nodes]
        for i in range(M):
            for j in succ[i]:
                pred[j].append(i)
        stack = list(fair)
        while stack:
            v = stack.pop()
            for u in pred[v]:
                if u not in fair:
                    fair.add(u); stack.append(u)
        inits = []
        for i, (s, p, c) in enumerate(nodes):
            if not all(clause_true(cl, s) for cl in self.init):
                continue
            p0 = 0
            for e, (D, gl) in enumerate(E):
                if d_true(e, s) and not lit_true(gl, s):
                    p0 |= 1 << e
            if p == p0:
                inits.append(i)
        reach = set(i for i in inits if i in fair)
        stack = list(reach)
        while stack:
            v = stack.pop()
            for w in succ[v]:
                if w in fair and w not in reach:
                    reach.add(w); stack.append(w)
        def aug(i):
            s, p, c = nodes[i]
            x = s
            for gi, gl in enumerate(goals):
                if ((c >> gi) & 1) and not lit_true(gl, s):
                    x |= 1 << (n + gi)
            return x
        CS = set(aug(i) for i in reach)
        CE = set((aug(i), aug(j)) for i in reach for j in succ[i] if j in reach)
        CI = set(aug(i) for i in inits if i in reach)
        return CS, CE, CI


class DB:
    def __init__(self, P):
        self.P = P
        N = P.N
        self.init = list(P.init)
        self.univ = list(P.univ)
        self.steps = list(P.steps)
        for (D, gl) in P.events:
            self.univ.append(tuple(sorted(set(D) | {gl, (P.wvar[gl], True)})))
        for gl in P.goals:
            w = P.wvar[gl]
            self.steps.append(tuple(sorted([(w, False), (gl[0] + N, gl[1]), (w + N, True)])))

    def V(self, x):
        return all(clause_true(c, x) for c in self.univ)

    def T(self):
        N = self.P.N
        Vs = [self.V(x) for x in range(1 << N)]
        succ = {}
        for x in range(1 << N):
            succ[x] = []
            if not Vs[x]:
                continue
            for y in range(1 << N):
                if Vs[y] and all(clause_true(c, x | (y << N)) for c in self.steps):
                    succ[x].append(y)
        return Vs, succ


def no_reach_region(N, Vs, succ, gl):
    """K* : V-states from which no path of length >= 0 reaches an l-state."""
    reach = set(x for x in range(1 << N) if Vs[x] and lit_true(gl, x))
    changed = True
    while changed:
        changed = False
        for x in range(1 << N):
            if Vs[x] and x not in reach and any(y in reach for y in succ[x]):
                reach.add(x); changed = True
    return set(x for x in range(1 << N) if Vs[x] and x not in reach)


def run(seed, rounds=40, mutation=None):
    rng = random.Random(seed)
    P = Problem(rng, rng.choice([2, 3]), None)
    N = P.N
    CS, CE, CI = P.canonical_sets()
    db = DB(P)
    # sanity: augmentation sound
    for c in db.univ:
        assert all(clause_true(c, x) for x in CS), "aug1"
    for c in db.steps:
        assert all(clause_true(c, x | (y << N)) for (x, y) in CE), "aug2"
    stats = {"dead": 0, "native": 0, "recur": 0, "wA": 0, "unsat": 0}
    for _ in range(rounds):
        Vs, succ = db.T()
        r = rng.random()
        new_u, new_s = [], []
        # choose a source cube: random state, then drop literals randomly
        allstates = [x for x in range(1 << N) if Vs[x]]
        if not allstates:
            stats["unsat"] += 1
            if CI:
                return ("UNSOUND: V inconsistent but original SAT", seed)
            break
        if not any(all(clause_true(c, x) for c in db.init) for x in allstates):
            stats["unsat"] += 1
            if CI:
                return ("UNSOUND: I&V inconsistent but original SAT", seed)
            break
        s = rng.choice(allstates)
        lits = [(v, bool((s >> v) & 1)) for v in range(N)]
        def sat_A(A):
            return [x for x in range(1 << N) if cube_true(A, x)]
        if r < 0.25:
            # Dead with greedy generalisation
            if succ[s]:
                continue
            A = list(lits)
            rng.shuffle(A)
            for l in list(A):
                B = [m for m in A if m != l]
                if all(not succ[x] for x in sat_A(B)):
                    A = B
            new_u.append(tuple(sorted((v, not p) for (v, p) in A)))
            stats["dead"] += 1
            if any(v >= P.n for (v, p) in A): stats["wA"] += 1
        else:
            gl = rng.choice(P.goals)
            K = no_reach_region(N, Vs, succ, gl)
            if not all(y in K for y in succ[s]):
                continue
            A = list(lits)
            rng.shuffle(A)
            for l in list(A):
                if rng.random() < 0.2:
                    continue
                B = [m for m in A if m != l]
                if all(y in K for x in sat_A(B) for y in succ[x]):
                    A = B
            # independent re-check of Entry/Avoid/Close for K
            for x in sat_A(A):
                for y in succ[x]:
                    assert y in K
            for x in K:
                assert not lit_true(gl, x)
                for y in succ[x]:
                    assert y in K
            notA = [(v, not p) for (v, p) in A]
            if any(v >= P.n for (v, p) in A): stats["wA"] += 1
            w = P.wvar[gl]
            uncond = [D for (D, g2) in P.events if g2 == gl and D == ()]
            if mutation == "unguarded_recurrence":
                if any(g2 == gl for (D, g2) in P.events):
                    new_u.append(tuple(sorted(notA)))
            elif uncond and r < 0.4:
                new_u.append(tuple(sorted(notA)))
                stats["recur"] += 1
            else:
                for (D, g2) in P.events:
                    if g2 == gl:
                        new_u.append(tuple(sorted(set(D) | {gl} | set(notA))))
                if mutation == "step_without_goal":
                    new_s.append(tuple(sorted({(w, False)} | {(v + N, q) for (v, q) in notA})))
                elif mutation == "step_without_guard":
                    new_s.append(tuple(sorted({(gl[0] + N, gl[1])} | {(v + N, q) for (v, q) in notA})))
                else:
                    new_s.append(tuple(sorted({(w, False), (gl[0] + N, gl[1])} | {(v + N, q) for (v, q) in notA})))
                stats["native"] += 1
        for c in new_u:
            for x in CS:
                if not clause_true(c, x):
                    return ("UNSOUND univ", seed, c, x, P.goals, P.events)
            db.univ.append(c)
        for c in new_s:
            for (x, y) in CE:
                if not clause_true(c, x | (y << N)):
                    return ("UNSOUND step", seed, c, (x, y), P.goals, P.events)
            db.steps.append(c)
    return ("ok", stats, bool(CI))


if __name__ == "__main__":
    mutation = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != "none" else None
    trials = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    agg = {"dead": 0, "native": 0, "recur": 0, "wA": 0, "unsat": 0}
    nsat = 0
    for seed in range(trials):
        res = run(seed, mutation=mutation)
        if res[0] != "ok":
            print("FOUND", res)
            break
        for k in agg: agg[k] += res[1][k]
        nsat += res[2]
    else:
        print("no violation;", trials, "problems;", nsat, "originally SAT;", agg)
