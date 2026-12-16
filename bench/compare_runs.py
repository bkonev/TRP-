#!/usr/bin/env python3
"""Compare several run_benchmarks.py result files.

Usage:
  python3 -I bench/compare_runs.py NAME=RESULTS.csv [NAME=RESULTS.csv ...]
      [--truth TRUTH.csv] [--by family|subfamily]

For each configuration and group (family or subfamily) it prints the number
of formulas solved, split by the independent answer from TRUTH.csv (see
ground_truth.py) when given, the number solved by that configuration only,
and the total time on the formulas that every configuration solved. Any
answer that contradicts TRUTH.csv, or another configuration, is listed as a
disagreement.
"""
import argparse
import collections
import csv
import sys


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('runs', nargs='+', help='NAME=RESULTS.csv')
    ap.add_argument('--truth')
    ap.add_argument('--by', choices=['family', 'subfamily'], default='subfamily')
    args = ap.parse_args()

    runs = collections.OrderedDict()
    for spec in args.runs:
        name, _, path = spec.partition('=')
        runs[name] = {r['file']: r for r in csv.DictReader(open(path))}
    truth = {}
    if args.truth:
        truth = {r['file']: r['truth'] for r in csv.DictReader(open(args.truth))}
    names = list(runs)
    files = sorted(set.intersection(*[set(r) for r in runs.values()]))
    first = runs[names[0]]

    def group(path):
        r = first[path]
        if args.by == 'family':
            return r['family']
        return r['family'] + '/' + r['subfamily'] if r['subfamily'] else r['family']

    solved = lambda r: r['answer'] in ('SAT', 'UNSAT')

    # disagreements
    bad = []
    for p in files:
        answers = {n: runs[n][p]['answer'] for n in names if solved(runs[n][p])}
        if truth.get(p) in ('SAT', 'UNSAT'):
            answers['truth'] = truth[p]
        if len(set(answers.values())) > 1:
            bad.append((p, answers))

    groups = collections.OrderedDict()
    for p in files:
        groups.setdefault(group(p), []).append(p)
    groups['ALL'] = files

    width = max(len(g) for g in groups) + 1
    hdr = '%-*s %6s' % (width, 'group', 'n')
    for n in names:
        hdr += ' | %-10s %5s %5s %5s %8s' % (n[:10], 'SAT', 'UNSAT', 'only', 'common-s')
    print(hdr)
    print('-' * len(hdr))
    for g, ps in groups.items():
        line = '%-*s %6d' % (width, g[:width], len(ps))
        common = [p for p in ps if all(solved(runs[n][p]) for n in names)]
        for n in names:
            rs = runs[n]
            s = [p for p in ps if solved(rs[p])]
            ssat = sum(1 for p in s if rs[p]['answer'] == 'SAT')
            only = sum(1 for p in s if not any(solved(runs[m][p]) for m in names if m != n))
            t = sum(f(rs[p]['seconds']) for p in common)
            line += ' | %-10s %5d %5d %5d %8.1f' % ('', ssat, len(s) - ssat, only, t)
        print(line)
    if truth:
        print()
        print('Solved formulas by independent answer (Spot):')
        for n in names:
            c = collections.Counter(truth.get(p, '?') for p in files if solved(runs[n][p]))
            print('  %-12s %s' % (n, dict(sorted(c.items()))))
    print()
    print('Disagreements: %d' % len(bad))
    for p, a in bad[:20]:
        print('  %s %s' % (p, a))


if __name__ == '__main__':
    main()
