# Benchmarking TRP++

`run_benchmarks.py` runs TRP++ on a directory of LTL formulas and writes one
CSV row per formula. `summarize.py` prints a table per subfamily.

## Benchmarks

The standard set is the Schuppan–Darmawan collection from *Evaluating LTL
Satisfiability Solvers* (ATVA 2011): 7,446 formulas in seven families
(acacia, alaska, anzu, forobots, rozier, schuppan, trp). The archives in the
clausifier's input syntax are at

    http://www.schuppan.de/viktor/atva11/benchmarks/archives/<family>.trp.tar.bz2

Extract them into one directory, e.g. `~/atva11/benchmarks/<family>/...`.

## Running

Build TRP++ (CMake, Release) and the clausifier (`Clausifier/mine/buildb.sh`),
then:

```sh
python3 -I bench/run_benchmarks.py ~/atva11/benchmarks results.csv --timeout 60 --jobs 8
python3 -I bench/summarize.py results.csv
python3 -I bench/summarize.py results.csv --min-seconds 1   # shares over the hard formulas only
```

Each formula is translated once with `translate.bin -r -s` (the production
flags); the SNF files are cached in `results.csv.snf/` (or `--cache DIR`).
TRP++ is run with `--profile --time-limit T`, plus anything in `--trp-opts`
(e.g. `--trp-opts "-s BFS"`). `--only SUBSTRING` restricts the run to
matching paths.

Parallel jobs share memory bandwidth, so absolute times are somewhat higher
than for sequential runs; compare runs made with the same `--jobs`.

## CSV columns

| Column | Meaning |
|---|---|
| `answer` | `SAT`, `UNSAT`, `TIMEOUT` (TRP++ reached `--time-limit`), `KILLED` (no answer 30 s after the limit), `TRANSLATE_TIMEOUT`, `TRANSLATE_ERROR` or `ERROR(code)` |
| `seconds` | TRP++ run time (its own `Elapsed time`, or wall time) |
| `max_rss_mb` | peak resident memory of TRP++ |
| `resolvents`, `forward_subsumed`, `backward_subsumed` | TRP++ statistics |
| `initial_saturation_seconds` | step saturation before the first loop search |
| `loop_search_seconds` | loop search (building the loop-search clause set and the BFS iterations) |
| `loop_saturation_seconds` | step saturation after each temporal resolution step |
| `rounds` | rounds of the main loop (each tries the eventualities) |
| `loop_searches`, `successful_loop_searches` | loop searches started / that found a loop |
| `loop_iterations`, `max_loop_iterations` | BFS iterations, in total and in the longest search |
| `loop_clauses`, `max_loop_clauses` | clauses in the loops found, in total and the largest (0: the loop is the whole state space) |
| `loop_search_resolvents`, `total_resolvents` | resolvents generated inside loop search / in the whole run |
| `in_phase` | phase when the time limit struck: 0 none, 1 initial saturation, 2 loop search, 3 saturation after a loop |

The profile counters come from `trp++ --profile` (see `src/prover/profile.h`).
For a formula that hits the time limit they cover the run up to that point,
except that the resolvents of a loop search still in progress are not
counted in `loop_search_resolvents`.
