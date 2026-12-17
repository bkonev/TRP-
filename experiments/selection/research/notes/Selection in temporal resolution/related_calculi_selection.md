# Selection functions in resolution calculi for logics close to PLTL (CTL, K/K_n, labelled superposition for PLTL, monodic FOTL)

Source access note: several primary PDFs (ACM DL, Springer, core.ac.uk, MPI domino) refused automated access. The CTL material comes from the full text of the 2008 Liverpool technical report "First-order resolution for CTL" (ULCS-08-010). That report is the long version behind the CADE 2009, AI Communications 2010 and TOCL 2014 papers. The modal material comes from the full text of the TOCL 2019 accepted manuscript and the IJCAI 2017 abridged KSP report. The LS4 material comes from the authors' IJCAR 2012 slides (full paper not reachable). The TSPASS material comes from the full text of the ULCS-09-008 technical report. I extracted the text of these PDFs locally, so some symbols came out garbled. In the notes below, "proved" means a theorem in the source and "heuristic/empirical" means an experimental observation.

## 1. CTL resolution (Zhang, Hustadt, Dixon): how ordering and selection are used, restrictions, loop search, experiments

### Takeaway
The CTL calculus R^{≻,S}_CTL applies a standard ordering + selection restriction to the step resolution rules SRES1–SRES8 only. The ordering is any well-founded total atom ordering, and the selection function picks any set of negative literals. The restriction applies only to the literals inside the next-state (right-hand) parts of step clauses. The eventuality resolution rules ERES1/ERES2 and the E-loop search are not restricted by the ordering or selection. Completeness is proved for every such ordering and selection function, using a behaviour-graph deletion argument that falls back on completeness of propositional ordered resolution with selection. The published experiments compare CTL-RP only with the Tableau Workbench (TWB). None of the sources I could read has an ablation of selection versus no selection.

### Cited Findings
**Bibliography**
- L. Zhang, U. Hustadt, C. Dixon, "A resolution calculus for the branching-time temporal logic CTL", ACM Transactions on Computational Logic 15(1), 2014, pp. 1–38. Abstract: "restrict the resolution rules with an ordering and a selection function to reduce the search space", and the calculus is sound, complete and terminating — [Manchester Research Explorer](https://research.manchester.ac.uk/en/publications/a-resolution-calculus-for-the-branching-time-temporal-logic-ctl/); [Liverpool repository](https://livrepository.liverpool.ac.uk/13453/)
- L. Zhang, U. Hustadt, C. Dixon, "A Refined Resolution Calculus for CTL", CADE-22, LNCS/LNAI, Springer 2009, DOI 10.1007/978-3-642-02959-2_20. Its step resolution rules use an atom ordering ≻ and a selection function S, which helps to "prune the search space dramatically" — [Springer](https://rd.springer.com/chapter/10.1007/978-3-642-02959-2_20); [bibtex](https://bibtex.github.io/CADE-2009-ZhangHD.html)
- L. Zhang, U. Hustadt, C. Dixon, "CTL-RP: A computation tree logic resolution prover", AI Communications 23(2–3), 2010 — [IOS Press](https://content.iospress.com/articles/ai-communications/aic463); [Hustadt page](https://www.csc.liv.ac.uk/~ullrich/publications/Zhang+Hustadt+Dixon@AIC2010.html)
- Technical report (full text used for the details below): L. Zhang, U. Hustadt, C. Dixon, "First-order resolution for CTL", ULCS-08-010, University of Liverpool, 2008 — [PDF](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)

**How ordering and selection are defined (proved setting)**
- "An atom ordering for R^{≻,S}_CTL is a well-founded and total ordering ≻ on the set P_PL." It is extended to literals by treating p as {p} and ¬p as {p,p}, so ¬p ≻ p but ¬p is smaller than q or ¬q whenever q ≻ p — [ULCS-08-010](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)
- "A selection function is a function S mapping every propositional disjunction C to a possibly empty subset S(C) of the negative literals occurring in C." Selection is applied to the propositional disjunction C on the right-hand (next-state) side of a clause, not to the left-hand conjunction P — [ULCS-08-010](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)
- Restriction of step rules. A step resolution rule (SRES1–SRES8, covering the A-step/A-step, E-step/A-step, E-step/E-step (same index), step/global and global/global combinations) is applicable only under one of two conditions:
  - (C1) l is positive, l is strictly maximal in C, and nothing is selected in C∨l. In addition, ¬l is selected in D∨¬l, or nothing is selected there and ¬l is maximal in D.
  - (C2) is the same with the polarities swapped.
  This is exactly the standard first-order "eligible literal" condition — [ULCS-08-010](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)
- Left-hand sides are never resolved on. In the first-order emulation in CTL-RP, the first-order ordering makes literals at the successor term app(s,x) larger than literals at x. The paper states that the first-order calculus "does not allow an inference resolving literals from left-hand sides of determinate clauses". The first-order selection function is defined to mirror S: a negative literal in the right-hand part is selected iff the corresponding propositional literal is selected by S — [ULCS-08-010](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)

**How completeness is proved (proved)**
- The proof works on a "labelled behaviour graph" and shows that every node or edge deletion can be matched by step or eventuality resolution. For the propositional part, the proof uses the fact that the relevant clause set "has a refutation by propositional ordered resolution with selection using the same ordering and selection function as for R^{≻,S}_CTL". Completeness therefore holds for any well-founded total ordering and any negative-literal selection function — [ULCS-08-010](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)
- The conclusion claims "a new completeness proof with a different approach from [Bolotov]", which "also shows that some eventuality resolution rules in [5], which are the most costly rules of the calculus, are redundant". Theorem 9 shows that a refutation by R^{≻,S}_CTL exists iff an emulating refutation exists by first-order ordered resolution with selection (SPASS) plus the eres loop procedure — [ULCS-08-010](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)

**Loop search and eventuality rules**
- ERES1/ERES2 have side conditions on sets of (merged) step clauses and are not subject to the ordering or selection conditions. Premises are found by an E-loop search algorithm adapted from Bolotov and Dixon. This algorithm assumes "the set T is saturated by step resolution, that is, rules SRES1 to SRES8". In this setting an A-loop search is unnecessary because E-loop search is enough for both ERES rules — [ULCS-08-010](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)
- In CTL-RP, the loop search (procedure eres) is run by first-order resolution on goal clauses marked with a special literal ls(x), together with condensation and subsumption. The completeness proof restricts ERES "to loop formulae that can be found by a CTL equivalent of our loop search algorithm" and argues that this restriction is still complete — [ULCS-08-010](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)

**Experiments (CTL-RP 00.09 vs TWB 3.4; no selection ablation)**
- Setup: Intel Core 2 at 2.13 GHz, 3 GB RAM, Fedora 9. The authors note "There is no established way to evaluate the performance of CTL decision procedures", so they built four benchmark sets themselves — [ULCS-08-010](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)
- CTL-BF1 (8 textbook equivalences): both provers take under 0.1 s on every formula. Examples: A□p ≡ ¬E◇¬p takes 0.008 s with CTL-RP vs 0.005 s with TWB; the E(pUq) unfolding takes 0.049 s vs 0.005 s; the A(pUq) unfolding takes 0.068 s vs 0.005 s. TWB is clearly faster on 2 formulae — [ULCS-08-010](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)
- CTL-BF2 (finite-state system plus 5 properties): CTL-RP outperforms TWB by about 1000x on 2 formulae and about 100x on the other 3 — [ULCS-08-010](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)
- CTL-BF3 (100 random formulae, each with 30 transition and 5 property specifications, mixed sat/unsat, 200 s limit): CTL-RP solved all 100 in under 1 s each, most in under 0.5 s. TWB failed on 21 of 100 — [ULCS-08-010](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)
- CTL-BF4 (Alternating Bit Protocol, 3 valid properties): CTL-RP took 1.39 s, 192.86 s and 326.02 s. TWB "did not terminate within 20 hours" on any of them — [ULCS-08-010](https://techreports.csc.liv.ac.uk/tr2008/ulcs-08-010.pdf)

### Inferences
- This design is the closest analogue to adding selection in TRP++. In SNF-style step clauses P ⇒ ○C, ordering and selection apply only to the next-state disjunction C, and to global (universal) clauses. Completeness holds for arbitrary negative selection because the propositional core is standard ordered resolution with selection and the behaviour-graph argument reduces to it.
- In CTL, the loop search runs on a clause set saturated by step resolution under ordering/selection. So the loop search can only find loops whose merged clauses are derivable under the restricted rules. The completeness proof covers this case. For TRP++, the analogous question is whether the loop search still finds all loops when the saturation underneath it uses selection. The CTL proof suggests this works when the loop search is defined over "clauses derivable by the restricted step rules", but the argument would have to be checked for TRP++'s own loop-search implementation.
- The "dramatic pruning" claim (CADE 2009) seems to refer mainly to the refined rules and the redundant ERES rules relative to Bolotov's calculus. No source I read shows an experiment isolating the effect of the selection function.

### Gaps
- I could not access the TOCL 2014 and AI Communications 2010 full texts. They may contain further experiments, for example later CTL-RP versions or comparisons with other CTL provers. I found no evidence of experiments comparing different selection functions, or selection versus no selection, in CTL-RP.
- I could not confirm which concrete selection function CTL-RP uses by default. It inherits SPASS's selection options through the first-order encoding, but the report does not say which setting was used in the experiments.

## 2. Modal resolution for K_n (Nalon, Hustadt, Dixon; prover KSP): refinements and sat/unsat results

### Takeaway
KSP implements a modal-layered hyper-resolution calculus on top of a set-of-support, given-clause loop. Users can choose ordered, negative, positive, or negative+ordered resolution. Selection functions in the Bachmair–Ganzinger sense are not a separate KSP option: "selection" in these papers means choosing the given clause, for example the shortest clause.

Ordered resolution is not complete in general for the modal calculus, because ordered resolution lacks consequence completeness. It is complete only after a normal-form change (SNF++_ml) that adds fresh literals and constrains the ordering. Negative resolution needs its own normal form (SNF+_ml).

The experimental findings differ between papers:
- IJCAI 2017 / IJCAR 2016 (1000 s limit): ordered ("cord") is best on MQBF for both sat and unsat formulae.
- TOCL 2019 (60 s limit): negative is best on MQBF, and ordered and unrefined are almost tied (906 vs 901 solved).
- LWB: the refinements tie on total solved but differ sharply per class. Ordered is hurt by the extra symbols and clauses that SNF++_ml introduces.

### Cited Findings
**Bibliography**
- C. Nalon, U. Hustadt, C. Dixon, "KSP: A resolution-based prover for multimodal K", IJCAR 2016 — [author PDF](https://cgi.csc.liv.ac.uk/~ullrich/publications/Nalon+Hustadt+Dixon@IJCAR2016.pdf) (not fetchable); [IJCAR 2016 slides](https://www.uc.pt/en/congressos/ijcar2016/files/presentationIJCAR_Nalon)
- C. Nalon, U. Hustadt, C. Dixon, "KSP: A Resolution-based Prover for Multimodal K, Abridged Report", IJCAI 2017, pp. 4919–4923 — [IJCAI](https://www.ijcai.org/proceedings/2017/0694.pdf)
- C. Nalon, C. Dixon, U. Hustadt, "Modal Resolution: Proofs, Layers and Refinements", ACM TOCL 20(4), 2019, pp. 1–38, DOI 10.1145/3331448 — [Liverpool repository](https://livrepository.liverpool.ac.uk/3045580/); [AAM PDF](https://livrepository.liverpool.ac.uk/3045580/1/layered-ksp-tocl.pdf)
- C. Nalon, U. Hustadt, C. Dixon, "KSP: Architecture, Refinements, Strategies and Experiments", Journal of Automated Reasoning, 2020, DOI 10.1007/s10817-018-09503-x — [Springer](https://link.springer.com/article/10.1007/s10817-018-09503-x) (full text not accessible)
- C. Nalon, U. Hustadt, C. Dixon, "A modal-layered resolution calculus for K", TABLEAUX 2015 (cited as [40] in the TOCL paper, which "extends" it) — [TOCL AAM](https://livrepository.liverpool.ac.uk/3045580/1/layered-ksp-tocl.pdf)

**Refinements implemented (IJCAI 2017)**
- The main loop is Otter's given-clause algorithm, a variant of set of support. Clauses are partitioned by modal level, and "for each modal level ml, a literal clause is selected" and resolved only with clauses at the same level or with modal clauses at level ml−1 — [IJCAI 2017](https://www.ijcai.org/proceedings/2017/0694.pdf)
- LRES (literal resolution) can additionally be restricted to:
  - ordered: resolve only on maximal literals "with respect to an ordering chosen by the prover in such a way to preserve completeness"
  - negative: one premise is a negative clause
  - positive: one premise is a positive clause
  - negative + ordered
  The authors note that "the completeness of some of these refinements depends on the particular normal form chosen" — [IJCAI 2017](https://www.ijcai.org/proceedings/2017/0694.pdf)

**Completeness conditions (proved, TOCL 2019)**
- Negative resolution: the plain layered calculus is not complete under negative resolution (Example 6.3). It becomes complete (Theorem 6.4) on SNF+_ml, where only positive literals appear in the scope of modal operators, which is achieved by renaming ¬p under □/◇ with fresh t′. The proof uses consequence completeness of negative (semantic) resolution: every negative clause that is a consequence of the literal clauses gets generated, which is what the GEN1/GEN3 hyper-rules need — [TOCL 2019 AAM](https://livrepository.liverpool.ac.uk/3045580/1/layered-ksp-tocl.pdf)
- Ordered resolution: the ordering is "a well-founded and total ordering" on the propositional symbols, extended so that ¬p ≻ p. "Ordering refinements … are not complete in general. We show, however, that there is a particular ordering for which the calculus given here is complete."
  - Example 6.6 shows that the ordering t0 ≻ t1 ≻ t2 ≻ p ≻ q blocks every inference on an unsatisfiable set.
  - The fix (SNF++_ml) renames literals in the scope of modal operators with fresh t′ and extends the ordering with p ≻ t′ for all original p, so the new symbols are minimal. Under that condition ordered LRES derives the literal clauses that GEN1/GEN3 need (Lemma 6.8, Theorem 6.9).
  - The underlying problem is that "ordered resolution lacks consequence completeness" — [TOCL 2019 AAM](https://livrepository.liverpool.ac.uk/3045580/1/layered-ksp-tocl.pdf)
- Related work: refinements "based on selection functions and ordering for the labelled resolution calculus for Hybrid logics are given in [3]", i.e. C. Areces, D. Gorín, "Resolution with Order and Selection for Hybrid Logics", JAR 46(1), 2011, pp. 1–42 — [TOCL 2019 AAM](https://livrepository.liverpool.ac.uk/3045580/1/layered-ksp-tocl.pdf)

**Experiments: IJCAI 2017 / IJCAR 2016 (1000 s limit, median of 5 runs, Intel i7-2600 at 3.4 GHz)**
- Benchmarks:
  - MQBF: 1016 formulae, 617 satisfiable and 399 unsatisfiable (status as reported by at least one prover)
  - LWB: 1008 formulae, half satisfiable and half unsatisfiable
  - 3CNF_K: 1000 formulae, 457 satisfiable and 464 unsatisfiable
  — [IJCAI 2017](https://www.ijcai.org/proceedings/2017/0694.pdf)
- Comparing refinements on MQBF (plain, negative, positive, negative-ordered, cord): "The cord configuration offers the best performance." Ordered resolution "restricts the applicability of the rules further than the other refinements". This is "an advantage on satisfiable formulae in that a saturation can be found more quickly, but also on unsatisfiable formulae where with this refinement KSP finds refutations much more quickly than with any of the other refinements." The numbers are only in a cactus plot, Fig. 2a — [IJCAI 2017](https://www.ijcai.org/proceedings/2017/0694.pdf)
- Comparison with other provers:
  - MQBF: KSP beats BDDTab, FaCT++, InKreSAT, Spartacus, and OFT+Vampire.
  - LWB: KSP is roughly on par with BDDTab, FaCT++ and InKreSAT, while Spartacus is best.
  - 3CNF_K (low modal depth): KSP is worst.
  — [IJCAI 2017](https://www.ijcai.org/proceedings/2017/0694.pdf)

**Experiments: TOCL 2019 (60 s limit, median of 5 runs, shortest clause chosen as given clause, forward+backward subsumption)**
- MQBF: "negative resolution performs better than both ordered and unrefined resolution". "Somehow surprisingly, unrefined resolution performs almost as well as ordered resolution": 906 formulae solved with ordered vs 901 with unrefined. The authors' explanation is that each modal level has few propositional symbols, and that the normal forms needed for the refinements add symbols — [TOCL 2019 AAM](https://livrepository.liverpool.ac.uk/3045580/1/layered-ksp-tocl.pdf)
- LWB: "no discernible difference" in total solved, but large differences per class (Table 4: number solved / highest parameter solved, for unrefined, negative, ordered).
  - Ordered resolution is better on k_branch_n, k_poly_n and k_poly_p:

    | Class | Unrefined | Negative | Ordered |
    |---|---|---|---|
    | k_branch_n | 2 / 2 | 4 / 4 | 12 / 12 |
    | k_poly_n | 10 / 20 | 11 / 40 | 18 / 180 |
    | k_poly_p | 11 / 40 | 11 / 40 | 19 / 200 |

  - Ordered resolution is much worse on the k_t4p classes:

    | Class | Unrefined | Negative | Ordered |
    |---|---|---|---|
    | k_t4p_n | 31 / 2200 | 31 / 2200 | 19 / 1000 |
    | k_t4p_p | 50 / 9000 | 50 / 9000 | 39 / 3000 |

  The _p classes are provable (unsatisfiable negation) and the _n classes are non-provable (satisfiable) — [TOCL 2019 AAM](https://livrepository.liverpool.ac.uk/3045580/1/layered-ksp-tocl.pdf)
- Cost of the normal form required for completeness:
  - MQBF: average propositional symbols per problem go from 4605 (SNF_ml) to 4661 (SNF+) to 9016 (SNF++), and clauses go from 6410 to 6426 to 10781.
  - LWB: symbols go 7496 → 8189 → 13377 (+9% for SNF+, +78% for SNF++), and clauses go 10633 → 11309 → 16498 (+6%, +55%).
  - Unrefined resolution on SNF++ is "significantly worse", which the authors use to explain ordered resolution's poor results — [TOCL 2019 AAM](https://livrepository.liverpool.ac.uk/3045580/1/layered-ksp-tocl.pdf)
- Subsumption under negative resolution: forward subsumption is essential. Adding backward subsumption gains 20 more formulae (2.2%) on MQBF and 86 more (30.0%) on LWB — [TOCL 2019 AAM](https://livrepository.liverpool.ac.uk/3045580/1/layered-ksp-tocl.pdf)

### Inferences
- The IJCAI 2017 result (cord best) and the TOCL 2019 result (negative best, ordered ≈ unrefined) are based on different time limits (1000 s vs 60 s) and probably different prover versions and normal-form settings. Taken together, the ranking of refinements depends on the benchmark and on the configuration, and no single refinement dominates.
- The main lesson for TRP++: when a refinement needs a normal-form change to stay complete (here, fresh minimal symbols for ordered resolution), the extra symbols and clauses can cancel out the pruning. A fixed selection of one negative literal in TRP++ needs no normal-form change if, as in the CTL and fine-grained calculi, completeness holds for arbitrary negative selection. That avoids this particular cost.
- KSP's negative resolution is close in spirit to "always select a negative literal": a clause with a negative literal resolves only on it. The KSP experiments suggest that negative-literal-driven restrictions can be competitive on large structured unsat/sat mixes such as MQBF.

### Gaps
- I could not access the JAR 2020 paper. It probably has the most complete refinement × strategy tables, including positive resolution and sat/unsat breakdowns per refinement.
- The IJCAI 2017 refinement comparison is graphical only. I have no per-refinement solved counts split by sat/unsat.
- KSP does not appear to implement Bachmair–Ganzinger-style literal selection functions as a separate option. I found no statement that it does.

## 3. Labelled superposition for PLTL (Suda, Weidenbach; prover LS4): orderings, selection, comparison with TRP++

### Takeaway
LPSup treats a PLTL clause set as an infinite set of propositional clauses over time-indexed signatures, represented finitely by labelled clauses. It replaces TRP++-style temporal (loop) resolution with saturation plus a repetition check and a "Leap" inference. The authors say the labelled framework "inherently justifies ordering restrictions, redundancy elimination and effective partial model building".

LS4 itself is a SAT-solver-driven (Minisat 2.2.0) implementation with partial model guidance. On the IJCAR 2012 benchmarks it clearly beats trp++ 2.0, especially on satisfiable problems: 38 satisfiable HW-reach and 38 satisfiable HW-live problems solved, against 3 and 7 for trp++.

### Cited Findings
**Bibliography**
- M. Suda, C. Weidenbach, "Labelled Superposition for PLTL", LPAR-18, LNCS 7180, pp. 391–405, Springer 2012. Extended version: MPI-I-2012-RG1-001, January 2012, 42 pp. — [MPI report record](https://domino.mpi-inf.mpg.de/internet/reports.nsf/144ba569acc69e99c125647900447126/44df142a97f61c63c125797d002e1c25); [MaRDI](https://portal.mardi4nfdi.de/wiki/Publication:2891470)
- M. Suda, C. Weidenbach, "A PLTL-Prover Based on Labelled Superposition with Partial Model Guidance", IJCAR 2012, LNCS 7364, DOI 10.1007/978-3-642-31365-3_42 — [Springer](https://link.springer.com/doi/10.1007/978-3-642-31365-3_42); [bibtex](https://bibtex.github.io/IJCAR-2012-SudaW.html)
- M. Suda, "Variable and clause elimination for LTL satisfiability checking", arXiv:1306.5539 (v2, Sep 2013) — [arXiv](https://arxiv.org/abs/1306.5539)

**Calculus (from abstracts and search snippets of the report)**
- The approach treats temporal formulae as infinite sets of purely propositional clauses over an extended signature, represented by finite sets of labelled propositional clauses. "The new representation enables the replacement of the complex temporal resolution rule … by a fine-grained repetition check of finitely saturated labelled clause sets followed by a simple inference." Saturated labelled clause sets can be used to generate counterexamples for non-valid conjectures — [MPI report record](https://domino.mpi-inf.mpg.de/internet/reports.nsf/144ba569acc69e99c125647900447126/44df142a97f61c63c125797d002e1c25); [pure.mpg.de](https://pure.mpg.de/pubman/item/item_1857502_5)

**LS4 implementation and experiments (IJCAR 2012 slides)**
- Implementation: about 1K lines of C++, with Minisat 2.2.0 as the back-end SAT solver, extended to track clause dependencies, plus variable and clause elimination adapted to the temporal setting. It was compared with trp++ 2.0 and the LWB 1.1 tableau functions "satisfiable" (Janssen) and "model" (Schwendimann) — [IJCAR 2012 slides](https://pdfs.semanticscholar.org/1999/8b8fe26ed3902eaf7539297c15730ff49c7c.pdf)
- Experiment I (SAT/UNSAT answers within 60 s):

  | Set (size) | LS4 | trp++ | LWB satisfiable | LWB model |
  |---|---|---|---|---|
  | TRP-suite (22) | 2/20 | 2/19 | 2/13 | 2/13 |
  | HW-reach (465) | 38/55 | 3/30 | 0/0 | 0/0 |
  | HW-live (118) | 38/15 | 7/7 | 3/4 | 0/1 |

  — [IJCAR 2012 slides](https://pdfs.semanticscholar.org/1999/8b8fe26ed3902eaf7539297c15730ff49c7c.pdf)
- Experiment II (largest formula size solved under 60 s):

  | Family (range) | LS4 | trp++ | LWB satisfiable | LWB model |
  |---|---|---|---|---|
  | bincnt (1–16) | 10 | 16 | 11 | 6 |
  | binip (2–10) | 10 | 5 | 6 | 3 |

  So trp++ beat LS4 on bincnt — [IJCAR 2012 slides](https://pdfs.semanticscholar.org/1999/8b8fe26ed3902eaf7539297c15730ff49c7c.pdf)
- The full IJCAR paper reportedly states that LS4 is the only system to solve all problems in the TRP-suite. I only saw this in a search snippet and could not verify it against the paper — [ResearchGate](https://www.researchgate.net/publication/262289815_A_PLTL-Prover_Based_on_Labelled_Superposition_with_Partial_Model_Guidance)
- Later independent work (search snippets only) reports that LS4 and trp++ both "substantially benefit" from Suda's temporal variable/clause elimination preprocessing, and that on some families a SAT-based LTL checker was fastest with TRP++ slowest — [arXiv 1306.5539](https://arxiv.org/pdf/1306.5539); [arXiv 1401.5677](https://arxiv.org/pdf/1401.5677)

### Inferences
- LS4's advantage over trp++ comes mainly from a different architecture: SAT-solver-driven, model-guided search with incremental repetition detection. It does not come from a cleverer ordering or selection within resolution. Its largest gains over trp++ are on satisfiable inputs (HW-reach 38 vs 3, HW-live 38 vs 7), where saturation-based TRP++ has to saturate fully, and selection only shrinks that saturation by pruning inferences.
- Selection in TRP++ could reduce the size of the saturated set on satisfiable problems, which is where TRP++ is weakest compared with LS4. No source tests this.

### Gaps
- I could not read the LPAR 2012 paper or the MPI report full text, so I cannot report the exact ordering or selection conditions of LPSup. My unverified recollection is that LPSup uses an ordering in which next-state (primed or later-time) variables are larger than current-state ones, and that its completeness argument depends on this. This needs checking against MPI-I-2012-RG1-001.
- Suda's PhD thesis (2015) was not located or read. It may contain larger LS4 vs TRP++ comparisons, for example on the Schuppan–Darmawan ATVA'11 benchmarks.
- I found no statement that LS4 uses a literal selection function. Its "selection" is effectively the SAT solver's partial-model-driven choice of which clause to derive.

## 4. Ludwig & Hustadt (TSPASS): selection functions, model construction, experiments

### Takeaway
TSPASS (built on SPASS 3.0) and TeMP implement ordered fine-grained resolution with selection. For propositional temporal problems, this calculus is sound and complete for any admissible ordering (well-founded, total) and any negative-literal selection function. This is proved (Theorem 5 of the underlying paper, quoted as Theorem 2 by Ludwig and Hustadt).

Ludwig and Hustadt's model construction for satisfiable PLTL problems reuses the Bachmair–Ganzinger model construction for clause sets saturated under ordered resolution with selection. It therefore also works with a selection function, although their worked examples use an empty selection function. Their reported experiments concern model-construction overhead, not selection versus no selection.

### Cited Findings
**Bibliography**
- M. Ludwig, U. Hustadt, "Implementing a fair monodic temporal logic prover", AI Communications 23(2–3), 2010, pp. 69–96, DOI 10.3233/AIC-2010-0457. TSPASS is based on SPASS 3.0, and the paper presents a fair inference architecture motivated by TeMP's inability to guarantee fair derivations — [IOS Press](https://content.iospress.com/articles/ai-communications/aic457); [bib](https://www.csc.liv.ac.uk/~ullrich/publications/Ludwig+Hustadt@AIC2010.bib)
- M. Ludwig, U. Hustadt, "Resolution-Based Model Construction for PLTL", TIME 2009. Extended version: Technical Report ULCS-09-008, University of Liverpool, 10 Nov 2009 — [PDF](https://techreports.csc.liv.ac.uk/tr2009/ulcs-09-008.pdf)
- TSPASS source — [GitHub](https://github.com/michel-ludwig/tspass)

**Ordering and selection (proved)**
- "We assume that we are given an admissible ordering ≻, that is, a strict partial ordering on propositional symbols that is well-founded and total, and a selection function S which maps any propositional clause C to a (possibly empty) subset of its negative literals." A literal is eligible if it is selected, or if nothing is selected and it is maximal. The restriction applies to resolution between universal clauses, between initial and universal clauses, and between initial clauses. It also applies to fine-grained step resolution between two step clauses, or between a step clause and a universal clause, on the next-state disjunctions — [ULCS-09-008](https://techreports.csc.liv.ac.uk/tr2009/ulcs-09-008.pdf)
- The eventuality resolution rule (premises are merged step clauses satisfying loop side conditions) is not restricted by ordering or selection: "rule (v) is much more complex, as it requires … an indeterminate (though finite) number of complex combinations of step clauses" — [ULCS-09-008](https://techreports.csc.liv.ac.uk/tr2009/ulcs-09-008.pdf)
- "Ordered fine-grained resolution with selection is sound and complete for propositional temporal problems" (Theorem 2, citing [8], Theorem 5). The statement is: for any admissible ordering ≻ and any selection function S, P is unsatisfiable iff there is a refutation, and "P is unsatisfiable iff any fair … derivation is a refutation of P". A version without ordering or selection appeared first in [10] — [ULCS-09-008](https://techreports.csc.liv.ac.uk/tr2009/ulcs-09-008.pdf)
- Model construction uses Bachmair–Ganzinger's result (Theorem 3, citing [1], Thm 3.16): for any admissible ordering and selection function, a saturated clause set without the empty clause is satisfied by the constructed interpretation I_{≻,S}(N). Lemma 5 has an extra ordering hypothesis, Symbols(N)∖{a1..an} ≻ a1..an, meaning certain distinguished symbols must be smallest. In the worked examples the saturation is done "(and an empty selection function)" — [ULCS-09-008](https://techreports.csc.liv.ac.uk/tr2009/ulcs-09-008.pdf)

**Experiments (model construction in TSPASS vs LWB)**
- Setup: Intel Core 2 E6400, 3 GB, 5-minute timeout, average of 3 runs. Benchmark classes: C1_ran and C2_ran (n=5, 12) plus formulas E3 and E4. LWB keeps its advantage on C2_ran, where it finds models of length 2. TSPASS model construction "proves quite successful" on C1_ran. On E3, model construction takes 34.78 s because there are many critical merged step clauses. On E4, model construction takes 0.71 s, but the initial saturation takes 65.81 s — [ULCS-09-008](https://techreports.csc.liv.ac.uk/tr2009/ulcs-09-008.pdf)

### Inferences
- The fine-grained calculus that TRP++ implements already has a completeness theorem covering arbitrary negative selection functions (Theorem 5 of the cited monodic fine-grained resolution paper, reference [8] in ULCS-09-008). So adding a fixed one-literal selection function to TRP++ is covered by existing theory for the step, universal and initial rules. What remains to check is whether TRP++'s loop-search implementation (which runs its own saturations) keeps finding all loops when those saturations use selection. A further question is whether TRP++'s particular ordering constraints are needed, for example the constraint on loop-search marker symbols, which resembles Lemma 5's minimal-symbol hypothesis.
- Model construction for satisfiable inputs (a TSPASS feature) remains possible with selection, because the Bachmair–Ganzinger construction supports selection. The published examples, however, only use empty selection.

### Gaps
- I could not access the AI Communications 2010 full text. I do not know which SPASS selection setting TSPASS uses by default, or whether any experiment compares selection strategies. The TSPASS GitHub source could be inspected to find out.
- The exact citation for [8] (the fine-grained resolution with selection completeness theorem) was not visible in the extracted text. I believe it is the TeMP or monodic fine-grained resolution work by Hustadt, Konev, Riazanov and Voronkov, but I have not verified this.

## 5. Other temporal/modal resolution provers with selection (TeMP, hybrid logic, coalition logic)

### Takeaway
Calculi with ordering and selection for related logics (hybrid logic, coalition logic, monodic FOTL) all prove completeness for broad classes of orderings and selection functions. Those I read do so as long as selection is restricted to negative literals and the non-local rules (eventuality, modal hyper-rules) are either unrestricted or supported by a normal-form adjustment. I found no published head-to-head experiment that isolates literal selection versus plain ordered resolution in any temporal or modal resolution prover.

### Cited Findings
- TeMP (Hustadt, Konev, Riazanov, Voronkov), built on Vampire, implements ordered fine-grained resolution with selection for monodic FOTL. TSPASS was motivated by the fact that TeMP's architecture cannot guarantee fair derivations — [Ludwig & Hustadt AIC 2010 (IOS)](https://content.iospress.com/articles/ai-communications/aic457); [TeMP on ResearchGate](https://www.researchgate.net/publication/2929817_TeMP_A_temporal_monodic_prover)
- Hybrid logic: C. Areces, D. Gorín, "Resolution with Order and Selection for Hybrid Logics", JAR 46(1), 2011, pp. 1–42, which gives ordering and selection refinements for labelled hybrid-logic resolution (cited in Nalon et al.) — [TOCL 2019 AAM](https://livrepository.liverpool.ac.uk/3045580/1/layered-ksp-tocl.pdf)
- Coalition logic: U. Hustadt, P. Gainer, C. Dixon, C. Nalon, L. Zhang, TABLEAUX 2015 (ordered resolution for coalition logic; seen only as a search hit, contents not read) — [PDF](https://cgi.csc.liv.ac.uk/~ullrich/publications/Hustadt+Gainer+Dixon+Nalon+Zhang@TABLEAUX2015.pdf)
- Classical background cited by Nalon et al.: hyper-resolution is complete under ordering refinements for any ordering on literals, but "for ordered semantic resolution, consequence completeness does not hold for all orderings", which is why ordered modal resolution needs special orderings — [TOCL 2019 AAM](https://livrepository.liverpool.ac.uk/3045580/1/layered-ksp-tocl.pdf)

### Inferences
- The common pattern across CTL, monodic/PLTL fine-grained resolution and hybrid logic is that local, binary propositional-style rules accept an arbitrary well-founded total ordering plus arbitrary negative selection without losing completeness. Trouble appears only where a rule needs consequence completeness, meaning a specific derived clause must be generated: KSP's GEN1/GEN3 hyper-rules and, by analogy, loop search. In TRP++, the loop search is the component to examine. Where the loop search needs particular clauses to be derived (merged step clauses ending in ¬l, or loop-formula candidates), selection may block those derivations unless the loop search's own saturation is unrestricted, or is proved complete with selection as in the CTL Theorem 9 argument.
- Empirically, the only refinement ablations available in neighbouring logics (KSP) show:
  - effects depend strongly on the benchmark (ordered: 12 vs 2 solved on k_branch_n, but 19 vs 31 on k_t4p_n)
  - modest aggregate differences (906 vs 901 on MQBF)
  - the cost of any normal-form change needed for completeness can dominate the result
  The neighbouring literature therefore does not predict whether selection in TRP++ will pay off, so it has to be measured, ideally split by satisfiable and unsatisfiable problems.

### Gaps
- I found no paper on TeMP or TSPASS that reports experiments varying the selection function.
- I did not find evidence that Dixon's TRP or other PLTL clausal resolution provers (for example the Schuppan–Darmawan evaluation) used literal selection.
