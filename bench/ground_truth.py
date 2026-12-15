#!/usr/bin/env python3
"""Independent SAT/UNSAT answers for LTL benchmarks, using Spot.

Each *.trp formula (the clausifier's input syntax) is converted to Spot
syntax and checked with `ltlfilt --satisfiable`. The result is a CSV with
one row per formula: file, truth (SAT, UNSAT, TIMEOUT or ERROR), seconds.

Usage:
  python3 -I bench/ground_truth.py BENCH_ROOT OUT.csv [--timeout S] [--jobs N]
      [--ltlfilt PATH] [--only SUBSTRING]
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
import threading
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


class Parser:
    def __init__(self, tokens):
        self.t = tokens
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self):
        tok = self.peek()
        if tok is None:
            raise ValueError('unexpected end of formula')
        self.i += 1
        return tok

    def formula(self):
        f = self.binary(0)
        if self.peek() is not None:
            raise ValueError('unexpected %r' % self.peek())
        return f

    def binary(self, level):
        if level == len(BINARY_LEVELS):
            return self.unary()
        ops = BINARY_LEVELS[level]
        left = self.binary(level + 1)
        while self.peek() in ops:
            op = ops[self.take()]
            right = self.binary(level + 1)
            left = '(%s %s %s)' % (left, op, right)
        return left

    def unary(self):
        tok = self.peek()
        if tok in UNARY:
            self.take()
            return '(%s %s)' % (UNARY[tok], self.unary())
        return self.primary()

    def primary(self):
        tok = self.take()
        if tok == '(':
            f = self.binary(0)
            if self.take() != ')':
                raise ValueError('missing )')
            return f
        if tok == 'True':
            return 'true'
        if tok == 'False':
            return 'false'
        if tok in ('alwaysp', 'sometimep'):
            raise ValueError('past-time operators are not supported')
        if tok in KEYWORDS or not re.match(r'[A-Za-z]', tok):
            raise ValueError('unexpected %r' % tok)
        return '"%s"' % tok


def convert(text):
    return Parser(tokenize(text)).formula()


def convert_deep(text):
    """convert() with enough stack for deeply nested formulas."""
    result = {}

    def work():
        try:
            result['f'] = convert(text)
        except Exception as e:  # reported to the caller
            result['e'] = e
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(1000000)
    threading.stack_size(512 * 1024 * 1024)
    th = threading.Thread(target=work)
    th.start()
    th.join()
    threading.stack_size(0)
    sys.setrecursionlimit(old)
    if 'e' in result:
        raise result['e']
    return result['f']


def check(args, path):
    rel = os.path.relpath(path, args.root)
    start = time.monotonic()
    try:
        with open(path) as f:
            formula = convert(f.read())
    except RecursionError:
        with open(path) as f:
            formula = convert_deep(f.read())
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
    args = ap.parse_args()
    if args.convert:
        with open(args.convert) as f:
            print(convert_deep(f.read()))
        return
    if not args.root or not args.out:
        ap.error('BENCH_ROOT and OUT.csv are required')
    args.root = os.path.abspath(args.root)
    args.cache = os.path.abspath(args.cache or (args.out + '.ltl'))
    files = sorted(os.path.join(d, n) for d, _, ns in os.walk(args.root)
                   for n in ns if n.endswith('.trp') and args.only in os.path.join(d, n))
    print('%d formulas, %d jobs, time limit %ds' % (len(files), args.jobs, args.timeout),
          file=sys.stderr)
    with open(args.out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['file', 'truth', 'seconds', 'note'])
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
