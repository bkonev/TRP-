# Resolution refinements on satisfiable inputs (saturation size and time)

Scope: which resolution refinement keeps saturations small when a saturation-based prover must saturate fully to answer "satisfiable". Context is TRP++ (ordered resolution on SNF clauses) and the Schuppan–Darmawan LTL benchmark set.

Legend: **[SAT-specific]** marks evidence measured on, or argued for, satisfiable inputs. **[general]** marks evidence on whole benchmark sets, mostly unsatisfiable.

Method note: full texts were read for Hoder et al. 2016 (via ar5iv), Nalon–Hustadt–Dixon JAR 2020 (published PDF), Schuppan–Darmawan ATVA 2011 (author preprint) and Hustadt–Konev "TRP++: A temporal resolution prover" (author PDF). For the other works only abstracts, catalogue entries or search snippets were reachable. The Manchester (Schmidt) pages and the MPI report server timed out or refused connections, and Springer pages redirect to a login.

---

## 1. Theory: saturated-set size under ordered resolution, ordered resolution with selection, and hyperresolution; saturation as a decision procedure

### Takeaway
No source found compares, in general, the size of propositional saturated sets under ordering, selection and hyperresolution; none of these refinements dominates the others on that measure. The decision-procedure literature uses ordering and selection as tools: they make saturation terminate on a fragment and let a model be read off the saturated set. Selection is the essential ingredient when the procedure is meant to simulate tableaux or build models (Hustadt & Schmidt; Ganzinger & de Nivelle). For a propositional input with a fixed atom ordering, ordered resolution is directional resolution, so the bound "exponential in the induced width of the chosen ordering" applies (see Section 4).

### Cited Findings
- The Handbook chapter "Resolution Decision Procedures" (C. G. Fermüller, A. Leitsch, U. Hustadt, T. Tammet, in J. A. Robinson and A. Voronkov (eds.), *Handbook of Automated Reasoning*, vol. II, Elsevier/MIT Press, 2001, pp. 1791–1849, DOI 10.1016/B978-044450813-3/50027-8) has separate sections on "decision procedures based on ordering refinements", "hyperresolution as decision procedure" and "resolution decision procedures for description logics". Ordering-based and hyperresolution-based termination are thus treated as the two main families. Records disagree on author order (Fermüller, Leitsch, Hustadt, Tammet vs Fermüller, Hustadt, Leitsch, Tammet). — [O'Reilly catalogue entry](https://www.oreilly.com/library/view/handbook-of-automated/9780444508133/B9780444508133500278_1.xhtml); [researchr](https://researchr.org/publication/FermullerLHT01); [TTU library record](https://ws.lib.ttu.ee/digibase/en/Publ/Register/Item/80392)
- H. Ganzinger and H. de Nivelle, "A Superposition Decision Procedure for the Guarded Fragment with Equality", LICS 1999, pp. 295–303. They decide guarded clauses (a strict superset of the guarded fragment with equality) by superposition with a *liftable ordering combined with selection*, which lets them reuse standard completeness results. De Nivelle's earlier 1998 procedure used a non-liftable ordering. According to the abstract, *no sophisticated simplification or redundancy elimination* is needed for termination, and the procedure is time-optimal. — [LICS 1999 abstract page](https://lics.siglog.org/1999/GanzingerdeNivelle-ASuperpositionDecis.html); [PDF](https://people.mpi-inf.mpg.de/~hg/papers/conferences/99LICS.2.pdf)
- Kazakov and de Nivelle later combined redundancy elimination and ordering constraints with a selection function for the guarded fragment with transitive guards. — [Kazakov & de Nivelle PDF](https://www.cs.ox.ac.uk/isg/people/yevgeny.kazakov/publications/confs/KazNiv04Res4GFTG.pdf) (seen only as a search-result summary)
- **[SAT-specific: model building]** U. Hustadt and R. A. Schmidt, "Using Resolution for Testing Modal Satisfiability and Building Models", *J. Automated Reasoning* 28(2):205–232, 2002 (earlier in *SAT 2000*, IOS Press, pp. 459–483). This is a translation-based resolution decision procedure for multi-modal K(m) with intersection, union and converse. It is *based on a selection refinement rather than the ordering refinements* of earlier resolution decision procedures. Its derivations correspond to tableau/sequent derivations, it works as a satisfiability checker *and a model builder*, and it was implemented as an extension of SPASS with comparative experiments. — [dblp](https://dblp.uni-trier.de/rec/journals/jar/HustadtS02.html); [MaRDI record](https://portal.mardi4nfdi.de/wiki/Publication:1610669); [Schmidt publication page](https://staff.cs.manchester.ac.uk/~schmidt/publications/HustadtSchmidt02a.html) (page timed out; details from search snippets)
- Refinements depend on the normal form for completeness, and the renaming they require makes the input bigger. In KSP (modal K_n), negative resolution is incomplete unless the literals in the scope of modal operators are positive (normal form SNF+), ordered resolution needs SNF++, and positive resolution needs SNF− or SNF−−. The authors note that the SNF++ clause set is larger than SNF+, which is typically larger than plain SNF. *"This counterbalances the advantages gained from the more constrained proof search of the refinements."* — [Nalon, Hustadt, Dixon, JAR 64(3):461–484, 2020, published PDF](https://livrepository.liverpool.ac.uk/3031374/3/Nalon2018_Article_AResolution-BasedTheoremProver.pdf)
- **Set of support is unsound for "satisfiable" when combined with ordering.** KSP gives a concrete counterexample. Δ = {p∨q, p∨¬q, ¬p∨q, ¬p∨¬q} is unsatisfiable. With p ≻ q, ordered resolution and the usable set filled with the non-negative clauses (`populate_non_negative`), only one resolvent, ¬q, is produced, and no usable clause has q maximal. The procedure stops and *reports the set satisfiable*. KSP lists the safe combinations: `populate_non_negative` with negative resolution, and `populate_max_lit_positive` with negative or ordered resolution. — [Nalon et al. 2020, §5.4](https://livrepository.liverpool.ac.uk/3031374/3/Nalon2018_Article_AResolution-BasedTheoremProver.pdf)
- Vampire returns "Unknown" whenever it saturates under an *incomplete* selection, so incomplete strategies can never prove satisfiability. — [Hoder et al. 2016 (ar5iv)](https://ar5iv.labs.arxiv.org/html/1604.08055)

### Inferences
- Background knowledge, not re-verified this session: in the Bachmair–Ganzinger framework (Handbook ch. 2, "Resolution Theorem Proving", 2001, the selection-function reference cited by Hustadt & Konev), a saturated set under ordered resolution with *any* selection of negative literals yields a Herbrand model by the standard model construction. A selection function therefore costs no completeness or model-construction ability for "satisfiable" answers. Selecting *all* negative literals of every non-positive clause gives (ordered) positive hyperresolution, the classic model-generation calculus.
- What selection can buy on satisfiable inputs, by analogy with the decision-procedure papers above:
  1. Fewer inferences per clause, since a clause with a selected negative literal takes part in only one inference position.
  2. Possibly a smaller saturated set.
  3. Derivations shaped like tableau or model search (Hustadt & Schmidt).

  Point 2 is not guaranteed. Selection can also *grow* the saturation, because clauses with selected literals act as "rules" that can fire many times. Hoder et al.'s "lookahead" selection exists precisely because the effect depends on the clause set.
- Set of support is not an option for TRP++'s "satisfiable" answers unless the usable set is closed in a way proven complete. KSP's counterexample is directly applicable, since TRP++ already uses ordered resolution.
- Hyperresolution (select all negative literals) would require positive-literal-friendly renaming of the temporal clauses, as KSP's SNF+ shows. The added clauses can offset the gains.

### Gaps
- I found no theorem or empirical study that compares the *size of saturated sets* for propositional clause sets under ordering vs ordering+selection vs hyperresolution. Such a comparison is not expected to exist in general: for any fixed refinement, inputs can be built where it is worse.
- Lock resolution (Boyer 1971) and semantic resolution: no source found in this session with data on satisfiable inputs or saturation size.
- Condensation: no source found. For propositional clauses it reduces to merging duplicate literals, which any set-based clause representation already does (inference).
- The Bachmair–Ganzinger handbook chapter and de Nivelle's work could not be fetched. Bibliographic details: L. Bachmair and H. Ganzinger, "Resolution Theorem Proving", *Handbook of Automated Reasoning* vol. I, pp. 19–99, Elsevier 2001 (cited thus in the Hustadt & Konev TRP++ paper below).

---

## 2. Empirical evidence from first-order provers on literal selection, especially on satisfiable problems

### Takeaway
The only large study found, Hoder–Reger–Suda–Voronkov (IJCAR 2016), shows that literal selection strongly affects Vampire's success. On satisfiable TPTP problems, which need a complete selection, the best complete selections are within about 1–4 problems of each other. Complete lookahead selection (choose the literal that yields the fewest immediate children) is best when AVATAR is off: 195 of 207 satisfiable problems solved. Incomplete selections win on unsatisfiable problems but are unusable for "satisfiable".

### Cited Findings
- Citation: K. Hoder, G. Reger, M. Suda, A. Voronkov, "Selecting the Selection", IJCAR 2016, LNCS 9706, pp. 313–329, DOI 10.1007/978-3-319-40229-1_22; arXiv 1604.08055. — [researchr](https://researchr.org/publication/HoderR0V16/bibtex); [arXiv](https://arxiv.org/abs/1604.08055)
- Selections evaluated in Vampire, by number:
  - 0 = total selection; 1 = maximal selection.
  - SPASS-like: 20 = selection off (all maximal literals), 21 = several maximal, 22 = always select the largest negative literal.
  - E-like: 30 SelectNegativeLiterals, 31 SelectPureVarNegLiterals, 32 SelectSmallestNegLit, 33 SelectDiffNegLit, 34 SelectGroundNegLit, 35 SelectOptimalLit.
  - "Quality" selections built by composing preorders (complete/incomplete pairs): 2/1002 = weight; 3/1003; 4/1004; 10/1010.
  - Lookahead: 11/1011 picks the literal with the fewest estimated children; 12/1012 picks the most, as a control.

  — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)
- Setup: TPTP 6.3.0 FOF/CNF problems, excluding unit-equality and rating-0 problems, 10 s per strategy-problem pair, discount saturation loop, age:weight 1:5, 3 GB. — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)
- **[general]** Results with AVATAR on (solved / unique solutions):
  - 1011 (incomplete lookahead): 4718 / 156
  - 1010: 4461 / 31
  - 11 (complete lookahead): 4333 / 26
  - 1002: 4327 / 62
  - 10: 4226 / 8
  - 2: 4081 / 1
  - 0 (total): 3362 / 8
  - 12: 3308 / 3
  - 1012: 2532 / 5

  With AVATAR off, 5,563 problems were solved in total (5,356 unsatisfiable, 207 satisfiable):
  - 1010: 4289
  - 1011: 4255
  - 1002: 4207
  - 11: 4121
  - 0: 3279
  - 1012: 2403

  Some totals in the AVATAR-on text extraction are garbled. With AVATAR on, about 5,908 problems were solved by some strategy, including 287 satisfiable ones. — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)
- **[SAT-specific]** With AVATAR on, out of 287 satisfiable problems solved by some strategy, the best complete selections were 33 (SelectDiffNegLit, 248, 86.4%), 22 (SPASS "select largest negative", 247) and 11 (complete lookahead, 246). The top three differ by about two problems. — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)
- **[SAT-specific]** With AVATAR off, out of 207 satisfiable problems solved, complete lookahead 11 came first with 195 (94.2%), then 4 (191) and 3 (190). — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)
- Incomplete selections beat their complete counterparts in almost all pairs (exceptions 3 and 12), but Vampire cannot report satisfiability after saturating under them. — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)
- Selection overhead as a share of proof-search time: quality selections about 0.1%, complete lookahead about 1.74%, incomplete lookahead about 4.27%. The authors argue the lookahead cost is "more than well spent". — [ar5iv](https://ar5iv.labs.arxiv.org/html/1604.08055)
- E's widely used default-style selection, SelectMaxLComplexAvoidPosPred (SelectMLCAPP), picks a maximal negative literal, breaking ties by the number of positive literals sharing its predicate symbol. Zipperposition's `e_sel` replicates it. — [Zipperposition Selection docs](https://ocaml.org/p/libzipperposition/2.0/doc/Libzipperposition/Selection/index.html); [Duper Selection docs](https://fredraj3.github.io/SemicircleLaw/docs/Duper/Selection.html)
- **[SAT-specific, propositional, older TRP++ engine]** Hustadt & Konev compared TRP++'s step-resolution engine (ordered resolution, no selection) with SPASS 2.0 (splitting disabled), Vampire 2.0 and Vampire 5.0 on SATLIB, giving median / total CPU seconds and "–" where not all instances were solved:

  | Set | TRP++ | SPASS 2.0 | Vampire 2.0 | Vampire 5.0 |
  |---|---|---|---|---|
  | uf20-91 (sat) | 0.02 / 2.04 | 0.04 / 4.45 | 0.05 / 4.49 | 0.02 / 2.09 |
  | flat30-60 (sat) | 11.49 / 2618.82 | 2289.01 / – | 17.75 / – | 2.95 / 597.10 |
  | uf50-218 (sat) | 196.76 / 27867.16 | 244.86 / – | 34.34 / – | 2.30 / 300.60 |
  | uuf50-218 (unsat) | 108.57 / 19060.00 | 52.26 / 13552.70 | 5.25 / 936.53 | 1.80 / 202.20 |

  Vampire 5.0, which uses literal selection and clause preference, was about 90x faster in total on satisfiable uf50-218. The authors attribute the other provers' advantage on uuf50-218 to "clause selection and preference techniques". — [Hustadt & Konev, "TRP++: A temporal resolution prover", Collegium Logicum vol. 8, Kurt Gödel Society, 2004 (author PDF)](https://cgi.csc.liv.ac.uk/~konev//pdf/HK04.pdf)

### Inferences
- On satisfiable problems, the choice *among reasonable complete selections* matters much less than the choice between complete and incomplete. Any of "select a maximal or largest negative literal" (SPASS 22, E-like 33) or "complete lookahead" (Vampire 11) is a defensible first choice. Lookahead is the one with the best AVATAR-off satisfiable score. TRP++ has no AVATAR, so the AVATAR-off numbers are the closer analogue.
- Lookahead is cheap to implement in a propositional prover: the number of children of selecting literal ¬p equals the number of active clauses with p eligible. TRP++ already groups active clauses by maximal literal, which makes the count an index lookup.
- The SATLIB table is old (2003–04 systems) and mixes clause-selection and literal-selection effects. It suggests the *refinement plus heuristics* gap on satisfiable random CNF can be one to two orders of magnitude, but it does not isolate literal selection.

### Gaps
- No Schulz/E study with per-selection-function results on satisfiable/CounterSatisfiable problems was found. E's manual and the CASC reports were not fetched.
- No SPASS-specific selection study on satisfiable problems was found beyond the Vampire paper's re-implementation of SPASS options 20–22.
- No iProver data on selection for satisfiable problems was found. iProver's resolution component is secondary to its instantiation engine.

---

## 3. Empirical evidence from modal and temporal resolution provers (KSP, TRP/TRP++, Schuppan–Darmawan)

### Takeaway
In KSP (modal K_n), *ordered resolution* gave the best overall results. Its authors say explicitly that the advantage on satisfiable formulae comes from *finding a saturation more quickly*, but the margins over plain or negative resolution were small because the required normal forms are larger. Negative resolution won on random 3CNF_K formulae, about half of them satisfiable, and positive resolution was clearly worst. For TRP++, the original authors observed that most step-resolution saturations are on *satisfiable* clause sets, even for unsatisfiable inputs. The atom ordering changed the number of derived clauses, and they predicted that a selection function would reduce derived clauses further. In Schuppan–Darmawan, TRP++'s best configuration had the highest single-tool score (0.752). TRP++ is weaker on rozier_random and strong on rozier_counter (sat), but the paper does not give a TRP++-specific sat/unsat breakdown in its text.

### Cited Findings
**KSP: C. Nalon, U. Hustadt, C. Dixon, "A Resolution-Based Theorem Prover for K_n: Architecture, Refinements, Strategies and Experiments", J. Automated Reasoning 64(3):461–484, 2020, DOI 10.1007/s10817-018-09503-x** — [published PDF](https://livrepository.liverpool.ac.uk/3031374/3/Nalon2018_Article_AResolution-BasedTheoremProver.pdf); [repository record](https://livrepository.liverpool.ac.uk/id/eprint/3031374)
- Refinements offered:
  - `ordered`: resolve only on maximal literals, using an ordering the prover chooses so that completeness is preserved.
  - `negative`: one premise is a negative clause.
  - `positive`: one premise is a positive clause.
  - `negord`: both negative and ordered.

  Clause selection is set-of-support-based with heuristics shortest, newest, oldest, smallest and greatest. The usable set can be pre-filled with various `populate_*` options.
- Experimental setup:
  - Collections: MQBF, LWB, and 3CNF_K, the last with 1000 formulae of which 457 are known satisfiable and 464 known unsatisfiable.
  - Median of 5 runs with a 1000 CPU-s limit, on an Intel i7-2600 3.4 GHz with 16 GB.
  - Settings for every refinement: shortest-clause selection, forward and backward subsumption, unit and lhs-unit resolution, `prenex` and `early_mlple`.
- **[general]** Results:
  - KSP(ordered) was best on MQBF and LWB.
  - KSP(negative) was best on 3CNF_K.
  - KSP(plain) was slightly worse than both on all three collections.
  - KSP(positive) was significantly worse than the other three.
  - Overall, KSP(ordered) performed best.
- **[SAT-specific claim]** The authors on why ordered resolution wins: ordering "restricts the applicability of the rules further than the other refinements". This is "an advantage on satisfiable formulae in that a saturation can be found more quickly", and also on unsatisfiable formulae. They add that "the difference between KSP(plain), KSP(negative) and KSP(ordered) is smaller than one might expect", because the normal forms each refinement needs are larger.
- Searching the extracted text found no separate sat/unsat breakdown per refinement. The cactus plots (Fig. 2) cover whole collections.

**TRP++ engine: U. Hustadt and B. Konev, "TRP++: A temporal resolution prover", in *Collegium Logicum*, vol. 8, Kurt Gödel Society, 2004** — [author PDF](https://cgi.csc.liv.ac.uk/~konev//pdf/HK04.pdf)
- TRP++ represents SNF clauses as propositional clauses whose literals carry an attribute (initial, global-now, global-next). It uses a total ordering on these literals with initial < now < next, and restricts resolution to maximal literals. Step resolution corresponds exactly to first-order ordered resolution on the arithmetic translation, with p(x) ≺ q(s(x)) ≺ r(s(s(x))).
- Saturation is an OTTER-like given-clause loop (active/passive), with subsumption and forward subsumption resolution, using a trie index that supports forward and backward subsumption.
- **[SAT-specific]** In the authors' words: "on a typical run of the saturation method, the given set of clauses is satisfiable (since the set of clauses are originating from the search algorithm needed for the eventuality resolution rule)". For this reason no special clause-selection or preference heuristics were used; passive clauses are just grouped by maximal literal.
- **[SAT-specific]** On random PLTL class C²_ran, TRP++ and its predecessor TRP derived different numbers of clauses purely because of the *atom ordering*. TRP orders lexicographically by name, while TRP++ by default uses order of first occurrence in the clause set. Satisfiable formulae cause more eventuality-rule applications, and each application launches more step-resolution saturations, so the ordering effect compounds on satisfiable inputs.
- The conclusion says orderings "play an important role", but "at the moment we have no heuristics which could help us to choose the most appropriate ordering". They expected "that the use of a selection function [Bachmair & Ganzinger] can further reduce the number of derived clauses and may in some cases even eliminate the fundamental disadvantage that PLTL decision procedures based on temporal resolution have over tableaux-based decision procedures on classes of PLTL formulae like C²_ran."

**Schuppan & Darmawan: V. Schuppan and L. Darmawan, "Evaluating LTL Satisfiability Solvers", ATVA 2011, LNCS 6996, pp. 397–413, DOI 10.1007/978-3-642-24372-1_28** — [author preprint](https://www.schuppan.de/viktor/VSchuppanLDarmawan-ATVA-2011-preprint.pdf); [project page with full version, 689-page tables, raw data](https://www.schuppan.de/viktor/atva11/); [dblp](https://dblp.uni-trier.de/rec/conf/atva/SchuppanD11.html)
- Solvers evaluated: ALASKA, LWB, NuSMV-BDD, NuSMV-SBMC, pltl (graph/tree), TRP++ (v2.x) and TSPASS (0.94-0.16). LS4 is not included because it appeared later.
- TRP++ options: s/nos (simplification), r/nor (rewriting), al/noal (order statement), dfs/bfs (loop search), p/nop (sometime-resolution pretest), fsr/nofsr (forward subsumption resolution). TRP++ cannot construct models.
- Preliminary stage: configurations with "s nor" were inferior, so only "s r", "nos r" and "nos nor" were kept. The effects of al/noal, dfs/bfs and fsr/nofsr were "unclear", so all combinations were kept, while nop/p had little effect. That left 24 configurations.
- **[general]** Winning configuration per tool (weighted share solved; best / worst / virtual-best over that tool's configurations):

  | Tool | Winning configuration | Best | Worst | VBS |
  |---|---|---|---|---|
  | TRP++ | s r noal bfs nop fsr | 0.752 | 0.593 | 0.776 |
  | NuSMV-BDD | dcx fflt dyn elbwd | 0.743 | – | – |
  | LWB | mod | 0.740 | – | – |
  | NuSMV-SBMC | nodcx c | 0.723 | – | – |
  | pltl | tree | 0.694 | – | – |
  | TSPASS | ext nogrp nosev sub nosls rfmrr- norbmrr nomod mor | 0.667 | – | – |
  | ALASKA | noc nos nob | 0.581 | – | – |

  LWB was declared hors concours because of bugs.
- **[mixed]** Family-level observations:
  - TRP++ is state of the art on instances in rozier_counter, which are satisfiable and have exponentially long shortest models.
  - rozier_random "is solved well by non-resolution-based tools but somewhat more difficult for TRP++ and TSPASS"; the roles are reversed on the trp family.
  - TRP++ and TSPASS have similar strengths and weaknesses, which are complementary to those of the model-searching tools LWB, NuSMV-SBMC and pltl.
- **[SAT-specific, other tools]** NuSMV-SBMC shows the largest sat/unsat difference and solves the most sat instances. 95% of satisfiable instances have shortest models of size 3 or less. The text points to App. D.3/D.4 of the full version for sat-vs-unsat plots of all tools, but gives no TRP++ sat/unsat numbers itself.
- Portfolios: single configurations reach at most a weighted share of 0.752, while a portfolio reaches up to 0.931. All portfolios scoring at least 0.9 contain LWB or NuSMV-SBMC *and* TRP++ or TSPASS. The best two-member portfolios are (LWB, TRP++), (LWB, TSPASS), (NuSMV-SBMC, TRP++) and (NuSMV-SBMC, TSPASS).
- On rozier_formulas, performance varies "considerably" more between an instance and its negation for TRP++ and TSPASS than for the BDD tools. This is consistent with sensitivity to clause-set shape and ordering.

**Other temporal work located but not read in full**
- M. Suda and C. Weidenbach, "A PLTL-Prover Based on Labelled Superposition with Partial Model Guidance", IJCAR 2012, LNCS 7364, DOI 10.1007/978-3-642-31365-3_42 (the LS4 prover). It replaces the temporal resolution rule with a fine-grained repetition check of finitely saturated labelled clause sets, builds partial models on the fly to guide search, and "considerably advance[s] the state of the art" on a benchmark set. The source is on GitHub and based on MiniSat. — [researchr](https://researchr.org/publication/SudaW12); [GitHub](https://github.com/quickbeam123/ls4)
- U. Hustadt and R. A. Schmidt, "Scientific Benchmarking with Temporal Logic Decision Procedures", KR 2002, Toulouse, pp. 533–544 (some listings give 533–546). It is a hypothesis-driven benchmarking methodology, with TRP among the procedures compared. — [bibtex.github.io](https://bibtex.github.io/KR-2002-HustadtS.html); [Schmidt page](https://staff.cs.manchester.ac.uk/~schmidt/publications/HustadtSchmidt02b.html) (timed out)

### Inferences
- The strongest direct evidence for TRP++ is that most of its saturations are of satisfiable step-clause sets, run repeatedly inside loop search. Reducing the saturated-set size is therefore the lever for *all* inputs, and especially for satisfiable LTL formulae, where loop search iterates more.
- KSP shows that ordered resolution is a better baseline than negative or positive resolution, and that positive resolution (or hyperresolution in the "positive premise" sense) is the worst option. Nothing found yet measures ordered resolution *plus* negative selection against plain ordered resolution in a modal or temporal prover.
- Avoid any refinement that forces renaming into a larger normal form. KSP's gains were eaten up by the larger normal forms. A selection function for TRP++ needs no new normal form if it selects only negative literals and keeps ordering for the rest, and is therefore cheap in this respect.
- TRP++'s weakness on rozier_random and its sensitivity to negation fit the hypothesis that the order of first occurrence is a poor default ordering. Section 4 gives a principled alternative.

### Gaps
- KSP sat-vs-unsat breakdown per refinement: not in the main text. Fig. 2 aggregates by collection only.
- Schuppan–Darmawan TRP++ sat-vs-unsat numbers: only in App. D.3/D.4 of the full version (`VSchuppanLDarmawan-ATVA-2011-full.pdf`, over 10 MB, which exceeded the fetch limit) and in the 689-page aggregate tables.
- Suda–Weidenbach IJCAR 2012 tables comparing LS4 with TRP++ by sat/unsat: not retrieved (Springer login; MPI report server refused the connection). The technical report is MPI-I-2012-RG1-001.
- Rozier & Vardi (SPIN 2007 / STTT 2010): not retrieved this session. They did not evaluate TRP++ as far as I know (unverified).
- TSPASS (Ludwig & Hustadt; "Resolution-Based Model Construction for PLTL", TIME 2009, cited in Schuppan–Darmawan): its use of ordered resolution with selection was not verified.

---

## 4. Propositional SAT perspective: directional resolution as ordered resolution with a fixed variable order

### Takeaway
Directional resolution (Davis–Putnam elimination along a fixed variable order) is ordered resolution under a fixed atom ordering. Its "directional extension" is non-empty, i.e. contains no empty clause, if and only if the input is satisfiable. A model can be read off backtrack-free in linear time, and time and space are exponential in the *induced width* w*(d) of the ordering d. So the atom ordering, not selection, is the first-order determinant of saturation size on satisfiable propositional inputs. Directional resolution greatly outperforms DPLL on low-width (chain, k-tree) problems.

### Cited Findings
- R. Dechter and I. Rish, "Directional Resolution: The Davis-Putnam Procedure, Revisited", KR'94 (UCI tech. report R29). Directional resolution is a variant of the original DP algorithm. Its worst-case complexity is bounded by *induced width* and *diversity*, which identifies structure-based tractable classes. Experiments on structured problems (chains, k-tree embeddings) show it substantially outperforming DP backtracking. — [UCI page R29](https://ics.uci.edu/~dechter/publications/r29.html); [UCI PDF](https://ics.uci.edu/~dechter/publications/r29-dr_KR94.pdf); [presentation slides](https://www.cse.sc.edu/~mgv/csce781sp13/presentations/dechter94.pdf)
- The DP corollary as restated by Dechter & Rish: a theory has a non-empty directional extension iff it is satisfiable. — [UCI page R29 / search summary](https://ics.uci.edu/~dechter/publications/r29.html)
- I. Rish and R. Dechter, "Resolution versus Search: Two Strategies for SAT" (UCI R80; journal version in *J. Automated Reasoning* 24(1–2), 2000, DOI 10.1023/A:1006303512524). DR's complexity is tied to the width w* of the problem graph, and DR is very efficient on low-w* problems, "greatly outperforming" DPLL. DR also yields a compiled theory from which each model is found in linear time (knowledge-compilation property). They also propose DR/DPLL hybrids with parameters that bound the resolution effort. — [UCI page R80](https://ics.uci.edu/~dechter/publications/r80.html); [UCSC course copy](https://www.cse.sc.edu/~mgv/csce582sp24/links/R80.pdf); [DOI](https://www.doi.org/10.1023/A:1006303512524)
- Course material restating the bound: time and memory are exponential in w*(d), the induced width along ordering d. — [UCI ICS-276 slides, 2019](https://ics.uci.edu/~dechter/courses/ics-276/spring-19/slides/class3-2019.pdf)

### Inferences
- Exact correspondence (my derivation): with a total atom ordering x_1 < … < x_n, ordered resolution resolves only on a clause's maximal atom. Processing buckets from x_n down, DR resolves every pair of clauses in bucket x_i on x_i and places the resolvent in the bucket of its own maximal atom, which is lower. This is a fair ordered-resolution saturation. Without redundancy deletion, the ordered-resolution closure is the directional extension. With subsumption and tautology deletion it is a subset of it. Hence:
  1. Every ordered-resolution saturation of a propositional set is bounded by O(n · exp(w*(d))) clauses for the ordering d used.
  2. Choosing the TRP++ atom ordering is exactly choosing an elimination order.
  3. Standard elimination-order heuristics (min-degree, min-fill, min-induced-width, computed on the primal graph of the step clauses) give a principled answer to the question Hustadt & Konev left open ("no heuristics which could help us to choose the most appropriate ordering").
- TRP++'s ordering is constrained: initial < now < next, so next-state atoms must be eliminated first. A width-minimising heuristic is free only *within* each attribute layer. Still, the default "order of first occurrence" is essentially arbitrary with respect to width.
- Selection vs ordering in this view: selecting a negative literal ¬p in a clause whose maximal atom is q > p means the clause is resolved "out of order" on p. This can break the bucket discipline and the induced-width bound. Selection therefore helps when it *prunes* inferences, for example a clause with a selected literal that never meets a matching positive clause produces nothing. It can hurt when it re-opens eliminated variables. That is exactly why a clause-local, count-based choice such as Vampire's lookahead (fewest children) is the safer form of selection.
- The backtrack-free model extraction from a directional extension mirrors the Bachmair–Ganzinger model construction from an ordered saturated set. TRP++ could build an LTL model from its final saturated step-clause sets plus the loop structure; TSPASS does resolution-based model construction for PLTL (Ludwig & Hustadt, TIME 2009, unverified detail).

### Gaps
- I found no published experiment that varies the atom ordering of a saturating ordered-resolution prover on satisfiable propositional or temporal benchmarks and reports saturation size. Dechter & Rish compare DR with DPLL, not orderings with each other, as far as the fetched abstracts show. The full papers may contain ordering comparisons (min-width vs random) that I could not verify.
- I found no empirical comparison of ordered resolution with selection against pure ordered resolution (DR) on satisfiable random 3-CNF in terms of saturated-set size.
