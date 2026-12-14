import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import clause_ref as C
F = frozenset
a, b, c = 0, 1, 2
L = lambda v, s=True: (v, s)
univ = [F([L(a), L(b), L(c)]), F([L(a, 0), L(b, 0)]), F([L(a, 0), L(c, 0)]), F([L(b, 0), L(c, 0)])]
steps = [(F([L(a)]), F([L(b), L(c)])), (F([L(b)]), F([L(a), L(b)])), (F([L(c)]), F([L(c)]))]
events = [(F([L(a, False)]), L(b)), (F([L(a, False)]), L(c)), (F([L(c, False)]), L(c))]
I = C.Inst(3, [F([L(a)])], univ, steps, events)
print('ground truth SAT?', C.ground_truth(I))
for mode in ['note', 'nostep', 'nostate']:
    r, it, db, g = C.reference(I, mode=mode)
    print(mode, 'SAT' if r else 'UNSAT', 'iterations', it)
