# Unsatisfiable cores and MUSes (propositional first, LTL second) and how they could speed up TRP++

Scope note: the coordinator asked for the notes to centre on the propositional SAT MUS literature, with LTL core work kept short. Sections 1–4 cover SAT MUSes and core-guided reasoning. Section 5 covers LTL cores. Section 6 lists transferable ideas for TRP++.

Sourcing conventions:
- Items marked **[read]** were checked against the full text in this session. That covers Schuppan's Acta Informatica and QAPL papers, Belov and Marques-Silva FMCAD'11, the opening of Nadel, Ryvchin and Strichman FMCAD'13, Li et al. HVC'15, and Roveri et al. arXiv 2203.04834.
- Items marked **[meta]** were checked only against abstracts, search snippets or bibliographic metadata.
- Items marked **[bg]** are standard results stated from background knowledge. Their links go to DOIs or DBLP searches but were not re-read here. The report writer should treat [bg] bibliographic details (pages, volume numbers) as needing a check.

---

## 1. Propositional cores, MUSes, MCSes and the hitting-set duality

### Takeaway
An unsatisfiable core (US/UC) is any unsatisfiable subset of a CNF. A MUS is a subset-minimal one. A MCS is a minimal set of clauses whose removal restores satisfiability. MUSes and MCSes are minimal hitting sets of each other, and this duality drives almost every enumeration and smallest-MUS algorithm. Solvers give a cheap core "for free". Getting a minimal one costs O(|core|) extra SAT calls, reduced in practice by clause-set refinement and model rotation.

### Cited Findings
- Definitions as used by modern extractors: an unsatisfiable subformula (core) is an unsatisfiable subset of the clauses. A MUS is a core from which removing any clause makes it satisfiable **[read]** — [Nadel, Ryvchin, Strichman, "Efficient MUS Extraction with Resolution", FMCAD 2013](https://www.cs.utexas.edu/users/hunt/FMCAD/FMCAD13/papers/12-Efficient-MUS-Extraction.pdf)
- **Transition/necessary clause.** A clause C of an unsatisfiable F is necessary (transition) iff F \ {C} is satisfiable. Every MUS contains all necessary clauses. A model h of F \ {C} is a *witness* that C is necessary **[read]** — [Belov & Marques-Silva, "Accelerating MUS Extraction with Recursive Model Rotation", FMCAD 2011, pp. 37–40](https://www.cs.utexas.edu/~hunt/FMCAD/FMCAD11/papers/74.pdf)
- **Proposition 3 (Belov & Marques-Silva 2011).** For any assignment h, the set Unsat(F,h) of clauses falsified by h contains at least one clause from every MUS of F. The reason: otherwise F \ Unsat(F,h) would contain a MUS but be satisfied by h. So every assignment's falsified set is a hitting set of the MUSes, i.e. a correction set. The paper uses this as a clause-ordering heuristic: try to remove clauses from Unsat(F,h) next **[read]** — [Belov & Marques-Silva FMCAD 2011](https://www.cs.utexas.edu/~hunt/FMCAD/FMCAD11/papers/74.pdf)
- **MUS/MCS duality.** The set of MUSes and the set of MCSes are minimal hitting sets of each other. The duality goes back to Reiter's diagnosis theory. CAMUS uses it by enumerating all MCSes and then computing hitting sets to get all MUSes **[bg]** — [Liffiton & Sakallah, "Algorithms for computing minimal unsatisfiable subsets of constraints", J. Automated Reasoning 40(1):1–33, 2008](https://dblp.org/search?q=Algorithms+for+computing+minimal+unsatisfiable+subsets+of+constraints)
- Survey and monotone-predicate view: MUS, MCS, MSS (maximal satisfiable subset), prime implicants and backbones are all instances of "minimal sets over monotone predicates" (MSMP). The same algorithm skeletons (deletion, insertion, QuickXplain, dichotomic, progression) apply to all of them **[meta]** — [Marques-Silva, Janota, Belov, "Minimal Sets over Monotone Predicates in Boolean Formulae", CAV 2013, LNCS 8044](https://link.springer.com/content/pdf/10.1007/978-3-642-39799-8_39.pdf)
- Handbook-level background: Kleine Büning & Kullmann, "Minimal Unsatisfiability and Autarkies", Handbook of Satisfiability (2009; 2nd ed. 2021), covers theory (deficiency, autarkies, complexity). Deciding whether a formula is a MUS is D^P-complete **[bg]** — [DBLP search](https://dblp.org/search?q=Minimal+Unsatisfiability+and+Autarkies)
- Survey of algorithms and applications: J. Marques-Silva, "Minimal Unsatisfiability: Models, Algorithms and Applications", ISMVL 2010 **[bg]** — [DBLP search](https://dblp.org/search?q=Minimal+Unsatisfiability+Models+Algorithms+and+Applications)

### Inferences
- For TRP++, Proposition 3 is the key bridge. **Any model of a relaxation of the problem says which constraints must contribute to every refutation.** The analogue is a lasso model of all SNF clauses except some, or a SAT model of a bounded unrolling that falsifies some clauses. This makes models (cheap on satisfiable and near-satisfiable inputs) as informative as cores.

### Gaps
- I did not obtain the Handbook MUS chapter text, so no chapter or page numbers.

---

## 2. Getting cores from CDCL solvers, MUS extraction algorithms, and their costs

### Takeaway
There are two ways to get a cheap core. The first is assumption/selector literals: add a fresh selector to each clause or group and read the failed assumptions, as MiniSat's `analyzeFinal` does. The second is a resolution-proof trace: zChaff or Zhang–Malik style, or DRAT-trim cores. Neither core is minimal. The state of the art for one MUS is deletion-based search with incremental SAT, clause-set refinement and (recursive) model rotation, as in MUSer2. Resolution-based HaifaMUC with path strengthening and eager rotation outperformed MUSer2 in 2013. On the 500 SAT-Competition-2011 MUS-track instances, MUSer2 + RMR solved 490 within 1200 s.

### Cited Findings
**Cheap cores from a single SAT call**
- Two implementation styles. *Resolution-based* extraction relies on the proof the solver keeps to detect the core at each step. *Assumption-based* extraction adds a new assumption literal to each clause and reads the core off the assumptions. Earlier work found the resolution-based style faster, "mainly because of the overhead of maintaining assumption literals" **[read]** — [Nadel, Ryvchin, Strichman FMCAD 2013](https://www.cs.utexas.edu/users/hunt/FMCAD/FMCAD13/papers/12-Efficient-MUS-Extraction.pdf)
- Proof-trace cores and iterating "core of the core" to shrink them: Zhang & Malik, "Extracting small unsatisfiable cores from unsatisfiable Boolean formulas", SAT 2003 **[bg]** — [DBLP search](https://dblp.org/search?q=Extracting+small+unsatisfiable+cores+from+unsatisfiable+Boolean+formulas)
- Assumption interface and final-conflict analysis, which returns the subset of assumptions responsible for UNSAT: Eén & Sörensson, "An Extensible SAT-solver" (MiniSat), SAT 2003. Also "Temporal induction by incremental SAT solving", BMC 2003 **[bg]** — [DBLP search](https://dblp.org/search?q=Een+Sorensson+extensible+SAT-solver)
- Cores from clausal (DRAT) proofs: DRAT-trim can emit the core used in the trimmed proof. MUS extraction from clausal proofs: Belov, Heule, Marques-Silva, "MUS extraction using clausal proofs", SAT 2014 **[bg]** — [DBLP search](https://dblp.org/search?q=MUS+extraction+using+clausal+proofs)

**Single-MUS algorithms**
- **Deletion-based (destructive).** The skeleton used by MUSer2 and HaifaMUC starts with an *approximation stage* that finds a not-necessarily-minimal core with one or more SAT calls. Then it loops: remove a candidate clause c and call SAT. If the result is SAT, c is necessary and goes back marked as such. If UNSAT, c is dropped. Two standard optimisations are used. One is incremental SAT across calls. The other is *clause-set refinement*: on UNSAT, also drop every clause outside the new core **[read]** — [Nadel, Ryvchin, Strichman FMCAD 2013](https://www.cs.utexas.edu/users/hunt/FMCAD/FMCAD13/papers/12-Efficient-MUS-Extraction.pdf)
- **Insertion-based (constructive), dichotomic, QuickXplain.** Insertion grows a set until it becomes unsatisfiable, and the last clause added is necessary. Dichotomic search binary-searches for the transition clause. QuickXplain (Junker, AAAI 2004) is divide-and-conquer and needs O(k·log(n/k)) checks for a MUS of size k out of n. It is a good fit when the MUS is much smaller than the input **[bg]** — [Junker, "QUICKXPLAIN: Preferred Explanations and Relaxations for Over-Constrained Problems", AAAI 2004](https://dblp.org/search?q=QUICKXPLAIN+Junker); unified as MSMP algorithms in [Marques-Silva, Janota, Belov CAV 2013](https://link.springer.com/content/pdf/10.1007/978-3-642-39799-8_39.pdf) **[meta]**
- **HYB and model rotation (MR).** Introduced by Marques-Silva & Lynce, "On improving MUS extraction algorithms", SAT 2011. When a SAT call shows that clause C is necessary with model h, flip each variable of C in h. If exactly one other clause C' becomes falsified, C' is also necessary, and no SAT call is needed **[bg for the original; mechanism read in]** — [Belov & Marques-Silva FMCAD 2011](https://www.cs.utexas.edu/~hunt/FMCAD/FMCAD11/papers/74.pdf)
- **Recursive model rotation (RMR).** The paper notes that the stopping criterion still bounds the total number of rotations by |M|·c_max (M = MUS, c_max = longest clause in M) even when all variables of a clause are rotated. Rotations on different variables of a transition clause give pairwise disjoint sets Unsat(F,h|¬x) (Prop. 2), so recursion finds more necessary clauses **[read]** — [Belov & Marques-Silva FMCAD 2011](https://www.cs.utexas.edu/~hunt/FMCAD/FMCAD11/papers/74.pdf)
- **RMR numbers.**
  - Setup: 500 instances from the SAT Competition 2011 MUS track, pre-trimmed; sources include hardware BMC, FPGA routing, HW/SW verification, equivalence checking, abstraction refinement, design debugging and functional decomposition. Limits were 1200 s and 4 GB on 3 GHz Xeon E5450.
  - Instances solved: MUSer2 without MR 457, with MR 474, with RMR 488, with RMR + reordering 490.
  - On the commonly solved instances, total time was 44,227 / 20,249 / 12,609 / 12,153 s and total SAT calls were 1,741,954 / 797,490 / 570,303 / 570,867.
  - Average MUS size was about 93.4 % of the (already trimmed) input in all variants. MR detected 61.3 % of the transition clauses, RMR about 77.5 %.
  - Scatter plots show 1–3 orders of magnitude speed-ups from RMR over MR on many instances.
  - Per class (no rotation vs RMR): design debugging 103→120 solved of 120, 129,651→4,679 SAT calls, 94.8 % of clauses found by rotation. Intel abstraction-refinement 41→48 solved of 49, 31,640→346 SAT calls, 97.3 % by rotation.
  - Source: **[read]** [Belov & Marques-Silva FMCAD 2011](https://www.cs.utexas.edu/~hunt/FMCAD/FMCAD11/papers/74.pdf)
- RMR has "negligible memory overhead" and uses the SAT solver as a black box, unlike the resolution-based 1MN (Dershowitz–Hanna–Nadel), which needs solver modifications. MUSer2 beat 1MN except on two 4pipe instances, with about 100× on longmult **[read]** — [Belov & Marques-Silva FMCAD 2011](https://www.cs.utexas.edu/~hunt/FMCAD/FMCAD11/papers/74.pdf)
- **MUSer2 system description.** A. Belov and J. Marques-Silva, "MUSer2: An Efficient MUS Extractor", JSAT 8:123–128, 2012. Implements deletion, insertion, dichotomic and QuickXplain-like algorithms, plus group-MUS and variable-MUS modes **[meta]** — [IOS Press](https://content.iospress.com/articles/journal-on-satisfiability-boolean-modeling-and-computation/sat190094); [UL repository](https://researchrepository.ul.ie/articles/journal_contribution/MUSer2_an_efficient_MUS_extractor_system_description/19853791)
- Journal analysis of these techniques: Belov, Lynce, Marques-Silva, "Towards efficient MUS extraction", AI Communications 25(2), 2012 **[meta]** — [IOS Press](https://content.iospress.com/articles/ai-communications/aic523)
- **HaifaMUC (resolution-based).** Its techniques:
  - applies to plain MUS the "MUS-biased search" previously used for group MUS (steer the search to use remainder/necessary clauses rather than candidate clauses);
  - shows model rotation works with resolution-based extraction;
  - introduces *eager rotation* and *path strengthening*.
  - The authors report it then "outperforms leading MUS extractors" **[read: abstract and intro]** — [Nadel, Ryvchin, Strichman FMCAD 2013](https://www.cs.utexas.edu/users/hunt/FMCAD/FMCAD13/papers/12-Efficient-MUS-Extraction.pdf). Earlier: Nadel, "Boosting minimal unsatisfiable core extraction", FMCAD 2010; Ryvchin & Strichman, "Faster extraction of high-level minimal unsatisfiable cores", SAT 2011 **[bg]** — [DBLP search](https://dblp.org/search?q=Boosting+minimal+unsatisfiable+core+extraction)

### Inferences
- The numbers say the cost of a MUS is dominated by the count of SAT calls, which is about |MUS| without rotation. Rotation removes 60–97 % of those calls when models of "F minus one clause" generalise well. That is typical of structured (BMC-like) instances, which is what bounded unrollings of SNF are.
- On BMC-like instances, the solver's raw core plus trimming was already close to the MUS: about 93 % of the trimmed input survived. So a cheap core is often "good enough" for relevance filtering, and full minimisation is mainly worth it for explanation, not for guidance.

### Gaps
- I could not read HaifaMUC's quantitative comparison table from my extraction, so no head-to-head numbers versus MUSer2 are given.
- I did not obtain the MUSer2 JSAT text itself.

---

## 3. Enumeration, smallest MUSes, and group / high-level MUSes

### Takeaway
MARCO enumerates MUSes and MSSes/MCSes online. It does so by keeping a "map" formula over clause-selector variables and using the duality to get seeds. CAMUS goes via all MCSes and hitting sets. FORQES (CP 2015) computes a smallest MUS by implicit minimal hitting-set dualisation. Group/high-level MUS (GMUS) asks for a minimal set of *groups* of clauses given an always-included remainder. This is exactly the right abstraction for "which SNF clauses or eventualities are needed", where each SNF clause becomes one group of time-indexed copies.

### Cited Findings
- **MARCO.** Liffiton, Previti, Malik, Marques-Silva, "Fast, flexible MUS enumeration", Constraints 21(2):223–250, 2016 (earlier: Previti & Marques-Silva, "Partial MUS enumeration", AAAI 2013; Liffiton & Malik CPAIOR 2013). A map solver over indicator variables yields unexplored seeds. Each seed is grown to an MSS (blocking its complement-MCS) or shrunk to a MUS (blocking its supersets). This gives anytime enumeration of both MUSes and MCSes **[bg; PDF host unreachable during session]** — [author PDF](https://sun.iwu.edu/~mliffito/publications/constraints_liffiton_marco.pdf)
- **CAMUS.** Enumerate all MCSes (via an AtMost-k relaxation), then all minimal hitting sets → all MUSes. It does not scale when there are very many MCSes **[bg]** — [Liffiton & Sakallah JAR 2008](https://dblp.org/search?q=Algorithms+for+computing+minimal+unsatisfiable+subsets+of+constraints)
- Later enumerators: ReMUS / MUST (Bendík, Černá et al., e.g. "Recursive online enumeration of all minimal unsatisfiable subsets", ATVA 2018) **[bg]** — [DBLP search](https://dblp.org/search?q=Recursive+online+enumeration+of+all+minimal+unsatisfiable+subsets)
- **Smallest MUS.** FORQES computes a smallest MUS of an unsatisfiable CNF, or a smallest MES of a satisfiable one **[meta]** — [FORQES page](https://alexeyignatiev.github.io/software/forqes); algorithm: Ignatiev, Previti, Liffiton, Marques-Silva, "Smallest MUS Extraction with Minimal Hitting Set Dualization", CP 2015, LNCS 9255 **[meta]** — [DOI](https://unpaywall.org/10.1007/978-3-319-23219-5_13). Earlier branch-and-bound SMUS: Liffiton, Mneimneh, Lynce, Andraus, Marques-Silva, Sakallah, Constraints 14, 2009 **[meta]** — [author PDF](https://sun.iwu.edu/~mliffito/publications/constraints_liffiton_smus.pdf)
- **Group MUS.** Clauses are split into user-given groups ("interesting constraints") plus a remainder that is always kept. A GMUS is a minimal set of groups that, together with the remainder, is unsatisfiable. It is also called a high-level MUS. Plain deletion/resolution algorithms lift to GMUS, and resolution-based GMUS is improved considerably by "MUS-biased search" **[read]** — [Nadel, Ryvchin, Strichman FMCAD 2013](https://www.cs.utexas.edu/users/hunt/FMCAD/FMCAD13/papers/12-Efficient-MUS-Extraction.pdf)
- Group-MUS in an analogous temporal setting (minimal inductive validity cores): the cheap approach IVC_UC takes the UNSAT core of the inductive (k-induction) query over activation literals per model element. It is fast but not guaranteed minimal. IVC_UCBF adds brute-force deletion to reach minimality. FMCAD'16 slides report average sizes of about 12.7 (UC) vs 12.2 (UCBF) elements. Enumerating all minimal IVCs cost about 1.6× finding one minimal IVC on average **[meta]** — [Ghassabani, Whalen, Gacek, "Efficient Generation of All Minimal Inductive Validity Cores", FMCAD 2017](https://cs.utexas.edu/~hunt/FMCAD/FMCAD17/preprints/s2p1.pdf); [FMCAD'16 slides](https://fmcad.forsyte.at/FMCAD16/slides/sf03.pdf); [Kind 2 docs](https://kind.cs.uiowa.edu/kind2_user_docs/v2.1.0/9_other/10_inductive_validity_core.html)

### Inferences
- The IVC result is the closest published analogue to "cores for unbounded temporal proofs from SAT". The cheap core of the *inductive step* query was within about 4 % of minimal on average. This suggests cheap assumption cores over per-SNF-clause groups would already be near-minimal relevance sets.
- MCSes (via MARCO's grow step or via models) are the natural object for "what must I add / saturate next". MUSes say what a refutation uses. MCSes say what every refutation must touch.

### Gaps
- I could not fetch MARCO's experimental tables (host unreachable), so no MARCO vs CAMUS numbers.
- I found no reliable published cost numbers for FORQES in this session.

---

## 4. Core-guided reasoning techniques

### Takeaway
Cores have been used as *guidance* in five settings. (a) Proof-based abstraction in hardware model checking: keep only the latches or gates used in the BMC-k refutation, check the abstraction unboundedly, increase k if needed. (b) Core-guided MaxSAT: relax only clauses in the latest core. (c) Interpolation from resolution proofs. (d) IC3/PDR, which shrinks cubes with assumption cores. (e) Explicit LTL satisfiability: Aalta uses minimal cores to build "conflict sequences" that act like a SAT-driven loop search. Relevance filtering in FO provers (SInE, MePo) is a syntactic analogue with no core involved.

### Cited Findings
- **Proof-based abstraction (PBA).** "uses proofs of unsatisfiability derived from SAT-based bounded model checking as a guide to choosing an abstraction for unbounded model checking". Unlike counterexample-guided refinement, it produces an abstraction that refutes *all* counterexamples up to the bound **[meta]** — [McMillan & Amla, "Automatic Abstraction without Counterexamples", TACAS 2003, LNCS 2619, pp. 2–17](https://researchr.org/publication/McMillanA03)
- The follow-up comparison reports proof-based abstraction substantially more efficient than counterexample-based abstraction and proposes a hybrid **[meta]** — [Amla & McMillan, "A Hybrid of Counterexample-Based and Proof-Based Abstraction", FMCAD 2004](https://www.cs.utexas.edu/~hunt/FMCAD/2004/accepted/38.html)
- A single incremental SAT instance for both PBA and CEGAR, using activation literals per abstracted element **[meta]** — [Eén, Mishchenko, Amla, FMCAD 2010, arXiv:1008.2021](https://arxiv.org/pdf/1008.2021)
- Iterative abstraction using the unsat core at each BMC depth to select the abstract model, with abstractions conservative for LTL properties **[meta]** — Gupta, Ganai, Yang, Ashar, "Iterative abstraction using SAT-based BMC with proof analysis", ICCAD 2003 ([PDF](https://websrv.cecs.uci.edu/~papers/compendium94-03/papers/2003/iccad03/pdffiles/06a_2.pdf); timed out during fetch, so details unverified)
- Model rotation was dramatically effective on the Intel *abstraction-refinement* MUS benchmarks: 97 % of MUS clauses found by rotation, SAT calls 31,640→346. In other words, MUS extraction for PBA-style problems is cheap with modern tools **[read]** — [Belov & Marques-Silva FMCAD 2011](https://www.cs.utexas.edu/~hunt/FMCAD/FMCAD11/papers/74.pdf)
- **Core-guided MaxSAT.** Fu & Malik, "On solving the partial MAX-SAT problem", SAT 2006: repeatedly get a core, relax its soft clauses with fresh relaxation variables plus an at-most-one constraint, repeat. Descendants include WPM1/2, MSU3, OLL and RC2. "Relax only what a core blames" is the general pattern **[bg]** — [DBLP search](https://dblp.org/search?q=On+solving+the+partial+MAX-SAT+problem)
- **Interpolation.** A Craig interpolant can be computed in linear time from the resolution refutation of an A∧B partition of a BMC unrolling. It over-approximates the image and gives a complete unbounded model checker **[bg]** — [McMillan, "Interpolation and SAT-based Model Checking", CAV 2003](https://dblp.org/search?q=Interpolation+and+SAT-based+Model+Checking+McMillan)
- **IC3/PDR.** Inductive generalisation of a blocked cube uses the core of the relative-induction query (failed assumptions) to drop literals. That is a per-query cheap core as a generaliser **[bg]** — [Bradley, "SAT-Based Model Checking without Unrolling", VMCAI 2011](https://dblp.org/search?q=SAT-Based+Model+Checking+without+Unrolling)
- **Aalta (SAT-based explicit LTL satisfiability).** When every pending eventuality ψ is postponed (xnf(φ) ∧ v(ψ) is UNSAT), it takes a minimal unsat core S1 of the current state's conjuncts. It then asks SAT for a successor avoiding S1 (xnf(φ) ∧ ¬X(∧S1)). If that is UNSAT, it takes a core S2, and so on, forming a monotone sequence θ_i = ψ ∧ ∧_{j≤i} S_j that terminates. Example from the paper: the core xnf(Gb) ∧ ¬X(Gb) shows Gb invariant, so F¬b is unfulfillable, and unsatisfiability follows "without constructing more than one state" **[read]** — [Li, Zhu, Pu, Vardi, "SAT-Based Explicit LTL Reasoning", HVC 2015, LNCS 9434](https://dblp.org/search?q=SAT-Based+Explicit+LTL+Reasoning)
- **Aalta results** (Schuppan–Darmawan-style benchmark collection):
  - The unsat-core heuristic is what lets Aalta v2.0 solve all of /trp/N12/ and /forobots/ (mostly unsatisfiable).
  - Satisfiable instances solved: Aalta v2.0 6750, NuXmv-BMCINC 6714, NuXmv-IC3-Klive 6700, Aalta v1.2 6689, ls4 6648, TRP++ 4711.
  - Unsatisfiable instances solved: NuXmv-IC3-Klive 620, Aalta v2.0 617, NuXmv-BMCINC 356, ls4 335, Aalta v1.2 309, TRP++ 307.
  - The authors note Aalta v2.0 "requires large number of SAT calls to identify an unsatisfiable core" and plan to use a dedicated MUS solver.
  - Source: **[read]** [Li et al. HVC 2015](https://dblp.org/search?q=SAT-Based+Explicit+LTL+Reasoning)
- **Relevance filtering in first-order provers.** SInE selects axioms by transitive "trigger" relations over rare symbols, starting from the conjecture. MePo (Meng & Paulson) iteratively adds clauses that share enough relevant symbols. Both are syntactic, not core-based **[bg]** — [Hoder & Voronkov, "Sine Qua Non for Large Theory Reasoning", CADE 2011](https://dblp.org/search?q=Sine+Qua+Non+for+Large+Theory+Reasoning); [Meng & Paulson, "Lightweight relevance filtering for machine-generated resolution problems", J. Applied Logic 7(1), 2009](https://dblp.org/search?q=Lightweight+relevance+filtering+for+machine-generated+resolution+problems)

### Inferences
- PBA is the template that maps most directly onto TRP++. The *abstraction* is a subset of SNF clauses. Since dropping clauses only weakens the formula, refuting the subset refutes the whole, so the abstraction is sound for UNSAT. The *refinement signal* is either a larger-bound core (proof-based) or a lasso model of the subset that violates an omitted clause (counterexample-based).
- Aalta's conflict sequence is essentially a SAT-plus-core implementation of a loop search for a single eventuality: find a set S such that S propagates to itself and blocks ψ. It is evidence that cores can replace or accelerate the breadth-first loop search's fixpoint iteration, not only rank what to search.

### Gaps
- I did not obtain concrete benchmark numbers from McMillan & Amla 2003 or Gupta et al. 2003 (snippets only; the ICCAD PDF timed out).
- ls4 (Suda & Weidenbach, IJCAR 2012) is a SAT-assumption-driven clausal LTL prover that may use failed-assumption sets in a core-like way. I did not verify its use of cores in this session.

---

## 5. LTL unsatisfiable cores (secondary)

### Takeaway
Schuppan built LTL core extraction into TRP++ (trp++uc) by recording a resolution graph of the temporal resolution proof, including BFS loop search, and mapping the SNF core back to LTL syntax-tree occurrences. On 607 unsatisfiable instances from the Schuppan–Darmawan families, the run-time overhead was at most 65 % for non-trivial instances outside trp/N12y (worst case 150–300 %). Peak memory stayed below 200 MB, and cores were typically 57–77 % smaller (median) than the input. SAT/BMC-based and BDD-based LTL core extractors exist (NuSMV with activation variables). On the LTLf comparison, SAT-based Aalta-f was fastest, while trp++ and BDD covered the hard tail.

### Cited Findings
- **Notion.** Schuppan, "Towards a notion of unsatisfiable cores for LTL", FSEN 2009, LNCS 5961 ([DOI](https://www.doi.org/10.1007/978-3-642-11623-0_7)); journal version "Towards a notion of unsatisfiable and unrealizable cores for LTL", Science of Computer Programming 77(7–8), 2012 **[meta]**. He notes that cores are well studied for SAT and CP but not for LTL, and that existing LTL cores are coarse because tools "do not look inside temporal subformulas" **[meta]** — [Schuppan tech report](https://typeset.io/pdf/towards-a-notion-of-unsatisfiable-cores-for-ltl-3m0vdgzxp4.pdf)
- **trp++uc.** Schuppan, "Extracting unsatisfiable cores for LTL via temporal resolution", TIME 2013; full version Acta Informatica 53(3), 2016, DOI 10.1007/s00236-015-0242-1; arXiv:1212.3884. It builds and optimises resolution graphs for TRP++'s saturation and BFS loop search, and maps the SNF core back to LTL **[read]** — [arXiv:1212.3884](https://arxiv.org/abs/1212.3884v2)
- **trp++uc setup and overhead.**
  - Hardware and limits: Core i7 M620 2 GHz, 600 s / 6 GB.
  - Instances: of 749 instances, 48 were simplified to FALSE during translation, 607 were proved UNSAT by TR, and 94 were unsolved. UC extraction caused one extra timeout.
  - Run-time overhead was at most 65 % for instances taking at least 0.7 s, except trp/N12y at 150–300 %.
  - Memory overhead was at most 526 % for instances taking at least 0.2 s, with peak memory below 200 MB.
  - Source: **[read]** [arXiv:1212.3884](https://arxiv.org/abs/1212.3884v2)
- **Per-family coverage** (solved without UC → with minimal UC): alaska_lift 70→69, anzu_genbuf 15, forobots 25, schuppan_O1 27, O2 8, phltl 4, rozier_random 61, trp 397 (minimal UC 330; deletion-based minimisation failed on all 67 trp/N12y) **[read]** — [arXiv:1212.3884](https://arxiv.org/abs/1212.3884v2)
- **Core sizes vs input** (syntax-tree nodes):
  - alaska_lift and anzu_genbuf: cores at least 76 % smaller; several subfamilies have constant-size cores found by TRP++.
  - forobots: 47–97 % smaller, median 77 %.
  - rozier_random: 6–95 % smaller, median 75 %.
  - trp: min 26 %, median 57 %, max 88 % smaller.
  - schuppan_O2 instances are themselves minimal.
  - Source: **[read]** [arXiv:1212.3884](https://arxiv.org/abs/1212.3884v2)
- **Minimisation and grouping costs.**
  - Deletion-based minimisation of the LTL UC (one TRP++ call per removal): run-time overhead up to 428 % and memory up to 87 %, outside small trp instances.
  - Disabling the resolution-graph optimisations raised memory by more than 1000 % on some instances in every application and random family (up to more than 6500 % on alaska_lift), but run time by at most 40 %.
  - Grouped-propositions UC: run time at most +24 %, memory at most +111 %.
  - Source: **[read]** [arXiv:1212.3884](https://arxiv.org/abs/1212.3884v2)
- Comparison with PLTL-MUP (Goré, Huang, Sergeant, Thomson 2013, BDD-based, subset-of-conjuncts cores) and procmine (Awad et al. 2012): TRP++ mostly outperforms both on the application families and trp, is outperformed on crafted, and is mixed on rozier_random. Example: procmine's core for alaska_lift liftf_l1_2 keeps 6 of 15 top-level conjuncts, which TRP++ refines further inside those conjuncts **[read]** — [arXiv:1212.3884](https://arxiv.org/abs/1212.3884v2)
- **Temporal relevance.** Schuppan, "Enhancing unsatisfiable cores for LTL with information on temporal relevance", QAPL 2013, EPTCS 117 pp. 49–65 (arXiv:1306.2694); journal version in Theoretical Computer Science (2016/2017, DOI 10.1016/j.tcs.2016.01.014).
  - Each core subformula gets the set of time points at which it is relevant, computed from the TRP++ resolution graph.
  - A UC was obtained for 611 of 698 instances.
  - The overhead for application instances was mostly at most 50 % time and 100 % memory.
  - Findings include subformulas needed only every 4th, 5th or 12th time point (anzu_genbuf, trp), and only the first two time points mattering in a forobots instance.
  - Source: **[read]** [arXiv:1306.2694](https://arxiv.org/pdf/1306.2694); [MaRDI record](https://portal.mardi4nfdi.de/wiki/Publication:507378)
- **Hantry & Hacid.** Conflict-driven DFS LTL tableau that extracts cores from conflicts without re-exploring history; "Handling Conflicts in Depth-First Search for LTL Tableau to Debug Compliance Based Languages", EPTCS 68, 2011 (DOI 10.4204/EPTCS.68.5) **[meta]** — [arXiv:1109.2656](https://ar5iv.arxiv.org/html/1109.2656). Hantry, Saïs and Hacid show that the minimal-unsatisfiable-LTL search problems are FPSPACE-complete **[meta]** — [arXiv:1203.3706](https://www.arxiv.org/pdf/1203.3706)
- **SAT/BDD-based LTL cores.** Cimatti, Roveri, Schuppan, Tchaltsev, "Diagnostic information for realizability", VMCAI 2008 (activation variables in symbolic and BMC encodings) **[bg]** ([DBLP](https://dblp.org/search?q=Diagnostic+information+for+realizability)). Cimatti, Roveri, Schuppan, Tonetta, "Boolean Abstraction for Temporal Logic Satisfiability", CAV 2007, LNCS 4590 pp. 532–546: SMT-style search over the Boolean abstraction plus a temporal solver, with conflict sets ruling out spurious abstract assignments **[meta]** ([bibtex](https://bibtex.github.io/CAV-2007-CimattiRST.html))
- **LTLf core comparison.** Roveri, Di Ciccio, Di Francescomarino, Ghidini, "Computing unsatisfiable cores for LTLf specifications", arXiv:2203.04834; JAIR 2024.
  - Approaches: activation variables per conjunct with four back-ends (NuSMV-BDD, NuSMV-SBMC with completeness check and k ≤ 50, trp++uc, Aalta-f with assumptions).
  - Benchmarks: 1,377 unsatisfiable problems, 600 s / 4 GB.
  - Timeouts: NuSMV-B 1158, trp++ 624, NuSMV-S 358, aaltaf 85.
  - NuSMV-S reached k = 50 undecided in 985 cases.
  - The fastest tool gave the smallest core only in about half the cases, and the hard tail of the virtual-best curve came from trp++ and BDD.
  - Source: **[read]** [arXiv:2203.04834](https://ar5iv.labs.arxiv.org/html/2203.04834); [JAIR](https://jair.org/index.php/jair/article/download/15313/27046)

### Inferences
- trp++uc shows that recording TRP++'s proof dependencies, including through loop search, costs less than 2× in most cases. A guidance scheme that needs dependency information *inside* TRP++ (for example "which step clauses did the last loop use") is therefore affordable.
- The temporal-relevance results (subformulas needed only every k-th step) are a strong hint that bounded-unrolling cores carry time-indexed structure. Per-time-frame groups could reveal periodicity that TRP++'s loop search must discover the hard way.
- The LTLf data warn that pure BMC-style cores without a completeness argument often fail to conclude (985 of 1377 undecided at k = 50). Cores from bounded unrollings should guide TRP++, not replace its completeness.

### Gaps
- I did not verify concrete numbers for Awad et al. (procmine) or PLTL-MUP beyond what Schuppan reports.
- The TIME 2013 conference version's numbers may differ from the Acta version (the Acta version disables same-polarity sharing in the translation).

---

## 6. Concrete ways SAT cores and MUSes could speed up TRP++ (inferences, unless stated)

### Takeaway
The best-supported transfer is proof-based abstraction over SNF clauses and eventualities. Here is how it would work:
- Build a bounded unrolling (or a k-induction / lasso encoding) of the SNF problem with one selector per SNF clause (group MUS) and per eventuality.
- Take a cheap assumption core, refined by MUS techniques if cheap.
- Run TRP++ step saturation and loop search only on the core clauses and eventualities. This is sound, since a refutation of a subset is a refutation.
- Refine with a larger bound or a model-guided MCS when the subset turns out satisfiable.

Models are as useful as cores. By the MUS/MCS duality (Belov & Marques-Silva Prop. 3), a lasso model of all clauses except a few identifies clauses every refutation must use. A model that fulfils an eventuality shows that loop search on that eventuality alone is futile. Aalta's conflict sequences show that cores can also drive the loop-search fixpoint itself.

### Cited Findings (evidence underpinning the ideas)
- PBA soundness template and its efficiency over CEGAR in hardware model checking **[meta]** — [McMillan & Amla TACAS 2003](https://researchr.org/publication/McMillanA03); [Amla & McMillan FMCAD 2004](https://www.cs.utexas.edu/~hunt/FMCAD/2004/accepted/38.html)
- MUS extraction on abstraction-refinement instances is cheap with model rotation (SAT calls 31,640→346) **[read]** — [Belov & Marques-Silva FMCAD 2011](https://www.cs.utexas.edu/~hunt/FMCAD/FMCAD11/papers/74.pdf)
- Group-MUS formulation with a remainder, and resolution-based GMUS speedups **[read]** — [Nadel, Ryvchin, Strichman FMCAD 2013](https://www.cs.utexas.edu/users/hunt/FMCAD/FMCAD13/papers/12-Efficient-MUS-Extraction.pdf)
- Cheap cores of inductive queries are near-minimal (about 12.7 vs 12.2 elements) **[meta]** — [FMCAD'16 IVC slides](https://fmcad.forsyte.at/FMCAD16/slides/sf03.pdf)
- Core-driven eventuality analysis in Aalta solved the mostly-unsatisfiable trp/N12 and forobots families. TRP++ solved 4711 satisfiable and 307 unsatisfiable instances on the same collection, against 6750/617 for Aalta v2.0 **[read]** — [Li et al. HVC 2015](https://dblp.org/search?q=SAT-Based+Explicit+LTL+Reasoning)
- TRP++ resolution-graph recording costs at most 65 % run time for most instances **[read]** — [Schuppan, Acta Inf. 2016 / arXiv:1212.3884](https://arxiv.org/abs/1212.3884v2)
- No published evaluation was found of SAT-core-guided clause or eventuality selection *inside* a temporal resolution prover (see Gaps).

### Inferences (proposals for TRP++, ranked by expected payoff and ease)

1. **Core-based clause/eventuality abstraction (PBA for SNF).**
   - Encoding:
     - Initial clauses I are asserted at frame 0.
     - Each step clause G(P → X Q) is copied for frames 0…k−1 under one selector s_c (a group).
     - Each sometime clause G(P → F l) gets a selector e_j. Under e_j, add a *bounded-fulfilment* constraint, e.g. P at t implies l at some t' ∈ [t, k], or a lasso-closed version with loop-back variables as in standard LTL BMC.
   - Solve under assumptions {s_c, e_j}. If UNSAT, the failed assumptions give a set S of step clauses and E of eventualities.
   - Run TRP++ on I ∪ S ∪ E. If TRP++ refutes it, the whole problem is unsatisfiable (monotonicity), and saturation was over a smaller set.
   - If TRP++ finds the subset satisfiable, or the bounded query is SAT, refine. Proof-based refinement: increase k and re-take the core. Counterexample-based refinement: take a lasso model of I ∪ S ∪ E, check the omitted clauses on it, and add the violated ones, which form a correction set.
   - Caveat: with bounded fulfilment, the UNSAT answer is not an LTL refutation. That is fine because the core is only a heuristic for selection, and soundness rests on TRP++.
   - Initial and step clauses may be the larger part of the input on application families, where trp++uc cores were at least 76 % smaller than the input. So the saturation workload could shrink correspondingly. This assumes core size in SNF clauses tracks Schuppan's syntax-tree reductions, which is unverified.
2. **Use models (MCS side) to prune loop searches, especially on satisfiable inputs.**
   - Suppose a SAT lasso search finds a model of all universal (initial + step) clauses that fulfils eventuality e_j. Then no refutation uses e_j *alone* with the current universal clauses. A BFS loop search for e_j can be postponed until new universal clauses (for example those derived from other eventualities' loops) invalidate the model, which is cheap to recheck by evaluating new clauses on the stored model, as in model rotation.
   - If one lasso fulfils *all* eventualities, the problem is satisfiable. This is an early exit that TRP++ lacks: compare the 4711 vs 6750 satisfiable instances solved.
   - Recursive model rotation translated to this setting: flip the model locally to find which single clause or eventuality blocks it. Each such clause is necessary in every refutation (Prop. 3) and should be saturated or loop-searched first.
3. **Order loop searches and step saturation by cores.**
   - Rank eventualities by frequency in cores of increasing bounds, or by membership in a GMUS. Run BFS loop search first for eventualities in the core.
   - In step saturation, use core clauses as a set of support or with higher selection priority (fewer generated clauses before the empty clause appears).
   - Schuppan's temporal-relevance periodicity (relevant only every 4th, 5th or 12th step) suggests time-indexed core frames could seed candidate loop lengths. This is speculative.
4. **SAT-driven loop-search steps (Aalta/IC3 style).**
   - Each BFS loop-search iteration checks whether the current candidate H_i together with the step clauses implies X(H_i ∧ ¬l)-style conditions. Those checks are propositional and can be posed as incremental SAT queries with assumptions.
   - The core of the failed query gives a smaller H (generalisation, as in IC3 cube shrinking). Aalta's conflict-sequence monotone iteration θ_{i+1} ⇒ θ_i is a published instance of exactly this.
   - Expected gain: fewer and smaller loop candidates; replacing full resolution saturation within each loop iteration by SAT calls.
5. **Use TRP++'s own dependency tracking (trp++uc) for incremental reuse.** After a loop is found, its proof dependencies (the trp++uc resolution-graph slice) name the step clauses the loop needed. Store this "loop core". After refinement adds clauses, revalidate only loops whose core is unaffected, and prioritise clauses that appear in many loop cores. Overhead evidence: at most 65 % run time for most instances, at most 526 % memory.
6. **Cost control.**
   - Use cheap assumption cores plus clause-set refinement (one or a few SAT calls) by default. Minimise only if the core is much larger than the next refinement step would justify.
   - RMR suggests MUS minimisation over SNF groups could be cheap when unrollings are structured, at about 1–3 SAT calls per necessary group.
   - Use incremental SAT across bounds: Eén–Sörensson-style activation literals and one solver instance (Eén–Mishchenko–Amla 2010).

### Gaps
- **No published evaluation** was found of SAT-core-guided abstraction or eventuality selection inside a *resolution-based* LTL prover (TRP++, TSPASS, ls4). The closest evidence is:
  - Aalta's core-based conflict analysis (explicit, SAT-based tableau);
  - IVCs (k-induction for safety);
  - PBA (hardware model checking).
  - This gap is itself a finding, though my search was limited (about 30 tool calls).
- Whether SNF-level cores are much smaller than the SNF clause set on the Schuppan–Darmawan families is unknown. Schuppan reports reductions on LTL syntax-tree nodes, not SNF clause counts.
- The right bounded encoding of SNF sometime clauses for core extraction (bounded fulfilment vs lasso with loop-back vs k-liveness counters) is untested. The LTLf results (985 of 1377 undecided at k = 50 for BMC) suggest bounded cores can be weak on deep problems.
- Concrete numbers for McMillan & Amla 2003, Gupta et al. 2003, MARCO, FORQES and HaifaMUC vs MUSer2 were not obtained in this session.
