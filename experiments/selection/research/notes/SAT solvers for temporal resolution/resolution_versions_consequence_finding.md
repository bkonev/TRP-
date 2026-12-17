> **Correction (checked in the code, 15 December 2026).** This note claims that TRP++ performs now-now resolution inside loop search and recommends suppressing it. That is wrong: in loop-search mode `loopSearchCompatibilityTable` (`src/stl_tim/attribute.cc`) makes `step_now` compatible with nothing, so `resolveMaximals` never resolves on a now-literal there. TRP++ already stops at the L0_V stage. Ignore that recommendation (rank 1 in the final table). The statement that selection is not projection-complete also does not apply to selection restricted to next-state literals, which agreed with brute force in all lab checks.

# Versions of propositional resolution, judged by consequence finding / projection (not refutation)

Scope: TRP++'s loop search repeatedly saturates a propositional clause set over "now" and "next" atoms (next ≻ now) and needs the *projection* onto the now-vocabulary: a set of now-only clauses logically equivalent to ∃next.(clause set). The question is whether any known refinement or version of resolution does that better than ordered (maximal-literal) resolution.

Companion notes, not repeated here: `../Selection in temporal resolution/` (selection theory, satisfiable refinements, directional resolution as ordered resolution) and `./sat_in_saturation.md` Q4 (SAT-based projection), `./unsat_cores.md` (MUS/MCS).

Sourcing conventions:
- **[read]** verified against the full text (or extracted full text) in this session: Simon & del Val IJCAI 2001 (all tables), Bonet–Esteban–Galesi–Johannsen (abstract + §1–2 of the authors' PDF), Buresh-Oppenheim–Mitchell–Pitassi ECCC TR01-074 abstract, Previti et al. IJCAI 2015 experiments (text mirror), CoAPI (ar5iv), and TRP++'s own `src/loop_search/loopsearch.h`, `src/stl_tim/infer.cc`.
- **[meta]** seen only in an abstract, publisher record, or search snippet.
- **[bg]** background knowledge, bibliographic details not re-verified; treat page numbers as needing a check.

---

## 0. The task, stated precisely, and what TRP++ already does

### Takeaway
The headline answer: **ordered resolution is not merely adequate for this task, it *is* the known-best refinement for it.** Under the name *bucket elimination / directional resolution / kernel resolution with a vocabulary-based target language*, ordered resolution with the projected vocabulary ordered **last** is the standard complete algorithm for projection, and Tison's prime-implicate method is the same algorithm with the target language relaxed to "all clauses". Every refinement that restricts inferences *further* than ordering (negative/hyper/semantic/linear/SL/input/unit/lock/set-of-support) is either incomplete for consequence finding, or complete only for a sub-class of consequences. The realistic gains therefore come not from a different refinement, but from (a) a better atom ordering, (b) a better *representation* of the clause set (ZBDD multi-resolution), (c) **stopping earlier** (LUB instead of prime implicates), (d) replacing saturation by SAT model enumeration, and (e) simplification/inprocessing.

### Cited findings
- **Kernel resolution definition** [read]. Variables are totally ordered x₁ … xₙ. A kernel clause C is split into a *skip* s(C) and a *kernel* k(C); input clauses have k(C) = C, s(C) = ∅. Resolution is permitted only on kernel literals; the literal l resolved upon splits the resolvent into the literals smaller than l (new skip) and larger than l (new kernel); and a resolvent R is kept only if it is L_T-*acceptable*, i.e. s(R) ∈ L_T for the target language L_T (assumed closed under subsumption). — [Simon & del Val, "Efficient Consequence Finding", IJCAI 2001, pp. 359–370, §2](https://www.labri.fr/perso/lsimon/downloads/papers/simon-delval-ijcai01.pdf)
- **Bucket elimination L_T-BE and its completeness** [read]. L_T-BE processes buckets b[x₁] … b[xₙ] in order, resolving each bucket on its variable and filing resolvents by the indexing function. With standard subsumption policies (so that L_T-BE(Σ) = μ(L_T-BE(Σ))), it is complete for the target language: **L_T-BE(Σ) ∩ L_T = PI_{L_T}(Σ)**. — [Simon & del Val IJCAI 2001, §2](https://www.labri.fr/perso/lsimon/downloads/papers/simon-delval-ijcai01.pdf)
- **The two extremes are Tison and Davis–Putnam** [read]. L-BE (full language) is identical to Tison's prime-implicate method; L_□-BE (target = {□}) is identical to directional resolution, i.e. the original resolution-based Davis–Putnam satisfiability algorithm; L_□-BE(Σ) is the *directional extension* DR(Σ). — [Simon & del Val IJCAI 2001, §2](https://www.labri.fr/perso/lsimon/downloads/papers/simon-delval-ijcai01.pdf), citing [del Val, AAAI 1999] and [Dechter & Rish, KR 1994]
- **The projection case, L_V, is treated explicitly, and in two grades** [read]. Both assume *the variables of V are ordered last*.
  - **L⁰_V-BE** runs exactly as directional resolution and **stops right before the first V-variable is processed**. Its output restricted to L_V is a *L_V-LUB* of Σ: logically equivalent to PI_{L_V}(Σ) but not necessarily identical. The paper states it is "strictly cheaper than deciding satisfiability with DR under such orderings".
  - **L¹_V-BE** continues, computing the prime implicates of L⁰_V-BE(Σ) ∩ L_V with full kernel resolution over the V-buckets, giving L¹_V-BE(Σ) ∩ L_V = PI_{L_V}(Σ).
  — [Simon & del Val IJCAI 2001, §2](https://www.labri.fr/perso/lsimon/downloads/papers/simon-delval-ijcai01.pdf)
- **What TRP++ actually computes** [read, from source]. `src/stl_tim/infer.cc` resolves only on the leading (maximal) literal of each clause (`resolveMaximals`, "clauses are ordered from maximal to minimal literal"), with attributes `initial`/`universal`/`step_now`/`step_next` and *step_now always less than step_next*. `src/loop_search/loopsearch.h::inferenceBFS` (i) copies the loop clause set, (ii) adds, for every clause C currently in the loop list, a step clause with next-part C ∨ l (l the eventuality literal), (iii) saturates, (iv) extracts **all clauses with empty step_next part** (`next_false_as_universal_begin/end`), (v) terminates when the new list `subsumesOrEqual` the old one, else repeats.

### Inferences
- TRP++'s loop search is **L_V-BE with V = the now-vocabulary**, run inside a fixpoint iteration, with the *subsumption-minimal* extraction done by the prover's forward/backward subsumption. This is exactly the algorithm the consequence-finding literature converges on; TRP++ was not using a second-best method.
- But TRP++ is nearer **L¹_V-BE than L⁰_V-BE**. Once a clause's next part is empty, its maximal literal is a `step_now` literal, so the ordered restriction permits resolution *between two now-only clauses*. Those inferences are precisely the "extra" Tison-style work over the V-buckets that L⁰_V-BE skips. They are **logically redundant for the loop**: the new step clauses built in step (ii) are ⇒ ○(C ∨ l) for each C in the list, and ⋀_C ○(C ∨ l) ≡ ○((⋀_C C) ∨ l), so only the *conjunction* of the list matters up to equivalence. Any L_V-LUB gives the same loop (this matches Hustadt–Konev–Schmidt's observation that the refined rules do not change the loops found).
- Therefore: **suppressing now–now resolution inside loop search (stopping at L⁰_V-BE) is sound for the loop found and strictly cheaper.** The cost is that the fixpoint test in step (v) is `subsumesOrEqual`, which is syntactic: two equivalent but non-prime lists may fail it and cause extra iterations, or (worse) a weaker-looking list may not be detected as a fixpoint. The fix is an entailment test (one SAT call per candidate clause, or a single "is H_{i+1} ⊨ H_i and conversely" check), i.e. exactly the global-subsumption machinery discussed in `sat_in_saturation.md` Q5. **This is the single most concrete, lowest-risk experiment suggested by this survey.**
- Equally: the 2001 paper's own experiments warn that projecting is not always cheaper than full prime implicates. On every `adder-n` instance, `zres-tison` (full PI) beat L¹_V-BE on the circuit's I ∪ O vocabulary, and the authors call this "clearly counter-intuitive", noting an earlier observation that computing DR on a *subset* of variables can be harder than on the whole set [read]. So "project less" is not a universal win; it has to be measured.

### Gaps
- No source states the model-construction condition under which an *ordered saturation with selection* still yields a complete projection (see §1, negative/selection entry). The argument given there is mine.
- I did not check whether `getForLoop` already re-uses a previously saturated base set across loop-search iterations in a way that would interact with suppressing now–now inferences.

---

## 1. Classical refinements, judged by projection-completeness

### Takeaway
Only three of the classical refinements are complete for consequence finding in the sense TRP++ needs: unrestricted resolution (Lee), ordered/A-ordered resolution with the projected vocabulary last (= bucket elimination = Tison restricted to a target language), and linear resolution *with merging and subsumption* (Minicozzi & Reiter) — the last of which is not a saturation procedure and has no subsumption-based fixpoint story. Semantic resolution (hence hyperresolution, P1/N1) is complete only for consequences **false in the chosen interpretation I**. C-ordered linear resolution, SL/SLD, input, unit and connection-style refinements are incomplete for consequence finding; Inoue's Skip rule exists precisely to repair this.

### Cited findings
- **Lee's theorem (unrestricted resolution)** [meta]. Lee defined consequence finding as: for every logical consequence D of Σ, the procedure derives some clause C that *subsumes* D. Lee's 1967 completeness theorem was proved for the original (unrestricted) resolution principle. — [search summary of Inoue, "Consequence-Finding Based on Ordered Linear Resolution", IJCAI 1991](https://ijcai.org/proceedings/1991/24)
- **Semantic resolution** [meta]. J. R. Slagle, C.-L. Chang, R. C. T. Lee, "Completeness Theorems for Semantic Resolution in Consequence-Finding", IJCAI 1969, pp. 281–286. Given an interpretation I, any prime (non-trivial) consequence **which is false in I** can be derived by I-(semantic) resolution. — [IJCAI 1969 proceedings entry](https://ijcai.org/proceedings/1969/27) (abstract/metadata page only)
- **Linear strategies** [meta]. E. Minicozzi, R. Reiter, "A note on linear resolution strategies in consequence-finding", *Artificial Intelligence* 3 (1972), pp. 175–180 (also UBC TR-72-01, 1972). Linear resolution **with merging and subsumption is complete** for consequence finding; linear resolution with merging **and C-ordering is incomplete**. — [search summary; UBC TR-72-01 is a scanned PDF I could not extract](https://www.cs.ubc.ca/sites/default/files/tr/1972/TR-72-01.pdf)
- **Why C-ordered linear is used anyway** [meta]. "Since linear resolution with clause ordering is incomplete for consequence-finding, it has been used mainly for proof-finding." — [Inoue, IJCAI 1991](https://ijcai.org/proceedings/1991/24)
- **Directional resolution / bucket elimination = ordered resolution**, with |E_o(φ)| ≤ n·3^(w*+1) and time O(n·9^(w*)) in the induced width of the ordering — already covered in `sat_for_heuristics.md` Q3 and `../Selection in temporal resolution/satisfiable_refinements.md` §4; not repeated. [bg/read there]
- **Set of support is unsafe in combination with ordering**: KSP's counterexample (Δ = {p∨q, p∨¬q, ¬p∨q, ¬p∨¬q} with p ≻ q reported satisfiable) is recorded in `../Selection in temporal resolution/satisfiable_refinements.md` §1. [read there]

### Inferences
- **Hyperresolution / P1 / N1 / semantic resolution are the wrong family for projection.** By Slagle–Chang–Lee, semantic resolution with interpretation I derives only the prime consequences false in I. For TRP++ the needed now-clauses are arbitrary (both polarities), so a single I cannot deliver all of them. The known cure is to run the dual as well, or to choose I as the all-false interpretation and accept only positive consequences — neither is what loop search needs.
- **Why negative-literal selection makes loop search several times more expensive — a structural explanation, not just constant factors.** Two mechanisms, both consistent with the measured slowdown:
  1. *Bucket discipline.* Selecting a negative literal ¬p in a clause whose maximal atom is q ≻ p forces an inference "out of order", re-opening an already-eliminated variable and voiding the induced-width bound (this argument is already in `sat_for_heuristics.md` Q3).
  2. *Projection completeness.* For ordered resolution **without** selection and with every next atom above every now atom, the standard Bachmair–Ganzinger model construction extends any model of the now-only part of a saturated set N to a model of all of N, because every clause containing a next literal has that literal maximal and is productive. If selection may pick a *now* literal in a clause that still contains next literals, that clause is no longer productive on a next atom and the extension argument breaks — so the now-restriction of the saturation need no longer be equivalent to the projection. The HKS calculus already forbids selection on the left-hand (now) literals of step clauses, which is exactly what keeps the projection complete; selection confined to next literals is safe but prunes only the inferences that the ordering was going to make anyway, and it loses the "one bucket at a time" elimination order. (My argument; see Gaps.)
- Lock resolution (Boyer 1971), input, unit, SL/SLD, tree-like, regular and connection-style refinements: all are refutation-oriented and either incomplete for consequence finding or (regular/tree) orthogonal restrictions on proof shape that give nothing for saturation. No source in this session reports a consequence-finding completeness result for any of them.

### Gaps
- Minicozzi & Reiter's exact theorem statements and counterexamples: the UBC scan could not be OCR'd here, and the journal version was not fetched.
- No source was found that proves or refutes "projection completeness of ordered resolution **with** selection on next literals only". The model-construction argument above is an inference.
- Lock resolution: nothing found about consequence finding.

---

## 2. Consequence-finding resolution proper

### Takeaway
The line Tison (1967) → Kean & Tsiknis (1990) → Inoue SOL (1992) → del Val kernel/SFK (1999) → Simon & del Val ZBDD (2001) is *all* ordered resolution with a target-language filter; the differences are the filter, the data structure, and incrementality. The 2001 experiments are the only large-scale numbers and they say: a ZBDD representation of the clause set, not a different refinement, is what moves the frontier (up to 10⁷¹ prime implicates handled), while an explicit trie implementation stays faster whenever the clause sets involved stay in the thousands.

### Cited findings
- **Tison 1967** [meta, bibliographic detail read from the IJCAI 2001 reference list]. P. Tison, "Generalized consensus theory and application to the minimization of boolean circuits", *IEEE Transactions on Computers* EC-16 (1967), pp. 446–456. = L-BE, i.e. ordered resolution with all variables processed in a fixed order and no target restriction.
- **Kean & Tsiknis 1990 (IPIA)** [meta, bibliographic detail read from the IJCAI 2001 reference list]. A. Kean, G. Tsiknis, "An incremental method for generating prime implicants/implicates", *Journal of Symbolic Computation* 9 (1990), pp. 185–206. Incremental: given PI(Σ) and a new clause, compute PI(Σ ∪ {C}). (Also: Kean & Tsiknis, "Clause management systems", *Computational Intelligence* 9 (1993), pp. 11–40.)
- **Inoue 1992 (SOL)** [meta]. K. Inoue, "Linear resolution for consequence finding", *Artificial Intelligence* 56(2–3), 1992, pp. 301–353. Generalizes consequence finding to *characteristic clauses* (consequences belonging to a *production field*); extends Model Elimination with a **Skip** rule to SOL-resolution, complete for finding characteristic clauses. The Skip operation shields selected literals from the resolution cut, which is what repairs the incompleteness of C-ordered linear resolution. Precursor: Inoue, "Consequence-Finding Based on Ordered Linear Resolution", IJCAI 1991. — [unpaywall record](https://unpaywall.org/10.1016%2F0004-3702%2892%2990030-2); [IJCAI 1991](https://ijcai.org/proceedings/1991/24)
- **del Val 1999 (SFK / kernel resolution)** [meta]. A. del Val, "A new method for consequence finding and compilation in restricted languages", AAAI 1999, pp. 259–264. SFK = *skip-filtered kernel* resolution. In its most restrictive form it coincides with directional resolution; in its most general form with Tison's prime-implicate algorithm. Claimed advantages: more flexible search, first-order completeness, wider inferential range. Applications: abduction, LUB approximation, incremental and lazy knowledge compilation, polynomial-size approximations (all implicates shorter than a constant). — [AAAI listing / mlanthology abstract](https://mlanthology.org/aaai/1999/delval1999aaai-new/). The AAAI-99 PDF at cdn.aaai.org is a **scanned image**; I could not read its theorems.
- **Companion complexity papers** [meta, bibliographic detail read from the IJCAI 2001 reference list]: del Val, "The complexity of restricted consequence finding and abduction", AAAI 2000, pp. 337–342; del Val, "Tractable classes for directional resolution", AAAI 2000, pp. 343–348.
- **Marquis survey** [meta]. P. Marquis, "Consequence finding algorithms", in D. Gabbay, Ph. Smets (eds.), *Handbook of Defeasible Reasoning and Uncertainty Management Systems*, vol. 5 (*Algorithms for Uncertainty and Defeasible Reasoning*, eds. Kohlas & Moral), Kluwer, pp. 41–145. The IJCAI 2001 reference list dates it 1999; the publisher record dates the volume 31 December 2000. Its conclusion — quoted by Simon & del Val — is that consequence-finding approaches are of limited computational scope and that there is little hope of significantly better algorithms; the 2001 paper is explicitly a rebuttal. — [Springer chapter record](https://rd.springer.com/chapter/10.1007/978-94-017-1737-3_1)
- **ZRes / multi-resolution** [read for the definition and the citations; the ZRes papers themselves not read]. Multiresolution: for ∆⁺, ∆⁻ not containing xᵢ, (xᵢ ∨ ⋀∆⁺) ∧ (¬xᵢ ∨ ⋀∆⁻) ⇒ ⋀Rᵢ where Rᵢ is the distribution of ∆⁺ over ∆⁻. Computed at the *set* level on ZBDDs by a `clause-distribution` operator, its cost can be independent of the number of classical resolution steps. ZRes also has subsumption-free union and set-difference; all three operators delete subsumed and tautologous clauses during the bottom-up ZBDD construction. Focusing is implemented by keeping two ZBDDs, **live** and **dead**: a clause dies when it can no longer be resolved under the L_T restriction (for L_□ after one of its variables is processed, for L_K after K+1 of them). — [Simon & del Val IJCAI 2001, §4](https://www.labri.fr/perso/lsimon/downloads/papers/simon-delval-ijcai01.pdf)
  - **Bibliographic conflict, unresolved** [meta]: Springer gives Chatalic & Simon, "ZRes: The Old Davis–Putnam Procedure Meets ZBDD", CADE-17, LNCS 1831, **pp. 449–454**, DOI 10.1007/10721959_35, and researchr gives "Multi-resolution on compressed sets of clauses", ICTAI 2000, **pp. 2–10**. The IJCAI 2001 reference list has the two page ranges **swapped**. Journal version: Ph. Chatalic, L. Simon, "Multiresolution for SAT checking", *Int. J. on AI Tools* 10(4), 2001, pp. 451–481 (publisher page returned HTTP 403).
  - Secondary report [meta]: Chatalic & Simon showed that pigeonhole instances PHP(n+1,n) can be solved in polynomial time with compressed clause sets. — [Revisiting Decision Diagrams for SAT, arXiv 1805.03496](https://arxiv.org/pdf/1805.03496)

### Numbers — Simon & del Val, IJCAI 2001 [read]
Setup: Pentium-II 400 MHz (DIMACS machine scale: 305 % time saving), **1000 s timeout**, **dynamic min-diversity** variable ordering (choose the variable minimising the product of its positive and negative occurrence counts, i.e. minimising immediate resolvents). More than 60 CPU-days, >10 000 structured runs and about as many random runs. `picomp`/`drcomp` are trie-based (explicit clauses, pairwise resolution); `zres-*` are ZBDD-based. "–" = timeout/failure.

**Table 1, full prime implicates (Tison = L-BE), seconds:**

| Benchmark | #PIs | picomp (trie) | zres-tison (ZBDD) |
|---|---|---|---|
| adder-10 | 826 457 | 171 | **1.07** |
| adder-50 | 1.0e+25 | – | 172 |
| adder-100 | 7.2e+48 | – | 381 |
| chandra-100 | 9.2e+15 | – | 12.23 |
| chandra-400 | 2.8e+63 | – | 318 |
| m6k6 | 823 585 | 1.18 | 0.36 |
| m30k25 | 1.9e+37 | – | 256 |
| n-queens-5 | 3 845 | **1.72** | 4.26 |
| pigeons-5-5 | 7 710 | **12.4** | 49.6 |
| pigeons-6-5 | 17 085 | **93.5** | 356 |
| pipes-simple-08 | 71 900 | 390 | **38.9** |
| pipes-syn-10 | 30 848 | 35.2 | **2.69** |
| serial-adder-10-4 | 8.4e+7 | – | 4.33 |
| type1-800 | 319 600 | **16.4** | 219 |
| type5-150 | 3.7e+71 | – | 330 |

Authors' reading [read]: `zres-tison` is **relatively independent of the number of PIs** (easy instances with 10⁷¹ PIs; hard instances with few PIs — n-queens and satisfiable pigeonhole); `picomp` stays faster when each multiresolution step distributes fewer than about a thousand clauses.

**Table 3, directional resolution (L_□-BE), seconds — the ordering heuristic dominates the representation:**

| Benchmark | #KB | zres, input order | drcomp, input order | zres, min-div. | drcomp, min-div. |
|---|---|---|---|---|---|
| adder-400 | 7 192 | 482 | 1.36 | 310 | **1.23** |
| chandra-400 | 1.3e+36 | 132 | – | 28.2 | **0.02** |
| m30k25 | 8.76e+37 | 292 | – | 79.1 | **0.05** |
| par8-2-c | 15 001 | 332 | – | 1.24 | **0.04** |
| pret150-25 | 1.75e+15 | 8.69 | – | **4.83** | 20.8 |
| ssa0432-003 | 2.01e+9 | 407 | – | 45.2 | **0.01** |

Authors' reading [read]: "good heuristics have a major effect"; with input ordering the KB grows so much that only ZBDDs cope, but min-diversity "seems to invert the picture", keeping clause sets to tens of thousands, where the trie wins and ZBDDs carry significant overhead.

**Table 4, projection onto a vocabulary (abduction on circuits), ZBDD, L⁰_V vs L¹_V:**

| Benchmark | L⁰_V time | #L_V-LUB | L¹_V time | #PI_{L_V} |
|---|---|---|---|---|
| adder-10 | 0.78 | 18 184 | 3.6 | 354 172 |
| adder-20 | 3.51 | 1.88e+7 | 36.51 | 2.09e+10 |
| adder-25 | 5.88 | 6.03e+8 | – | – |
| adder-100 | 423.51 | 2.28e+32 | – | – |
| mult-128 | 2.25 | 1 307 | 585.99 | 39 398 |
| bnp-7-50-1 | 6.12 | 193 605 | 6.39 | 193 605 |
| bnp-10-50-4 | 671.61 | 1.76e+19 | – | – |

So the LUB (L⁰_V) is 3–260× cheaper than the full prime L_V-implicates on these, and solves instances L¹_V cannot. **Directly relevant to the §0 inference.**

**Table 2, bounded-length compilation (L_K-BE, "kbound") vs Tison** [read]: cell (i,j) = % of benchmarks solved faster by i than j, with median CPU gain in parentheses. `zres-tison` is faster than kbound(3) in 53 % of cases (median gain 2.88) and faster than kbound(5)/(6) in 58 % (2.88); kbound(3) is faster than `zres-tison` in **31 %** of cases with **median CPU gain 3.70**. Authors: Tison remains the fastest in most cases with a median CPU gain of about 285 %, but "when zres-tison fails, kbound remains an available solution"; kbound(5) and kbound(6) perform similarly while (6) computes a much more interesting base.

**Table 9, random 3-CNF** (AMD Athlon 1 GHz; 1000 formulae, ratio 4, 30 variables, 120 clauses, 80 % satisfiable; satisfiable ones have mean 494 PIs, median 65, max 20 000):

| Program | Mean | Median | Std | 50 % interval | Unsolved (max time) |
|---|---|---|---|---|---|
| zres-tison | 8.15 | 3.43 | 14.03 | 1.32–8.95 | 0 (232 s) |
| picomp | 32.79 | 9.79 | 64.61 | 2.72–27.78 | **42** |
| zres-kbound 3 | 3.78 | 2.67 | 3.61 | 1.57–4.71 | 0 (34.3 s) |
| zres-kbound 4 | 7.48 | 3.93 | 10.28 | 1.83–8.66 | 0 (152 s) |
| zres-kbound 5 | 8.86 | 3.97 | 14.52 | 1.81–9.61 | 0 (218 s) |

Compression on random instances [read]: per-run maximum clause count median 4 890 (mean 5 913, max 30 147) vs maximum ZBDD node count median 3 393 (mean 3 918, max 19 231) — **under one node per clause**, although most clauses are longer than 4.

Other families [read]: Aralia fault-tree benchmarks solved directly by L_V-BE (e.g. `edf9206` 669.3 s for 7.15e+9 prime L_V-implicates) — "the first time that such direct CF approach succeeds"; ISCAS model-based diagnosis: of 40 instances, 3 too hard for L⁰_V-BE and 14 failed on the implicant phase; the trie implementation **failed on all circuit abduction benchmarks except adder-5**.

### Inferences
- The one refinement-level knob that mattered in these experiments is the **target language**, i.e. how early a clause is declared dead. That is the same knob as TRP++'s "stop at the now-bucket".
- ZBDD multi-resolution is a *representation* change, orthogonal to the refinement; it wins exactly when the intermediate clause sets are huge and highly redundant, and loses (Tables 3 and 1: type1-800, n-queens, pigeons) when they stay in the thousands. TRP++'s loop-search clause sets are generally small, so a naive ZBDD port would likely lose; the case for it is the blow-up families (`rozier`, `trp`, `alaska`) where saturation explodes.
- `kbound` (all implicates up to length K) is an **approximation**: it is not complete for projection unless K ≥ the longest needed now-clause. But its profile — 31 % of cases faster with median gain 3.7, never times out — makes it an attractive *anytime fallback* for loop searches that currently blow up, if loop soundness can be re-established by a check (a loop candidate is always checkable).

### Gaps
- The ZRes CADE/ICTAI papers and the IJAIT journal version were not obtained; the pigeonhole/Urquhart polynomial-time claims are second-hand.
- del Val's AAAI-99 and AAAI-2000 papers are scans; their theorem statements and complexity results are unverified here.
- No consequence-finding experiment in any source uses temporal/SNF-shaped inputs.

---

## 3. Non-resolution ways to compute the same projection

### Takeaway
SAT-based prime compilation beats ZBDD kernel resolution by two orders of magnitude in instances solved on the IJCAI-2015 benchmarks (719/743 vs 11/743), which is the strongest quantitative signal in this whole survey that a non-resolution method dominates for this task. But the task there is *all prime implicants/implicates of a non-clausal formula*, not the projected LUB, and the method is model enumeration with blocking clauses — the same family as McMillan's SAT-based image computation.

### Cited findings
- **Previti, Ignatiev, Morgado, Marques-Silva, "Prime Compilation of Non-Clausal Formulae", IJCAI 2015, pp. 1980–1987** [read, from a text mirror of the paper]. Hardware: Intel Xeon E5-2630 2.60 GHz, 64 GB; **3600 s**, 10 GB; built on MiniSat. 743 instances: QG6 83, Geffe generator 600, crafted F+PHP 30, F+GT 30.

  | Tool | QG6 (83) | Geffe (600) | F+PHP (30) | F+GT (30) | Total (743) |
  |---|---|---|---|---|---|
  | **ZRes-tison** | 0 | 0 | 11 | 0 | **11** |
  | primer-a (PIn) | 53 | 596 | 30 | 26 | 705 |
  | primer-a (PIe) | 28 | 588 | 30 | 27 | 673 |
  | **primer-b (PIn)** | 64 | 595 | 30 | 30 | **719** |
  | primer-b (PIe) | 30 | 577 | 30 | 27 | 664 |

  Method: dual-rail encoding (x_v, x̄_v with (0,0) = don't care, (1,1) forbidden) so that partial assignments can be enumerated; primer-a uses **maximal** models, primer-b **minimal** models; each model either satisfies the formula (reduce to a prime implicant, block with negative literals) or falsifies it (reduce to a prime implicate, block with positive literals); reduction to primes by QuickXplain on the Tseitin CNF; loop ends when the blocking formula becomes unsatisfiable. CUDD could not even build BDDs for most families within the hour. — [IJCAI 2015 proceedings](https://ijcai.org/proceedings/2015/281)
- **CoAPI (follow-up)** [read, ar5iv]. Two phases: (1) *CompileCover* — repeatedly find an unblocked model of ¬φ, shrink its unsatisfiable core against φ using multi-order decision strategies (forward/interval/backward), add the negated over-approximate implicate to the blocking set, until UNSAT; (2) *CompileAll* — dual-rail encode the cover and enumerate minimal models. On the same 743 instances and 3600 s: primer-a 664, primer-b 665, CoAPI-qx 675, CoAPI-1it 679 (the paper's per-task slash notation is ambiguous). CoAPI-1it faster than primer-a in 92 % and primer-b in 96 % of cases, about 10× faster in 26–27 %; on cases where primer took > 1000 s, CoAPI-1it was faster in ~93 % and at least 10× faster in 50 % of them. — [arXiv 1906.03085](https://arxiv.org/pdf/1906.03085)
- **McMillan, "Applying SAT Methods in Unbounded Symbolic Model Checking", CAV 2002, LNCS 2404, pp. 250–264, DOI 10.1007/3-540-45657-0_19** [meta]. Symbolic model checking using CNF instead of BDDs, with **SAT-based quantifier elimination** for the image computation step. The Springer PDF is behind an IdP redirect; I did not read the algorithm or its experiments. — [DBLP/Springer record](https://link.springer.com/doi/10.1007/3-540-45657-0_19)
- **Brauer, King, Kriener (CAV 2011)**: existential quantifier elimination by incremental SAT — model enumeration plus shortest-prime-implicant generalisation. Already recorded in `sat_in_saturation.md` Q4. [meta there]
- **MUS enumeration (MARCO)**: Liffiton, Previti, Malik, Marques-Silva, "Fast, flexible MUS enumeration", *Constraints* 21(2):223–250, 2016, DOI 10.1007/s10601-015-9183-0; map solver over indicator variables, seeds grown to MSSes or shrunk to MUSes. Already recorded in `unsat_cores.md` §3. [meta]. I could not retrieve its experimental tables in this session (the IWU host timed out twice).
- **Forgetting / variable elimination with gate detection** [bg]. The projection TRP++ needs is forgetting the next-vocabulary. The relevant literature is Lang, Liberatore & Marquis on propositional independence and forgetting (JAIR 2003), and gate/definability detection used to avoid eliminating defined variables by resolution (Lagniez, Lonca & Marquis). Second-order quantifier elimination by resolution is the **SCAN** algorithm (Gabbay & Ohlbach 1992), implemented on OTTER: it generates "constraint resolvents" on the predicate being eliminated, i.e. it is exactly ordered resolution with the eliminated predicate maximal, plus unskolemisation; it may fail to terminate, and no complete algorithm can exist. — [MPI SCAN theory page](https://resources.mpi-inf.mpg.de/departments/rg1/software/scan/theory.html); [Computing Witnesses Using the SCAN Algorithm, arXiv 2506.00163](https://arxiv.org/pdf/2506.00163)

### Inferences
- **The 719-vs-11 gap is not a like-for-like comparison with loop search**, for three reasons: (i) the inputs are non-clausal circuits where ZRes must first process a Tseitin CNF, (ii) the task is *all primes*, where enumeration-with-blocking pays off and saturation generates vast intermediate sets, (iii) ZRes was run as `zres-tison` (full L, no target restriction) rather than as L_V-BE. Still, the direction matches the inference in `sat_in_saturation.md` Q4: when the *output* is small, enumeration beats saturation; when the output is huge, ZBDD saturation is the only thing that scales (10⁷¹ clauses).
- For loop search, the output H_i is usually small, which favours the model-enumeration side. The concrete TRP++ shape: one incremental SAT solver holding the loop clause set; repeatedly ask for a model of (clause set ∧ ¬H_so_far), take the now-part of the model, shrink it to a minimal now-clause entailed by the set (QuickXplain / core-based, as in primer and CoAPI), add it to H, repeat until UNSAT. The number of SAT calls is O(|H| · |now-vocabulary|), which is attractive exactly when |H| is small.
- CoAPI's phase 1 produces an **over-approximate cover** — in TRP++ terms, an L_V-LUB — before any dual-rail enumeration. That is the same "stop at the LUB" structure as L⁰_V-BE, reached from the SAT side, and it is where its speed-up comes from. It is further evidence that the LUB, not the prime set, is the right intermediate object.
- The fixpoint test caveat from §0 applies to all of these: a SAT-derived H_{i+1} is not syntactically comparable with the resolution-derived H_i, so the loop-termination test must become an entailment test.

### Gaps
- McMillan CAV 2002's algorithm details and its numbers were not obtained (paywall redirect).
- MARCO's experimental numbers still not obtained (second failed attempt; also noted in `unsat_cores.md`).
- No published work applies prime-compilation (primer/CoAPI) or SAT-based projection to temporal resolution; this remains the open experiment.

---

## 4. Proof-complexity separations between refinements

### Takeaway
All published separations are about **refutation length**, not saturation size or consequence-finding cost, so they bound what a refinement can do on the *unsatisfiable* branch of TRP++ only. Within that scope the ranking is unambiguous and bad for ordered resolution: ordered ⊂ regular ⊂ general, with exponential separations at both steps, and ordered resolution is exponentially weaker than *negative* resolution on a specific family.

### Cited findings
- **Bonet, Esteban, Galesi, Johannsen, "On the Relative Complexity of Resolution Refinements and Cutting Planes Proof Systems", *SIAM J. Computing* 30(5):1462–1484, 2000** [read, authors' PDF §1–2]:
  - Definitions used: *regular* — on any path from the empty clause to an initial clause no variable is eliminated twice; *ordered* (called Davis–Putnam resolution in Goerdt's paper and in the preliminary version) — there is a variable ordering such that eliminations respect it on every path, hence **ordered is a restriction of regular**; *negative* — one parent of each resolution step must be all-negative.
  - Exponential separation between tree-like and dag-like resolution (Corollary 20), between tree-like and negative resolution (Cor. 20), and between tree-like and both regular and ordered resolution (Cor. 23), extending Goerdt's superpolynomial separation.
  - **"Finally, an exponential separation between ordered resolution and unrestricted resolution (also negative resolution) is proved" (Corollary 29)**: a CNF family requiring exponential-size ordered refutations but with polynomial-size *negative* resolution proofs. Only a superpolynomial separation (Goerdt) was known before.
  — [authors' PDF](https://www.ifi.lmu.de/institut/personen/jjohannsen/jj_papers/begj00.pdf); [SIAM](https://epubs.siam.org/doi/10.1137/S0097539799352474)
- **Buresh-Oppenheim & Pitassi, "The complexity of resolution refinements", *J. Symbolic Logic* 72(4):1336–1352, 2007 (LICS 2003)** [meta]. Six refinements: DP (ordered), DLL (tree), semantic, negative, linear, regular. A *nearly complete characterization* of their relative complexities, in a unifying framework; first separation of **semantic** resolution from general resolution; first **exponential** separation of negative resolution from general resolution. — [LICS 2003 abstract](https://lics.siglog.org/2003/BureshOppenheimPita-TheComplexityofReso.html); [Project Euclid](https://projecteuclid.org/journals/journal-of-symbolic-logic/volume-72/issue-4/The-complexity-of-resolution-refinements/10.2178/jsl/1203350790.full) (full text not served)
- **Buresh-Oppenheim, Mitchell, Pitassi, "Linear and Negative Resolution are weaker than Resolution", ECCC TR01-074, October 2001** [read, abstract]. Exponential separations between negative, resp. linear, resolution and general resolution; previously only a superpolynomial separation for negative was known (Goerdt). Also: "there is no strong relationship between the size and width of refutations in negative and linear resolution." — [ECCC TR01-074](https://eccc.weizmann.ac.il/report/2001/074/download)
- **Alekhnovich, Johannsen, Pitassi, Urquhart, "An Exponential Separation between Regular and General Resolution", *Theory of Computing* 3 (2007), Article 5, pp. 81–102** [meta]. Two families with polynomial-size general resolution proofs requiring exponential-size regular refutations; previous best was quasi-polynomial (Goerdt 1993); announced at STOC 2002. — [Theory of Computing](https://toc.cs.uchicago.edu/articles/v003a005/)

### Inferences
- These results say TRP++'s ordered restriction can cost exponentially on the refutation side, and that the cheapest escape in principle is unrestricted resolution — which is useless as advice, because unrestricted resolution has no termination discipline and no bucket bound. The practical reading is the opposite of the theoretical one: on *saturating* (satisfiable) runs, which dominate loop search, the ordering is what makes the saturation finite and bounded by induced width, and no separation result speaks to that.
- No separation result is known to me, or found here, in terms of the *size of the saturated set needed to expose all projected consequences*. That is the measure TRP++ cares about, and it is not studied.

### Gaps
- The exact simulation/separation table of Buresh-Oppenheim & Pitassi (which of the six simulate which) was not obtained; both JSL and Project Euclid served no full text.

---

## 5. Simplifications that change the picture more than the refinement does

### Takeaway
Every quantitative result in this survey is dominated by something other than the refinement: the variable ordering heuristic (Table 3: 0.02 s vs 28.2 s on the same program and benchmark), the data structure (Table 1), the target-language cut-off (Table 4: 3–260×), and subsumption. Simplification is also the one area with a *measured* TRP++ result.

### Cited findings
- **Subsumption is built into the completeness statement** [read]. L_T-BE is defined with standard subsumption policies, L_T-BE(Σ) = μ(L_T-BE(Σ)), and the completeness theorem is stated for that version; the ZBDD operators delete subsumed and tautologous clauses during construction. So subsumption and tautology deletion are not merely compatible with kernel/ordered consequence finding — they are part of it. — [Simon & del Val IJCAI 2001, §§2, 4](https://www.labri.fr/perso/lsimon/downloads/papers/simon-delval-ijcai01.pdf)
- **Min-diversity ordering** [read]: choose the variable minimising (positive occurrences × negative occurrences), "thus trying to minimize the number of resolvents" — the same quantity as SatELite/CaDiCaL's bounded-variable-elimination criterion, used *dynamically*. Its effect in Table 3 is larger than the trie-vs-ZBDD difference.
- **Variable and clause elimination for LTL** [read in `sat_in_saturation.md` Q5]: Suda's VCE gave trp++ 2582 → 2638 solved of 3723 and 370 490 s → 350 023 s. Self-subsuming resolution is part of the SatELite recipe. — [arXiv 1306.5539](https://ar5iv.labs.arxiv.org/html/1306.5539)
- **Bounded variable addition / reencoding** [meta]. Manthey, Heule, Biere, "Automated Reencoding of Boolean Formulas", HVC 2012: BVA greedily reduces variables + clauses, introduces a new variable only when it eliminates more clauses than it adds; reported gains on bio-informatics, circuit and competition benchmarks. Inprocessing: Järvisalo, Heule, Biere, IJCAR 2012. — [JKU record](https://research.jku.at/en/publications/automated-reencoding-of-boolean-formulas/); [SBVA](https://www.cs.cmu.edu/~mheule/publications/SBVA.pdf)

### Inferences
- **Atom ordering within the now-layer is free and unexploited.** TRP++'s ordering is constrained only by initial ≺ now ≺ next; within each layer it is essentially the order of first occurrence. Min-diversity (dynamic) or min-fill/min-degree (static, on the primal graph) are drop-in. In the Simon–del Val data this knob was worth two to three orders of magnitude on DR. This is the second concrete experiment, and cheaper than any of the others.
- **BVA is risky for projection**: introduced definition variables are not in the now-vocabulary and must be ordered above it so that they are eliminated before the now bucket is reached; otherwise the extracted "now clauses" would mention variables the loop search cannot interpret. Untested anywhere.
- Blocked clause elimination preserves satisfiability, not equivalence, so it cannot be applied where the exact consequence set is needed (already noted in `sat_in_saturation.md` Q5); it is not safe inside loop search.

### Gaps
- No measurement of ordering heuristics inside a temporal or first-order saturation prover (also a gap in `sat_for_heuristics.md` Q3).

---

## 6. Ranking: plausibility of beating ordered resolution on TRP++ loop search

"Beat" = fewer generated clauses / less time to the same loop, on the Schuppan–Darmawan benchmarks. Risk = chance the change is unsound or needs a completeness argument.

| # | Version / change | Projection-complete? | Plausibility | Effort / risk | Why |
|---|---|---|---|---|---|
| 1 | **Stop at the LUB (L⁰_V-BE): forbid resolution between two clauses with empty next part** | Yes (gives an L_V-LUB, which is all the loop needs) | **High** | Low effort; medium risk — the `subsumesOrEqual` fixpoint test must become an entailment test | Table 4: 3–260× cheaper than the prime version, and solves instances the prime version cannot; ⋀_C ○(C∨l) argument shows the loop is unchanged |
| 2 | **Better atom ordering inside the now- and next-layers (min-diversity, min-fill, min-degree)** | Yes (ordering choice is free) | **High** | Low effort, no soundness risk | Table 3: same algorithm, 28.2 s vs 0.02 s; induced-width bound n·3^(w*+1) |
| 3 | **Simplification: VCE/BVE + self-subsuming resolution, as inprocessing inside loop search** | Yes, if restricted to equivalence-preserving steps | **High** | Low–medium | Suda already measured +56 solved as *preprocessing*; inprocessing untested |
| 4 | **SAT model enumeration with core-based clause shrinking (primer/CoAPI/Brauer–King–Kriener style) replacing the saturation** | Yes (enumerates the projection directly) | **Medium-high** | High effort; medium risk | 719/743 vs 11/743 vs ZRes on prime compilation; CoAPI's phase 1 computes exactly an LUB; favoured when H_i is small, which is the common case |
| 5 | **Incremental consequence finding (Kean–Tsiknis IPIA, del Val's incremental/lazy compilation)** | Yes | **Medium** | Medium | Matches TRP++'s usage exactly — saturate once, add a few clauses, re-saturate — but no modern implementation or numbers found |
| 6 | **ZBDD multi-resolution (ZRes-style clause-distribution) as the saturation engine** | Yes | **Medium** (high on blow-up families, negative elsewhere) | Very high effort | Table 1 handles 10⁷¹ clauses, but Tables 1/3 show tries winning whenever clause sets stay in the thousands — which is TRP++'s normal regime |
| 7 | **Bounded-length target language (L_K-BE / kbound) as an anytime fallback** | No (approximation unless K is large enough) | **Medium** | Medium; loop candidates must still be validated | Faster than Tison in 31 % of cases, median gain 3.7, never timed out in Table 9 — a good escape hatch for loop searches that explode |
| 8 | **Kernel/SOL-style focusing with a richer target language than "now-only"** | Yes by construction | **Low-medium** | Medium | The ordering already implements the only focusing TRP++ needs; extra skip machinery buys nothing without a different target |
| 9 | **Bounded variable addition / extension inside the next-layer** | Unclear — new definition variables must be eliminated before the now-bucket | **Low-medium** | High risk | No evidence for consequence finding; could reduce clause counts on structured families |
| 10 | **Negative-literal selection, hyperresolution, P1/N1, semantic resolution** | **No** in general (Slagle–Chang–Lee: only consequences false in I) | **Low** | — | Already measured as several times more expensive in TRP++; §1 gives two structural reasons (bucket discipline, loss of the model-extension argument) |
| 11 | **Set of support** | Not for saturation + ordering | **Low** | Unsound in combination | KSP's counterexample (recorded in the companion note) |
| 12 | **Linear / SL / SLD / input / unit / lock / connection-style** | No (Minicozzi–Reiter: C-ordered linear is incomplete for CF; only linear + merging + subsumption is complete) | **Low** | — | Not saturation procedures; no fixpoint/subsumption story for the H_i iteration |
| 13 | **Tree-like / regular restrictions** | Irrelevant to saturation | **Low** | — | Proof-shape restrictions; exponentially weaker on refutations (Bonet et al.; Alekhnovich et al.) |
| 14 | **MUS enumeration (MARCO) over step clauses** | Enumerates a different object | **Low** | High | The loop needs the projection, not the MUSes; see `unsat_cores.md` for where cores *do* help (guidance, not replacement) |

---

## 7. Consolidated gaps

1. No published consequence-finding experiment uses temporal/SNF-shaped inputs; every number above is from circuits, random CNF, diagnosis or crafted families.
2. No theorem found on **projection completeness of ordered resolution with selection**; the model-construction argument in §1 is mine and should be checked against Bachmair–Ganzinger before it is relied on.
3. No proof-complexity result measures *saturation size for consequence finding*; all separations are about refutation length.
4. Unread sources that would most change this note: del Val AAAI 1999 and AAAI 2000 (scanned PDFs, need OCR); Chatalic & Simon's ZRes papers and the IJAIT 2001 journal version (403/paywalled); Buresh-Oppenheim & Pitassi's separation table (no full text served); McMillan CAV 2002 (Springer IdP redirect); MARCO's experimental tables (host timed out twice).
5. Bibliographic conflict to resolve: the CADE-17 vs ICTAI 2000 page ranges for the two Chatalic–Simon papers are swapped between the Springer record and the IJCAI 2001 reference list.
