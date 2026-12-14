"""Reviewer's clause-level implementation of the note's reference procedure
(Section 7.3) over random small propositional SNF instances, compared with an
independent explicit LTL/Buchi satisfiability check over the ORIGINAL
vocabulary.  Also checks Lemma Hcert, Section 7.4 claims (R_k, merged-loop
cover), DP projection (Appendix A), and builds the Theorem 7.3 lasso and
verifies it against the original formula.

Literals: (var, bool).  Clause: frozenset of literals.  Cube: frozenset.
Step: (cube P, clause Q) meaning G(P -> X Q).
"""
import itertools, random, sys

def sat_clause(c, s):
    return any(s[v] == b for v, b in c)

def sat_cube(a, s):
    return all(s[v] == b for v, b in a)

def taut(c):
    return any((v, not b) in c for v, b in c)

def cube_of(s):
    return frozenset((v, s[v]) for v in range(len(s)))

def neg_cube(a):
    return frozenset((v, not b) for v, b in a)

class Inst:
    def __init__(self, n, init, univ, steps, events):
        self.n, self.init, self.univ, self.steps, self.events = n, init, univ, steps, events

def rand_lit(rng, n):
    return (rng.randrange(n), rng.random() < 0.5)

def rand_clause(rng, n, lo, hi):
    k = rng.randint(lo, hi)
    c = frozenset(rand_lit(rng, n) for _ in range(k))
    return c

def rand_inst(rng, n):
    init = [rand_clause(rng, n, 1, 2) for _ in range(rng.randint(0, 2))]
    univ = [c for c in (rand_clause(rng, n, 2, 3) for _ in range(rng.randint(0, 2))) if not taut(c)]
    goals = [rand_lit(rng, n) for _ in range(rng.choice([1, 2, 2]))]
    steps = []
    for _ in range(rng.randint(2, 9)):
        P = frozenset(rand_lit(rng, n) for _ in range(0 if rng.random() < 0.1 else rng.randint(1, 2)))
        if taut(P):
            continue
        if rng.random() < 0.4:
            g = rng.choice(goals)
            Q = frozenset([(g[0], not g[1])]) | rand_clause(rng, n, 0, 1)
        else:
            Q = rand_clause(rng, n, 1, 2)
        if taut(Q) or not Q:
            continue
        steps.append((P, Q))
    ev = []
    for _ in range(rng.randint(1, 3)):
        D = rand_clause(rng, n, 0, 2)
        if taut(D):
            D = frozenset()
        ev.append((D, rng.choice(goals)))
    return Inst(n, init, univ, steps, ev)

# ---------------- ground truth (original vocabulary) -----------------
def ground_truth(I):
    n = I.n
    states = [s for s in itertools.product([False, True], repeat=n) if all(sat_clause(c, s) for c in I.univ)]
    idx = {s: i for i, s in enumerate(states)}
    def succs(s):
        out = []
        for t in states:
            if all(sat_clause(Q, t) for P, Q in I.steps if sat_cube(P, s)):
                out.append(t)
        return out
    k = len(I.events)
    def pend_next(p, t):
        q = 0
        for i, (D, l) in enumerate(I.events):
            dem = not sat_clause(D, t)
            goal = t[l[0]] == l[1]
            if ((p >> i) & 1 or dem) and not goal:
                q |= 1 << i
        return q
    nodes = [(s, p) for s in states for p in range(1 << k)]
    adj = {v: [] for v in nodes}
    for (s, p) in nodes:
        for t in succs(s):
            adj[(s, p)].append((t, pend_next(p, t)))
    reach = {}
    for v in nodes:
        seen = set(); st = list(adj[v])
        while st:
            u = st.pop()
            if u in seen: continue
            seen.add(u); st.extend(adj[u])
        reach[v] = seen
    good = set()
    for v in nodes:
        if v not in reach[v]: continue
        scc = [u for u in nodes if u in reach[v] and v in reach[u]]
        if all(any(not (u[1] >> i) & 1 for u in scc) for i in range(k)):
            good.add(v)
    for s in states:
        if not all(sat_clause(c, s) for c in I.init): continue
        p0 = 0
        for i, (D, l) in enumerate(I.events):
            if not sat_clause(D, s) and s[l[0]] != l[1]:
                p0 |= 1 << i
        v = (s, p0)
        if v in good or reach[v] & good:
            return True
    return False

def check_lasso(I, prefix, loop):
    """Check a lasso over AP^+ projected to original vars against the ORIGINAL problem."""
    n = I.n
    word = [tuple(s[:n]) for s in prefix + loop]
    L = len(word); start = len(prefix)
    nxt = lambda i: i + 1 if i + 1 < L else start
    if not all(sat_clause(c, word[0]) for c in I.init): return 'init'
    for i in range(L):
        s = word[i]
        if not all(sat_clause(c, s) for c in I.univ): return 'univ'
        t = word[nxt(i)]
        for P, Q in I.steps:
            if sat_cube(P, s) and not sat_clause(Q, t): return 'step'
    for D, l in I.events:
        for i in range(L):
            if sat_clause(D, word[i]): continue
            # F l from i: positions i.. along lasso
            j, seen, ok = i, set(), False
            while j not in seen:
                seen.add(j)
                if word[j][l[0]] == l[1]: ok = True; break
                j = nxt(j)
            if not ok: return 'event'
    return None

# ---------------- the note's reference procedure ----------------------
class DB:
    def __init__(self, I):
        self.I = I
        goals = sorted(set(l for D, l in I.events))
        self.goals = goals
        self.wvar = {l: I.n + i for i, l in enumerate(goals)}
        self.N = I.n + len(goals)
        self.init = set(I.init)
        self.univ = set(I.univ)
        self.steps = set(I.steps)
        for D, l in I.events:
            c = D | {l, (self.wvar[l], True)}
            if not taut(c): self.univ.add(frozenset(c))
        for l in goals:
            self.steps.add((frozenset([(self.wvar[l], True)]), frozenset([l, (self.wvar[l], True)])))
    def graph(self):
        W = [s for s in itertools.product([False, True], repeat=self.N) if all(sat_clause(c, s) for c in self.univ)]
        Wset = set(W)
        succ = {}
        for s in W:
            act = [Q for P, Q in self.steps if sat_cube(P, s)]
            succ[s] = [t for t in W if all(sat_clause(Q, t) for Q in act)]
        return W, succ

def H_of(W, succ, l):
    goal = {s for s in W if s[l[0]] == l[1]}
    reach = set(goal)
    changed = True
    while changed:
        changed = False
        for s in W:
            if s not in reach and any(t in reach for t in succ[s]):
                reach.add(s); changed = True
    pos = {s for s in W if any(t in reach for t in succ[s])}
    return [s for s in W if s not in pos], pos

def R_iter(W, succ, l):
    """Section 7.4: R_{k+1} = {x : exists succ x' with l(x') or R_k(x')}; return list of R_k."""
    Rs = [set()]
    while True:
        R = Rs[-1]
        Rn = {s for s in W if any(t[l[0]] == l[1] or t in R for t in succ[s])}
        Rs.append(Rn)
        if Rn == R: return Rs

def pos_paths_upto(W, succ, l, k):
    cur = {s for s in W if s[l[0]] == l[1]}  # states reachable in 0 steps to l: l-states
    # positive path length <= k: exists j in 1..k with a j-step path ending in l
    res = set(); frontier_targets = cur
    layer = cur
    for j in range(1, k + 1):
        layer = {s for s in W if any(t in layer for t in succ[s])}
        res |= layer
    return res

def reference(I, extra=None, rng=None, mode='note', checks=True):
    db = DB(I)
    it = 0
    while True:
        it += 1
        W, succ = db.graph()
        # initial consistency with V
        if not any(all(sat_clause(c, s) for c in db.init) for s in W):
            return False, it, db, None
        Delta = []
        for s in W:
            if not succ[s]:
                Delta.append(('u', neg_cube(cube_of(s))))
        Hs = {}
        for l in db.goals:
            H, pos = H_of(W, succ, l)
            Hs[l] = H
            Hset = set(H)
            K = {s for s in H if s[l[0]] != l[1]}
            if checks:
                # Lemma Hcert
                for s in H:
                    assert all(t in K for t in succ[s]), 'entry'
                for s in K:
                    assert all(t in K for t in succ[s]), 'close'
                # Section 7.4: R_k exactly positive paths <= k; complement is H
                Rs = R_iter(W, succ, l)
                for k, R in enumerate(Rs):
                    assert R == pos_paths_upto(W, succ, l, k), 'Rk'
                assert set(W) - Rs[-1] == Hset, 'Rcompl'
                # merged-loop cover: V & OR_{s in H} A_s == H, and V&B_s subset of K
                Acubes = {}
                for s in H:
                    A = frozenset().union(*[P for P, Q in db.steps if sat_cube(P, s)]) if any(sat_cube(P, s) for P, Q in db.steps) else frozenset()
                    Acubes[s] = A
                    Bsucc = [t for t in W if all(sat_clause(Q, t) for P, Q in db.steps if sat_cube(P, s))]
                    assert set(Bsucc) == set(succ[s])
                    assert all(t in K for t in Bsucc)
                cover = {u for u in W if any(sat_cube(A, u) for A in Acubes.values())}
                assert cover == Hset, ('cover', len(cover), len(Hset))
            for s in H:
                a = cube_of(s)
                if mode != 'nostate':
                    for D, ll in I.events:
                        if ll != l: continue
                        Delta.append(('u', frozenset(D | {l} | neg_cube(a))))
                if mode != 'nostep':
                    Delta.append(('s', (frozenset([(db.wvar[l], True)]), frozenset({l} | neg_cube(a)))))
        if extra is not None:
            # optional generalized Native-Loop with random cubes over AP^+ (checked certificate)
            for _ in range(extra):
                l = rng.choice(db.goals)
                A = frozenset(rng.sample([(v, rng.random() < 0.5) for v in range(db.N)], rng.randint(1, db.N)))
                H = set(Hs[l])
                K = {s for s in H if s[l[0]] != l[1]}
                srcs = [s for s in W if sat_cube(A, s)]
                if all(all(t in K for t in succ[s]) for s in srcs):
                    for D, ll in I.events:
                        if ll != l: continue
                        Delta.append(('u', frozenset(D | {l} | neg_cube(A))))
                    Delta.append(('s', (frozenset([(db.wvar[l], True)]), frozenset({l} | neg_cube(A)))))
        new = []
        for kind, c in Delta:
            if kind == 'u':
                if taut(c) or c in db.univ: continue
                new.append(('u', c))
            else:
                P, Q = c
                if taut(Q) or (P, Q) in db.steps: continue
                new.append(('s', c))
        if not new:
            return True, it, db, (W, succ)
        for kind, c in new:
            (db.univ if kind == 'u' else db.steps).add(c)

def build_lasso(I, db, W, succ):
    """Theorem 7.3 construction: from s0, visit r_l = (not w_l or l) cyclically."""
    goals = db.goals
    s0 = next(s for s in W if all(sat_clause(c, s) for c in db.init))
    def rpred(l):
        return lambda s: (not s[db.wvar[l]]) or s[l[0]] == l[1]
    def pos_path(src, pred):
        # BFS positive-length path from src to a pred-state
        from collections import deque
        par = {}
        dq = deque()
        for t in succ[src]:
            if t not in par:
                par[t] = None; dq.append(t)
        while dq:
            u = dq.popleft()
            if pred(u):
                path = [u]
                while par[path[-1]] is not None:
                    path.append(par[path[-1]])
                return path[::-1]
            for t in succ[u]:
                if t not in par:
                    par[t] = u; dq.append(t)
        return None
    seq = [s0]
    boundaries = {s0: 0}
    cur = s0
    while True:
        preds = [rpred(l) for l in goals] or [lambda s: True]
        for p in preds:
            path = pos_path(cur, p)
            assert path is not None, 'no positive path to r_l (Theorem 7.3 step fails)'
            seq.extend(path); cur = seq[-1]
        if cur in boundaries:
            i = boundaries[cur]
            return seq[:i + 1], seq[i + 1:]
        boundaries[cur] = len(seq) - 1

def main(trials, seed, extra):
    rng = random.Random(seed)
    stats = dict(sat=0, unsat=0, maxit=0, mism=0, nostate_mism=0, nostep_mism=0)
    import collections
    Wsz = collections.Counter()
    for tr in range(trials):
        n = rng.choice([2, 3, 3, 4])
        I = rand_inst(rng, n)
        gt = ground_truth(I)
        res, it, db, g = reference(I, extra=extra, rng=rng)
        stats['maxit'] = max(stats['maxit'], it)
        if res != gt:
            stats['mism'] += 1
            print('MISMATCH', tr, gt, res, vars(I)); continue
        if res:
            stats['sat'] += 1
            W, succ = g
            Wsz[len(W)] += 1
            pre, loop = build_lasso(I, db, W, succ)
            err = check_lasso(I, pre, loop)
            assert err is None, ('lasso fails', err, tr)
        else:
            stats['unsat'] += 1
        r2, _, _, _ = reference(I, mode='nostate', checks=False)
        if r2 != gt: stats['nostate_mism'] += 1
        r3, _, _, _ = reference(I, mode='nostep', checks=False)
        if r3 != gt: stats['nostep_mism'] += 1
    print(stats); print(sorted(Wsz.items()))

if __name__ == '__main__':
    main(int(sys.argv[1]), int(sys.argv[2]), None if sys.argv[3] == 'none' else int(sys.argv[3]))
