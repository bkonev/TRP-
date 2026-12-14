import itertools, random
def taut(c): return any((v, not b) in c for v, b in c)
def elim(N, p):
    pos = [c for c in N if (p, True) in c]; neg = [c for c in N if (p, False) in c]
    rest = [c for c in N if (p, True) not in c and (p, False) not in c]
    out = set(rest)
    for c in pos:
        for d in neg:
            r = (c - {(p, True)}) | (d - {(p, False)})
            if not taut(r): out.add(frozenset(r))
    return list(out)
def sat(N, s): return all(any(s[v] == b for v, b in c) for c in N)
rng = random.Random(0); bad = 0
for tr in range(3000):
    n = rng.randint(2, 6); m = rng.randint(0, 3)  # eliminate last m vars
    m = min(m, n)
    N = []
    for _ in range(rng.randint(0, 10)):
        c = frozenset((rng.randrange(n), rng.random() < .5) for _ in range(rng.randint(0, 3)))
        if not taut(c): N.append(c)
    E = N
    for p in range(n - m, n): E = elim(E, p)
    assert all(v < n - m for c in E for v, b in c)
    for s in itertools.product([False, True], repeat=n - m):
        ex = any(sat(N, s + t) for t in itertools.product([False, True], repeat=m))
        if ex != sat(E, s): bad += 1
print('DP projection mismatches', bad)
