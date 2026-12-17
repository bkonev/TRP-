# Property-Directed Temporal Resolution: review of the note, and an implementation plan for TRP++

Reviewed: `TRP_PDR_Technical_Note.tex` (14 Dec 2026), plus its `checks/` folder.
I did not run the bundled Python checker; it is untrusted downloaded code. I read it instead and checked it against independent reimplementations.

## How the review was done

Three independent referees read the whole note, each with a different focus:

- **A — soundness.** Sections 2–4.1: semantics, normal form, augmentation, the Dead and Native-Loop rules, the canonical expansion and Theorem 3.x (sound).
- **B — completeness and termination.** Section 7, Appendices A and B, and the companion checker.
- **C — PDR layer and proof interface.** Sections 4–6 and 8–10 and Appendix C: frames, core-to-merge, proof lifting, the worked example, the implementation routes and related work.

Each referee wrote small brute-force scripts to test conjectures. Those scripts are kept in `doc/pdr/review_scripts/` (run them with `python3 -I`). I re-ran the three key counterexamples myself and they reproduce. I also checked the note against the TRP++ code in this repository.

## 1. Verdict

**The mathematics is essentially right.** None of the three referees found a false soundness or completeness claim at the level of the core calculus. All of the following were checked by proof, and most also by exhaustive enumeration or fuzzing:

- the canonical-expansion soundness argument;
- Lemma Hcert and the model-existence theorem;
- the frame lemma;
- core-to-merge and proof lifting;
- the 2m+1 certificate checks;
- the worked example;
- the monodic induction argument.

The fuzzing behind this ran 9,000 random SNF problems with about 23,000 Native-Loop inferences, roughly 7,900 of them with w-literals in A, and found zero violations.

**Five corrections matter.** Several gaps and misstatements need fixing before the note is circulated or used as a spec:

1. **The soundness invariant is misnamed** (serious for implementation). "Conservativity under projection" is not what the proof preserves, and read literally it licenses unsound simplifications. The invariant actually maintained is: *the canonical expansion of every original model satisfies the database.*
   - Counterexample (verified): take the SAT problem with universal clauses ¬ℓ and q and eventuality G(q ∨ Fℓ). Adding the universal clause `w_ℓ` keeps it projection-conservative. But the checked certificate A = ⊤, K = ¬ℓ then yields the step clause G(¬w_ℓ ∨ Xℓ). That makes every state a dead end, so the calculus answers UNSAT on a SAT problem. (`soundness/conservative_not_inductive.py`)
   - The same rule must govern "sound simplification" (§3.1) and condition 2 of the hybrid theorem: only transformations entailed over AP⁺, or proved to preserve the canonical expansion, may touch w-variables.
2. **The finite checker (Appendix B) gives much weaker evidence than claimed.**
   - On the note's own families, deleting the step conclusions, aug1, aug2 or the state conclusions all give **0 mismatches**.
   - Two of those mutants are genuinely incomplete. For example, graph 0→1, 0→2, 1→0, 1→1, 2→2 with events G(at0→F at1) and G(at0∨at2→F at2) is UNSAT, but the calculus without step conclusions says SAT. (`completeness/cex_step.py` gives the clause-level version.)
   - The cause: with a single goal, Dead plus state cuts are already complete, and the note's families sit almost entirely in that regime.
   - The "shared waiting bit" cases are single-event instances in disguise, because the checker merges demands with equal goals before saturating.
   - Referee B ran the note's calculus exhaustively on 3 states / 2 events (16.8M cases) and found 0 mismatches. A sampled 4-state family is needed before aug2 even matters.
3. **The reference-saturation definition** (§7.1, "already entailed") must mean *propositional* entailment by V and T_V. Under temporal entailment the completeness theorem is false. (Init p, steps p→Xq and p→X¬q: then G¬p is temporally entailed, so the definition counts it as done, yet the problem is UNSAT.)
4. **The "generalization trap" paragraph (§4.2) is wrong as stated.** In standard IC3 the core is taken over the next-state literals while the full clause stays on the current side. The reduced clause then satisfies relative consecution automatically; only initiation must be rechecked.
   - Here initiation is a SAT query, because J_s is a CNF, not a cube.
   - Cheap repair: union the core with an initiation core.
5. **The outer property-directed loop is missing** (design gap; referee C).
   - Route B picks sources "from an unresolved loop-search obligation or a model of a relevant Boolean query", which is never defined. Each PDR call yields one clause ¬A_M, whereas BFS yields the whole maximal loop.
   - Without an outer loop that keeps choosing relevant sources, as FAIR and rlive do, the oracle is just a heuristic loop finder.
   - Also, SAT is only ever returned at baseline saturation, so **any gain is confined to UNSAT instances.**

**Smaller points:**

- A state over AP⁺ must be used throughout §4.1, i.e. a_s must include the w-literals. Otherwise Act(s) is undefined.
- The proof of the soundness theorem omits Recurrence-Loop, Conv and the initial-inconsistency return.
- Appendix C should say "once per (ℓ, A)", not "once per goal".
- The hybrid theorem's proof is a sketch: "progress" and "reset" need a well-founded measure.
- Subsumption deletion plus syntactic "already present" tests can loop forever. Compare Δ against an archive instead.
- Missing related work: FAIR (Bradley–Somenzi–Hassan–Zhang, FMCAD 2011) is the closest prior art, and k-liveness (Claessen–Sörensson, FMCAD 2012) should also be cited. Williams–Konev 2013 already cites both.
- The Suda "Chapter 5 / back to LS4" attribution could not be verified.

**Simplifications the referees found:**

- At saturation the Native-Loop *state* conclusions are redundant for completeness; only aug, the step conclusions and Dead are needed. They remain useful for search.
- Positive-length paths in H_ℓ matter only for generalised A, never for full-state cubes.
- PDR frames for a fixed (s, ℓ) remain valid across outer iterations, because the database only gets stronger. Reuse costs at most two SAT calls.

**What is genuinely new.**

- Native-Loop is exactly TRP++'s existing rule. The `aug S`/`aug U` and `tres S`/`tres U` clauses in `src/temporal_resolution/classicalrule.h` match Schuppan's Table 2.
- A certificate (A, K) is a Dixon loop H = A ∨ K given as a formula.
- Core-to-merge comes from Williams–Konev 2013, and IC3-based region exclusion is FAIR/rlive.
- New: seeding IC3 at the *successors* of one source, generalising that source through a core, and accepting **CNF** certificates.
- The last point gives a provable exponential separation, which the note itself does not show. Referee C's family:
  - V = (¬ℓ ∨ f₁ ∨ … ∨ f_m) ∧ ⋀ᵢ (¬fᵢ ∨ ¬aᵢ)(¬fᵢ ∨ ¬bᵢ)
  - steps c→X(aᵢ ∨ bᵢ), aᵢ→Xaᵢ, bᵢ→Xbᵢ
  - initial clause c, eventuality GFℓ
  - The m-clause certificate K = ⋀(aᵢ ∨ bᵢ) refutes it directly. Every native loop instead needs at least 2^m cubes: the 2^m special successor states each need their own cube, because any cube containing two of them contains a state that can reach ℓ.
  - Status: the cube argument is a proof sketch, checked exhaustively for m = 2, 3 (`pdr_interface/separation.py 3`). This is the strongest argument for the project and should go into the note.

## 2. Where the proposal lands in TRP++

| Note | TRP++ today |
|---|---|
| Augmentation aug1 and aug2, one w_ℓ shared per goal literal | `ClassicalRule::augment`: `aug U` = D ∨ ℓ ∨ w_ℓ and `aug S` = ¬w_ℓ ∨ X(ℓ ∨ w_ℓ); `makeLiteral` names it `w_<p>` / `w_not_<p>`. |
| Native-Loop conclusions | `ClassicalRule::generateResolvents`: for each loop clause C = ¬A it emits `tres S` ¬w_ℓ ∨ X(C ∨ ℓ) and `tres U` C ∨ ℓ ∨ D. A new loop finder only has to return a list of clauses C. |
| Loop search: greatest fixpoint, Conv disabled, antecedents carried along | `LoopList::inferenceBFS` (`src/loop_search/loopsearch.h`). Each iteration copies the clause set, adds ⊤→X(Cᵢ ∨ ℓ), and saturates in `loopSearch` mode, where `attribute.cc`'s compatibility table forbids resolving on step_now literals. Step_now literals are exactly the note's carried antecedent labels (Lemma lift). Next-variable elimination is complete, so each iteration computes the *whole* region. |
| V on the current copy of T_V | Not used in loop mode: `getForLoop` turns universal clauses into ⊤→X C only. That is sound, but loop antecedents are not simplified modulo V. |
| Pretest (goal relevance) | `search.h`: the pretest never fails, because `pretestOk` is initialised to `true` (found in the earlier code review). |
| Global state | `Adaptor::setMode` is global and static, and so are the proposition and clause-id tables. An oracle must run between saturations, never inside one. |
| SAT solver | None. Route B needs an incremental solver with assumptions, failed-assumption cores and proof output. CaDiCaL (MIT licence, IPASIR plus its native API, LRAT) fits and is compatible with GPLv2. |

So the cost that a goal-directed search would cut is clear: every BFS loop search recomputes, by full resolution saturation on a fresh copy, the entire region for one eventuality. The certificate a refutation actually needs may be small and local.

## 3. Implementation plan

Stages are ordered so that each one is useful on its own, and each has a go/no-go gate before the expensive work.

### Stage 0 — groundwork (small, in this repository)
0. **F2 (soundness of SAT answers) — done.** TRP++ used to report "nothing new" when a loop conclusion entered the active set without producing a surviving resolvent. It then answered **Satisfiable** on unsatisfiable inputs; see `doc/pdr/counterexamples/wrong_sat_{1,2}.in`, now regression tests `tests/regression_wrong_sat_{1,2}.in`.
   - `ClauseSet::saturate` now counts any clause that enters the active set as progress, and a clause deleted by backward subsumption is never re-admitted.
   - Re-admission is prevented by forward subsumption, which now detects every case backward subsumption deletes (it missed step clauses with an empty next part as subsumers in loop search). Debug builds assert this; release builds keep no archive.
   - **Still open: F1**, a semantic stopping test for BFS loop search. It is needed only for the termination proof.
   - Both are specified and proved in `doc/pdr/TRP_PDR_hybrid_proofs.tex`.
1. **Done:** the regressions and older bugs from the code review: comma `--trace`, the inner-subsumption fallback, Ctrl-C handling, the continue prompt on end of input, the order-file leak. Correcting `pretestOk` exposed that the pretest's "Satisfiable" shortcut is unsound (`doc/pdr/counterexamples/pretest_unsound.in`), so it stays disabled.
2. Add a benchmark harness: `tests/*.in` plus a standard LTL suite (e.g. Schuppan–Darmawan), translated to SNF with one fixed translator. Record SAT/UNSAT, time and memory.
3. Add profiling counters:
   - time in `LoopList::search` versus the main `saturate`;
   - BFS iterations per loop search;
   - number of loop clauses found and their width;
   - the size of each `tmpClauseSet` copy.

**Gate:** check that loop search is a large share of the time on *hard UNSAT* instances, and that loops are wide or numerous. If not, PDR will not help much, and the money is better spent on making BFS incremental.

### Stage 1 — SAT backend and snapshot export
1. Add a CMake option `TRP_WITH_SAT` with CaDiCaL as an external dependency, plus a thin `sat/` wrapper offering add-clause, solve-under-assumptions, model, failed assumptions and optional LRAT.
2. Add a `pdr/Snapshot` class built from the current `ClauseSet` between saturations. It holds:
   - V: universal clauses including `aug U`, `tres U` and learned ones;
   - step clauses (P_j, Q_j) with stable clause ids;
   - a variable map: proposition id ↦ (x var, x' var), with w-propositions included;
   - the goal literals, and for each goal its events (D_e).
3. Add a two-slice encoder for T_V = V(x) ∧ ⋀(P_j(x)→Q_j(x')) ∧ V(x'), with one selector per step clause.

### Stage 2 — certificate checker and cross-check mode (low risk, high value)
1. `checkCertificate(snapshot, ℓ, A, K)` runs the 2m+1 checks (Entry, Close, Avoid). A variant takes a loop H = ⋁Aᵢ, with K = H ∧ ¬ℓ.
2. A debug flag `--check-loops` that SAT-checks every loop BFS finds before `generateResolvents` runs. This is a free regression oracle for the existing prover.
3. Turn the referees' mutation tests into the project's test suite. Every rule must be shown necessary: drop the step conclusions, aug1, aug2, the ℓ disjunct, or the ¬w guard, and some test must catch it. Include the 3-state/2-event and sampled 4-state families.
4. Optional: log CaDiCaL's LRAT for each accepted certificate (RUP-only, so labels propagate as in Lemma lift) for independent checking.

### Stage 3 — cheap guidance experiments (Route A, optional)
1. An early closure check per BFS iteration (eq. earlyclosure). Referee C notes that this essentially coincides with BFS's own termination test, so expect little; measure it, and drop it if there is no gain.
2. Goal and source ordering only: which eventuality to search first, and reuse of the last loop for the same ℓ when its Entry check passes. This needs no change to inference or proof format.

### Stage 4 — bounded PDR loop oracle (Route B, the main prototype)

> **Update, 17 December 2026: Stage 4 now has a different design.** PDR is to become part of TRP++'s own loop search, not an external oracle. Frames over-approximate the breadth-first levels of loop search. They are built from cores of step clauses and kept from one search to the next. Sources are the states that wait for the eventuality literal ℓ and do not satisfy it. A loop found from source cube A is concluded with the single universal clause ¬w_ℓ ∨ ℓ ∨ ¬A, which implies TRP++'s present pair of conclusions.
>
> This design gives up the CNF certificates of the plan below, and with them the exponential separation, so that every conclusion stays an ordinary TRP++ loop. Section 6 of `TRP_PDR_hybrid_proofs.tex` proves it sound, complete and terminating. The brute-force check is `review_scripts/goal_directed/relev_bf.py`. The plan below is kept for reference.
1. **Local IC3** for (J_s, T_V, ¬ℓ), returning SAFE(K), UNSAFE(path) or UNKNOWN(budget):
   - frames as clause sets;
   - relative induction under assumptions;
   - an obligation queue;
   - generalisation with an initiation recheck (union with an initiation core);
   - pushing.
2. **Core to merge:** put selectors on the active Q_j, take the failed-assumption core M, and set A_M = ⋀_{j∈M} P_j. Minimise the number of *distinct predecessor literals*, and re-check Entry. Sources and A_M are over AP⁺, w-literals included.
3. **Export:** add `ClassicalRule::generateFromCertificate(ℓ, A)`. It emits `tres U` and `tres S` with C = ¬A for every event with target ℓ, once per (ℓ, A), through the normal `push_back` and saturation path. It is the same clause shape as today, so nothing downstream changes.
4. **Outer property-directed loop** (fills the note's gap), in FAIR style:
   1. Ask SAT for a source s ⊨ Init ∧ V ∧ dₑ ∧ ¬ℓ, i.e. an initial state with a pending request. Later, also ask for waiting states V ∧ w_ℓ ∧ ¬ℓ.
   2. Run local IC3 from J_s.
   3. On SAFE, export ¬A_M and re-query; the new clause excludes s.
   4. On UNSAFE, block s locally for this round and record the path as guidance.
   5. Stop on budget, or when no source remains, then hand over to the baseline.
5. **Scheduling** (the hybrid theorem's conditions):
   - in `Prover::search`, before `LoopList` for each eventuality, give the oracle a bounded budget;
   - always resume the baseline BFS;
   - keep an archive of accepted clauses, so that regeneration plus backward subsumption cannot cycle;
   - return SAT only at baseline saturation.
6. **Soundness guard rail** (correction 1): never add clauses about w-variables except through Native-Loop, Dead and resolution, and never import clauses from tools with different w semantics. Document this in `classicalrule.h`.
7. **Reuse:** keep frames per (s, ℓ) across outer iterations (valid as the database strengthens), and cache final certificates per ℓ and re-check their Entry for new sources.

**Gate:** on the UNSAT benchmarks, solved instances and time against baseline, with oracle overhead and timeouts reported separately. Use referee C's separation family as a sanity benchmark; it should show the exponential gap.

### Stage 5 — experiments
Follow the note's configuration table (Baseline → Guidance → Closure → PDR → PDR plus cores). Split results by SAT and UNSAT, and report loop-search work, oracle time, certificate size and source width. Expect no gain on SAT instances.

### Later and deprioritised
- **Route D** (PDR on TRP++'s own resolution kernel): referee C judges it unlikely to compete, because PDR issues thousands of small, mostly satisfiable, incremental queries, while resolution saturation offers no models and no incrementality. Revisit only if Stage 4 wins and the dependency on an external SAT solver becomes a problem.
- **Lasso search for SAT instances** (BMC or k-liveness style): the only goal-directed way to speed up *satisfiable* cases. It is orthogonal to this note.
- **Monodic extension (§9):** a separate research project.

## 4. Suggested edits to the note
1. Restate Theorem 3.x and the abstract with the canonical-expansion invariant. Restrict "sound simplification" and hybrid condition 2 accordingly, and add the `w_ℓ` counterexample.
2. Complete the proof of the soundness theorem for Recurrence-Loop, Conv and initial inconsistency. Define states and cubes over AP⁺ in §2.1 and §4.1.
3. Make "already entailed" in the reference-saturation definition propositional, and compare Δ against an archive.
4. Rewrite the generalization-trap paragraph: only initiation needs rechecking.
5. Specify the outer source-selection loop, and say plainly that gains are confined to UNSAT instances.
6. Add the exponential separation family (CNF certificate versus native loops).
7. Strengthen Appendix B: mutation tests, the 3-state/2-event family, a sampled 4-state family, and no "shared bit" claim. Better still, replace it with a clause-level checker that exercises generalised A.
8. Related work: add FAIR and k-liveness; verify the Suda attribution; fix Appendix C's "once per goal".
