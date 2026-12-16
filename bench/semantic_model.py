#!/usr/bin/env python3
"""Compute an assignment I for trp++ --select=model from an SNF file.

Usage:
  python3 -I bench/semantic_model.py FILE.snf OUT.model
      [--mode polarity|mss] [--order largest|smallest|input]
      [--helper PATH] [--stats]

OUT.model lists the propositions true in I, one per line. With semantic
selection trp++ selects, in every clause, its largest literal that is true
in I (only next-state literals in step clauses). A clause with no such
literal ("electron") resolves on its maximal literal, and every inference
pairs an electron with a non-electron. The fewer electrons, the fewer
inferences; I satisfying every clause means no inferences at all.

Modes:
  random    a pseudo-random assignment (--seed); for testing only.
  polarity  I(p) is true iff p occurs positively more often than
            negatively (near-Horn renaming heuristic; no SAT solver).
  mss       universal clauses are hard; the soft clauses are the
            right-hand sides of the step clauses (ordered by --order), then
            the eventuality literals, then the initial clauses. A greedy
            maximal satisfiable subset is computed with mss_helper
            (CaDiCaL). If the universal clauses are unsatisfiable, the
            whole problem is unsatisfiable; this is reported and the
            polarity assignment is written instead.
"""
import argparse
import collections
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIT = re.compile(r'(next|sometime)\((.*)\)$')


def parse_lit(text):
    """Return (kind, name, sign) for one literal of an SNF clause."""
    text = text.strip()
    kind = 'now'
    m = LIT.match(text)
    if m:
        kind, text = m.group(1), m.group(2).strip()
    sign = True
    if text.startswith('not'):
        rest = text[3:].strip()
        if rest.startswith('(') and rest.endswith(')'):
            rest = rest[1:-1].strip()
        if rest and (text[3] in ' (' ):
            sign, text = False, rest
    return kind, text, sign


def parse_snf(path):
    """Clauses as (type, [(kind, name, sign)]) with type initial, universal,
    step or eventuality."""
    data = open(path).read()
    clauses = []
    for m in re.finditer(r'(always\()?or\(\[(.*?)\]\)', data, re.S):
        lits = [parse_lit(t) for t in m.group(2).split(',') if t.strip()]
        kinds = {k for k, _, _ in lits}
        if not m.group(1):
            ctype = 'initial'
        elif 'sometime' in kinds:
            ctype = 'eventuality'
        elif 'next' in kinds:
            ctype = 'step'
        else:
            ctype = 'universal'
        clauses.append((ctype, lits))
    return clauses


def true_in(I, lit):
    _, name, sign = lit
    return (name in I) == sign


def electrons(clauses, I):
    """Count input clauses with no candidate literal true in I."""
    c = collections.Counter()
    for ctype, lits in clauses:
        if ctype == 'eventuality':
            # the loop clause true => next(l) is an electron iff l is false
            ev = [l for l in lits if l[0] == 'sometime']
            if not any(true_in(I, l) for l in ev):
                c['eventuality'] += 1
            continue
        cand = [l for l in lits if ctype != 'step' or l[0] == 'next']
        if not any(true_in(I, l) for l in cand):
            c[ctype] += 1
    return c


def polarity(clauses):
    score = collections.Counter()
    for _, lits in clauses:
        for _, name, sign in lits:
            score[name] += 1 if sign else -1
    return {n for n, s in score.items() if s > 0}


def mss(clauses, order, helper):
    names = sorted({n for _, lits in clauses for _, n, _ in lits})
    var = {n: i + 1 for i, n in enumerate(names)}
    enc = lambda l: var[l[1]] if l[2] else -var[l[1]]
    lines = []
    soft_steps, soft_ev, soft_init = [], [], []
    for ctype, lits in clauses:
        if ctype == 'universal':
            lines.append('h ' + ' '.join(str(enc(l)) for l in lits) + ' 0')
        elif ctype == 'step':
            soft_steps.append([enc(l) for l in lits if l[0] == 'next'])
        elif ctype == 'eventuality':
            soft_ev.append([enc(l) for l in lits if l[0] == 'sometime'])
        else:
            soft_init.append([enc(l) for l in lits])
    if order == 'largest':
        soft_steps.sort(key=len, reverse=True)
    elif order == 'smallest':
        soft_steps.sort(key=len)
    for c in soft_steps + soft_ev + soft_init:
        lines.append('s ' + ' '.join(str(x) for x in c) + ' 0')
    r = subprocess.run([helper], input='\n'.join(lines) + '\n',
                       capture_output=True, text=True, check=True)
    out = r.stdout.split('\n')
    if out[0].startswith('UNSAT'):
        return None, 'universal clauses unsatisfiable'
    true_vars = {int(x) for x in out[1].split() if x != '0'}
    inv = {i: n for n, i in var.items()}
    return {inv[v] for v in true_vars}, out[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('snf')
    ap.add_argument('out')
    ap.add_argument('--mode', choices=['polarity', 'mss', 'random'], default='mss')
    ap.add_argument('--seed', type=int, default=0, help='seed for --mode random')
    ap.add_argument('--order', choices=['largest', 'smallest', 'input'], default='largest')
    ap.add_argument('--helper', default=os.path.join(HERE, 'mss_helper'))
    ap.add_argument('--stats', action='store_true')
    args = ap.parse_args()
    clauses = parse_snf(args.snf)
    note = ''
    if args.mode == 'polarity':
        I = polarity(clauses)
    elif args.mode == 'random':
        # an arbitrary assignment (for testing completeness)
        import random
        rng = random.Random(args.seed)
        names = sorted({n for _, lits in clauses for _, n, _ in lits})
        I = {n for n in names if rng.random() < 0.5}
    else:
        I, note = mss(clauses, args.order, args.helper)
        if I is None:
            I = polarity(clauses)
    with open(args.out, 'w') as f:
        for n in sorted(I):
            f.write(n + '\n')
    if args.stats:
        e = electrons(clauses, I)
        total = collections.Counter(t for t, _ in clauses)
        print('%s | electrons: %s | clauses: %s' % (note, dict(e), dict(total)),
              file=sys.stderr)


if __name__ == '__main__':
    main()
