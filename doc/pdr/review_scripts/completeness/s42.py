import sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from explicit_check import family
for m in ['', 'no_aug2', 'no_step_concl']:
    mut = frozenset([m]) if m else frozenset()
    print(repr(m), family(4, 2, mut, sample=8000, seed=11), flush=True)
