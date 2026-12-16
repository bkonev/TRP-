#!/usr/bin/env python3
"""Independent SAT/UNSAT answers for LTL benchmarks, using Spot.

Each *.trp formula (the clausifier's input syntax) is converted to Spot
syntax and checked with `ltlfilt --satisfiable`. The result is a CSV with
one row per formula: file, truth (SAT, UNSAT, TIMEOUT or ERROR), seconds.

Usage:
  python3 -I bench/ground_truth.py BENCH_ROOT OUT.csv [--timeout S] [--jobs N]
      [--ltlfilt PATH] [--only SUBSTRING] [--resume]
  python3 -I bench/ground_truth.py --convert FILE.trp   # print the Spot formula

The conversion follows the clausifier's grammar (Clausifier/mine/foyacc.mly):
the unary operators (~, not, next, always, sometime) bind most tightly, then
&, ->, |, <->, unless, until, from tightest to loosest, all associating to
the left. The output is fully parenthesised, and every proposition is
quoted, so that names such as F or X cannot clash with Spot operators.
"""
import argparse
import concurrent.futures
import csv
import os
import re
import subprocess
import sys
import time

TOKEN = re.compile(r'\s+|;[^\n]*|<->|<=>|->|=>|[()~&|]|[A-Za-z][A-Za-z0-9_]*')
UNARY = {'~': '!', 'not': '!', 'next': 'X', 'always': 'G', 'sometime': 'F'}
# binary operators, loosest first, with their Spot spelling
BINARY_LEVELS = [
    {'until': 'U'},
    {'unless': 'W'},
    {'<->': '<->', '<=>': '<->'},
    {'|': '|'},
    {'->': '->', '=>': '->'},
    {'&': '&'},
]
KEYWORDS = set(UNARY) | {'until', 'unless', 'True', 'False',
                         'alwaysp', 'sometimep'}


def tokenize(text):
    tokens, pos = [], 0
    while pos < len(text):
        m = TOKEN.match(text, pos)
        if not m:
            raise ValueError('unexpected character %r at %d' % (text[pos], pos))
        t = m.group(0)
        pos = m.end()
        if t.isspace() or t.startswith(';'):
            continue
        tokens.append(t)
    return tokens


# binding strength of each binary operator (higher binds tighter) and its
# Spot spelling; all associate to the left
BINARY = {}
for strength, ops in enumerate(BINARY_LEVELS, 1):
    for tok, spot in ops.items():
        BINARY[tok] = (strength, spot)


def convert(text):
    """Convert one formula to Spot syntax.

    An operator-precedence (shunting-yard) parser with explicit stacks, so
    that deeply nested formulas need no recursion.
    """
    operands = []   # converted subformulas
    operators = []  # '(' , ('u', spot) for unary, ('b', strength, spot)
    expect_operand = True

    def apply_top():
        op = operators.pop()
        if op[0] == 'u':
            if not operands:
                raise ValueError('missing operand')
            operands.append('(%s %s)' % (op[1], operands.pop()))
        else:
            if len(operands) < 2:
                raise ValueError('missing operand')
            right = operands.pop()
            left = operands.pop()
            operands.append('(%s %s %s)' % (left, op[2], right))

    for tok in tokenize(text):
        if expect_operand:
            if tok in UNARY:
                operators.append(('u', UNARY[tok]))
            elif tok == '(':
                operators.append('(')
            elif tok == 'True':
                operands.append('true')
                expect_operand = False
            elif tok == 'False':
                operands.append('false')
                expect_operand = False
            elif tok in ('alwaysp', 'sometimep'):
                raise ValueError('past-time operators are not supported')
            elif tok in KEYWORDS or not re.match(r'[A-Za-z]', tok):
                raise ValueError('unexpected %r' % tok)
            else:
                operands.append('"%s"' % tok)
                expect_operand = False
        else:
            if tok in BINARY:
                strength, spot = BINARY[tok]
                # unary operators bind tighter than any binary one; binary
                # operators of the same strength associate to the left
                while operators and operators[-1] != '(' and (
                        operators[-1][0] == 'u' or operators[-1][1] >= strength):
                    apply_top()
                operators.append(('b', strength, spot))
                expect_operand = True
            elif tok == ')':
                while operators and operators[-1] != '(':
                    apply_top()
                if not operators:
                    raise ValueError('unbalanced )')
                operators.pop()
            else:
                raise ValueError('unexpected %r' % tok)
    if expect_operand:
        raise ValueError('unexpected end of formula')
    while operators:
        if operators[-1] == '(':
            raise ValueError('missing )')
        apply_top()
    if len(operands) != 1:
        raise ValueError('malformed formula')
    return operands[0]


def check(args, path):
    rel = os.path.relpath(path, args.root)
    start = time.monotonic()
    try:
        with open(path) as f:
            formula = convert(f.read())
    except ValueError as e:
        return {'file': rel, 'truth': 'ERROR', 'seconds': '0', 'note': str(e)}
    spot_file = os.path.join(args.cache, rel[:-len('.trp')] + '.ltl')
    os.makedirs(os.path.dirname(spot_file), exist_ok=True)
    with open(spot_file, 'w') as f:
        f.write(formula + '\n')
    try:
        r = subprocess.run([args.ltlfilt, '--satisfiable', '-F', spot_file],
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                           text=True, timeout=args.timeout)
    except subprocess.TimeoutExpired:
        return {'file': rel, 'truth': 'TIMEOUT', 'seconds': '%.3f' % (time.monotonic() - start), 'note': ''}
    seconds = '%.3f' % (time.monotonic() - start)
    # ltlfilt exits with 0 if it printed a formula, 1 if it printed none
    if r.returncode == 0:
        return {'file': rel, 'truth': 'SAT', 'seconds': seconds, 'note': ''}
    if r.returncode == 1:
        return {'file': rel, 'truth': 'UNSAT', 'seconds': seconds, 'note': ''}
    return {'file': rel, 'truth': 'ERROR', 'seconds': seconds,
            'note': r.stderr.strip().splitlines()[-1][:200] if r.stderr.strip() else str(r.returncode)}


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('root', nargs='?')
    ap.add_argument('out', nargs='?')
    ap.add_argument('--convert', metavar='FILE')
    ap.add_argument('--timeout', type=int, default=120)
    ap.add_argument('--jobs', type=int, default=max(1, (os.cpu_count() or 2) // 2))
    ap.add_argument('--ltlfilt', default='ltlfilt')
    ap.add_argument('--cache', default=None, help='directory for the Spot formulas (default: OUT.ltl/)')
    ap.add_argument('--only', default='')
    ap.add_argument('--resume', action='store_true',
                    help='keep the rows already in OUT.csv and check only the other formulas')
    args = ap.parse_args()
    if args.convert:
        with open(args.convert) as f:
            print(convert(f.read()))
        return
    if not args.root or not args.out:
        ap.error('BENCH_ROOT and OUT.csv are required')
    args.root = os.path.abspath(args.root)
    args.cache = os.path.abspath(args.cache or (args.out + '.ltl'))
    files = sorted(os.path.join(d, n) for d, _, ns in os.walk(args.root)
                   for n in ns if n.endswith('.trp') and args.only in os.path.join(d, n))
    resumed = 0
    if args.resume and os.path.exists(args.out):
        done_files = {r['file'] for r in csv.DictReader(open(args.out))}
        before = len(files)
        files = [p for p in files if os.path.relpath(p, args.root) not in done_files]
        resumed = before - len(files)
    print('%d formulas (%d already done), %d jobs, time limit %ds'
          % (len(files), resumed, args.jobs, args.timeout), file=sys.stderr)
    with open(args.out, 'a' if resumed else 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['file', 'truth', 'seconds', 'note'])
        if not resumed:
            w.writeheader()
        done = 0
        with concurrent.futures.ThreadPoolExecutor(args.jobs) as ex:
            for row in ex.map(lambda p: check(args, p), files):
                w.writerow(row)
                done += 1
                if done % 250 == 0:
                    f.flush()
                    print('%d/%d' % (done, len(files)), file=sys.stderr)


if __name__ == '__main__':
    main()
