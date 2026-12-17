p="src/loop_search/loopsearch.h"; s=open(p).read()
a="            myClauseSet.rollback();\n            // \n"
assert a in s
s=s.replace(a,a+'''            if (getenv("TRP_CHK"))
            {
                // Independent check: look for a state s that satisfies the universal clauses, is in no
                // P => next false found here, but whose triggered right-hand sides, the universal
                // clauses and the added clauses are jointly unsatisfiable.
                typedef PropositionalProver::Attribute At;
                static unsigned long its=0, missed=0, unsound=0, redundant=0, found=0, undecided=0; ++its;
                MiniCdcl A, B; std::vector<std::vector<int> > L, Rr;
                auto V = [&](const PropositionalProver::Literal& l) { const int v = l.getProposition().getId(); while ((int)A.val.size() <= v) A.newVar(); while ((int)B.val.size() <= v) B.newVar(); return 2*v + (l.isPositive() ? 0 : 1); };
                for (auto i = original.get_first().begin(); i != original.get_first().end(); ++i) for (auto j = (*i)->begin(); j != (*i)->end(); ++j) V(*j);
                for (auto& u : newClauseList) for (auto j = u.getInternalRep()->begin(); j != u.getInternalRep()->end(); ++j) V(*j);
                for (auto i = original.get_first().begin(); i != original.get_first().end(); ++i)
                { std::vector<int> l, r; for (auto j = (*i)->begin(); j != (*i)->end(); ++j) (j->getAttribute().getType() == At::step_next ? r : l).push_back(V(*j));
                  if (l.empty()) { A.add(r); B.add(r); } else { L.push_back(l); Rr.push_back(r); } }
                for (auto i = this->internal_begin(); i != this->internal_end(); ++i) { std::vector<int> g(1, V(myLiteral)); for (auto j = i->begin(); j != i->end(); ++j) g.push_back(V(*j)); B.add(g); }
                std::vector<int> sa, sb;
                for (size_t i = 0; i < L.size(); ++i) { const int a = A.newVar(); sa.push_back(2*a); for (int l : L[i]) A.add({2*a+1, l^1}); const int b = B.newVar(); sb.push_back(2*b); std::vector<int> c(Rr[i]); c.push_back(2*b+1); B.add(c); }
                std::vector<std::vector<int> > res;
                for (auto& u : newClauseList) { ++found; std::vector<int> c; for (auto j = u.getInternalRep()->begin(); j != u.getInternalRep()->end(); ++j) c.push_back(V(*j)); res.push_back(c);
                  std::vector<int> as; for (int l : c) as.push_back(l^1);
                  if (!A.solve(as)) ++redundant;
                  std::vector<int> bs; for (size_t i = 0; i < L.size(); ++i) { bool t = true; for (int l : L[i]) if (std::find(c.begin(), c.end(), l) == c.end()) { t = false; break; } if (t) bs.push_back(sb[i]); }
                  if (B.solve(bs)) ++unsound; }
                for (auto& c : res) A.add(c);
                int rounds = 0; bool miss = false;
                while (A.solve(std::vector<int>()))
                {
                    if (++rounds > 20000) { ++undecided; break; }
                    const std::vector<signed char> st = A.model; std::vector<int> bs; std::vector<char> trig(L.size());
                    for (size_t i = 0; i < L.size(); ++i) { bool t = true; for (int l : L[i]) if (st[l>>1] ^ (l&1)) { t = false; break; } trig[i] = t; if (t) bs.push_back(sb[i]); }
                    if (!B.solve(bs)) { miss = true; break; }
                    const std::vector<signed char> nx = B.model; std::vector<int> c;
                    for (size_t i = 0; i < L.size(); ++i) { bool h = false; for (int l : Rr[i]) if (nx[l>>1] ^ (l&1)) { h = true; break; } if (!h) c.push_back(sa[i]); }
                    A.add(c);
                }
                if (miss) ++missed;
                printf("CHK iterations %lu missed %lu unsound %lu undecided %lu found %lu contradictU %lu\\n", its, missed, unsound, undecided, found, redundant);
            }
''',1)
open(p,"w").write(s)
