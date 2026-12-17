p="src/loop_search/loopsearch.h"; s=open(p).read()
a="                for (auto& c : res) A.add(c);\n"
assert a in s
s=s.replace(a,'''                // exact soundness: no state in U and P has a successor satisfying the triggered
                // right-hand sides, U and the added clauses
                { MiniCdcl C; const int N = A.val.size(); for (int k = 0; k < 2*N; ++k) C.newVar();
                  auto nx = [&](int l) { return l + 2*N; };
                  for (auto i = original.get_first().begin(); i != original.get_first().end(); ++i)
                  { std::vector<int> c, u; bool step = false; for (auto j = (*i)->begin(); j != (*i)->end(); ++j) { const int l = V(*j); if (j->getAttribute().getType() == At::step_next) { c.push_back(nx(l)); u.push_back(l); } else { c.push_back(l); step = true; } } C.add(c); if (!step) C.add(u); }
                  for (auto i = this->internal_begin(); i != this->internal_end(); ++i) { std::vector<int> g(1, nx(V(myLiteral))); for (auto j = i->begin(); j != i->end(); ++j) g.push_back(nx(V(*j))); C.add(g); }
                  static unsigned long wrong = 0; for (auto& c : res) { std::vector<int> as; for (int l : c) as.push_back(l^1); if (C.solve(as)) ++wrong; }
                  printf("WRONG %lu ", wrong); }
'''+a,1)
open(p,"w").write(s)
