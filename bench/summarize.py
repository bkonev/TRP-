#!/usr/bin/env python3
"""Summarise a CSV written by run_benchmarks.py, per subfamily.

Usage: python3 -I bench/summarize.py RESULTS.csv [--min-seconds S]

Columns:
  n            formulas
  SAT/UNSAT/TO answers (TO: time limit, killed or translation failure)
  time         total TRP++ seconds over the formulas
  loop%        share of that time spent in loop search
  sat%         share spent in step saturation (initial and after loops)
  lres%        share of resolvents generated inside loop search
  maxit        most BFS iterations of a single loop search
  maxloop      most clauses in a found loop

--min-seconds restricts the shares to formulas that took at least S
seconds (or timed out), i.e. to the hard ones.
"""
import argparse
import collections
import csv


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('csv')
    ap.add_argument('--min-seconds', type=float, default=0.0)
    args = ap.parse_args()
    rows = list(csv.DictReader(open(args.csv)))
    groups = collections.OrderedDict()
    for r in sorted(rows, key=lambda r: (r['family'], r['subfamily'])):
        groups.setdefault((r['family'], r['subfamily']), []).append(r)
    groups[('ALL', '')] = rows

    head = '%-22s %5s %5s %5s %5s %9s %6s %6s %6s %6s %7s' % (
        'subfamily', 'n', 'SAT', 'UNSAT', 'TO', 'time', 'loop%', 'sat%',
        'lres%', 'maxit', 'maxloop')
    print(head)
    print('-' * len(head))
    for (fam, sub), rs in groups.items():
        c = collections.Counter(r['answer'] for r in rs)
        to = len(rs) - c['SAT'] - c['UNSAT']
        hard = [r for r in rs
                if f(r['seconds']) >= args.min_seconds or r['answer'] not in ('SAT', 'UNSAT')]
        t = sum(f(r['seconds']) for r in hard)
        loop = sum(f(r['loop_search_seconds']) for r in hard)
        sat = sum(f(r['initial_saturation_seconds']) + f(r['loop_saturation_seconds'])
                  for r in hard)
        lres = sum(f(r['loop_search_resolvents']) for r in hard)
        tres = sum(f(r['total_resolvents']) for r in hard)
        maxit = max([int(f(r['max_loop_iterations'])) for r in rs] or [0])
        maxloop = max([int(f(r['max_loop_clauses'])) for r in rs] or [0])
        pct = lambda a, b: ('%5.1f' % (100.0 * a / b)) if b else '    -'
        name = fam if not sub else '%s/%s' % (fam, sub)
        print('%-22s %5d %5d %5d %5d %9.1f %6s %6s %6s %6d %7d' % (
            name[:22], len(rs), c['SAT'], c['UNSAT'], to,
            sum(f(r['seconds']) for r in rs), pct(loop, t), pct(sat, t),
            pct(lres, tres), maxit, maxloop))


if __name__ == '__main__':
    main()
