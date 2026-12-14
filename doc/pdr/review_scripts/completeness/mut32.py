import sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from explicit_check import family
for m in ['', 'no_step_concl', 'zero_length_H', 'no_state_concl', 'step_concl_no_l', 'no_aug2', 'no_aug1']:
    mut = frozenset([m]) if m else frozenset()
    c, mm, r, f = family(3, 2, mut, sample=40000, seed=1)
    print(repr(m), 'cases', c, 'mismatches', mm, 'maxrounds', r, 'example', f, flush=True)
