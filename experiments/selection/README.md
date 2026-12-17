# Literal selection and SAT in TRP++: experiment archive

Everything needed to bring back the experiments of 15-17 December 2026 on
ordered resolution with selection, SAT-guided selection and SAT inside loop
search. This branch is an archive: it is not meant to be merged into `main`.

## Where the code is

| What | Where |
|---|---|
| `--select=none, largest, smallest, random, model` | `src/` on this branch (working, tested); added in commit `dddf027` |
| Assignments for `--select=model` | `bench/semantic_model.py`, `bench/mss_helper.cpp` |
| Selecting in only a share of the clauses (`TRP_SELP`) | `experiments/selection/patches/partial-selection.patch` |
| SAT-guided selection in loop search, the SAT "no loop" test, and the independent checker of next-false clauses | `patches/sat-guided.patch` |
| The same, with a derivation log | `patches/sat-guided-derivation-log.patch` |
| Selection stubbed out, used to measure its overhead | `patches/selection-removed-for-overhead.patch` |
| `mySelected` packed next to the id (64-byte clauses) | `patches/packed-clause.patch` |
| Saturation traces read by `scripts/trace/` | `patches/trace-v1.patch` ... `trace-v5.patch` |

Patches named `trace-*` apply to commit `dddf027`; all others apply to commit
`b6daf6f`, the parent of the first archive commit:

    git checkout -b try-again b6daf6f
    git apply experiments/selection/patches/sat-guided.patch   # take the file from this branch

Environment variables of the SAT prototype: `TRP_SATL=0..3` (0 off, 1 "no
loop" test first, 2 SAT assignment with the eventuality literal true, 3 with it
false), `TRP_CHK=1` (check every loop-search iteration), `TRP_DUMP`.

## Other contents

- `scripts/benchmarks/`: benchmark drivers and the scripts that summarise them.
  Paths in them are those of the machines they ran on and need adjusting.
- `scripts/loop_lab/`: small stand-alone model of loop search.
- `scripts/trace/`: analysis and independent replay of saturation traces.
- `scripts/prototypes/`: the scripts that generated the patches, and `minicdcl.h`.
- `results/`: raw results (gzipped CSV), `truth.csv.gz` holds the known answers.
- `research/`: the two literature reports and the notes behind them.

## Final experiment (17 December 2026) and the decision

Question: does selection help on problems that need loop search and take long?
From the 1,006 formulas that ordered resolution did not solve in 12 s, those
that timed out at 20 s and spent over half the time in loop search qualified
(552). 48 were drawn at random across six families before any long run. Each
was run for up to 3,600 s with ordered resolution and with `--select=largest`
(build `b6daf6f`, lxfarm01, 02, 04 and 05, six runs per machine).

| | All 48 | Ordered took over 600 s, or failed (27) |
|---|---|---|
| Both solved | 14 | 2 |
| Only ordered solved | 16 | 7 |
| Only `largest` solved | 0 | 0 |
| Neither solved | 18 | 18 |

No answers disagreed. Where both solved, `largest` was faster on 4 of 14, most
clearly on `schuppan/O2formula/O2formula8` (197 s against 819 s) and
`anzu/genbuf/genbuf/spec7` (1.3 s against 53 s). On the full set at 10 s it
also solved more of the alaska family (127 against 79) but 294 fewer formulas
overall. `smallest`, `random` and `model` were not part of this last run; they
had already done no better than `largest` overall, or needed an assignment
nobody knows how to choose.

Decision: remove selection from `main`. To bring it back, start from this
branch, or from commit `b6daf6f`.

Files: `results/long_runs.txt` (one line per problem), `long_runs.csv.gz` (with
loop-search profiles), `long_jobs.txt`, `long_pilot.csv.gz`; scripts `cand.py`,
`hard.py`, `pick.py`, `sumB.py` in `scripts/benchmarks/`.
