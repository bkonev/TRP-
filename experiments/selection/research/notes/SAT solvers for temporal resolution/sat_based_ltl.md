# SAT-solver-based methods for LTL satisfiability, and what they imply for TRP++

Scope note. Where a primary paper's full text was read (Suda 2013, Li et al. HVC 2015 / arXiv 1507.02519, Schuppan & Darmawan ATVA 2011), the numbers below are copied from its tables. Where only abstracts or search snippets were available (LS4 IJCAR/LPAR papers, Suda's thesis, BLACK, k-liveness), this is stated explicitly. Anything I could not source is under Gaps.

Benchmark-size clarification (relevant to all numbers): the Schuppan–Darmawan collection is 3,723 "representative" formulas; the 7,446 figure counts those formulas plus their negations — [Li, Zhu, Pu, Vardi, arXiv 1507.02519 §5.1](https://arxiv.org/abs/1507.02519). Suda 2013 uses the 3,723 set; Aalta 2.0 uses all 7,446. So Suda's and Li et al.'s counts are not directly comparable to each other, and the TRP++ project's own 7,446-formula numbers line up with Li et al.

---

## 1. LS4 (Suda & Weidenbach): how it uses a SAT solver, Leap / repetition check, and how it compares with TRP++

### Takeaway
LS4 replaces temporal resolution's loop search with a labelled-superposition calculus whose "Leap" rule and layer-repetition check play the role of loop detection, and it is driven by a MiniSat-based engine that builds partial models on the fly. On the Schuppan–Darmawan set it solves far more than TRP++ (3,583 vs 2,582 of 3,723 at 300 s), with its biggest margins on the large application families and on the `trp` random family. Within the 7,446 set, its edge over TRP++ comes almost entirely from satisfiable formulas.

### Cited Findings
- Bibliography: M. Suda, C. Weidenbach, "A PLTL-Prover Based on Labelled Superposition with Partial Model Guidance", IJCAR 2012, LNCS 7364, pp. 537–543, DOI 10.1007/978-3-642-31365-3_42 — [Springer](https://link.springer.com/doi/10.1007/978-3-642-31365-3_42); [researchr](https://researchr.org/publication/SudaW12)
- Bibliography: M. Suda, C. Weidenbach, "Labelled Superposition for PLTL", LPAR-18 (2012), LNCS 7180, pp. 391–405; also MPI-INF research report MPI-I-2012-RG1-001 — [MPI report PDF](https://domino.mpi-inf.mpg.de/internet/reports.nsf/81811f63fb36ef04c12571bc00364966/44df142a97f61c63c125797d002e1c25/$FILE/MPI-I-2012-RG1-001.pdf); [MPG PuRe](https://pure.mpg.de/pubman/item/item_1857502_5)
- Bibliography: M. Suda, "Resolution-based methods for linear temporal reasoning", PhD thesis, Charles University in Prague, 2015 (advisor Roman Barták). The abstract calls LS4 the strongest publicly available LTL prover and says the thesis relates superposition to the CDCL calculus of modern SAT solvers — [CUNI DSpace](https://dspace.cuni.cz/handle/20.500.11956/77916); [NUSL](https://invenio.nusl.cz/record/347434?ln=en)
- IJCAR 2012 abstract: labelled superposition can build partial models on the fly, and LS4 uses them to guide a new decision procedure that "considerably advance[s] the state of the art" on representative benchmarks — [Springer](https://link.springer.com/doi/10.1007/978-3-642-31365-3_42)
- LPAR 2012 / report: temporal formulas are treated as infinite sets of propositional clauses, represented finitely by labelled clauses. The calculus replaces the temporal resolution rule with saturation of certain labelled clauses followed by a simple Leap inference. Partial models can be used directly as counterexamples for non-valid conjectures — [MPI report](https://domino.mpi-inf.mpg.de/internet/reports.nsf/81811f63fb36ef04c12571bc00364966/44df142a97f61c63c125797d002e1c25/$FILE/MPI-I-2012-RG1-001.pdf) (from search snippets; the full text could not be fetched: connection refused)
- A search snippet of the IJCAR paper describes the termination condition: if two layer indices have equal layers, the algorithm returns UNSAT, because a layer repetition has been found — [Springer PDF (paywalled; seen as a snippet only)](https://link.springer.com/content/pdf/10.1007%2F978-3-642-31365-3_42.pdf)
- The LS4 implementation is on GitHub (quickbeam123/ls4), copyright Martin Suda, MPI-INF, 2012. Its sources are based on MiniSat and released under MiniSat's licence; directories include `core` and `simp` — [GitHub](https://github.com/quickbeam123/ls4)
- Li et al. describe ls4 as using SAT solvers "as an aid to the main reasoning engine, rather than serve as the main reasoning engine" — [arXiv 1507.02519, §1](https://arxiv.org/abs/1507.02519)
- Head-to-head with TRP++ (Suda 2013, Table 1; 3,723 problems, 300 s limit, 3.16 GHz Xeon; original/unsimplified inputs). Solved counts, LS4 vs trp++: acacia 71/71 vs 71/71; alaska 121/140 vs 9/140; anzu 93/111 vs 0/111; forobots 39/39 vs 39/39; rozier 2278/2320 vs 2063/2320; schuppan 41/72 vs 36/72; trp 940/970 vs 364/970. Total 3,583 (47,346 s) vs 2,582 (370,490 s) — [Suda, arXiv 1306.5539, Table 1](https://arxiv.org/abs/1306.5539)
- At 60 s, LS4 solves 3,556 of the 3,723. The best system in Schuppan & Darmawan, NuSMV 2.5 BMC, solves 3,368 under the same conditions — [Suda, arXiv 1306.5539, footnote 9](https://arxiv.org/abs/1306.5539)
- Sat/unsat split (Li et al., 7,446 formulas, 60 s; TRP++ run with `-sBFS -FSR`, both TRP++ and ls4 given SNF from LS4's `TST-translate`):
  - ls4 solves 6,648 satisfiable and 335 unsatisfiable formulas, with 463 unsolved.
  - TRP++ solves 4,711 satisfiable and 307 unsatisfiable, with 2,428 unsolved.
  - So ls4's lead over TRP++ is about 1,937 satisfiable formulas but only 28 unsatisfiable ones.

  — [arXiv 1507.02519, Table 1 and §5.2](https://arxiv.org/abs/1507.02519)
- Per-family totals from the same table, as (time in s, number unsolved), ls4 vs TRP++:
  - rozier/formulas (167, 0) vs (37,533, 523)
  - rozier/pattern (2,216, 38) vs (15,450, 237)
  - trp/N12x (3,345, 52) vs (45,739, 735)
  - trp/N12y (3,811, 56) vs (19,142, 265)
  - alaska/lift (2,381, 27) vs (15,602, 254)
  - rozier/counter (3,934, 62) vs (4,491, 44): one of the few families where TRP++ leaves fewer unsolved
  - trp/N5x and N5y: TRP++ is faster, (46, 0) vs (144, 0) and (95, 1) vs (448, 10)

  — [arXiv 1507.02519, Table 1](https://arxiv.org/abs/1507.02519)

### Inferences
- (Background, not verified against the full text in this session.) My understanding of LS4's architecture: it keeps a sequence of clause "layers", one SAT-solver context per time step. It tries to extend a partial model step by step with SAT calls. When a step fails, it learns a clause from the conflict, pushes it into the previous layer, and backtracks. A repeated layer means UNSAT, and a closed lasso that satisfies the goal means SAT. That makes it structurally close to IC3/PDR. It would explain why LS4 is strong on satisfiable inputs: model search comes first, and resolution happens only on demand to explain conflicts. Before relying on these details, read Suda's thesis or the MPI report.
- For TRP++: its 2,428 unsolved formulas (Li et al.) against 463 for LS4, with nearly the whole gap on satisfiable formulas, match the user's own finding (824 of 991 failures are satisfiable). TRP++ is broadly comparable to the model-guided provers on unsatisfiable inputs (307 vs 335) and loses on satisfiable ones. A model-search front end is therefore the highest-leverage change.
- The TRP++ setup in Li et al. (TST-translate SNF, `-sBFS -FSR`) predates the project's new Clausifier with `-r -s`. Today's TRP++ is likely better than these 2015 figures, and the comparison should be re-run.

### Gaps
- I could not read the exact definitions of the Leap rule, the labelled clause format, or the layer/repetition check. The Springer PDF is paywalled, the MPI server refused connections, and the CUNI thesis page returned HTTP 429. The thesis and MPI-I-2012-RG1-001 are the sources to read.
- I could not retrieve the IJCAR 2012 paper's own benchmark numbers for LS4 vs TRP++. The comparison above uses Suda 2013 and Li et al. 2015 instead.

---

## 2. Suda 2013, "Variable and clause elimination for LTL satisfiability checking": SAT preprocessing for SNF, measured gains for TRP++

### Takeaway
Suda adapted MiniSat's SatELite-style preprocessing (bounded variable elimination, subsumption, self-subsuming resolution) to LTL clause sets via labelled clauses. It removed 39% of variables and 32% of clauses overall at negligible cost (at most 0.3 s). It raised TRP++'s solved count from 2,582 to 2,638 of 3,723 (+56) and cut its total time by about 5.5%; LS4 went from 3,583 to 3,596.

### Cited Findings
- Bibliography: M. Suda, "Variable and clause elimination for LTL satisfiability checking", arXiv:1306.5539 [cs.LO], v1 24 June 2013, v2 30 Sept 2013, 20 pp. No journal or conference venue is listed — [arXiv](https://arxiv.org/abs/1306.5539)
- Method: using labelled clauses, LTL satisfiability is recast as a family of purely propositional problems. Satisfiability is equivalent to the existence of a (K,L)-model: initial clauses hold at state 0, step clauses hold for every pair of consecutive states, and goal clauses hold at states K + i·L. This lets resolution-based SAT simplifications transfer, with labels controlling which temporal contexts clauses may interact in — [arXiv 1306.5539, §3](https://arxiv.org/abs/1306.5539)
- The clause normal form ("LTL-specification") is a refinement of SNF, and the paper notes it can be read as a concise description of a Büchi automaton — [arXiv 1306.5539, §1–2](https://arxiv.org/abs/1306.5539)
- Subsumption is extended to labelled clauses, and the subsuming clause may be shifted in time. For example, (∗,∗,0)||q subsumes (∗,1,0)||p∨q′ — [arXiv 1306.5539, §4](https://arxiv.org/abs/1306.5539)
- Implementation:
  - It extends MiniSat 2.2's preprocessing loop, keeping its variable elimination, subsumption, self-subsuming resolution and elimination heuristics.
  - Labels are emulated with marker literals; for example, a goal clause C becomes C ∨ g for a fresh g.
  - For soundness, it never eliminates variables that occur both primed and unprimed. The author notes this does not exploit the full potential of labels.

  — [arXiv 1306.5539, §5](https://arxiv.org/abs/1306.5539)
- Size reduction: in total 39% of variables (7% original, 32% auxiliary) and 32% of clauses were eliminated. Family phltl: only 3% of variables and 2% of clauses. Family O1formula: 99% of variables and 98% of clauses, mostly pure literals — [arXiv 1306.5539, §5](https://arxiv.org/abs/1306.5539)
- Prover gains (3,723 problems, 300 s limit, original vs simplified):
  - trp++ total: 2,582 solved (370,490 s) vs 2,638 solved (350,023 s).
  - trp++ per family: alaska 9 → 12; rozier 2,063 → 2,120 (96,294 s → 76,921 s); schuppan 36 → 37; forobots 39 → 39 but 1,198.8 s → 194.2 s; acacia 39.3 s → 11.3 s; trp 364 → 359 (a loss); anzu 0 → 0.
  - LS4: 3,583 → 3,596 overall, and alaska 121 → 139 (6,607 s → 882 s).

  — [arXiv 1306.5539, Table 1](https://arxiv.org/abs/1306.5539)
- On the trp family, even though the net count fell, 16 problems for LS4 and 9 for trp++ were solved only in simplified form — [arXiv 1306.5539, §5](https://arxiv.org/abs/1306.5539)
- Simplification time is not included in the table and was negligible for most problems, at most 0.3 s on the largest instance — [arXiv 1306.5539, Table 1 caption](https://arxiv.org/abs/1306.5539)
- Proposed future work: other SAT preprocessing such as blocked clause elimination (Järvisalo, Biere, Heule, TACAS 2010) could be adapted the same way — [arXiv 1306.5539, §7](https://arxiv.org/abs/1306.5539)
- Tools, intermediate files and logs were said to be at http://www.mpi-inf.mpg.de/~suda/vce.html (2013; not checked for availability) — [arXiv 1306.5539, §5](https://arxiv.org/abs/1306.5539)

### Inferences
- For TRP++ this is a low-risk, already-validated preprocessing step that could sit between the Clausifier and the prover. Because TRP++ does not output models, the model-reconstruction stack that SAT elimination normally needs is not required for TRP++'s verdict.
- Much of the measured gain came from removing auxiliary variables introduced by the translator (32 of the 39 percentage points). The new Clausifier with `-r -s` may already avoid some of these, so the gain on today's pipeline could be smaller than in 2013. This should be measured, not assumed.
- The trp family regressed slightly (364 → 359), so elimination should be optional or guarded, for example by a growth bound on clauses.
- Elimination mostly speeds up saturation. It does not change the loop-search behaviour that dominates TRP++'s failures on satisfiable inputs, so it is complementary to, not a substitute for, a model-finding front end.

### Gaps
- There are no sat/unsat splits for the preprocessing gains.
- I could not tell whether the gains were measured with the same TRP++ options used elsewhere; the option set is not stated in the parts read.

---

## 3. Bounded model checking / lasso search, k-liveness, IC3-based liveness: how often short lassos settle satisfiable instances

### Takeaway
SAT-based BMC finds short lassos and solves most satisfiable instances: NuSMV-SBMC was the best single satisfiable-instance solver in Schuppan & Darmawan, and 95% of satisfiable instances have shortest models of size at most 3. In a portfolio, a 1–2 s SAT-based presolver followed by TRP++ was one of the four best two-solver combinations. Complete SAT-based methods (incremental BMC with completeness checking, IC3 + k-liveness in nuXmv) close most of the remaining gap on unsatisfiable formulas.

### Cited Findings
- Bibliography: V. Schuppan, L. Darmawan, "Evaluating LTL Satisfiability Solvers", ATVA 2011, LNCS 6996, pp. 397–413 (bibliographic details as cited in [Li et al. arXiv 1507.02519, ref. 27](https://arxiv.org/abs/1507.02519); DOI expected to be 10.1007/978-3-642-24372-1_28, not verified in this session). The text below was read from a locally held copy of the paper.
- NuSMV-SBMC (v2.5.0) performs incremental simple bounded model checking of LTL using MiniSat (Heljanko, Junttila, Latvala). With its completeness check disabled, it cannot solve unsatisfiable instances — Schuppan & Darmawan 2011, §3 (local copy; see bibliography above)
- "95 % of the satisfiable instances have shortest models of size 3 or less." Instances with shortest models larger than 11 come either from rozier counter (exponentially long models) or from application variants modified to trigger meaningful behaviour — Schuppan & Darmawan 2011, §7 "Track Model Construction Enabled"
- NuSMV-SBMC "solves most sat instances among the solvers", with rozier counter the notable exception. TRP++ was a state-of-the-art contributor on rozier counter (sat) — Schuppan & Darmawan 2011, §7
- The strengths of NuSMV-BDD, TRP++ and TSPASS are "somewhat complementary" to those of LWB, NuSMV-SBMC and pltl, which "essentially try to find models" — Schuppan & Darmawan 2011, §7
- Portfolio analysis (weighted share of solved instances, 60 s):
  - The best single configuration reaches 0.752, which is TRP++ (`s r noal bfs nop fsr`); a perfect-oracle portfolio reaches up to 0.931.
  - Every portfolio at 0.9 or more contains at least one of LWB or NuSMV-SBMC and at least one of TRP++ or TSPASS.
  - The four best two-configuration portfolios are (LWB, TRP++), (LWB, TSPASS), (NuSMV-SBMC, TRP++) and (NuSMV-SBMC, TSPASS).

  — Schuppan & Darmawan 2011, §7 and Table 2
- (NuSMV-SBMC, TRP++) portfolio, Table 3 (weighted share / weighted average time on solved instances, in s):
  - in isolation: SBMC 0.723/1.47, TRP++ 0.752/3.03
  - perfect oracle 0.880/1.11; perfect task switcher 0.874/1.37
  - SBMC as fast presolver: 1 s gives 0.823/1.03, 2 s gives 0.841/1.18
  - TRP++ as fast presolver: 1 s gives 0.860/0.97, 2 s gives 0.862/1.31
  - (LWB, TRP++) with LWB as a 2 s presolver reaches 0.885/1.30.

  — Schuppan & Darmawan 2011, Table 3
- Schuppan & Darmawan advocate a portfolio approach rather than declaring a single winner — Schuppan & Darmawan 2011, §8
- Complete incremental BMC: Heljanko, Junttila, Latvala, "Incremental and complete bounded model checking for full PLTL", CAV 2005, LNCS 3576, pp. 98–111 (this is nuXmv's `check_ltlspec_sbmc_inc -c`) — [cited in arXiv 1507.02519, ref. 13 and §5.1](https://arxiv.org/abs/1507.02519)
- k-liveness: K. Claessen, N. Sörensson, "A liveness checking algorithm that counts", FMCAD 2012, Cambridge UK, pp. 52–59. It reduces liveness to safety by counting and bounding how often a fairness constraint becomes true, is competitive with alternative methods, and adds a preprocessing step that derives extra fairness constraints — [Chalmers record](https://research.chalmers.se/en/publication/174862); [FMCAD PDF](https://cs.utexas.edu/~hunt/FMCAD/FMCAD12/013.pdf)
- nuXmv results on the 7,446 formulas (60 s, MiniSat backend), as (total time in s, number unsolved):
  - BMC-INC (`check_ltlspec_sbmc_inc -c`): (24,769, 376), solving 6,714 sat and 356 unsat.
  - IC3 + k-liveness (`check_ltlspec_klive -d`): (14,261, 126), solving 6,700 sat and 620 unsat, the best of all tools on unsatisfiable formulas.
  - TRP++, same setting: (163,142, 2,428).

  — [arXiv 1507.02519, Table 1 and §5.2](https://arxiv.org/abs/1507.02519)
- Rozier & Vardi, "LTL satisfiability checking", STTT 12(2):123–137, 2010, reduced LTL satisfiability to model checking. BDD-based checkers were later shown to be uncompetitive with specialised tools such as Aalta — [cited in arXiv 1507.02519, ref. 26 and §5.1](https://arxiv.org/abs/1507.02519)

### Inferences
- For TRP++ satisfiable failures, a bounded lasso search directly on the SNF would be cheap to add. Encode the initial clauses at state 0 and the step clauses between states i and i+1 for i < k. Then add a loop-back selector to some l ≤ k, plus a constraint that each eventuality literal holds somewhere in states l..k. Run this incrementally for k = 0, 1, 2, 3 (perhaps up to about 10). Given the 95% figure for shortest model size, and that 824 of the project's 991 failures are satisfiable, this should settle most of them. That is an inference: shortest-model size in the formula's own variables may differ from lasso length over SNF variables, and the Clausifier's renaming does not lengthen models in states but adds variables.
- The fast-presolver results suggest the cheapest integration: run the SAT lasso search with a roughly 1 s budget, then fall back to TRP++. Schuppan & Darmawan's data for exactly this shape (SBMC presolver, then TRP++) shows the weighted share rising from 0.752 to 0.823–0.841. An in-process presolver avoids NuSMV's start-up and translation costs and should do better.
- Because TRP++ cannot produce models, the lasso found by the presolver is a cheap satisfiability certificate, a feature TRP++ currently lacks. It can be checked independently by evaluating the clauses on the lasso.
- k-liveness or IC3 is overkill as a presolver but is the strongest published complement on unsatisfiable formulas. It would be a portfolio member rather than something to embed.

### Gaps
- I did not research FAIR (Bradley, Somenzi, Hassan, Zhang, "An incremental approach to model checking progress properties", FMCAD 2011) within the tool-call budget, and found no LTL-satisfiability numbers for it.
- I found no distribution of lasso lengths measured on SNF translations, as opposed to the original formulas.

---

## 4. SAT-based explicit LTL satisfiability: Aalta / Aalta 2.0, BLACK

### Takeaway
Aalta 2.0 builds the transition system explicitly, getting each state from a SAT call on the neXt normal form (XNF) of the current formula. Heuristics drive it to fulfil eventualities ("obligations") early and to close cycles eagerly, and minimal unsat cores refute obligations. It solves 7,367 of 7,446 at 60 s, against TRP++'s 5,018, and its heuristics are what make it strong on both satisfiable and unsatisfiable inputs. BLACK encodes Reynolds' one-pass tree-shaped tableau incrementally into SAT; I could not retrieve its benchmark numbers.

### Cited Findings
- Bibliography (conference): J. Li, S. Zhu, G. Pu, M. Y. Vardi, "SAT-Based Explicit LTL Reasoning", HVC 2015, LNCS 9434 — [Springer](https://link.springer.com/chapter/10.1007/978-3-319-26287-1_13); [arXiv 1507.02519 (v3, 4 Dec 2015)](https://arxiv.org/abs/1507.02519)
- Bibliography (journal): J. Li, S. Zhu, G. Pu, L. Zhang, M. Y. Vardi, "SAT-based explicit LTL reasoning and its application to satisfiability checking", Formal Methods in System Design 54(2), 2019, DOI 10.1007/s10703-018-00326-5 — [ECNU record](https://pure.ecnu.edu.cn/en/publications/sat-based-explicit-ltl-reasoning-and-its-application-to-satisfiab/)
- Predecessors: J. Li, L. Zhang, G. Pu, M. Vardi, J. He, "LTL satisfiability checking revisited", TIME 2013, pp. 91–98 (Aalta v1, tableau/normal-form based), and "Fast LTL satisfiability checking by SAT solvers", CoRR abs/1401.5677, 2014 — [cited in arXiv 1507.02519, refs 17–18](https://arxiv.org/abs/1507.02519)
- Architecture:
  - To build a state, compute xnf(φ), call the SAT solver on its propositional abstraction (xnf(φ))^p, and derive a state from the assignment.
  - The successor's "representative formula" is the conjunction of the X-parts. Until-conjuncts are "obligations", tracked in a global obligation set that is reset once empty.
  - Satisfiability is witnessed by a lasso on which the obligation set empties.

  — [arXiv 1507.02519, §4](https://arxiv.org/abs/1507.02519)
- Heuristics:
  - ELIMINATION and SAT PURSUING steer the SAT solver to fulfil obligations as early as possible.
  - Aggressive cycle closing: when the obligation set empties at state s3, a SAT call on xnf(φ3) ∧ (Xφ0 ∨ Xφ1) asks whether an earlier state can be a successor. "Although failed attempts have a computational cost, trying to close cycles aggressively does pay off."
  - CONFLICT ANALYZE uses minimal unsat cores to find why an obligation cannot be met immediately, and adds blocking constraints such as ¬Xb. It can prove unsatisfiability after constructing only one state, for example when xnf(Gb) ∧ ¬X(Gb) is unsatisfiable.

  — [arXiv 1507.02519, §4.2](https://arxiv.org/abs/1507.02519)
- Without heuristics, Aalta 2.0 is no better than Aalta v1.2: (31,554, 455) vs (31,208, 450) as (time in s, unsolved). The SAT solver can generate more states than a tableau; for φ1 ∨ φ2 it may produce three. With heuristics it reaches (7,868, 79) — [arXiv 1507.02519, §5.2 and Table 1](https://arxiv.org/abs/1507.02519)
- Overall results (7,446 formulas, 60 s, IBM iDataPlex at 2.83 GHz):

  | Solver | Unsolved | Total time (s) | Sat solved | Unsat solved |
  |---|---|---|---|---|
  | Aalta 2.0 with heuristics | 79 | 7,868 | 6,750 | 617 |
  | nuXmv IC3-klive | 126 | 14,261 | 6,700 | 620 |
  | nuXmv BMC-INC | 376 | 24,769 | 6,714 | 356 |
  | Aalta v1.2 | 450 | 31,208 | 6,689 | 309 |
  | ls4 | 463 | 32,014 | 6,648 | 335 |
  | TRP++ | 2,428 | 163,142 | 4,711 | 307 |

  No inconsistencies were found among the solvers' verdicts — [arXiv 1507.02519, Table 1 and §5](https://arxiv.org/abs/1507.02519)
- Per-family notes:
  - The trp/N12* and forobots families are "mostly unsatisfiable". Aalta 2.0 solves all of them thanks to unsat-core extraction.
  - The anzu amba and genbuf families (satisfiable) need the ELIMINATION and SAT PURSUING heuristics.
  - Aalta 2.0 is weaker than IC3-klive on alaska lift and schuppan phltl (unsatisfiable), because it needs many SAT calls to find unsat cores.

  — [arXiv 1507.02519, §5.2](https://arxiv.org/abs/1507.02519)
- BLACK (Bounded LTL sAtisfiability ChecKer): it encodes Reynolds' one-pass tree-shaped tableau into SAT and checks increasing depths k incrementally, looking for either an accepted branch or a witness of unsatisfiability. It is complete without a completeness threshold, thanks to the SAT encoding of the tableau's pruning rule. Main reference: L. Geatti, N. Gigante, A. Montanari, G. Venturato, "SAT Meets Tableaux for Linear Temporal Logic Satisfiability", Journal of Automated Reasoning 68, article 6 (2024), an extended version of the earlier conference papers. The authors conclude the technique is competitive on many classes of benchmarks; an earlier short paper reports low memory use. The LTL+Past extension is in TIME 2021 ("Past Matters") — [JAR 2024 DOI](https://doi.org/10.1007/s10817-023-09691-1); [uniud repository](https://air.uniud.it/handle/11390/1218137); [TIME 2021 via CORE](https://core.ac.uk/download/480431809.pdf)

### Inferences
- The Aalta 2.0 recipe maps well onto SNF. For SNF, "XNF" is trivial: the step clauses already relate the current state to the next. One SAT call on (universal clauses ∧ step clauses ∧ current-state literals) gives a successor state. An "obligation" is an outstanding eventuality literal, and cycle closing is a SAT call asking whether some earlier state is reachable in one step. An explicit lasso search over SNF states with SAT successor generation is therefore a natural design for a TRP++ satisfiable-side engine. It extends a fixed-k BMC presolver to unbounded depth.
- Aalta's CONFLICT ANALYZE step, finding a minimal reason why an eventuality cannot be met, is conceptually the same object that temporal resolution's loop search computes: a loop formula that blocks an eventuality. This suggests a hybrid. Run a SAT-driven model search, and when an eventuality repeatedly fails, hand the core (a candidate loop) to TRP++'s loop machinery to check or generalise it. This is my inference; I found no paper doing exactly this for TRP++.
- TRP++'s satisfiable-side deficit (4,711 against 6,648–6,750 for the model-guided tools) is about 2,000 formulas at 60 s in Li et al. On unsatisfiable formulas it is within 2–50 of ls4, Aalta v1.2 and BMC-INC, but about 310 behind Aalta 2.0 and IC3-klive.

### Gaps
- BLACK's numbers against TRP++, LS4 and Aalta were not retrieved: the JAR article was paywalled through redirects and uniud returned 403.
- The FMSD 2019 journal version may contain updated numbers; not read.

---

## 5. SAT-based or SAT-assisted temporal resolution, and published resolution + SAT combinations

### Takeaway
The closest published combinations of resolution-style LTL proving with SAT are Suda's line of work: LS4, labelled superposition linked to CDCL, and SAT-preprocessing for SNF. I found no published "STRP" or other SAT-assisted version of classical clausal temporal resolution (TRP++/TSPASS style).

### Cited Findings
- LS4 is the resolution/superposition-based prover that integrates a (MiniSat-derived) SAT engine for partial-model guidance — [Springer IJCAR 2012](https://link.springer.com/doi/10.1007/978-3-642-31365-3_42); [GitHub](https://github.com/quickbeam123/ls4)
- Suda's thesis explicitly connects superposition with the CDCL calculus of SAT solvers and adapts superposition to propositional LTL — [CUNI DSpace](https://dspace.cuni.cz/handle/20.500.11956/77916)
- Suda's variable and clause elimination uses MiniSat's preprocessor on SNF-like clause sets before running trp++ or LS4 — [arXiv 1306.5539](https://arxiv.org/abs/1306.5539)
- Schuppan & Darmawan describe symbolic fixed-point computation as "closer in spirit to temporal resolution as performed in TRP++" than model search, and the strengths and weaknesses of NuSMV-BDD resemble those of TRP++ and TSPASS — Schuppan & Darmawan 2011, §7

### Inferences
- There is an open niche for "SAT-assisted TRP++". Candidate designs, roughly in order of effort:
  1. **SAT lasso presolver** (BMC for k ≤ about 3–10) on the SNF, run before saturation. It targets the 83% of current failures that are satisfiable.
  2. **Minisat-style preprocessing** (Suda 2013) inside or after the Clausifier: measured +56 solved for trp++ on 3,723 formulas, with simplification costing at most 0.3 s.
  3. **SAT for step-saturation checks.** Initial and universal-clause consistency, and the "is the current loop candidate's step-clause set contradictory" checks in the breadth-first loop search, are propositional and could be done with incremental SAT under assumptions instead of full saturation. This is an inference: TRP++'s BFS loop search iteratively saturates step clauses under a candidate loop formula, and each iteration's emptiness test is a propositional unsatisfiability question.
  4. **LS4/IC3-style layered search** replacing BFS loop search entirely: the largest change. LS4's results suggest the largest gains, for example on alaska and anzu, where trp++ solves 9/140 and 0/111 against LS4's 121 and 93.
  5. **External portfolio**: the cheapest of all. Schuppan & Darmawan find TRP++ in every portfolio of two or more top configurations, paired with a model finder. A modern partner would be Aalta 2.0 or nuXmv IC3-klive.
- TRP++'s remaining strengths, which a portfolio would keep, include families with exponentially long models such as rozier counter, where BMC and explicit search struggle and TRP++ was among the best (44 unsolved, against 62 for ls4 and 40 for Aalta 2.0 in Li et al.), and the small trp/N5 random formulas, where TRP++ beats ls4, Aalta v1.2 and nuXmv BMC-INC but not Aalta 2.0 (N5x: 46 s against Aalta 2.0's 15 s; N5y: 95 s against 16 s, in Li et al.'s Table 1).

### Gaps
- I found no source for an "STRP" tool or any other SAT-assisted clausal temporal resolution prover. The search budget was limited, so absence of evidence is not conclusive.
- I found no published measurements of SAT-based step saturation inside TRP++ or TSPASS.
