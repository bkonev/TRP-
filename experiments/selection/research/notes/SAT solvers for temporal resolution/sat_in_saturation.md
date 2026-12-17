# SAT solvers inside resolution/saturation provers, and what this could mean for TRP++

Scope note: "Cited Findings" are what sources report, each with a link. "Inferences" are my own reasoning about TRP++ and are not reported in any source. Where I relied on background knowledge that I could not verify with a fetched source during this session, it is flagged in Gaps or marked "(unverified)".

Some sources could be read only in part. The Springer full texts of AVATAR (CAV 2014), Playing with AVATAR (CADE 2015) and LS4 (IJCAR 2012) are paywalled, so their figures come from the open sources cited below: slides, JAR 2023, arXiv papers and search snippets. I extracted text myself from two PDFs: Heule's AVATAR slides and Li et al.'s arXiv paper.

## Q1. AVATAR (Voronkov, CAV 2014) and follow-ups: splitting clauses into components with a SAT solver choosing branches; effect on satisfiable/saturating problems

### Takeaway
AVATAR is a large win for first-order provers. Most of the reported gain is on theorems (unsatisfiable problems). On propositional input it reduces to running a SAT solver, so for TRP++ it is not a new mechanism in itself. Its transferable idea is a different one: let a SAT model decide which clauses are active, and feed conflicts back as propositional clauses. On satisfiable inputs AVATAR can detect that a consistent model is saturated, but the JAR 2023 analysis shows that its completeness and fairness for saturation are subtle.

### Cited Findings
- **Bibliography.** A. Voronkov, "AVATAR: The Architecture for First-Order Theorem Provers", CAV 2014, LNCS 8559, pp. 696–710, DOI 10.1007/978-3-319-08867-9_46. The paper proposes splitting clauses into variable-disjoint components, with the splitting driven by a SAT or SMT solver. — [Springer](https://link.springer.com/10.1007/978-3-319-08867-9_46)
- **Mechanism.** A clause C1 ∨ … ∨ Cn whose components share no variables is sent to the SAT solver as a propositional clause over component names. The first-order prover then works on "assertion clauses" D ← A, where A is the set of components the clause depends on. The SAT solver's model decides which components are asserted. Deriving ∅ ← C'1, …, C'm sends the contradiction clause ¬C'1 ∨ … ∨ ¬C'm to the SAT solver. The prover terminates when the SAT solver reports UNSAT. — [Heule, slides adapting Voronkov's CAV'14 talk, ACL2 Seminar, 17 Feb 2015](https://cs.utexas.edu/~moore/acl2/seminar/2015.02.17-heule/avatar.pdf)
- **Results as stated on those slides (CASC 2014, first-order theorems):**
  - "Over 400 TPTP problems previously unsolved by any prover (including Vampire)".
  - "About 5-10% increase in the number of problems solved by a single strategy".
  - All of Vampire's earlier splitting options, and the code behind them, were removed.
  - Implementation problems the slides list: clause deletion and undeletion via frozen clauses, redundancy checking, and indexing with frozen clauses.
  — [Heule slides](https://cs.utexas.edu/~moore/acl2/seminar/2015.02.17-heule/avatar.pdf)
- **Further claims from the paper, reported via secondary sources:**
  - Nearly all problems solved by any of 481 splitting variants previously implemented in Vampire are also solved with AVATAR.
  - An AVATAR-enabled Vampire solved 421 TPTP problems that no system had solved before.
  — [search summary of Voronkov CAV'14](https://link.springer.com/10.1007/978-3-319-08867-9_46); [Ebner, Blanchette, Tourret, JAR 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10147822/)
- **The same slides contrast saturation with CDCL** on the four clauses {x∨y, x∨¬y, ¬x∨y, ¬x∨¬y}. The resolution prover derives x, y and ¬y by resolution before refuting. The CDCL solver needs one decision, one learned unit and propagation: "SAT solver won!" — [Heule slides](https://cs.utexas.edu/~moore/acl2/seminar/2015.02.17-heule/avatar.pdf)
- **Theory follow-up.** G. Ebner, J. Blanchette, S. Tourret, "Unifying Splitting", Journal of Automated Reasoning 67(2), article 16, 2023, DOI 10.1007/s10817-023-09660-8. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10147822/)
  - **What it covers.** The paper is a framework that adds splitting to a saturation calculus run by a SAT solver. AVATAR, labelled splitting and SMT with quantifiers are all instances of it.
  - **Reduces to SAT on propositional input.** AVATAR "reduces to a SAT solver on propositional problems".
  - **Locking breaks completeness.** "Locking" a clause that is locally redundant under the current model can break completeness and must be curtailed; the paper gives counterexamples.
  - **Fairness needs a stronger definition.** Fairness has to be defined over limit points of the sequence of SAT models. An unconstrained solver (for example one that restarts) can produce several limit points, and the prover may saturate only one of them.
  - **Satisfiable inputs.** A splitting prover can detect that a consistent model is saturated and stop, but it may also diverge.
  - **Calling the solver often enough matters.** Work done under an inconsistent model is wasted.
- **Playing with AVATAR.** G. Reger, M. Suda, A. Voronkov, "Playing with AVATAR", CADE-25, 2015, LNCS 9195, pp. 399–415. Its experimental set was TPTP. 5908 problems were solved by at least one strategy: 5621 unsatisfiable and 287 satisfiable. I could not access the per-option results. — [Springer](https://link.springer.com/chapter/10.1007/978-3-319-21401-6_28); [Manchester Research Explorer](https://research.manchester.ac.uk/en/publications/playing-with-avatar/); counts from a [search snippet via "Selecting the Selection", arXiv 1604.08055](https://arxiv.org/html/1604.08055v1)
- **Later extensions.** AVATAR modulo theories (Reger, Bjørner, Suda, Voronkov) puts an SMT solver in place of the SAT solver. — [Manchester repository PDF](https://pure.manchester.ac.uk/ws/portalfiles/portal/41043621/main.1.pdf)

### Inferences
- **No splitting to exploit.** In propositional TRP++ every clause is ground, and its literals are already "components". AVATAR splitting on such clauses would simply hand the clause set to a SAT solver. That is consistent with the JAR 2023 remark that AVATAR reduces to SAT on propositional problems. Splitting in the AVATAR sense therefore offers nothing new.
- **What does transfer is the architecture.** That means a SAT solver holding a propositional abstraction, the saturation engine working only under the current model, and conflicts returned as clauses. In TRP++ the natural abstraction is the universal clauses (plus initial clauses at time 0). The "theory" the SAT solver lacks is the temporal (step clause and eventuality) reasoning. This is essentially the design of LS4 (see Q3).
- **Little evidence for TRP++'s weak spot.** The AVATAR gains reported above are almost all on theorems: unsatisfiable problems and previously unsolved TPTP problems. I found no figure showing that AVATAR speeds up saturation of satisfiable sets. The JAR 2023 analysis suggests that model-switching makes saturation on satisfiable inputs harder to guarantee, not easier. TRP++ mostly fails on satisfiable inputs, so AVATAR-style splitting is unlikely to be the main lever.

### Gaps
- I could not read the CAV 2014 or CADE 2015 full texts (paywalled). Missing: the exact per-strategy tables, AVATAR's measured effect on satisfiable TPTP problems, and the Playing-with-AVATAR comparison of options such as split-at-activation, the SAT solver choice and minimisation.

## Q2. Inst-Gen / iProver (Korovin): instantiation with a SAT solver; SAT-guided model building for satisfiable problems

### Takeaway
Inst-Gen abstracts first-order clauses to ground ones. A SAT solver finds a model, and the prover refines the abstraction by adding instances wherever the model cannot be lifted. When the process saturates, a model can be extracted, which is why it suits satisfiable problems and finite model finding. For purely propositional input there is no abstraction gap, and Inst-Gen collapses to a single SAT call. Its relevance to TRP++ is therefore conceptual: a CEGAR-style, model-guided refinement loop.

### Cited Findings
- **Bibliography.** K. Korovin, "iProver – an instantiation-based theorem prover for first-order logic (system description)", IJCAR 2008, LNCS 5195. — [unpaywall record](https://unpaywall.org/10.1007%2F978-3-540-71070-7_24)
- **Design.** iProver combines Inst-Gen with ordered resolution and superposition. Instantiation is guided by propositional models. Ground reasoning is delegated to MiniSat (in the CADE 2009 version), and the framework is designed so that any state-of-the-art SAT solver can be plugged in. — [Korovin, CADE 2009](https://korovin.gitlab.io/pub/cade09.pdf); [iProver SMT-COMP 2023 description](https://smt-comp.github.io/2023/system-descriptions/iProver.pdf)
- **Model extraction.** Inst-Gen is refutationally complete, and a model can be extracted when the process saturates. Korovin and Sticksel discuss compact model representations for satisfiable input. — [Korovin & Sticksel, ARW 2012](https://korovin.gitlab.io/pub/arw_2012.pdf)
- **Finite model finding.** This is done by reducing to EPR, a fragment that instantiation-based methods decide. — [iProver SMT-COMP 2023](https://smt-comp.github.io/2023/system-descriptions/iProver.pdf); [Instance Based Methods overview, arXiv 1202.6148](https://ar5iv.arxiv.org/html/1202.6148)
- **Global subsumption.** This technique, which tests SAT-entailment of ground subclauses, "was first implemented in iProver and later included in Vampire". — [Reger & Suda, "Global Subsumption Revisited (Briefly)", Vampire Workshop 2017, EasyChair](https://easychair.org/publications/paper/QDj)

### Inferences
- **For TRP++ the ground abstraction is the problem itself.** Universal plus initial clauses can be handed straight to an incremental SAT solver; nothing needs instantiating.
- **The refinement loop maps onto loop search.** Inst-Gen's pattern is: get a SAT model, try to extend it to a full model, and when that fails add a clause that blocks it. In TRP++ this would read: find a model of the current clauses, try to extend it into an infinite path that respects the step clauses and fulfils the eventualities, and when that fails learn a clause (for example the negation of a loop) that excludes the model. LS4 (Q3) is the published instance of this idea for propositional LTL. Inst-Gen itself adds nothing on propositional inputs.
- **Global subsumption is the most directly reusable iProver idea** (see Q5).

### Gaps
- I did not retrieve iProver numbers on satisfiable problems (such as CASC FNT/SAT division results). None of the sources I read quantified how much SAT-guided model building helps satisfiable inputs compared with saturation.

## Q3. Using a SAT solver to answer propositional saturation questions directly (entailment, inductiveness of loops/invariants, IC3/PDR); "resolution versus CDCL"

### Takeaway
There is direct, quantified evidence on TRP++'s own benchmarks:
- **LS4.** Suda and Weidenbach's LS4 is a propositional LTL prover that re-casts temporal resolution as labelled superposition run in CDCL/SAT style with partial-model guidance. It solves about 1000 more of Schuppan and Darmawan's 3723 problems than TRP++ at 300 s.
- **Aalta.** Li et al.'s SAT-based Aalta shows TRP++'s total time on satisfiable formulas is about 15 times its time on unsatisfiable ones.

Single SAT calls can decide entailment of a clause and check that a given candidate loop is inductive. Deciding satisfiability (where CDCL p-simulates resolution) is not the same task as computing all consequences, which is what TRP++'s saturations produce. Replacing saturation by SAT therefore needs a different algorithm: IC3/LS4-style incremental clause learning rather than a drop-in call.

### Cited Findings
- **LS4 bibliography and claim.** M. Suda, C. Weidenbach, "A PLTL-Prover Based on Labelled Superposition with Partial Model Guidance", IJCAR 2012, LNCS 7364, pp. 537–543, DOI 10.1007/978-3-642-31365-3_42. The calculus builds partial models on the fly, which sets it apart from other resolution approaches, and uses them to steer the search. The implementation "considerably advance[s] the state of the art" on a representative benchmark set. — [Springer](https://link.springer.com/doi/10.1007/978-3-642-31365-3_42); [researchr](https://researchr.org/publication/SudaW12)
- **Underlying calculus.** The calculus treats temporal formulas as infinite sets of purely propositional clauses over an extended signature, with labels for time indices. Partial models built from saturated labelled clause sets can be used as counterexamples. — [Suda & Weidenbach, "Labelled superposition for PLTL", MPI-I-2012-RG1-001](https://domino.mpi-inf.mpg.de/internet/reports.nsf/81811f63fb36ef04c12571bc00364966/44df142a97f61c63c125797d002e1c25/$FILE/MPI-I-2012-RG1-001.pdf)
- **LS4 and CDCL.** Suda's PhD thesis (Charles University, 2015, "Resolution-based methods for linear temporal reasoning") states that LS4 was designed using a connection between superposition and the CDCL calculus of modern SAT solvers. It calls LS4 "an algorithm for LTL satisfiability based on SAT" and, at the time, the strongest publicly available LTL prover. — [Charles University repository record](https://dspace.cuni.cz/handle/20.500.11956/77916) (record listed in search; page timed out when fetched); [defense slides](https://sambuz.com/doc/resolution-based-methods-for-linear-temporal-reasoning-ppt-presentation-59276)
- **Head-to-head, LS4 vs trp++.** Source: M. Suda, "Variable and clause elimination for LTL satisfiability checking", arXiv 1306.5539, 2013. — [ar5iv](https://ar5iv.labs.arxiv.org/html/1306.5539)
  - Benchmark: Schuppan and Darmawan's 3723 problems, 300 s limit.
  - LS4 solved 3583 problems (47,345.8 s total).
  - trp++ solved 2582 problems (370,490.0 s total).
  - NuSMV BMC solved 3368 and LS4 3556 at a 60 s limit (footnote).
- **Satisfiable vs unsatisfiable times.** Source: J. Li, G. Pu, L. Zhang, M. Y. Vardi, J. He, "Fast LTL Satisfiability Checking by SAT Solvers", arXiv 1401.5677v2, 2014. — [arXiv](https://arxiv.org/pdf/1401.5677)
  - Setup: Schuppan-collected benchmarks (7446 formulas), 60 s timeout. Versions: TRP++ 2.2 with "-sBFS -FSR" and translate "-s -r"; ls4 1.0.1 with "-r2l".
  - Total checking time in seconds, satisfiable / unsatisfiable rows, for the patterns the table keeps:

    | Tool | Satisfiable (s) | Unsatisfiable (s) |
    |---|---|---|
    | TRP++ | 78,288.4 | 5,217.0 |
    | ls4 | 24,806.4 | 3,555.6 |
    | pltl | 19,375.9 | 20,477.8 |
    | NuSMV-BDD | 61,069.8 | 11,090.2 |
    | Aalta v0.2 (SAT-based, MiniSat) | 9,480.8 | 9,730.6 |

  - Per pattern, TRP++'s satisfiable times include rozier/formulas at 41,922.5 s (ls4: 65.3 s) and alaska/lift at 10,959.3 s (ls4: 2,155.4 s).
  - The table drops patterns that no tool could decide or that every tool solved quickly.
  — [Li et al.](https://arxiv.org/pdf/1401.5677)
- **How Aalta uses SAT.** Aalta v0.2 abstracts LTL obligations to Boolean "obligation formulas" and calls MiniSat. In the authors' words: "an LTL formula is satisfiable if the corresponding Boolean obligation formula is satisfiable" (for the satisfiable direction). They also report that BMC is fastest on satisfiable formulas but incomplete. — [Li et al.](https://arxiv.org/pdf/1401.5677)
- **IC3/PDR.** A. R. Bradley, "SAT-Based Model Checking without Unrolling", VMCAI 2011, LNCS 6538. — [muni.cz copy](https://is.muni.cz/el/fi/jaro2020/IA159/um/Bra11.pdf); ["Understanding IC3"](https://theory.stanford.edu/~arbrad/papers/Understanding_IC3.pdf)
  - IC3 builds clauses that are inductive relative to stepwise reachability frames F_k, using many small and individually trivial SAT queries instead of unrolling.
  - A clause c generalising a counterexample state s is a subclause of ¬s such that F_{k-1} ∧ c ∧ T ⇒ c′ and Init ⇒ c. Each such check is one SAT call.
- **CDCL vs resolution.** CDCL p-simulates general resolution. — [Atserias, Fichte, Thurley, arXiv](https://arxiv.org/abs/1401.3868); [search summary of Pipatsrisawat–Darwiche results](https://arxiv.org/pdf/1401.3868)
  - Pipatsrisawat and Darwiche (independently of Atserias et al.) showed that CDCL with restarts, learning one asserting clause per conflict, p-simulates general resolution with an O(n⁴) overhead. The key notion is "1-empowerment".
  - A. Atserias, J. K. Fichte, M. Thurley, "Clause-Learning Algorithms with Many Restarts and Bounded-Width Resolution", JAIR 40:353–373, 2011: with high probability a CDCL solver with restarts "behaves as width-k resolution after no more than O(n^{2k+2}) conflicts and restarts".
  - Whether CDCL *without* restarts p-simulates resolution was still listed as open.

### Inferences
1. **CDCL simulates refutations, not saturation.** The CDCL ⇔ resolution results concern finding refutations. They say a CDCL solver can be as short as any resolution proof of unsatisfiability. They say nothing about producing the *saturated set*, all non-redundant consequences, that TRP++ needs on satisfiable inputs. On a satisfiable set a SAT solver returns one model; TRP++ needs every universal clause derivable over the current-state vocabulary to feed loop search.
2. **Where SAT can replace the initial saturation:**
   - (a) **Fast unsat exit.** One SAT call on initial ∧ universal clauses detects the cases where the initial saturation would already derive ⊥. Unrolling a few steps (a BMC-style check) catches more, but that is cheap only for unsatisfiability.
   - (b) **Fast sat certificate.** On satisfiable inputs, BMC-style SAT search for a lasso-shaped model (bounded unrolling with a loop-back) yields a satisfying model quickly when a short one exists. Li et al. report that BMC is the fastest method on satisfiable formulas. This directly targets TRP++'s main failure mode (satisfiable inputs), at the price of being incomplete for unsatisfiability. It is cheap to bolt on as a portfolio or pre-phase that runs before or beside the resolution engine.
3. **One SAT call checks a given loop.** For a candidate loop formula H (in DNF over current-state literals) and eventuality ◇l, H is a loop iff universal ∧ step ∧ H ∧ ¬○(H ∧ ¬l) is unsatisfiable. Both H and ¬H can be encoded with Tseitin variables. Checking that the BFS fixpoint has been reached (H_{i+1} ≡ H_i) is two SAT calls.
4. **Finding the loop is the costly part.** TRP++'s BFS loop search builds the sequence H_0, H_1, … by full saturations. It could instead build it by IC3-style generalisation: start from a SAT model that violates the current candidate, generalise it to a minimal clause, and add it. LS4 does essentially this with labelled clauses and partial models. On TRP++'s benchmark set it solves about 39% more problems (3583 vs 2582 of 3723, at 300 s), and its gap is largest on satisfiable formulas (24,806 s vs 78,288 s). This is the strongest evidence that a CDCL-style reorganisation of temporal resolution pays off on satisfiable inputs.
5. **Ranking of options by expected benefit for satisfiable inputs** (my assessment):
   - (i) An LS4-style CDCL/partial-model architecture (high benefit, high effort; effectively a new prover).
   - (ii) BMC/lasso pre-check for satisfiable instances (medium benefit, low effort; incomplete).
   - (iii) SAT-based entailment and strengthening inside saturation (Q5; medium benefit, moderate effort).
   - (iv) SAT-checked loop fixpoint and inductiveness tests (low benefit unless combined with (i) or (iii), because the saturations themselves still dominate).

### Gaps
- I could not read the LS4 IJCAR 2012 full text. Missing: its own TRP++ comparison table and LS4's algorithmic details (how often the SAT solver is called; whether it uses MiniSat internally or a custom CDCL-like loop).
- Li et al.'s table does not say how timeouts are counted in the totals, so the totals give relative weight rather than solved counts. Some patterns were dropped (see the table finding above).
- I did not fetch the k-liveness and IC3-for-LTL-satisfiability literature (e.g. Claessen & Sörensson, FMCAD 2012; nuXmv-based LTL satisfiability). Those would provide SAT-based liveness and fixpoint baselines.
- I did not confirm the full bibliographic record of Pipatsrisawat & Darwiche's journal paper. From memory (unverified): "On the power of clause-learning SAT solvers as resolution engines", Artificial Intelligence 175(2), 2011, with a CP 2009 conference version.

## Q4. Prime implicates / consequence finding with SAT (projections over the current-state vocabulary)

### Takeaway
What TRP++ needs from a saturation is essentially a projection: the universal consequences with empty next part, i.e. ∃next-state vars. (clauses), restricted to current-state literals. These are not all prime implicates. SAT-based techniques for projection and prime compilation exist (incremental SAT with model enumeration plus shortest-prime-implicant generalisation; SAT-based prime compilation). The classic incremental prime-implicate algorithms are resolution-based. I found no study applying SAT-based projection to temporal resolution.

### Cited Findings
- **Classic incremental prime-implicate algorithms (resolution/consensus based):**
  - Kean & Tsiknis (UBC TR-88-16, 1988): incremental generation from existing prime implicates plus one new clause. — [UBC TR](https://www.cs.ubc.ca/sites/default/files/tr/1988/TR-88-16.pdf)
  - de Kleer (AAAI 1992), "An Improved Incremental Algorithm for Generating Prime Implicates", and Jackson's PIGLET (1992). — [search summary](https://unpaywall.org/10.1007%2F3-540-55602-8_170)
  - Ngair (IJCAI 1993), a new algorithm based on a new operation. — [IJCAI](https://ijcai.org/proceedings/1993/7)
- **SAT-based projection.** Brauer, King, Kriener (CAV 2011) eliminate existential quantifiers by incremental SAT: model enumeration combined with generating shortest prime implicants. — [Kent repository PDF](https://www.cs.kent.ac.uk/pubs/2011/3094/content.pdf)
- **SAT-based prime compilation.** Previti, Ignatiev, Morgado, Marques-Silva, "Prime Compilation of Non-Clausal Formulae", IJCAI 2015, compile non-clausal formulae into prime implicants or prime implicates using SAT. — [IJCAI 2015](https://ijcai.org/proceedings/2015/281)
- **CDCL data structures for prime implicants.** Déharbe et al. use CDCL data structures to compute prime implicants efficiently, implemented in Sat4j. — [Déharbe et al. PDF](https://people.montefiore.uliege.be/pfontain/Deharbe9.pdf)
- **Complexity of prime implicates.** Bienvenu (JAIR 2009): prime implicates can be output incrementally, without duplicates, in single-exponential space, but this does not yield a practicable generation method. The number of prime implicates can be exponential. — [arXiv 1401.3475](https://arxiv.org/pdf/1401.3475)
- **Modulo theories.** A framework for implicate generation modulo theories also exists. — [arXiv 1807.04557](https://arxiv.org/pdf/1807.04557)

### Inferences
- **What ordered resolution actually computes.** TRP++ orders next-state literals above current-state ones. Saturating then acts like Davis–Putnam elimination of the next-state literals. The clauses with empty next part in the saturated set are (up to subsumption) equivalent to the projection onto current-state variables. They are not necessarily all prime implicates.
- **So the right SAT analogue is projection/forgetting, not prime-implicate enumeration.** The Brauer–King–Kriener loop fits: find a model of F ∧ ¬G, where G is the conjunction of projected clauses found so far; generalise its current-state part into a shortest blocking clause entailed by F (shrink the clause using SAT calls under assumptions or unsat cores); add it to G; repeat until UNSAT.
- **Cost profile.** Each iteration is a handful of incremental SAT calls, and the output is a *small* entailed clause set rather than everything ordered resolution generates. This is the same mechanism IC3 uses for clause generalisation.
- **Likely benefit.** The projected sets TRP++ needs in loop search, the clauses describing H_{i+1}, are often small even when the intermediate resolvents are many. The SAT approach avoids generating intermediate resolvents that are later subsumed. I expect this to help most on satisfiable problems where saturation blows up but the final projected set is small. That is a hypothesis to measure, not a reported result.
- **Caveat.** Model-enumeration projection can need a number of SAT calls exponential in the projected clause count. When the projected set is large, ordered resolution with good subsumption may remain competitive.

### Gaps
- I found no paper comparing SAT-based projection against saturation-based (resolution) consequence finding on the same propositional inputs. I also found none applying SAT-based projection inside a temporal-resolution loop search.
- The Handbook of Satisfiability chapters on knowledge compilation and consequence finding were not fetched.
- McMillan's "Applying SAT methods in unbounded symbolic model checking" (CAV 2002) uses SAT with blocking clauses for image computation by quantification. It is closely related, but I did not verify its details in this session.

## Q5. SAT-based redundancy/subsumption checks, SAT preprocessing (BVE à la SatELite, blocked clause elimination) and their relation to resolution saturation

### Takeaway
- **Preprocessing.** Variable and clause elimination (SatELite-style) has already been adapted to LTL clause sets by Suda. It gave trp++ +56 solved problems (2582 → 2638 of 3723) and about 5.5% less total time, and gave LS4 +13. This is the cheapest proven SAT-technology win for TRP++.
- **Global subsumption.** iProver's and Vampire's global subsumption (shrink a clause to a subclause the SAT solver proves entailed) is the most promising SAT-based in-loop redundancy technique for a propositional saturator.
- **SAT-based subsumption.** Recent SAT-based subsumption work targets first-order matching and is irrelevant for ground clauses.

### Cited Findings
- **SatELite.** N. Eén, A. Biere, "Effective Preprocessing in SAT through Variable and Clause Elimination", SAT 2005, LNCS 3569. — [paper PDF](https://khoury.northeastern.edu/~pete/courses/Decision-Procedures/2007-Fall/readings/Een_Biere_Preprocessing_SAT_Var_Clause_Elimination.pdf); [Freiburg BVE page](https://cca.informatik.uni-freiburg.de/bounded-variable-elimination); [CMU preprocessing slides](https://www.cs.cmu.edu/~mheule/15816-f22/slides/preprocessing.pdf)
  - Bounded variable elimination combined with subsumption and self-subsuming resolution. A variable's clauses are replaced by all non-tautological resolvents on it, but only if the formula does not grow.
  - This is now standard pre- and inprocessing in most solvers.
- **Blocked clause elimination.** Järvisalo, Biere, Heule study BCE and related simplifications. — [Järvisalo, Biere, Heule, JAR 2012](https://cca.informatik.uni-freiburg.de/papers/JarvisaloBiereHeule-JAR12.pdf)
- **VCE for LTL.** M. Suda, "Variable and clause elimination for LTL satisfiability checking", arXiv 1306.5539, 2013. — [ar5iv](https://ar5iv.labs.arxiv.org/html/1306.5539)
  - Adapts VCE to LTL clause sets via labelled clauses.
  - Variables occurring both primed and unprimed (that is, in two temporal contexts in one clause) are not eliminated.
  - Implemented with a modified MiniSat 2.2 preprocessor that emulates labels with marker literals.
- **Effect of VCE on the 3723 Schuppan–Darmawan problems** (300 s limit; same paper):
  - It removed 39% of variables (7% original, 32% auxiliary) and 32% of clauses. Families ranged from about 3%/2% (phltl) to 99%/98% (O1formula).

    | Prover | Solved, original → simplified | Total time, original → simplified |
    |---|---|---|
    | trp++ | 2582 → 2638 | 370,490.0 s → 350,023.4 s |
    | LS4 | 3583 → 3596 | 47,345.8 s → 40,854.3 s |

  - Per family, trp++ went 9 → 12 on alaska and 2063 → 2120 on rozier, but 364 → 359 on the "trp" family.
  - BCE was not applied; the paper leaves it for future work.
  - The paper does not split results into satisfiable and unsatisfiable.
- **Global subsumption.** — [Reger & Suda, "Global Subsumption Revisited (Briefly)", Vampire 2017, EasyChair](https://easychair.org/publications/paper/QDj)
  - The prover maintains a set S of ground clauses implied by the input, inside a SAT solver.
  - For a clause C it checks whether (a grounding of) a proper subclause D follows from S, and if so replaces C by D.
  - First in iProver, later in Vampire. The paper discusses which groundings to put in S, how to choose D, and integration with AVATAR.
- **SAT-based subsumption for first-order logic.** Coutelier, Kovács, Rawson, Rath encode first-order subsumption and subsumption resolution as SAT problems in Vampire and report noticeably faster performance than the previous state of the art. — [arXiv 2401.17832](https://arxiv.org/abs/2401.17832); [extended version, arXiv 2412.16058](https://export.arxiv.org/pdf/2412.16058); [FMSD article](https://link.springer.com/article/10.1007/s10703-024-00454-1)

### Inferences
- **How BVE relates to saturation.** BVE is a *bounded* form of the resolution saturation TRP++ performs: Davis–Putnam elimination, kept only while the formula shrinks. TRP++'s step-clause saturation is unbounded elimination of next-state literals. So VCE-style preprocessing is not just compatible with TRP++, it is TRP++'s own inference restricted to the cheap cases.
- **How to integrate it.** Suda's measured gain for trp++ is modest but cheap. TRP++'s Clausifier (the `-s -r` translator) could run a MiniSat/CaDiCaL-style eliminator, respecting Suda's restriction on primed/unprimed variables, before handing SNF to TRP++. The gain would probably be larger if elimination also ran on the intermediate clause sets in loop search (inprocessing), but that is untested.
- **Global subsumption in TRP++.** Keep an incremental SAT solver loaded with all universal clauses derived so far (and, when relevant, initial clauses). For each new clause C, test candidate subclauses D ⊂ C by solving under the assumptions ¬D. Replace C by the shortest entailed D found; dropping one literal at a time costs at most |C| SAT calls.
  - Shorter clauses mean fewer and shorter resolvents and stronger forward subsumption.
  - In the propositional case this is sound and cheap, since there is no grounding issue.
  - It strengthens TRP++'s subsumption-based redundancy into *entailment-based* redundancy, which is exactly what saturation of satisfiable sets lacks: many derived clauses are entailed but not subsumed.
  - Risk: shortening may change which clauses ordered resolution can see, so the effect on completeness has to be argued. Replacing a clause by an entailed subclause is a standard sound simplification in resolution-based saturation (unverified for TRP++'s exact calculus).
- **SAT-based subsumption (Coutelier et al.) is not relevant.** It speeds up first-order matching; in TRP++ subsumption is a subset test on ground literal sets.
- **Blocked clause elimination needs care.** It preserves satisfiability but not equivalence, so it can only be applied where TRP++ needs equisatisfiability, not the exact consequence set. It is also unsafe for the clauses loop search depends on unless its labelled conditions are respected. I would rank it below VCE and global subsumption.

### Gaps
- No numbers found for global subsumption in iProver or Vampire (the 2017 workshop paper was not fully read).
- No study of BCE for LTL clause sets.
- No source separates VCE's effect on satisfiable and unsatisfiable inputs.

## Q6. Model-guided / semantically guided saturation (SCOTT, model-guided clause selection in Vampire or SPASS), and results on satisfiable inputs

### Takeaway
Semantic guidance is old: SCOTT (1993–94) uses a model from a finite model finder to bias clause selection. The idea reappears in AVATAR (the model decides active clauses) and in LS4 (partial models steer the search). On satisfiable propositional inputs that must be fully saturated, clause selection changes only the order of work, not the final saturated set. Its main lever is how much is subsumed early, so I found no evidence that model-guided selection alone fixes saturation blow-up on satisfiable inputs. Model guidance pays off when it changes *what* is derived (LS4 partial models; avoiding work under refuted models), not merely the order.

### Cited Findings
- **SCOTT.** J. Slaney, E. Lusk, W. McCune, "SCOTT: Semantically Constrained Otter (system description)", CADE-12, 1994, LNCS 814, pp. 764–768, DOI 10.1007/3-540-58156-1_56. It combines the Otter prover with the FINDER model generator. — [ANU SCOTT page](https://users.cecs.anu.edu.au/%7Ejks/scott/index.html); [bibtex](https://bibtex.github.io/CADE-1994-SlaneyLM.html)
- **False preference strategy.** J. Slaney, "SCOTT: A Model-Guided Theorem Prover", IJCAI 1993, (optionally) uses the "false preference strategy": each kept clause is tested against a guiding model, and clauses true in the model get greater weight (are deprioritised). — [IJCAI 1993](https://ijcai.org/proceedings/1993/16)
- **SCOTT-5.** Hodgson & Slaney (IJCAR 2001) redesigned the saturation-plus-constraint-solver combination ("Semantically guiding a first-order theorem prover with a soft model"). — [Springer](https://link.springer.com/doi/10.1007/3-540-45744-5_36); [ANU repository](https://openresearch-repository.anu.edu.au/entities/publication/1e2c9ab4-6b81-48ab-ab08-53e391670510)
- **Model guidance in AVATAR and LS4.** In AVATAR the SAT model determines which clauses take part in inferences (see Q1). — [Ebner et al., JAR 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10147822/) LS4 uses partial models built on the fly to steer the search, reported as a considerable improvement in the state of the art for PLTL. — [Suda & Weidenbach, IJCAR 2012](https://link.springer.com/doi/10.1007/978-3-642-31365-3_42)
- **Selection on satisfiable problems.** "Selecting the Selection" (Reger, Suda, Voronkov, IJCAR 2016) studies literal-selection functions in Vampire with satisfiable problems analysed separately. The search snippet reports that with AVATAR turned off, lookahead selection came first. I could not verify the satisfiable-problem figures. — [arXiv 1604.08055](https://arxiv.org/html/1604.08055v1)

### Inferences
- **Selection order is the weak lever.** For a terminating propositional saturation, the final saturated set is fixed up to redundancy. Clause-selection order affects only how many clauses are generated before they would be subsumed. SCOTT-style "false preference" could still help TRP++ in two ways:
  - Get a SAT model M of the current universal clauses and prefer clauses that M falsifies. Those are the clauses that can refute M, and they drive progress towards loops or contradictions.
  - Use M to detect early that a candidate loop H_i is violated.
- **A reorganisation is the stronger lever.** The order-only argument suggests that the bigger wins on satisfiable inputs come from restructuring the search, not from tuning selection:
  - (a) LS4-style partial models, which let the prover stop as soon as a model of the temporal problem is confirmed, so it need not saturate fully.
  - (b) Projection via SAT (Q4).
  - (c) Entailment-based simplification (Q5).
  The Li et al. data fit this view. TRP++'s time on satisfiable formulas exceeds LS4's by about 3× in total, and by orders of magnitude on some families such as rozier/formulas: 41,922.5 s vs 65.3 s. — [Li et al.](https://arxiv.org/pdf/1401.5677)
- **Temporal-specific guidance.** A cheap experiment is to use a BMC-found lasso model (Q3, inference 2b) as the guiding model for TRP++'s loop-search clause selection.

### Gaps
- No quantitative SCOTT results were retrieved.
- No results found on model-guided clause selection in SPASS.
- No Vampire "SAT-guided clause selection" study with numbers on satisfiable inputs was found.
- No study separates the effect of semantic guidance on satisfiable versus unsatisfiable problems.
