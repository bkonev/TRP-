"""Independent re-implementation (written by the reviewer) of the explicit-state
native saturation and a generalized-Buchi reference, plus mutation tests.

Native side: Jacobi/snapshot style (all conclusions computed on one snapshot,
then applied), as in the note's reference procedure.  One waiting bit per
*event* or per *distinct goal* (option).  Mutations allow checking whether the
enumerated families are discriminating.
"""
import itertools, sys, random

def bits(m):
    while m:
        l = m & -m
        yield l.bit_length() - 1
        m ^= l

def native(nb, graph, events, mut=frozenset(), share=True):
    # group events by goal set if share
    if share:
        groups = {}
        for d, g in events:
            groups.setdefault(g, []).append(d)
        goals = list(groups.keys())
        evs = [(gi, d) for gi, g in enumerate(goals) for d in groups[g]]
    else:
        goals = [g for d, g in events]
        evs = [(i, d) for i, (d, g) in enumerate(events)]
    k = len(goals)
    W = 1 << k
    N = nb * W
    def base(s): return s // W
    def wb(s): return s % W
    # aug1: for each event (gi,d): d & ~g -> w_gi
    allowed = 0
    for s in range(N):
        b, w = base(s), wb(s)
        ok = True
        for gi, d in evs:
            if (d >> b) & 1 and not (goals[gi] >> b) & 1 and not (w >> gi) & 1:
                ok = False
        if 'no_aug1' in mut:
            ok = True
        if ok:
            allowed |= 1 << s
    succ = [0] * N
    for s in bits(allowed):
        b, w = base(s), wb(s)
        for t in bits(allowed):
            c, v = base(t), wb(t)
            if not (graph >> (b * nb + c)) & 1:
                continue
            good = True
            if 'no_aug2' not in mut:
                for gi in range(k):
                    if (w >> gi) & 1 and not ((goals[gi] >> c) & 1) and not (v >> gi) & 1:
                        good = False
            if good:
                succ[s] |= 1 << t
    goalset = []
    for gi in range(k):
        m = 0
        for s in range(N):
            if (goals[gi] >> base(s)) & 1:
                m |= 1 << s
        goalset.append(m)
    waitset = [sum(1 << s for s in range(N) if (wb(s) >> gi) & 1) for gi in range(k)]
    rounds = 0
    while True:
        rounds += 1
        # snapshot
        dead = 0
        for s in bits(allowed):
            if succ[s] & allowed == 0:
                dead |= 1 << s
        remove = dead
        cut_edges = []  # (sourceset, forbidden targets)
        for gi in range(k):
            g = goalset[gi] & allowed
            # zero-or-more reach
            reach = g
            while True:
                new = reach
                for s in bits(allowed & ~reach):
                    if succ[s] & reach:
                        new |= 1 << s
                if new == reach:
                    break
                reach = new
            if 'zero_length_H' in mut:
                pos = reach
            else:
                pos = 0
                for s in bits(allowed):
                    if succ[s] & reach:
                        pos |= 1 << s
            H = allowed & ~pos
            for gj, d in evs:
                if gj != gi:
                    continue
                dm = sum(1 << s for s in range(N) if (d >> base(s)) & 1)
                if 'no_state_concl' in mut:
                    pass
                elif 'state_concl_no_l' in mut:
                    remove |= H & dm
                elif 'recurrence_misuse' in mut:
                    remove |= H
                else:
                    remove |= H & dm & ~goalset[gi]
            if 'no_step_concl' not in mut:
                forb = H if 'step_concl_no_l' in mut else H & ~goalset[gi]
                cut_edges.append((waitset[gi], forb))
        new_allowed = allowed & ~remove
        new_succ = list(succ)
        for src, forb in cut_edges:
            for s in bits(src & allowed):
                new_succ[s] &= ~forb
        for s in range(N):
            new_succ[s] = new_succ[s] & new_allowed if (new_allowed >> s) & 1 else 0
        if new_allowed == allowed and new_succ == succ:
            break
        allowed, succ = new_allowed, new_succ
    viable = 0
    for s in bits(allowed):
        viable |= 1 << base(s)
    return viable, rounds

def buchi(nb, graph, events):
    k = len(events)
    P = 1 << k
    N = nb * P
    adj = [[] for _ in range(N)]
    for b in range(nb):
        for p in range(P):
            for c in range(nb):
                if not (graph >> (b * nb + c)) & 1:
                    continue
                q = 0
                for i, (d, g) in enumerate(events):
                    if (((p >> i) & 1) or ((d >> c) & 1)) and not ((g >> c) & 1):
                        q |= 1 << i
                adj[b * P + p].append(c * P + q)
    # reachability matrix via closure (small)
    reach = [0] * N
    for v in range(N):
        seen = 0
        stack = list(adj[v])
        while stack:
            u = stack.pop()
            if (seen >> u) & 1:
                continue
            seen |= 1 << u
            stack.extend(adj[u])
        reach[v] = seen  # positive-length reachability
    # accepting: v on a cycle (v in reach[v]); SCC(v) = {u: u in reach[v] and v in reach[u]} plus v
    good = 0
    for v in range(N):
        if not (reach[v] >> v) & 1:
            continue
        scc = [u for u in range(N) if (reach[v] >> u) & 1 and (reach[u] >> v) & 1]
        if all(any(not ((u % P) >> i) & 1 for u in scc) for i in range(k)):
            good |= 1 << v
    viable = 0
    for b in range(nb):
        p0 = 0
        for i, (d, g) in enumerate(events):
            if (d >> b) & 1 and not (g >> b) & 1:
                p0 |= 1 << i
        v = b * P + p0
        if (good >> v) & 1 or (reach[v] & good):
            viable |= 1 << b
    return viable

def family(nb, ne, mut=frozenset(), share=True, sample=None, seed=0):
    S = 1 << nb
    choices = list(itertools.product(range(S), repeat=2))
    graphs = range(1 << (nb * nb))
    mism = 0
    cases = 0
    maxr = 0
    first = None
    it = itertools.product(graphs, itertools.product(choices, repeat=ne))
    if sample:
        rng = random.Random(seed)
        it = ((rng.randrange(1 << (nb * nb)), tuple(rng.choice(choices) for _ in range(ne))) for _ in range(sample))
    for graph, events in it:
        nv, r = native(nb, graph, events, mut, share)
        bv = buchi(nb, graph, events)
        maxr = max(maxr, r)
        for init in range(S):
            cases += 1
            if bool(init & nv) != bool(init & bv):
                mism += 1
                if first is None:
                    first = (graph, events, init, nv, bv)
    return cases, mism, maxr, first

if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'base':
        for nb, ne in [(3, 1), (2, 2)]:
            for share in (True, False):
                print(nb, ne, 'share' if share else 'separate', family(nb, ne, share=share))
    elif what == 'mut':
        muts = ['zero_length_H', 'no_state_concl', 'state_concl_no_l', 'recurrence_misuse',
                'no_step_concl', 'step_concl_no_l', 'no_aug1', 'no_aug2']
        for m in muts:
            for nb, ne in [(3, 1), (2, 2)]:
                c, mm, r, f = family(nb, ne, frozenset([m]))
                print(m, nb, ne, 'cases', c, 'mismatches', mm, 'example', f)
    elif what == 'big':
        nb, ne, n = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
        print(nb, ne, family(nb, ne, sample=n, seed=int(sys.argv[5]) if len(sys.argv) > 5 else 0))
