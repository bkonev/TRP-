import sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from explicit_check import family
m = sys.argv[1] if len(sys.argv) > 1 else ''
mut = frozenset([m]) if m else frozenset()
print(repr(m), family(3, 2, mut), flush=True)
