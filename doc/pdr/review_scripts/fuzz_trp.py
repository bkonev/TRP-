"""Differential fuzzing of bin/trp++ against an independent Buchi-product
satisfiability check (reviewer B's clause_ref.ground_truth).

Usage: python3 -I fuzz_trp.py TRIALS SEED [n_atoms_max]
"""
import os, sys, random, subprocess, json
REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'completeness')
sys.path.insert(0, REF)
import clause_ref as C

TRP = os.environ.get('TRP', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'bin', 'trp++'))
OUT = os.environ.get('FUZZ_OUT', os.getcwd())

def lit(l):
    v, b = l
    return f'p{v}' if b else f'not(p{v})'

def to_trp(I):
    items = []
    for c in I.init:
        if not c:
            return None
        items.append('or([' + ','.join(lit(l) for l in sorted(c)) + '])')
    for c in I.univ:
        if not c:
            return None
        items.append('always(or([' + ','.join(lit(l) for l in sorted(c)) + ']))')
    for P, Q in I.steps:
        parts = [lit((v, not b)) for v, b in sorted(P)] + [f'next({lit(l)})' for l in sorted(Q)]
        if not parts:
            return None
        items.append('always(or([' + ','.join(parts) + ']))')
    for D, g in I.events:
        parts = [lit(l) for l in sorted(D)] + [f'sometime({lit(g)})']
        items.append('always(or([' + ','.join(parts) + ']))')
    # declare all atoms so the vocabulary matches
    return 'and([\n  ' + ',\n  '.join(items) + '\n]).\n'

def run(path, opts):
    try:
        r = subprocess.run([TRP, '-q'] + opts + [path], capture_output=True, text=True, timeout=10)
    except subprocess.TimeoutExpired:
        return 'TIMEOUT'
    out = r.stdout.strip().splitlines()
    if not out:
        return 'ERR:' + r.stderr.strip()[:80]
    return out[0].strip()

def main():
    trials, seed = int(sys.argv[1]), int(sys.argv[2])
    nmax = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    rng = random.Random(seed)
    configs = {'DFS': [], 'BFS': ['-s', 'BFS'], 'FSR': ['--FSR'], 'BFS+FSR': ['-s', 'BFS', '--FSR'], 'pretest': ['--pretest']}
    if os.environ.get('FUZZ_CONFIGS'):
        # e.g. FUZZ_CONFIGS='{"largest": ["--select=largest"]}'
        configs = json.loads(os.environ['FUZZ_CONFIGS'])
    stats = {k: {'agree': 0, 'wrongSAT': 0, 'wrongUNSAT': 0, 'other': 0} for k in configs}
    truth_counts = {True: 0, False: 0}
    bad = []
    path = os.path.join(OUT, 'cur.in')
    done = 0
    while done < trials:
        n = rng.randint(2, nmax)
        I = C.rand_inst(rng, n)
        txt = to_trp(I)
        if txt is None:
            continue
        done += 1
        truth = C.ground_truth(I)
        truth_counts[truth] += 1
        with open(path, 'w') as f:
            f.write(txt)
        for name, opts in configs.items():
            res = run(path, opts)
            if res == 'Satisfiable':
                ok = truth
                key = 'agree' if ok else 'wrongSAT'
            elif res == 'Unsatisfiable':
                ok = not truth
                key = 'agree' if ok else 'wrongUNSAT'
            else:
                key = 'other'
                ok = False
            stats[name][key] += 1
            if not ok:
                fn = os.path.join(OUT, f'bad_{seed}_{done}_{name}.in')
                with open(fn, 'w') as f:
                    f.write(txt)
                bad.append({'file': fn, 'config': name, 'trp': res, 'truth': 'SAT' if truth else 'UNSAT'})
    print(json.dumps({'trials': done, 'truth': {'SAT': truth_counts[True], 'UNSAT': truth_counts[False]},
                      'stats': stats, 'bad_examples': bad[:20]}, indent=1))

if __name__ == '__main__':
    main()
