"""Show: projection-conservativity is not preserved by Native-Loop.

AP = {l, q}; universal clauses: ~l, q; eventuality G(q | F l).
Original problem is SAT (q always, l never).
DB0 = original + aug1 G(q|l|w) + aug2 G(~w | X(l|w)).
DB1 = DB0 + universal clause w  (projection-conservative: every DB0 model
      with w reset to constantly true is a DB1 model with same projection).
Native-Loop on DB1 with A = T, K = ~l (Entry/Avoid/Close checked below)
adds G(q|l) and G(~w | X l).  Then every V-state is a dead end, and Dead
derives the empty clause.
"""
import itertools
# state = (l, q, w)
states = list(itertools.product([0, 1], repeat=3))

def V(s, extra_w):
    l, q, w = s
    ok = (not l) and q and (q or l or w)
    if extra_w:
        ok = ok and w
    return ok

def T(s, t, extra_w, loopstep=False):
    if not (V(s, extra_w) and V(t, extra_w)):
        return False
    if s[2] and not (t[0] or t[2]):          # aug2
        return False
    if loopstep and s[2] and not t[0]:       # Native-Loop step ~w | X l
        return False
    return True

for extra in (False, True):
    Vs = [s for s in states if V(s, extra)]
    # certificate A = T, K = ~l
    entry = all(not t[0] for s in states for t in states if T(s, t, extra))
    avoid = all(not s[0] for s in Vs)
    close = entry  # K = ~l and successors already avoid l
    succ_after = {s: [t for t in states if T(s, t, extra, loopstep=True)] for s in Vs}
    dead = [s for s in Vs if not succ_after[s]]
    print(f"DB{'1 (with w)' if extra else '0'}: V-states={Vs} cert(Entry,Avoid,Close)={entry,avoid,close}")
    print(f"   after Native-Loop step clause, dead V-states={dead}; all dead -> UNSAT: {len(dead) == len(Vs) and len(Vs) > 0}")
