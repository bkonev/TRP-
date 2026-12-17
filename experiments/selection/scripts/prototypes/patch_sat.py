import sys; r=sys.argv[1]
def sub(p,pairs):
    s=open(r+p).read()
    for a,b in pairs:
        assert a in s,(p,a); s=s.replace(a,b,1)
    open(r+p,'w').write(s)
sub('/src/stl_tim/clause.h',[('        static SelectionMode\n        getSelectionMode()','        static void setModelById(const std::vector<signed char>& m) { ourModelCache = m; }\n        static SelectionMode\n        getSelectionMode()')])
sub('/src/stl_tim/stl_tim.h',[('        // Changes whenever an active clause is added','        void copyCurrentState(const ClauseSet& c) { myCurrentState = c.myCurrentState; }\n        // Changes whenever an active clause is added')])
sub('/src/loop_search/loopsearch.h',[
('namespace TemporalProver\n{','''#include "minicdcl.h"
#include <cstdio>
#include <cstdlib>
#include <chrono>
#include "stl_tim/stl_tim.h"
// experiment: TRP_SATL 0 off; 1 SAT test, then ordered; 2 assignment per eventuality, literal true; 3 same, literal false
static const int gSatl = getenv("TRP_SATL")?atoi(getenv("TRP_SATL")):0;
struct SatlStat { unsigned long searches=0, litImpossible=0, allSat=0, steps=0, dropped=0, baseRes=0, emptyIter=0, emptyIterRes=0, calls=0; double satSec=0;
 ~SatlStat(){ printf("Satl: %lu %lu %lu %lu %lu %lu %lu %lu %lu %.3f\\n",searches,litImpossible,allSat,steps,dropped,baseRes,emptyIter,emptyIterRes,calls,satSec); } };
inline SatlStat& satl(){ static SatlStat s; return s; }
namespace TemporalProver
{'''),
('''    template<typename ClauseSet> 
    inline bool 
    LoopList<ClauseSet>::inferenceBFS()
    {''','''    template<typename ClauseSet> 
    inline bool 
    LoopList<ClauseSet>::inferenceBFS()
    {
        ClauseSet& original = myClauseSet;
        ClauseSet* work = &original;
        std::unique_ptr<ClauseSet> fresh;
        ++satl().searches;
        struct Restore { ~Restore(){ if (gSatl >= 2) PropositionalProver::Clause::setSelection(PropositionalProver::Clause::selectNone); } } restore;
        if (gSatl)
        {
            std::chrono::steady_clock::time_point t0 = std::chrono::steady_clock::now();
            MiniCdcl sat;
            std::vector<std::vector<int> > soft;
            auto lit = [&](const PropositionalProver::Literal& l) {
                const int v = l.getProposition().getId();
                while ((int)sat.val.size() <= v) sat.newVar();
                return 2 * v + (l.isPositive() ? 0 : 1); };
            for (auto i = original.get_first().begin(); i != original.get_first().end(); ++i)
            {
                std::vector<int> c; bool step = false;
                for (auto j = (*i)->begin(); j != (*i)->end(); ++j)
                {
                    if (j->getAttribute().getType() == PropositionalProver::Attribute::step_next) c.push_back(lit(*j));
                    else step = true;
                }
                if (step) soft.push_back(c); else sat.add(c);
            }
            int ev = lit(myLiteral);
            if (gSatl == 3) ev ^= 1;
            const bool possible = sat.solve(std::vector<int>(1, ev));
            if (possible) sat.add(std::vector<int>(1, ev)); else { ++satl().litImpossible; sat.solve(std::vector<int>()); }
            unsigned long dropped = 0;
            for (size_t k = 0; k < soft.size(); ++k)
            {
                bool holds = false;
                for (int l : soft[k]) if (sat.model[l >> 1] ^ (l & 1)) { holds = true; break; }
                if (!holds)
                {
                    const int a = sat.newVar();
                    std::vector<int> c(soft[k]); c.push_back(2 * a + 1); sat.add(c);
                    std::vector<signed char> old = sat.model;
                    holds = sat.solve(std::vector<int>(1, 2 * a));
                    if (!holds) { sat.model = old; ++dropped; if (gSatl == 1) break; }
                }
                if (holds) sat.add(soft[k]);
            }
            satl().steps += soft.size(); satl().dropped += dropped; satl().calls += sat.calls;
            satl().satSec += std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
            if (!dropped && possible && gSatl != 3) { ++satl().allSat; this->clear(); return false; }
            if (gSatl >= 2)
            {
                std::vector<signed char> m(sat.model);
                for (auto& x : m) if (x < 0) x = 0;
                PropositionalProver::Clause::setSelection(PropositionalProver::Clause::selectModel);
                m.resize(m.size() + 1, 0);
                PropositionalProver::Clause::setModelById(m);
                fresh.reset(new ClauseSet());
                fresh->copyCurrentState(original);
                for (auto i = original.get_first().begin(); i != original.get_first().end(); ++i)
                {
                    PropositionalProver::SortedLiteralList sl;
                    for (auto j = (*i)->begin(); j != (*i)->end(); ++j) sl.push_back(*j);
                    fresh->get_second().push_back(PropositionalProver::PClause(new PropositionalProver::Clause(sl, (*i)->getInfo())));
                }
                const unsigned long r0 = original.getInternalStatistics().getNumberOfResolvents();
                fresh->saturate(myOptions);
                satl().baseRes += original.getInternalStatistics().getNumberOfResolvents() - r0;
                work = fresh.get();
            }
        }
        ClauseSet& myClauseSet = *work;'''),
('            if (myClauseSet.saturate(myOptions).first)','            const unsigned long itRes = myClauseSet.getInternalStatistics().getNumberOfResolvents();\n            if (myClauseSet.saturate(myOptions).first)'),
('            if (newClauseList.size() == 0)\n            {','            if (newClauseList.size() == 0)\n            {\n                ++satl().emptyIter; satl().emptyIterRes += original.getInternalStatistics().getNumberOfResolvents() - itRes;'),
])
