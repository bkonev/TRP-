# Resolution calculi for propositional non-classical logics, and how SAT solvers have been combined with or replaced them

Scope: modal K / multimodal K_n, description logics, CTL, intuitionistic propositional logic, QBF, coalition/ATL/epistemic logics. For each: (a) the resolution approach and its provers, (b) SAT-based or SAT-assisted approaches, (c) published head-to-head comparisons, (d) how SAT was used, (e) lessons for TRP++ (in the "Inferences" subsections; everything under "Cited Findings" is reported in the source).

Method note: the primary PDFs I read in full text were MoSaiC (IJCAI 2017), the KSP journal paper (JAR 2020), Goré & Kikkert's CEGARBox++(KSP) paper (AiML 2026), the CTL-RP technical report, and Fiorentini/Goré/Graham-Lengrand (TABLEAUX 2019). The other items come from abstracts, publisher pages or search snippets, and are marked as such where it matters.

---

## 1. Modal logic K / multimodal K_n: resolution (KSP) vs SAT-based (InKreSAT, Km2SAT, MoSaiC/RECAR, CEGARBox), and combinations

### Takeaway
On the standard K benchmarks (MQBF/TANCS-2000, LWB, random 3CNF_K), no single approach wins everywhere:
- The resolution prover KSP is best on high-modal-depth problems (MQBF), and mainly on the satisfiable ones there, because saturation proves satisfiability without building a possibly exponential Kripke model.
- SAT-based CEGAR approaches (MoSaiC/RECAR, CEGARBox) are strongest on unsatisfiable problems and overall.
- The most directly relevant result for TRP++ is from 2026. Goré & Kikkert ran KSP alongside a SAT-based CEGAR-tableau prover and fed KSP's per-layer saturated clauses in as "SAT-shortcuts" (fixpoints). The combination beat both components, and was better than a portfolio, especially on large satisfiable problems. They describe it as, to their knowledge, the first effective integration of SAT, tableaux and resolution for modal satisfiability.

### Cited Findings

**Resolution side: KSP (Nalon, Hustadt, Dixon)**
- KSP implements a hyper-resolution-based calculus for multimodal K_n. It is written in C, uses a variant of the set-of-support strategy, and supports local and global reasoning. The abridged report says it works well on problems with high nesting of modal operators, where separating the modal layers makes reasoning more efficient. — [Nalon, Hustadt, Dixon, "KSP: A Resolution-based Prover for Multimodal K, Abridged Report", IJCAI 2017, pp. 4919–4923, doi:10.24963/ijcai.2017/694](https://ijcai.org/proceedings/2017/694)
- Full description: C. Nalon, U. Hustadt, C. Dixon, "KSP: A Resolution-Based Theorem Prover for K_n: Architecture, Refinements, Strategies and Experiments", Journal of Automated Reasoning 64(3), 2020. Clauses carry a modal-layer label, resolution is restricted to clauses at the same modal level (the layered normal form SNF_ml), and refinements include ordered, negative and positive resolution. — [JAR, doi:10.1007/s10817-018-09503-x](https://doi.org/10.1007/s10817-018-09503-x)
- The KSP journal paper describes no SAT-solver component. Propositional reasoning is done entirely by resolution plus subsumption, unit/lhs-unit resolution, and pure-literal and simplification steps. A grep of the full text found no "SAT solver"/MiniSat mention. — [JAR 2020](https://doi.org/10.1007/s10817-018-09503-x)
- Benchmarks used in the KSP paper (and reused by MoSaiC and CEGARBox), time limit 1000 CPU s, median of 5 runs, Intel i7-2600:
  - MQBF (TANCS-2000 plus Kaminski–Tebbi extras): 1016 formulae, 617 sat / 399 unsat, modal depth 19–225.
  - LWB: 18 classes × 56 parameter values = 1008 formulae, 504 sat / 504 unsat, median size 342,077 and max 288M symbols, modal depth up to 30,004.
  - Random 3CNF_K, modal depth 1–2: 1000 formulae, 457 sat / 464 unsat. — [JAR 2020](https://doi.org/10.1007/s10817-018-09503-x)
- Refinements: ordered resolution on SNF⁺_ml clauses performed best overall. It found saturations faster on satisfiable formulae and refutations faster on unsatisfiable ones. The differences between refinements were smaller than expected, because the more constrained normal forms produce more clauses. — [JAR 2020](https://doi.org/10.1007/s10817-018-09503-x)
- Head-to-head against BDDTab, FaCT++ 1.6.3, InKreSAT 1.0, Spartacus 1.1.3 and OFT+Vampire 4.2.2:
  - **MQBF:** KSP(ordered) was better than all other provers, and on the qbfMS class "at least two orders of magnitude faster than any other prover".
  - **LWB:** KSP was slightly better than the rest, Spartacus second and OFT+Vampire worst. Best per class: KSP on 5 classes (plus 2 shared with Spartacus), Spartacus 4, InKreSAT 3, OFT+Vampire 3, BDDTab 1.
  - **3CNF_K (low modal depth):** InKreSAT was best and KSP worst. The authors explain that the layered normal form gives little benefit at low modal depth. — [JAR 2020](https://doi.org/10.1007/s10817-018-09503-x)
- Portfolio analysis in the same paper:
  - A per-instance virtual-best oracle would pick InKreSAT 912 times, KSP 849, Spartacus 748, BDDTab 674, FaCT++ 111 and OFT+Vampire 57 (with double counting). 227 of the ~3000 formulae were solved by no prover within 1000 s.
  - A practical portfolio runs KSP(ordered) when modal depth > 3 and another prover otherwise. Of these, KSP+InKreSAT was best, ahead of KSP+Spartacus and KSP+BDDTab, and better than an oracle restricted to InKreSAT and Spartacus. — [JAR 2020](https://doi.org/10.1007/s10817-018-09503-x)
- *SAT was excluded from the KSP comparison because it gave incorrect results on several benchmark formulae. — [JAR 2020](https://doi.org/10.1007/s10817-018-09503-x)

**SAT side: Km2SAT and InKreSAT**
- Km2SAT (Sebastiani & Vescovi 2009) is the eager, one-shot encoding. It translates φ into the propositional formula tr(φ, nm(φ)+1), with one world per modal operator, and calls a SAT solver once. The translation can be exponentially large. It also preprocesses with Box Lifting, Flattening and Truth Propagation. — as described in [Lagniez et al., IJCAI 2017](https://www.ijcai.org/proceedings/2017/0094.pdf)
- InKreSAT (M. Kaminski, T. Tebbi, "InKreSAT: Modal Reasoning via Incremental Reduction to SAT", CADE-24, LNCS 7898, pp. 436–442, 2013) decides K, T, K4 and S4.
  - It interleaves translation steps with SAT-solver calls, using solver feedback to decide what to encode next (lazy/incremental encoding), and integrates tableau-style blocking.
  - It is written in OCaml on MiniSat 2.2.0.
  - The authors report that it beats the one-phase Sebastiani–Vescovi encoding and is competitive with state-of-the-art tableau provers. — [Kaminski & Tebbi 2013 (PDF)](https://www.ps.uni-saarland.de/Publications/documents/KaminskiTebbi_2013_InKreSAT.pdf); [publication page](https://ps.uni-saarland.de/Publications/details/KaminskiTebbi:2013:InKreSAT.html)

**SAT side: CEGAR and RECAR in MoSaiC (Lagniez, Le Berre, de Lima, Montmirail)**
- J.-M. Lagniez, D. Le Berre, T. de Lima, V. Montmirail, "A Recursive Shortcut for CEGAR: Application to the Modal Logic K Satisfiability Problem", IJCAI 2017, pp. 674–680. — [PDF](https://www.ijcai.org/proceedings/2017/0094.pdf)
- **Over-approximation:** tr(φ, n), the Km2SAT-style encoding restricted to n worlds. Refinement is n → n+1, and satisfiability of tr(φ, n) implies satisfiability of tr(φ, n+1). — [IJCAI 2017](https://www.ijcai.org/proceedings/2017/0094.pdf)
- **Under-approximation (the "recursive shortcut"):** a fresh selector literal s_i is attached to each conjunct, and the SAT solver is called with the selectors as assumptions. On UNSAT, the unsatisfiable core over the selectors determines a sub-formula φ̌ that keeps only the conjuncts in the core. φ̌ often has far fewer modal operators, and its K-unsatisfiability implies that of φ. RECAR then recurses on φ̌. — [IJCAI 2017](https://www.ijcai.org/proceedings/2017/0094.pdf)
- **Implementation:** Glucose in incremental mode. Satisfying assignments are returned as Kripke models and used to raise the world bound (l ← |M|). — [IJCAI 2017](https://www.ijcai.org/proceedings/2017/0094.pdf)
- **Experiments:** the same three benchmark sets as KSP (3024 formulae), 900 s and 32 GB per run, against KSP 0.1, BDDTab, FaCT++, InKreSAT, *SAT, Km2SAT+Glucose, Spartacus and OFT+Vampire 4.0.
  - Unsatisfiable benchmarks: RECAR 1118/1367 vs plain CEGAR 155/1367.
  - Satisfiable benchmarks: RECAR 1446 vs CEGAR 1053.
  - Plain CEGAR was the worst solver overall, and RECAR outperformed all others on the global runtime distribution.
  - The best competitor was Spartacus, a tableau prover. The authors note that "SAT based-techniques were not the best way to tackle such problems up to now". They also note that plain over-approximation CEGAR is uncompetitive "because many of the available benchmarks are UNSAT". — [IJCAI 2017](https://www.ijcai.org/proceedings/2017/0094.pdf)
- **Follow-ups:**
  - Caridroit et al. (2017) use the same encoding for S5, with the diamond degree dd(φ) as the world bound. MoSaiC shows by counter-example that this bound is unsound for K. — cited in [IJCAI 2017](https://www.ijcai.org/proceedings/2017/0094.pdf)
  - A later paper by the same group, "a SAT-based approach for PSPACE modal logics", extends RECAR to other modal logics. — [HAL preprint](https://hal.univ-cotedazur.fr/hal-02271405/document) (seen only via search snippet)

**CEGAR-tableaux (CEGARBox, CEGARBox++) and the KSP integration**
- R. Goré, C. Kikkert, "CEGAR-Tableaux: Improved Modal Satisfiability via Modal Clause-Learning and SAT", TABLEAUX 2021, LNCS 12842, pp. 74–91. Their Haskell CEGARBox was overall best for K, KT and S4 on the standard benchmarks, "sometimes by orders of magnitude". The one exception was K-MQBF, where KSP solved about 50 more of the 1000 problems (32 s limit). — as summarised in [Goré & Kikkert, AiML 2026, arXiv:2606.31878](https://arxiv.org/abs/2606.31878)
- **Mechanism of CEGAR-tableaux:**
  - Each world, or modal layer in the linear-trie variant, has one persistent incremental SAT solver holding its classical clauses. The solver is called with unit assumptions (the literals demanded by the parent world's jump).
  - On SAT, the procedure takes the fired diamond clauses and recurses into a child with (d ; B), where B are the fired box consequents.
  - If a child returns UNSAT with core UC, the parent learns the classical clause ¬c ∨ ¬a_1 ∨ … ∨ ¬a_m, where c is the diamond trigger and the a_i are the box triggers whose consequents are in UC. It adds that clause to its own solver and restarts. This is "modal clause learning".
  - The authors credit the technique to Claessen & Rosén's intuit, which was itself inspired by Goré et al.'s BDD-based modal clause learning. — [AiML 2026](https://arxiv.org/abs/2606.31878)
- R. Goré, C. Kikkert, "Modal CEGAR-tableaux with RECAR and resolution-based SAT-shortcuts", Proc. AiML 2026, EPTCS 447, pp. 427–444 (arXiv:2606.31878, June 2026). — [arXiv](https://arxiv.org/abs/2606.31878)
  - **Diagnosis:** on MQBF, CEGARBox++ solves all unsatisfiable benchmarks but struggles on the satisfiable ones, while KSP solves all satisfiable benchmarks but struggles on the unsatisfiable ones. KSP wins overall because MQBF is 617 sat / 399 unsat. CEGARBox++ times out on satisfiable instances whose models need exponentially many worlds. KSP "doesn't need to explicitly build a model".
  - **Key observation:** "all resolvents in KSP are classical clauses as are all learnt clauses in CEGARTAB". A clause learned by CEGARTAB's restart rule corresponds exactly to a KSP [GEN] resolution inference. So a layer that KSP has saturated is a CEGARTAB fixpoint (Theorem 5.6). At a fixpoint, classical satisfiability under the current assumptions implies K_n-satisfiability (Lemma 5.5), so no children need to be generated.
  - **Integration:**
    - CEGARBox++ and KSP run as two threads, communicating naively via files.
    - KSP saturates layers bottom-up (deepest first) and writes each saturated layer's classical clauses.
    - CEGARBox++ explores top-down. When clauses for layer l are available, it imports them into that layer's SAT solver and marks the layer as a fixpoint. It still calls the SAT solver under the current assumptions, which is necessary because KSP has not checked those, but it skips the jump rule.
    - Both use KSP's layered normal form; Nalon modified KSP to support this.
  - **Results:** wall-clock times (multi-threaded), MiniSat; other SAT solvers made negligible difference.
    - CEGARBox++(KSP) beat CEGARBox++ "by a large margin" on MQBF, tied on 3CNF, and lost on LWB-K, so the two are roughly equal overall.
    - Against KSP alone on MQBF there were no satisfiable timeouts, with up to 100× speed-ups on hard satisfiable problems. This refutes the explanation that the gain comes only from doubling resources.
    - The authors stress that communicating fixpoints gave results "that a non-communicating portfolio could not".
    - The LWB-K loss is blamed on KSP's normal form producing about 2× as many clauses as CEGARTAB's, with KSP's simplification timing out on massive formulae.
  - **RECAR inside CEGAR-tableaux (RECARBox):** this variant tries to group diamonds into a single successor to obtain smaller models. It was worse than CEGARBox++ on every benchmark set. The authors attribute this to searching for small models being intractable, and wasted when such models do not exist. In contrast, the KSP route "doesn't create models, but just shows they exist".

**BDD-based**
- BDDTab (Goré et al. 2014) is a BDD-based modal prover, included in both comparisons above. It was best on 1 LWB class in the KSP study. — [JAR 2020](https://doi.org/10.1007/s10817-018-09503-x)
- Goré et al.'s BDD "modal clause learning" is credited as the ancestor of the SAT-based CEGAR line. — [AiML 2026](https://arxiv.org/abs/2606.31878)

### Inferences
- **Sat vs unsat split:**
  - For K, resolution (KSP) is strongest on satisfiable, high-modal-depth problems, because saturation certifies satisfiability without building a model.
  - SAT-based CEGAR (MoSaiC/RECAR, CEGARBox) is strongest on unsatisfiable problems. The SAT solver's learning plus core-based under-approximation finds short refutations.
  - This reverses the common folklore that "SAT-based search wins on satisfiable, resolution on unsatisfiable". What matters is whether models are exponentially large, not the logic per se.
- **Direct template for TRP++ (my inference):**
  - TRP++ and KSP share the SNF/clausal-resolution lineage (Hustadt/Dixon). CEGARTAB's learnt clauses are KSP resolvents, and KSP's saturated layers are CEGARTAB fixpoints.
  - The LTL analogue would be:
    - a SAT-based explicit-state search over the step clauses (one incremental solver encoding "now → next", called with assumptions for the current state, learning clauses when a successor demand fails), which is the CEGARTAB/Aalta-style direction;
    - run alongside TRP++'s step resolution and loop search;
    - TRP++'s derived universal and step clauses, including loop-search results of the form □¬(loop condition), would be pushed into the SAT solver as learned clauses;
    - saturation by TRP++ would act as a SAT-shortcut that removes the need to construct an ultimately periodic model.
  - The clause-to-clause correspondence makes this exchange sound in both directions. LTL is simpler than K here because all time points share a single clause set, a single "layer", so one solver suffices.
- **Core-guided relevance filtering (from MoSaiC's under-approximation):** put a selector literal on every SNF clause and call an incremental SAT solver on a bounded unrolling (BMC-style) with the selectors as assumptions. The UNSAT core would identify a small subset of initial, step and eventuality clauses that is already contradictory at depth k. TRP++ could then run temporal resolution on that subset first (a sound UNSAT shortcut, since a subset's unsatisfiability implies the whole set's), and fall back to the full set otherwise.
- **Avoid the RECARBox pitfall:** do not spend effort searching for small models. Prefer certifying satisfiability by saturation or fixpoints, as resolution does.
- **Portfolio as a cheap first step:** the KSP+InKreSAT portfolio keyed on a simple syntactic feature (modal depth > 3) beat a restricted oracle. A feature-based TRP++ vs SAT-based LTL solver portfolio (e.g. keyed on the number of eventualities, or step-clause density) is a low-cost baseline before deep integration.

### Gaps
- Exact solved counts for CEGARBox (TABLEAUX 2021) and CEGARBox++(KSP) (AiML 2026): the AiML paper gives results only as plots, so I could not extract numbers.
- Exact InKreSAT solved counts from the CADE 2013 paper: not retrieved.
- Apart from the 2026 Goré–Kikkert integration, I found no published version of KSP that uses a SAT solver for its propositional layer. The KSP JAR paper has none.
- The MoSaiC paper gives only aggregate (global) counts for competitors. Per-solver counts are said to be on the authors' web page, which I did not check.

---

## 2. Description logics: saturation/consequence-based reasoners and the role of SAT

### Takeaway
In mainstream DL reasoning, saturation in the form of consequence-based calculi (ELK and the line of Kazakov, Simančík, Motik, Horrocks and Bate et al.) and tableau/saturation hybrids (Konclude) dominate. SAT solvers play a niche role:
- most visibly in axiom pinpointing and justification enumeration for EL/EL+, via Horn-SAT encodings plus MUS/MCS enumeration;
- and in SAT encodings of ALC/K-style concept satisfiability, which coincide with the modal K work above.
I found no evidence of SAT solvers being used inside the core classification loop of the leading consequence-based reasoners.

### Cited Findings
- Konclude is primarily a tableau reasoner for SROIQV with standard optimisations (absorption, caching). It couples the tableau with a sound but incomplete consequence-based / completion-based saturation procedure to derive certain consequences quickly (Steigmiller, Glimm, Liebig 2014). — [Steigmiller, Glimm & Liebig 2014 (PDF)](https://www.uni-ulm.de/fileadmin/website_uni_ulm/iui.inst.090/Publikationen/2014/StLG14a.pdf); described in [Bate et al. JAIR](https://jair.org/index.php/jair/article/download/11257/26452)
- Consequence-based calculi were long unable to handle DLs with both disjunction and number restrictions, which was addressed by hybrid approaches. Bate et al. give a consequence-based calculus for ALCHOIQ: "Consequence-based Reasoning for Description Logics with Disjunction, Inverse Roles, Number Restrictions, and Nominals", IJCAI 2018. — [IJCAI 2018](https://www.ijcai.org/proceedings/2018/272); [arXiv:1805.01396](https://arxiv.org/pdf/1805.01396)
- Consequence-based calculi are commonly described as combining features of (hyper)tableau and resolution, i.e. a saturation method. — [Simančík thesis, Oxford](https://www.cs.ox.ac.uk/isg/people/frantisek.simancik/publications/thesis.pdf); [Simančík, Motik, Horrocks](https://www.cs.ox.ac.uk/boris.motik/pubs/smh14consequence-FPT.pdf)
- **SAT for axiom pinpointing:**
  - R. Sebastiani, M. Vescovi, "Axiom Pinpointing in Lightweight Description Logics via Horn-SAT Encoding and Conflict Analysis", CADE-22, LNCS 5663, 2009 (EL+SAT). EL+ classification is encoded as a Horn propositional formula, and justifications are found with SAT conflict analysis. — [Springer](https://link.springer.com/doi/10.1007/978-3-642-02959-2_6)
  - SATPin (Manthey, Peñaloza, Rudolph) reduces axiom pinpointing to minimal-unsatisfiable-subformula enumeration, with incremental SAT and partial restarts. It is reported to be faster than existing tools on large biomedical ontologies. — [DL 2016, CEUR Vol-1577 paper 33](https://www.ceur-ws.org/Vol-1577/paper_33.pdf)
  - EL2MCS (Arif, Marques-Silva) links EL+ pinpointing to MUS/MCS enumeration. — [arXiv:1503.08454](https://ar5iv.arxiv.org/html/1503.08454)

### Inferences
- In DLs, the hard propositional core (EL saturation) is Horn and polynomial, so a general SAT solver adds little to classification itself. SAT pays off for the combinatorial meta-task of enumerating minimal clause subsets.
- For TRP++, the analogue is extracting minimal unsatisfiable cores of SNF clause sets, for explanation or as a preprocessing filter. That is worth noting, but it is not a speed-up of the core loop. Schuppan's work on LTL unsat cores is the closer reference (out of scope here).

### Gaps
- I found no source describing SAT/SMT solvers inside ELK, Konclude or the consequence-based ALCHOIQ reasoners, nor head-to-head comparisons of SAT-based ALC reasoners against consequence-based reasoners on ontology benchmarks.

---

## 3. CTL: resolution (CTL-RP) vs SAT-based approaches

### Takeaway
CTL-RP (Zhang, Hustadt, Dixon) is a clausal resolution prover with a loop search for eventualities, a close relative of TRP++'s design. It is built on top of SPASS and was compared only with the Tableau Workbench (TWB), which it outperformed substantially. I found no published head-to-head between CTL-RP and SAT-based CTL satisfiability procedures, and no hybrid of the two. SAT/SMT technology appears in CTL mainly for bounded model checking and SMT-based CTL synthesis, not satisfiability checking of CTL formulae.

### Cited Findings
- L. Zhang, U. Hustadt, C. Dixon, "CTL-RP: A computation tree logic resolution prover", AI Communications 23(2–3): 111–136, 2010.
  - The resolution calculus works on an equi-satisfiable clausal normal form using indexed formulae.
  - The implementation is on top of SPASS, augmented with a loop search algorithm for CTL eventualities. — [IOS Press](https://content.iospress.com/articles/ai-communications/aic463); [Hustadt's page](https://www.csc.liv.ac.uk/~ullrich/publications/Zhang+Hustadt+Dixon@AIC2010.html)
- Technical report version: L. Zhang, U. Hustadt, C. Dixon, "First-order resolution for CTL", ULCS-08-010, University of Liverpool, 2008. CTL-RP 00.09 was compared with TWB 3.4 on four self-made benchmark sets:
  - CTL-BF1 (8 equivalences): both systems under 0.1 s; TWB was significantly faster on two.
  - CTL-BF2 (properties of a small transition system): CTL-RP was faster by about 1000× on two formulae and about 100× on three.
  - CTL-BF3 (100 formulae): CTL-RP solved all of them in under 1 s each; TWB failed to solve 21 within 200 s.
  - CTL-BF4 (Alternating Bit Protocol): CTL-RP proved all 3 properties; TWB did not terminate within 20 h.
  - The authors note that efficiency is not TWB's primary aim. — [ULCS-08-010 (PDF)](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)
- SMT-based CTL synthesis: T. Klenze, S. Bayless, A. J. Hu, "Fast, Flexible, and Minimal CTL Synthesis via SMT", CAV 2016, LNCS 9779, pp. 136–156. They reformulate CTL model checking as constraints in SAT Modulo Monotonic Theories, solved with MonoSAT. This allows direct synthesis of minimal models, and they report outperforming prior approaches on two families of synthesis benchmarks, one of them mutual exclusion. — [bibtex/record](https://bibtex.github.io/CAV-2016-KlenzeBH.html); [Bayless PhD thesis, UBC 2017](https://www.cs.ubc.ca/labs/isd/Projects/monosat/sam_bayless_thesis_2017.pdf)

### Inferences
- CTL-RP's architecture (clausal resolution on a SPASS base plus loop search) is close to TRP++'s, so any SAT integration designed for TRP++ (e.g. replacing loop-search saturation steps by incremental SAT queries) would likely transfer to CTL-RP. The empirical evidence base for CTL is thin, however: CTL-RP was only compared against TWB.
- Klenze et al.'s bounded-model-size SMT encoding (fix n states, encode CTL semantics as constraints, increase n) is the CTL counterpart of MoSaiC's over-approximation. Its strength is satisfiable and minimal-model problems, consistent with the modal-K pattern.

### Gaps
- No published comparison of CTL-RP against SAT/SMT/BDD-based CTL satisfiability solvers (e.g. MLSolver, BDD-based CTL deciders, or Klenze et al.'s encoding applied to satisfiability) was found.
- No hybrid SAT + CTL resolution system was found.

---

## 4. Intuitionistic propositional logic: intuit (SAT modulo intuitionistic implications) and follow-ups

### Takeaway
Claessen & Rosén's intuit (LPAR 2015) replaced sequent and tableau search for IPL with a DPLL(T)-style loop: one incremental SAT solver holds the "flat" classical clauses, and implication clauses are handled by a recursive theory check that adds learned clauses. As of 2015 it was reported as the best-performing IPL prover on standard benchmarks, including ILTP. The technique is the acknowledged ancestor of CEGAR-tableaux for modal logics. Later analyses showed that it implements a generalisation of the LJT/G4ip left-implication rule, and adding restarts (intuitR) improved it further.

### Cited Findings
- K. Claessen, D. Rosén, "SAT modulo intuitionistic implications", LPAR-20 (2015), LNCS 9450, pp. 622–637, doi:10.1007/978-3-662-48899-7_43. It uses an incremental SAT solver in a DPLL(T)-style approach where T is the "theory of intuitionistic implications". It is reported to scale to very large problems and to fit an SMT framework. — [Chalmers record](https://research.chalmers.se/en/publication/?id=230822); [Chalmers record 2](https://research.chalmers.se/en/publication/529757)
- Mechanism, as reconstructed by Fiorentini, Goré & Graham-Lengrand:
  - The input is split into flat clauses (in the SAT solver), a set X of implication clauses (a→b)→c, and a goal atom q.
  - intuitProve calls the SAT solver under assumptions A ∪ {¬q}. If it finds a classical countermodel M, intuitCheck tries, for each implication clause, to prove b from M ∪ {a} recursively (with that implication removed).
  - Success yields a new clause that is added to the SAT solver, and the loop repeats. Otherwise M is a Kripke countermodel.
  - The paper says intuit was the best-performing IPL prover as of 2015 on the benchmarks of Claessen & Rosén, which include ILTP, and that it needs no loop-detection machinery. — [C. Fiorentini, R. Goré, S. Graham-Lengrand, "A proof-theoretic perspective on SMT-solving for intuitionistic propositional logic", TABLEAUX 2019 (PDF)](https://www.csl.sri.com/users/sgl/Work/Reports/2019-07-G4-SMT-Tableaux19.pdf)
- The same paper shows that intuit implements a generalisation of the left-implication rule of LJT/G4ip (Dyckhoff), with counter-models obtained by gluing Kripke models. — [TABLEAUX 2019](https://www.csl.sri.com/users/sgl/Work/Reports/2019-07-G4-SMT-Tableaux19.pdf)
- C. Fiorentini, "Efficient SAT-based Proof Search in Intuitionistic Propositional Logic", CADE-28 (2021), LNAI 12699, pp. 217–233. intuitR adds a restart operation to intuit, and its main loop mimics root-first proof search in a sequent calculus LJT_SAT. On a replication of earlier experiments over 1200 benchmarks it performs better than intuit. — [Springer](https://link.springer.com/10.1007/978-3-030-79876-5_13)
- Extensions:
  - intuitRIL for intermediate logics: Fiorentini & Ferrari, IJCAR 2022. — [Springer](https://link.springer.com/10.1007/978-3-031-10769-6_5); [GitHub](https://github.com/cfiorentini/intuitRIL)
  - A version for general clauses in the Journal of Automated Reasoning (2024). — per [search summary of UniMi records](https://air.unimi.it/handle/2434/1073289) (not verified in full text)
- Goré & Kikkert state that SAT-based modal provers by several authors use "a technique originally due to Claessen and Rosén … for propositional intuitionistic logic", itself inspired by Goré et al.'s BDD-based modal clause learning. — [AiML 2026](https://arxiv.org/abs/2606.31878)

### Inferences
- The intuit loop keeps all classical reasoning in one incremental SAT solver, uses the theory only to generate new clauses, and learns clauses that are globally valid (valid in every Kripke world). That fits LTL directly: TRP++'s universal and step clauses are valid at every time point. A SAT solver could hold the universal clauses plus the two-vocabulary (now/next) step clauses, and a "theory" component (eventuality/loop handling) would only add learned clauses, such as loop-search results □¬L. This is essentially the intuit to CEGARTAB pattern transposed to LTL.
- intuitR's gain from restarts suggests that, in a TRP+++SAT loop, restarting the search after each learned temporal clause (rather than continuing a stale search) is worth testing.

### Gaps
- Concrete intuit/intuitR solved counts and the head-to-head numbers vs fCube, IntHistGC and imogen (LPAR 2015 and CADE 2021 tables) were not retrieved: the CADE PDF returned HTTP 403 and the LPAR text was not accessible.
- No resolution-based IPL prover was found in head-to-head comparisons. The competitors are sequent, tableau and BDD provers.

---

## 5. QBF: Q-resolution / long-distance resolution vs QCDCL vs expansion-based CEGAR

### Takeaway
QBF is the best-understood case where a "resolution" proof system (Q-resolution) and a SAT-oracle "expansion" approach (∀Exp+Res, as implemented by CEGAR solvers like RAReQS) are provably incomparable. Each has exponential separations over the other. Empirically, CEGAR-style solvers that call a SAT solver as an oracle and refine by clause satisfaction (CAQE, Qesto) won recent prenex-CNF evaluations. Combining refinement types, adding expansion refinement to CAQE, solved more instances than either alone.

### Cited Findings
- Expansion and Q-resolution are exponentially separated in both directions: there are families with polynomial ∀Exp+Res proofs but only exponential Q-resolution proofs, and vice versa. — [L. Tentrup, "On Expansion and Resolution in CEGAR Based QBF Solving", CAV 2017 (arXiv:1803.09559)](https://arxiv.org/pdf/1803.09559)
- Tentrup also shows:
  - clause-satisfaction-based CEGAR (Qesto, CAQE) corresponds to a different calculus from RAReQS's ∀Exp+Res, which explains their empirical differences;
  - ∀Red+Res polynomially simulates level-ordered Q-resolution;
  - adding expansion refinement to CAQE yields a combined solver. Per the search snippet, the combination was the overall best solver on eval2012, raising CAQE from 128 to 146 of 276 instances, ahead of RAReQS (134) and DepQBF 5.0 (139). — [arXiv:1803.09559](https://arxiv.org/pdf/1803.09559) (numbers taken from a search-tool summary of this paper; verify against the table)
- Non-recursive expansion (Bloem et al., FMCAD 2018) is proof-theoretically equivalent to recursive expansion, since both are ∀Exp+Res, so practical differences come from search strategy. — [Expansion-Based QBF Solving Without Recursion, FMCAD 2018](https://fmv.jku.at/papers/bloem-FMCAD18.pdf); [arXiv:1807.08964](https://arxiv.org/pdf/1807.08964)
- Böhm & Beyersdorff (SAT 2026) show that on QBFs of bounded quantifier complexity, both QCDCL and Q-resolution p-simulate CAQE's core procedure, and are strictly stronger. — [LIPIcs SAT 2026](https://drops.dagstuhl.de/storage/00lipics/lipics-vol377-sat2026/LIPIcs.SAT.2026.7/LIPIcs.SAT.2026.7.pdf)
- QCDCL with generalised Q-resolution (DepQBF 6.0, Lonsing & Egly): on QBF Gallery 2014 applications, six of eight DepQBF variants outperformed RAReQS, GhostQ, CAQE, Qesto and QELL. — [arXiv:1702.08256](https://arxiv.org/pdf/1702.08256)
- RAReQS's apparent lead on the QBF-Eval'16 main track (825 instances) was driven largely by the Mneimneh–Sakallah family, and preprocessing with Bloqqer helped RAReQS more than the comparison solver. — [arXiv:1611.01553, "QBF Solving by Counterexample-guided Expansion"](https://arxiv.org/pdf/1611.01553) (from search summary)
- Versions of CAQE are reported to have won each QBF evaluation in the prenex-CNF track since 2017. — from a search-tool summary, source among [QBF Gallery 2023, arXiv:2604.16153](https://arxiv.org/pdf/2604.16153) / [SAT 2026](https://drops.dagstuhl.de/storage/00lipics/lipics-vol377-sat2026/LIPIcs.SAT.2026.7/LIPIcs.SAT.2026.7.pdf) (not verified directly)
- Lagniez et al. explicitly cite the success of CEGAR for PSPACE-complete QBF as the motivation for applying CEGAR/RECAR to modal K. — [IJCAI 2017](https://www.ijcai.org/proceedings/2017/0094.pdf)

### Inferences
- Bounded unrolling of an LTL SNF problem (BMC-style) is the temporal analogue of universal expansion, and temporal resolution is the analogue of Q-resolution. By analogy with the QBF separations, it is plausible that neither TRP++'s calculus nor SAT-based unrolling dominates. That supports combining them rather than replacing one with the other. This is an analogy, not a proven separation for LTL.
- QBF practice also shows that "which solver wins" depends heavily on benchmark families (Mneimneh–Sakallah) and on preprocessing. TRP++ benchmarking with SAT assistance should report per-family results (e.g. Schuppan's families) and sat/unsat splits.

### Gaps
- I did not verify the exact eval2012 table numbers in Tentrup's paper, nor the "CAQE wins since 2017" claim against the primary QBFEVAL reports.
- Long-distance resolution was not separately researched here.

---

## 6. Coalition logic / ATL / epistemic logics: resolution calculi and SAT usage

### Takeaway
Resolution calculi exist for Coalition Logic (the next-time fragment of ATL): CLProver, and the ordered-resolution CLProver++. A fragment of ATL (XATL) also has a calculus. These come from the same Liverpool group (Nalon, Zhang, Dixon, Hustadt, Gainer). They were compared with tableau provers. I found no SAT usage in these resolution provers. Epistemic logic K_n is covered by KSP (multimodal K). I found no epistemic-specific resolution-plus-SAT work.

### Cited Findings
- C. Nalon, L. Zhang, C. Dixon, U. Hustadt, "A Resolution Prover for Coalition Logic", SR 2014, EPTCS (arXiv:1404.0841). It describes CLProver, which implements a resolution calculus on "coalition problems" (a normal form) and compares it with an existing tableau-based solver. The authors note that Coalition Logic is equivalent to the next-time fragment of ATL, and claim there were no other resolution methods for ATL or CL at the time. — [arXiv:1404.0841](https://arxiv.org/pdf/1404.0841)
- Journal calculus: "A resolution-based calculus for Coalition Logic", Journal of Logic and Computation, 2014. — [Liverpool repository](https://livrepository.liverpool.ac.uk/15113/)
- U. Hustadt, P. Gainer, C. Dixon, C. Nalon, L. Zhang, "Ordered Resolution for Coalition Logic", TABLEAUX 2015. It introduces Vector Coalition Logic and the DSNF_VCL normal form, implemented in CLProver++ (C++, Gainer). — [PDF](https://cgi.csc.liv.ac.uk/~ullrich/publications/Hustadt+Gainer+Dixon+Nalon+Zhang@TABLEAUX2015.pdf); [CLProver++ page](https://cgi.csc.liv.ac.uk/~ullrich/CLProver++/)
- A resolution calculus RXATL exists for a fragment XATL of ATL, with an extension to full ATL stated as future work. — [Liverpool technical report ULCS-13-004](https://techreports.csc.liv.ac.uk/tr2013/ulcs-13-004.pdf) (seen via search summary)

### Inferences
- These provers share TRP++'s SNF/DSNF style, so the SAT-integration ideas above would apply to them too. There is no empirical evidence of SAT use in this family.

### Gaps
- I found no SAT-based or SAT-assisted solvers for Coalition Logic or ATL satisfiability, and no resolution-vs-SAT comparisons there.
- I found no epistemic (S5_n, KD45_n) resolution provers using SAT. Caridroit et al.'s SAT-based S5 work (single-agent S5) is noted in Section 1.
- The CLProver vs tableau numbers were not extracted.

---

## 7. General patterns across logics

### Takeaway
Across modal K, IPL, QBF and CTL, the dominant modern SAT pattern is CEGAR or DPLL(T) built around one persistent incremental SAT solver per world or layer:
- called under assumptions;
- returning models (to explore further) or assumption cores (to learn globally valid clauses, or to build under-approximations).

Whether the SAT-based method or resolution wins depends on the sat/unsat split and on model size:
- SAT-based CEGAR excels on unsatisfiable modal problems;
- resolution and saturation excel on satisfiable problems whose models are exponentially large;
- combining them by exchanging clauses beats a portfolio.

### Cited Findings
- **Shared CEGAR/assumption-core pattern:**
  - MoSaiC: incremental Glucose, selector assumptions, cores used for under-approximation. — [IJCAI 2017](https://www.ijcai.org/proceedings/2017/0094.pdf)
  - CEGARBox: one SAT solver per world/layer, unit assumptions, cores used for modal clause learning. — [AiML 2026](https://arxiv.org/abs/2606.31878)
  - intuit: one incremental SAT solver, assumptions, learned implication clauses. — [TABLEAUX 2019](https://www.csl.sri.com/users/sgl/Work/Reports/2019-07-G4-SMT-Tableaux19.pdf)
  - InKreSAT: incremental lazy encoding guided by solver feedback. — [CADE 2013](https://www.ps.uni-saarland.de/Publications/documents/KaminskiTebbi_2013_InKreSAT.pdf)
- **Plain over-approximation CEGAR fails on UNSAT-heavy benchmarks;** UNSAT shortcuts via cores fix this (RECAR: 1118 vs 155 of 1367 unsat solved). — [IJCAI 2017](https://www.ijcai.org/proceedings/2017/0094.pdf)
- **Resolution's advantage on satisfiable problems with huge models:** on MQBF, KSP solves all satisfiable problems while CEGARBox++ times out on satisfiable problems needing exponentially many worlds. CEGARBox++ solves all the unsatisfiable ones. — [AiML 2026](https://arxiv.org/abs/2606.31878)
- **Integration beats portfolio:** CEGARBox++(KSP) reaches 100× speed-ups on hard satisfiable MQBF problems over KSP alone, with no satisfiable timeouts. The authors explicitly contrast this with a non-communicating portfolio. — [AiML 2026](https://arxiv.org/abs/2606.31878)
- **No single prover best everywhere:** the KSP study found that per-instance best provers are spread over InKreSAT, KSP, Spartacus and BDDTab, and that a modal-depth-keyed KSP+InKreSAT portfolio beat other combinations. — [JAR 2020](https://doi.org/10.1007/s10817-018-09503-x)
- **Incomparable proof systems:** QBF expansion vs Q-resolution are exponentially separated both ways, and combining refinements helps CAQE. — [Tentrup, arXiv:1803.09559](https://arxiv.org/pdf/1803.09559)
- **SAT-based LTL already exists and is cited by the modal CEGAR literature:** Li, Zhu, Pu, Vardi, "SAT-Based Explicit LTL Reasoning" (HVC 2015), and the 2019 journal follow-up; BLACK (Geatti, Gigante, Montanari, GandALF 2021). Both are cited in the AiML 2026 paper as the SAT-for-temporal counterparts. — reference list of [arXiv:2606.31878](https://arxiv.org/abs/2606.31878)

### Inferences
These are my proposals for TRP++, ranked by how directly the evidence supports them:
1. **Clause-exchanging hybrid (strongest evidence: CEGARBox++(KSP)).**
   - Run a SAT-based explicit LTL search with one incremental solver over the now/next step clauses (Aalta-style).
   - Exchange clauses bidirectionally with TRP++: TRP++ resolvents and loop-search outputs go into the solver as learned clauses; SAT-learned blocking clauses go into TRP++ as derived universal clauses, which is sound because both are consequences of the same SNF set.
   - Use TRP++ saturation as a SAT-shortcut, and SAT models as early satisfiability witnesses.
   - In the K setting, the resolution prover supplied the satisfiable-side strength. In LTL, TRP++'s saturation (including loop search terminating without contradiction) plays the same role.
2. **Incremental SAT with assumptions to implement loop search and step-resolution subproblems.** Each iteration of the loop search asks propositional questions about step clauses relative to a candidate loop formula, which is the kind of query intuit and CEGARBox answer with one persistent solver under assumptions. This is inferred by analogy; no paper does it for TRP++.
3. **Core-guided clause-set reduction (from MoSaiC's selectors).** Use bounded unrolling plus selector assumptions to find SNF subsets that are unsatisfiable at depth k, and prioritise them in TRP++ (a sound UNSAT shortcut).
4. **Avoid optimistic small-model search (from RECARBox's failure),** and avoid plain over-approximation CEGAR on UNSAT-heavy benchmark sets (MoSaiC's plain CEGAR).
5. **Feature-keyed portfolio as a baseline** (KSP+InKreSAT keyed on modal depth). Report sat/unsat splits per family when evaluating, as all the cited comparisons show split-dependent winners.

### Gaps
- No paper was found that integrates a SAT solver into a clausal temporal resolution prover for LTL (TRP++ or similar), or that compares TRP++ head-to-head with SAT-based explicit LTL solvers (Aalta, BLACK) within the sources read here. That comparison is presumably covered by other researchers in this project.
- Numeric results for the 2021 and 2026 CEGARBox papers exist only as plots in what I read.
