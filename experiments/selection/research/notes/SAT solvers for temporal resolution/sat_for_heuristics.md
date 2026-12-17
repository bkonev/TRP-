# Using SAT/MaxSAT/optimisation and other computational methods to choose resolution heuristics (literal selection, atom ordering) that minimise generated clauses

Scope: methods and evidence for computing good literal selections or atom orderings before or during saturation, and what they cost. The target is TRP++: propositional temporal resolution, ordered resolution with a fixed literal selection function that picks one negative literal per clause by proposition/sign (none/largest/smallest/random). Completeness requires a fixed selection function, and in step clauses only next-state literals may be selected.

Method note on sources. Full text was read for:
- Hoder, Reger, Suda, Voronkov, IJCAR 2016 (ar5iv HTML).
- Rish & Dechter, JAR 2000 (PDF; I extracted the text locally, so some spacing is garbled).
- Fichte, Lodha & Szeider, SAT 2017 (TU Wien tech-report PDF, extracted locally).
- Suda & Bártek, "Boosting Vampire with Neural Networks", 2025 (CEUR PDF, extracted locally).
- Waldmann et al., JAR 2022 (open-access PDF, extracted locally).
- The CaDiCaL elimination source code (`elim.cpp`).

Only abstracts, catalogue entries or search snippets were available for:
- Samer & Veith 2009.
- Berg, Järvisalo & Malone 2014.
- Slagle 1967.
- Ganzinger & Korovin 2003.
- Baumgartner (SGGS).
- Bártek & Suda 2021 (NPR).
- Eén & Biere 2005: only page 1 of the PDF could be extracted.

"Reported" means the source says it. "Inference" means my reasoning for TRP++, and it appears only in the Inferences subsections.

---

## Q1. Lookahead selection (Hoder, Reger, Suda, Voronkov, "Selecting the Selection", IJCAR 2016): definition, cost, results; static or dynamic variants

### Takeaway
Lookahead selection picks the literal whose selection is estimated to give the given clause the fewest immediate children. The estimate is the number of unification partners in the current active set, read from the prover's term indexes. It took about 1.7–4.3% of proof-search time. In Vampire it is the single best selection: the incomplete lookahead variant 1011 solved 4718 of 5621 unsatisfiable TPTP problems (83.9%) with 156 unique solutions. The method is inherently dynamic: the selection of a clause depends on the active set at the moment the clause is activated. It therefore does not obviously satisfy a fixed-selection-function requirement.

### Cited Findings
- **Bibliography.** K. Hoder, G. Reger, M. Suda, A. Voronkov, "Selecting the Selection", IJCAR 2016, LNCS 9706 (LNAI), Springer, pp. 313–329, DOI 10.1007/978-3-319-40229-1_22; arXiv:1604.08055 — [DBLP](https://dblp.org/rec/conf/cade/HoderR0V16.html); [arXiv](https://arxiv.org/abs/1604.08055)
- **Definition.** Lookahead "estimates (looks ahead) the effect of selecting a particular literal on the number of immediate children of the given clause and selects to minimize this value" — [arXiv abstract](https://arxiv.org/abs/1604.08055)
- **Estimate.** estimate(l) = Σᵢ |Tᵢ[l]| over the term indexes T₁..Tₙ built on the current active clauses. Vampire uses two superposition indexes and one binary-resolution index. Equality resolution is counted; factoring is not, because it is too costly. The estimate is an overestimate: ordering side conditions after unification are not checked, and children later deleted by retention tests are still counted — [ar5iv full text](https://ar5iv.labs.arxiv.org/html/1604.08055)
- **Two orders.** ⊳lmin prefers fewer children; ⊳lmax prefers more children and is included as a sanity check the authors expected to do badly. Ties are broken by a secondary quality order (⊳3) and then arbitrarily but deterministically. Vampire numbering: 11 = complete lmin, 12 = complete lmax, 1011/1012 = their incomplete versions — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)
- **Completeness condition used.** A selection is complete if it selects either a negative literal or all maximal literals. In the complete lookahead variant, lookahead chooses among negative literals. If there are no negative literals, all maximal literals are selected and no lookahead is done. The paper notes this misses cases where selecting all maximal literals would give fewer children — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)
- **Cost and implementation.** Index queries return iterators, so the minimum can be found by advancing all iterators in lockstep and stopping as soon as one is exhausted. This works for minimisation; maximisation must exhaust all but one iterator. Selection is computed when a clause is activated (moved from passive to active), so that the estimate is as accurate as possible. Measured overhead as a share of proof-search time — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055):
  - quality-order selection: about 0.1%
  - complete lookahead: about 1.74%
  - incomplete lookahead: about 4.27%
- **Experimental setup.** TPTP v6.3.0 FOF+CNF problems, excluding unit-equality problems and those rated 0.0: 11,107 problems. Vampire ran with discount saturation, age:weight ratio 1:5 and AVATAR, 10 s per strategy–problem pair, on StarExec (Intel Xeon 2.4 GHz, 3 GB). 23 selection functions were compared — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)
- **Results with AVATAR on.** 5621 unsatisfiable problems were solved by at least one strategy. Solved / % / unique — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055):

  | Strategy | Solved | % | Unique |
  |---|---|---|---|
  | 1011 (incomplete lookahead) | 4718 | 83.9 | 156 |
  | 1010 | 4461 | 79.3 | 31 |
  | 11 (complete lookahead) | 4333 | 77.0 | 26 |
  | 1002 | 4327 | 76.9 | 62 |
  | 10 | 4226 | 75.1 | 8 |
  | 12 (complete lmax) | 3308 | 58.8 | 3 |
  | 1012 (incomplete lmax) | 2532 | 45.0 | 5 |
- **Children per clause.** The paper reports average children per activated clause; 1011: 14.2 (solved runs) and 19.9 (all runs); 11: 16.5 and 13.6. So lookahead does not have the lowest children count on every statistic. In solved runs, the incomplete strategies violated the completeness condition on 13.3% (1011) and 12.1% (1010) of selections — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055) (the summarising agent flagged that the text's claim of "smallest child count" is not supported in every column)
- **Results with AVATAR off.** 1010 solved the most problems (4289, 80.0%); 1011 was second (4255, 79.4%, 104 unique) but had the highest u-score (412.7) — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)
- **Satisfiable problems.**
  - AVATAR on, 287 problems: E's SelectDiffNegLit (33) 248, SPASS-style (22) 247, complete lookahead (11) 246, maximal (1) 238.
  - AVATAR off, 207 problems: complete lookahead 11 was first with 195 (94.2%).
  - Incomplete selections cannot establish satisfiability: Vampire returns Unknown when it saturates under them — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)
- **Dynamic, not a fixed function.** The ordering underlying lookahead changes during search; footnote 5 says it is not a preorder in the usual sense. The same clause may get a different selection if it re-enters the search space — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)
- **Portfolio value.** In Vampire's strategy-schedule data (TPTP 6.1.0, 786k proofs, more than 160 CPU-years), 151 problems were solved only by selection 11 and 78 only by 1011. The authors conclude that both lookahead and incomplete selections are needed in a portfolio — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055) (the table extraction was partly garbled; values as read)
- **No other static variant found.** The paper defines static "quality" selections built from literal preorders (weight, polarity/equality, variable counts; strategies 2, 3, 4, 10). It also re-implements SPASS (20–22) and E (30–35, e.g. SelectNegativeLiterals, SelectSmallestNegLit, SelectDiffNegLit, SelectOptimalLit) selections. I found no published static or precomputed lookahead variant — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)

### Inferences
- **In TRP++ the lookahead estimate is cheap.** For propositional clauses, "unifiable partners" reduces to counting active clauses in which the complementary literal (here, positive p for a selected ¬p) is eligible: the maximal literal in a clause with no selection, or in TRP++ a next-state maximal literal in a step clause. A per-proposition counter of eligible positive occurrences in the active set gives the estimate in O(1) per candidate literal. This is cheaper than Vampire's term-index queries.
- **Making it a fixed function.** As implemented in Vampire, lookahead is not a fixed function of the clause. It can be made one in TRP++ in two ways:
  - (a) Static lookahead: compute the occurrence counts once from the input clause set, before saturation, then freeze a proposition priority ("prefer the negative literal whose proposition has the fewest eligible positive occurrences in the input"). This fits the existing "chosen from proposition/sign" design exactly, as a new ranking option.
  - (b) Memoised lookahead: decide each clause's selection at first activation and store it with the clause, so a re-derived identical clause gets the same selection. Whether (b) satisfies the TRP++ completeness proof depends on whether the proof needs selection to be a function on *all* clauses, including clauses regenerated after deletion and clauses created across successive loop-search saturations. Since the TRP++ proof (Bachmair–Ganzinger style, see sibling notes in "Selection in temporal resolution") assumes a fixed function, (a) is the safe choice. Option (b) would need a check of the proof.
- **Satisfiable inputs.** Only complete variants are usable, because satisfiability must be concluded from saturation. Hoder et al. found complete lookahead 11 to be the best or near-best selection on satisfiable TPTP problems. That is the most relevant evidence for TRP++, where satisfiable LTL instances need full saturation.

### Gaps
- I found no published evaluation of a static (precomputed) lookahead, and no completeness proof for lookahead as a dynamic selection in ordered resolution.
- I found no lookahead results on propositional or temporal inputs.

---

## Q2. Machine-learned clause/literal selection (ENIGMA, Deepire, learned heuristics in E/Vampire); has learned literal selection been tried?

### Takeaway
Machine learning for saturation provers has targeted clause selection (ENIGMA in E; Deepire and neural clause-selection queues in Vampire), symbol precedence, i.e. term ordering (Neural Precedence Recommender), and symbol weights. I found no published work that learns the literal selection function itself. The closest analogue for TRP++ is the Neural Precedence Recommender. It learns one cost per symbol and sorts symbols by cost to get a fixed precedence, computed once before proof search. That is structurally the same object as a TRP++ atom ordering or proposition-priority selection.

### Cited Findings
- **Survey by the Vampire group.** M. Suda, F. Bártek, "Boosting Vampire with Neural Networks", invited paper, CEUR-WS Vol-4116 (published 2025-12-02). It identifies heuristic choice points in Vampire and replaces them with neural models trained on prior prover runs. It discusses clause selection and the term ordering: the ordering, "together with a literal selection function", constrains inferences. The extracted text does not describe any learned literal selection — [CEUR-WS](https://ceur-ws.org/Vol-4116/invited2.pdf)
- **Neural Precedence Recommender (NPR).**
  - Bibliography: F. Bártek, M. Suda, "Neural Precedence Recommender", CADE-28, LNCS 12699, Springer 2021, pp. 525–542, DOI 10.1007/978-3-030-79876-5_30. A graph neural network (GNN) assigns a cost c(s) to every symbol, and the recommended precedence sorts symbols by cost — [Springer](https://link.springer.com/chapter/10.1007/978-3-030-79876-5_30); [CEUR survey](https://ceur-ws.org/Vol-4116/invited2.pdf)
  - Training: on TPTP problems with randomly sampled pairs of precedences; precedence π is "better" than ρ if Vampire solves the problem in fewer saturation-loop iterations. The symbol costs define a precedence cost C(π) = Σᵢ i·c(π(i)), and C-minimising precedences are exactly the cost-sorted ones; training uses binary cross-entropy on pairs — [CEUR survey](https://ceur-ws.org/Vol-4116/invited2.pdf)
  - Use and result: the precedence is fixed for the whole proof attempt, so the GNN runs once per problem. It beat a state-of-the-art precedence heuristic by more than 4% on unseen problems — [CEUR survey](https://ceur-ws.org/Vol-4116/invited2.pdf); [Springer abstract](https://link.springer.com/chapter/10.1007/978-3-030-79876-5_30)
- **Clause Weight Recommender (CWR).** Like ENIGMA and Deepire it targets clause selection, but it only learns per-symbol weights for the clause-weight criterion, again with a single GNN call at the start of proof search — [CEUR survey](https://ceur-ws.org/Vol-4116/invited2.pdf)
- **Neural clause selection with reinforcement learning.** In Vampire 4.9.13, an RL-trained neural clause-selection queue improved on Vampire's default strategy by about 20% on TPTP under a short CPU-instruction limit — [arXiv 2503.07792](https://arxiv.org/pdf/2503.07792); [Springer chapter](https://link.springer.com/chapter/10.1007/978-3-031-99984-0_22)
- **Search for learned literal selection.** A targeted search found no publication on learned or neural literal selection in Vampire or E. Lookahead (Q1) is the most sophisticated literal selection published for Vampire, and it is hand-designed — [Hoder et al. arXiv](https://arxiv.org/html/1604.08055v1); [CEUR survey](https://ceur-ws.org/Vol-4116/invited2.pdf)

### Inferences
- **NPR's recipe transfers to TRP++ almost unchanged, and needs no neural network at TRP++'s scale.** Sample random proposition orderings or priorities per benchmark. Record generated-clause counts. Learn per-proposition costs from simple features (positive/negative occurrence counts, occurrence in step-clause next parts, occurrence in eventualities) with pairwise ranking. Sort by cost. The result is a fixed ordering/selection, so completeness is preserved by construction.
- **Cheaper alternative.** Per-instance random sampling of orderings (a portfolio over seeds) on the Schuppan ATVA'11 set would directly measure how much the ordering or selection matters. That is a prerequisite before investing in learning.

### Gaps
- I found no learned literal-selection work (not confirmed absent; my search was not exhaustive).
- ENIGMA and Deepire primary papers were not fetched; I have no numbers for them beyond the survey's mention.

---

## Q3. Choosing the atom (variable) ordering to minimise resolution: directional resolution / bucket elimination, induced width heuristics, BVE ordering, and exact SAT/MaxSAT computation of elimination orders/treewidth

### Takeaway
For plain propositional CNF, saturating along a variable ordering o is directional resolution (DR, i.e. bucket elimination). Its output size is bounded by n·3^(w*_o+1) clauses and its time by O(n·9^(w*_o)), where w*_o is the induced width of the interaction graph along o. Choosing o to minimise w*_o is NP-hard (it is treewidth). In practice greedy min-degree, min-fill or min-width orderings are used, and they scale to thousands of variables. Exact SAT encodings (Samer & Veith 2009, improved by Bannach et al.) and MaxSAT encodings (Berg, Järvisalo et al.) compute optimal elimination orderings only for graphs of about 100 vertices. SAT-based local improvement of a greedy ordering (Fichte, Lodha & Szeider 2017) bridges the gap.

### Cited Findings
- **Bibliography.** I. Rish, R. Dechter, "Resolution versus Search: Two Strategies for SAT", Journal of Automated Reasoning 24(1–2), 2000, DOI 10.1023/A:1006303512524. The companion paper is R. Dechter, I. Rish, "Directional Resolution: The Davis–Putnam Procedure, Revisited", KR 1994 — [DOI](https://www.doi.org/10.1023/A:1006303512524); [PDF mirror](https://www.cse.sc.edu/~mgv/csce582sp24/links/R80.pdf); [UCI page](https://ics.uci.edu/~dechter/publications/r80.html)
- **DR algorithm.** Bucket i holds the clauses whose highest literal is Qᵢ. For i = n down to 1, resolve every pair (α∨Qᵢ), (β∨¬Qᵢ) in bucket i and put each resolvent into the bucket of its highest variable. The result is the directional extension E_o(φ). The authors note that "ordered resolution" can be viewed as a first-order version of DR — [Rish & Dechter PDF](https://www.cse.sc.edu/~mgv/csce582sp24/links/R80.pdf)
- **Complexity (Theorem 4).** Given ordering o, the time complexity of DR is O(n·9^(w*_o)) and |E_o(φ)| ≤ n·3^(w*_o+1) clauses. Each bucket holds at most 3^(k+1) clauses when w*_o = k. Theories with bounded w*_o are tractable. Theorem 3 gives time O(n·|E_o(φ)|²) — [Rish & Dechter PDF](https://www.cse.sc.edu/~mgv/csce582sp24/links/R80.pdf)
- **Model generation (Theorem 2).** Given E_o(φ) of a satisfiable theory, a model is produced backtrack-free in time O(|E_o(φ)|) — [Rish & Dechter PDF](https://www.cse.sc.edu/~mgv/csce582sp24/links/R80.pdf)
- **Effect of ordering, worked example.** For the same theory, DR generates 3 new 3-literal clauses along one ordering but a single binary clause along another — [Rish & Dechter PDF](https://www.cse.sc.edu/~mgv/csce582sp24/links/R80.pdf)
- **Diversity bound.** Induced diversity div*(o) bounds the clauses generated per bucket, giving |E_o(φ)| ≤ |φ| + n·div*(o). However, computing div*(o) is generally not polynomial — [Rish & Dechter PDF](https://www.cse.sc.edu/~mgv/csce582sp24/links/R80.pdf)
- **Ordering heuristics (Section 4.3).** Finding a minimum-induced-width ordering is NP-hard, and so is minimum induced diversity. The polynomial greedy heuristics are — [Rish & Dechter PDF](https://www.cse.sc.edu/~mgv/csce582sp24/links/R80.pdf):
  - min-width: repeatedly place last the vertex of smallest degree, and delete it.
  - min-degree: the same, but connect the vertex's neighbours before deleting it.
  - min-diversity: Theorem 8, time O(n²·c).
  - max-cardinality.

  min-degree "usually yields lower-w* orderings" than min-width. Ties are broken randomly.
- **Experiments: chains.** On 3-CNF chains (25 sub-theories of 5 variables, 125 variables, 299–549 clauses, 20 instances per row, min-diversity ordering, average w* about 5.2–5.5), DR took 1.4–4.0 s and generated 99–135 new clauses per instance. DP-backtracking averaged up to 9945.7 s with 908,861 dead-ends on the 349-clause row, where 70% of instances were satisfiable. The min-width ordering "may significantly improve" performance compared with the input ordering — [Rish & Dechter PDF](https://www.cse.sc.edu/~mgv/csce582sp24/links/R80.pdf)
- **Experiments: uniform random 3-CNF.** DR is exponential already at 20 variables and often ran out of memory on larger problems. Bounded resolution BDR(3) as preprocessing gave about 10% speed-up for DP at 150–250 variables (e.g. 929.9 s → 830.5 s at 250 variables). On aim-100-2_0-no-1 (w* = 54):
  - DR ran out of memory;
  - DP took more than 8000 s and Tableau more than 2000 s;
  - BDR-DP(3) took 0.9 s and cut dead-ends from more than 10⁸ to 5.

  [Rish & Dechter PDF](https://www.cse.sc.edu/~mgv/csce582sp24/links/R80.pdf)
- **BVE scheduling in CaDiCaL (modern bounded variable elimination).**
  - Variables are scheduled by score = elimprod·(pos·neg) + elimsum·(pos+neg), from the occurrence counts of each polarity; higher scores are tried first; a pure variable gets −(count).
  - A variable is eliminated only if the number of non-tautological resolvents ≤ pos + neg + elimbound, with elimbound = 0 meaning no increase in clause count.
  - Variables with both pos and neg above `elimocclim` are skipped.

  [CaDiCaL elim.cpp source](https://docs.rs/crate/rustsat-cadical/latest/source/cppsrc/src/elim.cpp)
- **SatELite.** N. Eén, A. Biere, "Effective Preprocessing in SAT through Variable and Clause Elimination", SAT 2005, LNCS 3569. It introduced bounded variable elimination combined with subsumption and self-subsuming resolution, bounded so that the clause set does not grow — [PDF](https://khoury.northeastern.edu/~pete/courses/Decision-Procedures/2007-Fall/readings/Een_Biere_Preprocessing_SAT_Var_Clause_Elimination.pdf); [Chalmers record](https://research.chalmers.se/en/publication/115015)
- **Exact SAT encoding.** M. Samer, H. Veith, "Encoding Treewidth into SAT", SAT 2009, LNCS 5584, pp. 45–50, DOI 10.1007/978-3-642-02777-2_6. It encodes "treewidth ≤ k" as CNF using the elimination-ordering characterisation: one Boolean per vertex pair for relative order, transitivity clauses, fill-in edges, and a cardinality constraint on the number of later neighbours — [Springer](https://link.springer.com/doi/10.1007/978-3-642-02777-2_6); [Fichte et al. TR](https://www.ac.tuwien.ac.at/files/tr/ac-tr-17-015.pdf)
- **Scalability of exact methods.** Exact treewidth methods, SAT encodings included, "are limited to rather small graphs with about hundred vertices". Greedy elimination-ordering heuristics "scale up to large graphs with thousands of vertices" but can be far from optimal. Bannach et al.'s improved Samer–Veith solver (Glucose with PBLib cardinality encodings) came third in the PACE 2016 exact treewidth track and was the best SAT-based entry — [Fichte, Lodha, Szeider TR](https://www.ac.tuwien.ac.at/files/tr/ac-tr-17-015.pdf)
- **Benchmark figures.** A later paper reports that the best SAT encoding for treewidth solved only 26 of 39 standard graph instances (900 s per SAT call, 3 h overall timeout) — [Ganian et al., SAT-Encodings for Treecut Width and Treedepth, arXiv 1911.12995](https://arxiv.org/pdf/1911.12995). For special treewidth and pathwidth, a partition-based encoding clearly beat the ordering-based one — [TU Wien TR AC-TR-17-012](https://www.ac.tuwien.ac.at/files/tr/ac-tr-17-012.pdf)
- **SAT-based local improvement.** J. K. Fichte, N. Lodha, S. Szeider, "SAT-Based Local Improvement for Finding Tree Decompositions of Small Width", SAT 2017, LNCS 10491, pp. 401–411. It starts from a greedy decomposition, repeatedly takes a subtree around a largest bag up to a local budget of lb vertices, and re-solves it exactly with the SAT encoding. Budgets lb = 100 and 125 worked best, and the SAT local solver gave the best results — [TU Wien TR](https://www.ac.tuwien.ac.at/files/tr/ac-tr-17-015.pdf); [Springer](https://link.springer.com/10.1007/978-3-319-66263-3_25)
- **MaxSAT.** J. Berg, M. Järvisalo, B. Malone, "Learning Optimal Bounded Treewidth Bayesian Networks via Maximum Satisfiability", AISTATS 2014, PMLR 33, pp. 86–95. It extends the Samer–Veith encoding into a weighted MaxSAT formulation and reports better scaling than a recent exact dynamic-programming algorithm — [PMLR](https://proceedings.mlr.press/v33/berg14.html); [PDF](https://www.cs.helsinki.fi/u/mjarvisa/papers/berg-jarvisalo-malone.aistats14.pdf). Berg & Järvisalo also have an ICTAI 2014 paper on SAT/MaxSAT for treewidth problems — [PDF](https://www.cs.helsinki.fi/u/jezberg/papers/ICTAI2014_Berg_Jarvisalo.pdf) (not read in full)

### Inferences
- **Ordered resolution and DR.** For propositional clause sets without selection, ordered resolution with atom ordering ≻ resolves only on maximal atoms. Its saturation (up to redundancy deletion) therefore corresponds to directional resolution along ≻, eliminating the largest atom first. So the bound n·3^(w*+1) and the heuristics min-degree/min-fill apply directly to choosing TRP++'s atom ordering for the universal part.
- **Building the interaction graph for TRP++.** Inference: the natural graph has one vertex per proposition and an edge between propositions co-occurring in a clause, where a step clause P → ○Q contributes the propositions of P and Q together. Edges from eventualities and loop-search clauses would also need adding. The bound is only heuristic for the temporal calculus. Step resolution and loop search generate clauses whose structure DR theory does not cover, and loop search runs repeated saturations with added clauses. The ordering is fixed across those saturations, so it should be computed once from the full SNF.
- **Practical recipe (my suggestion, not from a source).**
  1. Compute min-fill or min-degree on the proposition interaction graph. This takes milliseconds.
  2. Optionally improve it with a SAT treewidth solver if the graph has no more than about 100 propositions, or with local improvement for larger graphs.
  3. Use the elimination order reversed as the precedence: eliminate first means largest.

  The cost of the exact computation is plausible only for small instances. Most of the Schuppan benchmarks may have more propositions than that, which needs checking.
- **Relevance depends on structure.** Treewidth-minimising orders help most on structured, low-w* inputs, like chains. On random-like inputs DR is exponential whatever the ordering. The gain on the benchmark set is therefore an empirical question.
- **BVE criterion as a selection score.** The BVE criterion "resolvents ≤ pos + neg" is a cheap per-proposition score. A static priority "select or order first the propositions with the smallest pos·neg" is the CaDiCaL-style analogue of fewest children.

### Gaps
- I found no paper applying treewidth or elimination-order optimisation to choose the precedence in a saturation prover (ordered resolution or superposition), nor in temporal resolution.
- Exact numbers for Samer–Veith 2009 itself (graph sizes and times) were not obtained.
- Rish & Dechter's tables for orderings other than min-diversity were not extracted beyond the qualitative statement.

---

## Q4. Optimising the literal selection or ordering with SAT/MaxSAT/ILP to minimise saturation size; estimating resolvents per selection choice

### Takeaway
I found no published work that uses SAT, MaxSAT or ILP to choose a literal selection function, or a precedence, to minimise the size of a resolution saturation. The established ways to estimate resolvents per choice are:
- lookahead's unification-partner counts (Q1);
- BVE's occurrence product and bounded resolvent count (Q3);
- DR's induced-width and diversity bounds (Q3).

Exact optimisation over orderings is only practical through the treewidth proxy, and only for about 100 atoms.

### Cited Findings
- **Fewest children.** Lookahead is the published "fewest children" heuristic for literal selection. It counts potential partners in the active set, not true children, and so overestimates — [Hoder et al., ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)
- **Bounded elimination.** BVE's "eliminate x only if non-tautological resolvents ≤ occurrences" is the standard per-variable count of resolvents before committing to an elimination step. It is computed exactly by trial resolution, with an occurrence limit to bound the cost — [CaDiCaL elim.cpp](https://docs.rs/crate/rustsat-cadical/latest/source/cppsrc/src/elim.cpp)
- **Diversity bound.** Diversity bounds clauses generated per bucket, but computing induced diversity for an ordering is generally not polynomial — [Rish & Dechter PDF](https://www.cse.sc.edu/~mgv/csce582sp24/links/R80.pdf)
- **Static ordering choice is learned, not optimised.** In saturation provers, the state of the art for choosing a static ordering is learned (NPR, about 4% gain) or portfolio-based, not optimised with SAT — [CEUR survey](https://ceur-ws.org/Vol-4116/invited2.pdf)
- **Local improvement.** SAT encodings are used to optimise elimination orderings locally inside a heuristic framework (Fichte et al.), which is the nearest practical template — [TU Wien TR](https://www.ac.tuwien.ac.at/files/tr/ac-tr-17-015.pdf)

### Inferences
- **The exact problem is likely too hard to encode.** Inference, with no source: "find the selection function or ordering minimising the number of clauses generated by saturation" is a meta-problem over the whole saturation. An exact SAT/MaxSAT encoding would have to represent every potentially derivable clause, which is exponential in the number of atoms. The decision version is plausibly at least NP-hard, and likely harder, because it requires simulating saturation. Encoding it exactly is not realistic beyond toy sizes.
- **Feasible surrogate optimisations.**
  - (i) Minimise the induced width or fill-in of the proposition interaction graph: SAT/MaxSAT treewidth, about 100 vertices exact.
  - (ii) Choose a selection that minimises a static one-step estimate. One example: per proposition p, the number of input clauses in which p is eligible positively, times the number of clauses in which ¬p would be selected. As a weighted assignment problem (each clause picks one negative literal; cost depends on how many clauses select the same proposition), this could be posed as MaxSAT or ILP. But a greedy rank by occurrence counts is probably about as good, and the one-step estimate ignores later generations.
  - (iii) Empirical search: random restarts or a portfolio over orderings/selections, as in Vampire's strategy schedules and the NPR training data.
- **Constraint for TRP++.** Any such precomputation must output a fixed function, e.g. a proposition priority plus sign rule, restricted in step clauses to next-state literals. Surrogates (i)–(iii) all output such functions.

### Gaps
- I found no SAT/MaxSAT/ILP optimisation of selection or precedence for saturation size.
- I found no study of how well one-step resolvent estimates predict final saturation size.

---

## Q5. Semantic resolution and model-based selection (Slagle; hyperresolution as semantic resolution; models from a SAT solver): completeness and performance, especially on satisfiable inputs

### Takeaway
Semantic resolution (Slagle 1967) restricts resolution using a fixed interpretation I: every inference must involve a clause false in I, or equivalently, literals true in I are never resolved on in certain parents. It is complete for any I. Positive hyperresolution is the special case where I makes all atoms false. For TRP++ this means: selecting, in each clause, literals false in a fixed model M (obtained, e.g., from a SAT solver on part of the clause set) gives a fixed selection, compatible with the fixed-function requirement. Modern model-guided calculi (Inst-Gen with semantic selection, SGGS) use models dynamically and have their own completeness proofs. I found no performance study of SAT-model-derived selection inside ordered resolution.

### Cited Findings
- **Slagle 1967.** J. R. Slagle, "Automatic Theorem Proving With Renamable and Semantic Resolution", Journal of the ACM 14(4):687–697, October 1967, DOI 10.1145/321420.321428. Renamable and semantic resolution are defined and shown to be identical. The completeness theorems for ordinary, hyper- and set-of-support resolution follow from a slightly more general form of the semantic-resolution completeness theorem. The paper compares a semantic resolution program with hyperresolution and set-of-support programs — [JACM bibliography](https://projects.csail.mit.edu/jacm/References/slagle1967:687.html); [DBLP](https://dblp.org/rec/journals/jacm/Slagle67); [Springer reprint abstract](https://link.springer.com/chapter/10.1007/978-3-642-81955-1_4)
- **Hyperresolution as semantic resolution.** Hyperresolution is the case where I contains all negative literals (positive hyperresolution) or all positive literals — [search-snippet summary of a later survey; Baumgartner arXiv 1502.02535](https://arxiv.org/pdf/1502.02535) (I did not verify against Slagle's text)
- **SCOTT.** FINDER supplies OTTER with a guide model, used for an extended set-of-support strategy in which at least one parent of each resolution step must be false in the guide model — [Baumgartner, "On First-Order Model-Based Reasoning", arXiv 1502.02535](https://arxiv.org/pdf/1502.02535)
- **SGGS (Bonacina & Plaisted).** Semantically guided by a fixed initial interpretation I, like semantic resolution, and goal-sensitive like set-of-support. I-false literals are preferred for selection; an I-true literal is selected only in a clause whose literals are all I-true — [Baumgartner arXiv 1502.02535](https://arxiv.org/pdf/1502.02535); [PAAR 2014 SGGS paper](https://iris.univr.it/retrieve/79553000-9e9b-4a65-9cb3-8a7311abf9b8/PAAR-FLOC2014sggs.pdf)
- **Inst-Gen with semantic selection (SInst-Gen).** H. Ganzinger, K. Korovin, "New Directions in Instantiation-Based Theorem Proving", LICS 2003. In SInst-Gen the selection picks, in each clause, a literal true in the current propositional model of the ground abstraction, computed by a SAT solver. Ganzinger and Korovin proved this complete. If the clause set is Inst-Gen-saturated and the abstraction is satisfiable, there is no conflict among selected literals, so a model can be extracted. The selection changes as the SAT model changes, so it is dynamic — [Ganzinger & Korovin LICS 2003 PDF](https://people.mpi-inf.mpg.de/~hg/papers/conferences/_03LICS.pdf); [Korovin ARW 2012](https://korovin.gitlab.io/pub/arw_2012.pdf)
- **Hybrid of semantic selection and ordered resolution.** One system, from Lynch's group at Clarkson, combines SInst-Gen with ordered resolution: clauses in one set go to a SAT solver, inferences on the other are resolution steps; completeness is proved — [Clarkson PDF](https://lin-web.clarkson.edu/~clynch/PAPERS/20092.pdf) (not read in full)
- **Static vs dynamic completeness.** In the saturation framework of Waldmann, Tourret, Robillard & Blanchette (JAR 2022), the selection function fsel is a fixed parameter of the calculus. Extending it to ground clauses requires intersections of lifted redundancy criteria, and the needed ground selection depends on the saturated set N, so the simple lifting theorem does not apply. The framework does not treat a selection function that changes during a derivation — [Waldmann et al., JAR 2022](https://link.springer.com/content/pdf/10.1007/s10817-022-09621-7.pdf)

### Inferences
- **Model-based selection fits the TRP++ requirement.** Compute a model M once, e.g. with a SAT solver on the initial and universal clauses, with next-state literals renamed to fresh atoms for step clauses. Then select in each clause the negative literal(s) false in M. Equivalently, after renaming atoms so that M is all-false, this is a selection of negative literals, which is exactly the "select a negative literal" form TRP++'s fixed selection supports.
  - The restriction to one negative literal per clause, chosen by proposition/sign, can be kept: use M only to rank propositions (e.g. prefer ¬p where M(p) = true, so the selected literal is false in M).
  - Because M is computed before saturation and never changes, the selection is a fixed function.
  - In step clauses only next-state literals may be selected, so M's values on the next-state copies should drive the choice there.
- **Possible benefit on satisfiable inputs (speculative).** If M satisfies the whole clause set, every clause has an M-true literal. Semantic-resolution intuition suggests saturation then concentrates on M-false parts and may stay small. Without the temporal part, though, M is only a model of a fragment. I found no measurement of this effect.
- **Why SInst-Gen-style dynamics do not carry over.** SInst-Gen re-selects whenever the SAT model changes. Its completeness proof is specific to instance generation, not to ordered resolution, so it does not license a changing selection in TRP++.
- **Relation to existing TRP++ options.** "Select a negative literal" in every clause, uniformly, is the all-false model, i.e. the hyperresolution-like extreme. A SAT-model-based polarity choice generalises the sign part of the current none/largest/smallest/random options.

### Gaps
- I found no empirical comparison of SAT-model-guided literal selection against syntactic selection in ordered resolution, nor any on satisfiable inputs.
- Slagle's full text was not read. The exact hyperresolution correspondence is as reported by secondary sources.
- The Clarkson hybrid paper's authors, title and venue were not confirmed (only the PDF URL).
