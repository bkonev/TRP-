#!/usr/bin/env python3
"""Run TRP++ on a directory of LTL benchmarks and record the results.

Each formula (*.trp, in the clausifier's input syntax) is translated to
SNF once with `translate.bin -r -s`; the SNF is cached. TRP++ then runs on
it with --profile and --time-limit. One CSV row per formula records the
answer, run time, peak memory, the TRP++ statistics and the profile
counters.

Usage:
  python3 -I bench/run_benchmarks.py BENCH_ROOT OUT.csv
      [--translate PATH] [--trp PATH] [--timeout SECONDS] [--jobs N]
      [--cache DIR] [--trp-opts "OPTIONS"] [--only SUBSTRING] [--files LIST]

BENCH_ROOT is searched recursively for *.trp files, e.g. the extracted
Schuppan-Darmawan (ATVA 2011) archives
http://www.schuppan.de/viktor/atva11/benchmarks/archives/<family>.trp.tar.bz2
The family is the first directory below BENCH_ROOT, the subfamily the
second.
"""
import argparse
import concurrent.futures
import csv
import os
import re
import shlex
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

STAT_KEYS = {
    'Number of generated resolvents': 'resolvents',
    'Number of forward subsumed clauses': 'forward_subsumed',
    'Number of backward subsumed clauses': 'backward_subsumed',
}
PROFILE_KEYS = [
    'initial-saturation-seconds', 'loop-search-seconds',
    'loop-saturation-seconds', 'rounds', 'loop-searches',
    'successful-loop-searches', 'loop-iterations', 'max-loop-iterations',
    'loop-clauses', 'max-loop-clauses', 'loop-search-resolvents',
    'total-resolvents', 'in-phase',
]
FIELDS = (['family', 'subfamily', 'file', 'translate_seconds', 'snf_bytes',
           'model_seconds', 'model_note', 'answer', 'seconds', 'max_rss_mb']
          + sorted(set(STAT_KEYS.values()))
          + [k.replace('-', '_') for k in PROFILE_KEYS])


def run_with_rusage(argv, timeout):
    """Run argv with a timeout; return (exit code or None if killed,
    stdout, seconds, peak RSS in MB measured with wait4)."""
    start = time.monotonic()
    proc = subprocess.Popen(argv, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL)
    chunks = []
    deadline = start + timeout
    os.set_blocking(proc.stdout.fileno(), False)
    rc, rss = None, None
    while True:
        try:
            data = proc.stdout.read()
            if data:
                chunks.append(data)
        except BlockingIOError:
            pass
        pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
        if pid:
            rc = os.waitstatus_to_exitcode(status)
            # ru_maxrss is in bytes on macOS and in KiB on Linux
            scale = 1 if sys.platform == 'darwin' else 1024
            rss = usage.ru_maxrss * scale / 1048576.0
            break
        if time.monotonic() > deadline:
            proc.kill()
            os.wait4(proc.pid, 0)
            rc = None
            break
        time.sleep(0.005)
    try:
        rest = proc.stdout.read()
        if rest:
            chunks.append(rest)
    except (BlockingIOError, ValueError):
        pass
    proc.stdout.close()
    proc.returncode = rc if rc is not None else -9
    return rc, b''.join(chunks).decode(errors='replace'), \
        time.monotonic() - start, rss


def translate(args, src, snf):
    if os.path.exists(snf) and os.path.getsize(snf) > 0:
        return 0.0, None
    os.makedirs(os.path.dirname(snf), exist_ok=True)
    tmp = snf + '.tmp'
    start = time.monotonic()
    try:
        r = subprocess.run([args.translate, '-r', '-s', '-i', src, '-o', tmp],
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                           timeout=args.translate_timeout)
    except subprocess.TimeoutExpired:
        return time.monotonic() - start, 'TRANSLATE_TIMEOUT'
    seconds = time.monotonic() - start
    if r.returncode != 0 or not os.path.exists(tmp) or os.path.getsize(tmp) == 0:
        return seconds, 'TRANSLATE_ERROR'
    os.replace(tmp, snf)
    return seconds, None


def one(args, path):
    rel = os.path.relpath(path, args.root)
    parts = rel.split(os.sep)
    row = {k: '' for k in FIELDS}
    row['family'] = parts[0] if len(parts) > 1 else ''
    row['subfamily'] = parts[1] if len(parts) > 2 else ''
    row['file'] = rel
    snf = os.path.join(args.cache, rel[:-len('.trp')] + '.snf')
    tsec, err = translate(args, path, snf)
    row['translate_seconds'] = '%.3f' % tsec
    if err:
        row['answer'] = err
        return row
    row['snf_bytes'] = os.path.getsize(snf)
    model_opts = []
    if args.model_mode:
        # an assignment for --select=model (see semantic_model.py), cached
        model = snf[:-len('.snf')] + '.' + args.model_mode + '.model'
        start = time.monotonic()
        try:
            r = subprocess.run([sys.executable, '-I',
                                os.path.join(HERE, 'semantic_model.py'), snf, model,
                                '--mode', args.model_mode, '--stats'],
                               capture_output=True, text=True,
                               timeout=args.translate_timeout)
        except subprocess.TimeoutExpired:
            row['model_seconds'] = '%.3f' % (time.monotonic() - start)
            row['answer'] = 'MODEL_TIMEOUT'
            return row
        row['model_seconds'] = '%.3f' % (time.monotonic() - start)
        row['model_note'] = r.stderr.strip().splitlines()[-1] if r.stderr.strip() else ''
        if r.returncode != 0:
            row['answer'] = 'MODEL_ERROR'
            return row
        model_opts = ['--select=model', '--select-model=' + model]
    argv = ([args.trp, '--profile', '--time-limit', str(args.timeout)]
            + shlex.split(args.trp_opts) + model_opts + [snf])
    rc, out, seconds, rss = run_with_rusage(argv, args.timeout + 30)
    row['seconds'] = '%.3f' % seconds
    row['max_rss_mb'] = '' if rss is None else '%.1f' % rss
    first = out.splitlines()[0].strip() if out.strip() else ''
    if rc is None:
        row['answer'] = 'KILLED'
    elif first == 'Satisfiable':
        row['answer'] = 'SAT'
    elif first == 'Unsatisfiable':
        row['answer'] = 'UNSAT'
    elif first == 'Time limit reached' or rc == 3:
        row['answer'] = 'TIMEOUT'
    else:
        row['answer'] = 'ERROR(%s)' % rc
    m = re.search(r'Elapsed time ([0-9.]+)s', out)
    if m:
        row['seconds'] = m.group(1)
    for line in out.splitlines():
        if ':' in line:
            key, _, value = line.partition(':')
            if key in STAT_KEYS:
                row[STAT_KEYS[key]] = value.strip()
        if line.startswith('Profile: '):
            _, key, value = line.split()
            row[key.replace('-', '_')] = value
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('root')
    ap.add_argument('out')
    ap.add_argument('--translate',
                    default=os.path.join(ROOT, 'Clausifier', 'mine', 'translate.bin'))
    ap.add_argument('--trp', default=os.path.join(ROOT, 'bin', 'trp++'))
    ap.add_argument('--timeout', type=int, default=60)
    ap.add_argument('--translate-timeout', type=int, default=120)
    ap.add_argument('--jobs', type=int, default=max(1, (os.cpu_count() or 2) // 2))
    ap.add_argument('--cache', default=None,
                    help='directory for the SNF files (default: OUT.snf/)')
    ap.add_argument('--trp-opts', default='')
    ap.add_argument('--model-mode', default=None, choices=['mss', 'polarity', 'random'],
                    help='use --select=model with an assignment from semantic_model.py')
    ap.add_argument('--only', default='', help='only files whose path contains this')
    ap.add_argument('--files', default=None,
                    help='only the formulas listed in this file (paths relative to BENCH_ROOT)')
    args = ap.parse_args()
    args.root = os.path.abspath(args.root)
    args.cache = os.path.abspath(args.cache or (args.out + '.snf'))

    files = []
    for d, _, names in os.walk(args.root):
        for n in names:
            if n.endswith('.trp') and args.only in os.path.join(d, n):
                files.append(os.path.join(d, n))
    if args.files:
        wanted = {line.strip() for line in open(args.files) if line.strip()}
        files = [p for p in files if os.path.relpath(p, args.root) in wanted]
    files.sort()
    print('%d formulas, %d jobs, time limit %ds' % (len(files), args.jobs, args.timeout),
          file=sys.stderr)

    done = 0
    with open(args.out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        with concurrent.futures.ThreadPoolExecutor(args.jobs) as ex:
            for row in ex.map(lambda p: one(args, p), files):
                w.writerow(row)
                done += 1
                if done % 250 == 0:
                    f.flush()
                    print('%d/%d' % (done, len(files)), file=sys.stderr)


if __name__ == '__main__':
    main()
