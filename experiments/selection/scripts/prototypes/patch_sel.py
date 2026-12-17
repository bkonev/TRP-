import sys,re
r=sys.argv[1]
p=r+'/src/stl_tim/clause.cc'; s=open(p).read()
s=s.replace('''namespace PropositionalProver
{
''','''#include <cstdlib>
#include <cstdio>
// experiment only: counts by [in loop search][kind], and partial selection
bool gInLoop=false; unsigned long gCnt[2][5];
static const int gP = getenv("TRP_SELP")?atoi(getenv("TRP_SELP")):100;
static const int gWhere = getenv("TRP_SELW")?atoi(getenv("TRP_SELW")):0;
static struct Pr{~Pr(){for(int i=0;i<2;i++)printf("Count%d: %lu %lu %lu %lu %lu\\n",i,gCnt[i][0],gCnt[i][1],gCnt[i][2],gCnt[i][3],gCnt[i][4]);}} gPr;
namespace PropositionalProver
{
''',1)
# after the candidate loop
s=s.replace('''        if (count == 0)
        {
            return;
        }
        switch''','''        // kinds: 0 none negative; 1 maximal literal is negative (=ordered for largest);
        // 2 maximal positive, one negative; 3 maximal positive, two or more; 4 total
        ++gCnt[gInLoop][4];
        ++gCnt[gInLoop][count==0?0:first==0?1:count==1?2:3];
        if (count == 0)
        {
            return;
        }
        if (gP < 100 && (int)((hash ^ (hash>>17)) % 100ULL) >= gP) return;
        switch''',1)
open(p,'w').write(s)
p=r+'/src/prover/search.h'; s=open(p).read()
s=s.replace('namespace TemporalProver','extern bool gInLoop;\nnamespace TemporalProver',1)
s=s.replace('Profiling::startLoopSearch();','Profiling::startLoopSearch(); gInLoop=true;',1)
s=s.replace('Profiling::endLoopSearch(loopExists,','gInLoop=false; Profiling::endLoopSearch(loopExists,',1)
open(p,'w').write(s)
