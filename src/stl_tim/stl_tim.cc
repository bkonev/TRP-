/**************************************************************/
/* ********************************************************** */
/* *                                                        * */
/* *  Copyright (C) 2001-2011                               * */
/* *  Boris Konev                                           * */
/* *  The University of Liverpool                           * */
/* *                                                        * */
/* *  This program is free software; you can redistribute   * */
/* *  it and/or modify it under the terms of the GNU        * */
/* *  General Public License as published by the Free       * */
/* *  Software Foundation; either version 2 of the License, * */
/* *  or (at your option) any later version.                * */
/* *                                                        * */
/* *  This program is distributed in the hope that it will  * */
/* *  be useful, but WITHOUT ANY WARRANTY; without even     * */
/* *  the implied warranty of MERCHANTABILITY or FITNESS    * */
/* *  FOR A PARTICULAR PURPOSE.  See the GNU General Public * */
/* *  License for more details.                             * */
/* *                                                        * */
/* *  You should have received a copy of the GNU General    * */
/* *  Public License along with this program; if not, write * */
/* *  to the Free Software Foundation, Inc., 59 Temple      * */
/* *  Place, Suite 330, Boston, MA  02111-1307  USA         * */
/* *                                                        * */
/* *                                                        * */
/* ********************************************************** */
/**************************************************************/
#include "stl_tim.h"
#include "subsumptionindex.h"
#include <cstdint>
#include <unordered_set>
#include <sstream>
#include <vector>
#include "misc/i2s.h"
#include "interrupthandler.h"

namespace PropositionalProver
{
#ifdef DEBUG
    std::string
    ClauseSet::archiveKey(const PClause& clause)
    {
        // 4 bytes per literal: proposition id, sign and attribute type.
        std::string key;
        key.reserve(4 * clause->size());
        for (Clause::const_iterator it = clause->begin();
                it != clause->end();
                ++it)
        {
            const std::uint32_t code =
                (static_cast<std::uint32_t>(it->getProposition().getId()) << 3) |
                ((it->getSign() ? 1u : 0u) << 2) |
                static_cast<std::uint32_t>(it->getAttribute().getType());
            key.append(reinterpret_cast<const char*>(&code), sizeof(code));
        }
        return key;
    }
#endif // DEBUG

    // Signature for the inner subsumption pre-filter: one bit per
    // (proposition, sign), modulo 64.
    static inline std::uint64_t
    innerSignature(const PClause& clause)
    {
        std::uint64_t signature = 0;
        for (Clause::const_iterator it = clause->begin();
                it != clause->end();
                ++it)
        {
            const unsigned int bit =
                (2u * static_cast<unsigned int>(it->getProposition().getId()) +
                 (it->getSign() ? 1u : 0u)) % 64u;
            signature |= (std::uint64_t(1) << bit);
        }
        return signature;
    }

    std::pair<bool, bool>
    ClauseSet::saturate(const ClauseSet::Flags& f)
    {
        Active& active = get_first();    // pritty names
        Passive& passive = get_second();

        bool anythingNew = false;

        while (passive.size())
        {
            SignalHandling::processPending();
            // getting the next clause

//                        TRACE(resolutionModule, {
//                        std::cerr << "Selecting from:" << std::endl;
//                        passive.dump(std::cerr);
//                        std::cerr <<  std::endl;
//                        });
            PClause current = passive.select();
                         TRACE(resolutionModule, {
                                 std::cerr << "Selected clause: ";
                                 current->dump(std::cerr);
                                 std::cerr << std::endl;
                                 });
            // An empty clause can be pushed from outside (a temporal
            // resolution conclusion for a loop in true); it has no
            // leading literal, so it must not reach the inferences.
            if (current->size() == 0)
            {
                return std::make_pair(true, true);
            }
            // checking whether it is redundand: DISCOUNT algorithm
            unsigned int tmpResult = active.forwardSubsumption(current);
            if (tmpResult)
            {
#ifdef COLLECT_STAT
                ourStatistics.addForwardSubsumptions(1);
#endif //COLLECT_STAT
                        TRACE(resolutionModule, {
                                std::cerr << "Clause ";
                                current->dump(std::cerr); 
                                std::cerr << " is subsumed by active clause " <<
                                    tmpResult << std::endl;
                                });
                continue;
            }
#ifdef DEBUG
            // A clause deleted by backward subsumption must have been
            // rejected by forward subsumption (see stl_tim.h).
            Assert(myDeletedArchive.empty() ||
                    !myDeletedArchive.count(archiveKey(current)),
                    "forward subsumption admitted a clause deleted by "
                    "backward subsumption");
#endif // DEBUG
            // else
            // A new clause enters the active set: the clause set has
            // changed, even if no resolvent survives below.
            anythingNew = true;
            // simplifying Active by current..
#ifdef DEBUG
            std::vector<PClause> deleted;
            active.backwardSubsumption(current, ourStatistics, &deleted);
            for (std::vector<PClause>::const_iterator d = deleted.begin();
                    d != deleted.end();
                    ++d)
            {
                myDeletedArchive.insert(archiveKey(*d));
            }
#else
            active.backwardSubsumption(current, ourStatistics);
#endif // DEBUG
            // adding to active..
            active.push_back(current);
            //std::cerr << "going further" << std::endl;
            //        active.dump(std::cerr);
            // generating of new clauses...
            // returns a pointer on a list of generated clauses
            std::list<PClause> newlist;
            active.resolve(current, newlist);

            bool hasEmptyClause = false;
            for (std::list<PClause>::const_iterator it = newlist.begin();
                    it != newlist.end();
                    ++it)
            {
                if ((*it)->size() == 0)
                {
                    hasEmptyClause = true;
                    break;
                }
            }

            // Inner simplification: a new clause is redundant if another
            // remaining new clause subsumes it (as rangeSubsumes over
            // newlist did). Each candidate pair is first filtered by
            // size and by a 64-bit signature of (proposition, sign):
            // clauseSubsumes(c, d) implies that every (proposition, sign)
            // of c occurs in d, so sig(c) & ~sig(d) != 0 rules it out.
            struct InnerCandidate
            {
                PClause clause;
                std::uint64_t signature;
                size_t size;
                bool alive;
            };
            std::vector<InnerCandidate> innerCandidates;
            const bool useInnerScan = (newlist.size() > 1) && (!hasEmptyClause);
            if (useInnerScan)
            {
                innerCandidates.reserve(newlist.size());
                for (std::list<PClause>::const_iterator it = newlist.begin();
                        it != newlist.end();
                        ++it)
                {
                    InnerCandidate cand;
                    cand.clause = *it;
                    cand.signature = innerSignature(*it);
                    cand.size = (*it)->size();
                    cand.alive = true;
                    innerCandidates.push_back(cand);
                }
            }
//TRACE(resolutionModule, {
  //std::cerr << "newlist befoure simplifications:";
  //newlist.dump(std::cerr);
  //std::cerr << endl;
//});
            bool emptyKept = false;
            size_t innerPos = 0; // position of *p in innerCandidates
            for (std::list<PClause>::iterator p = newlist.begin();
                    p != newlist.end();)
            {
                SignalHandling::processPending();
#ifdef COLLECT_STAT
                ourStatistics.addResolvents(1);
                if(((*p)->size() !=0) && ((*p)->getLeadingLiteral().getAttribute() == PropositionalProver::universal_attr))
                {
                    ourStatistics.addUniversalResolvents(1);
                }
#endif //COLLECT_STAT
                bool redundand = false;
                // inner simplification of new clauses...
                if ((*p)->size() == 0)
                {
                    if (emptyKept)
                    {
#ifdef COLLECT_STAT
                        ourStatistics.addIndividualSubsumptions(1);
#endif //COLLECT_STAT
                        redundand = true;
                    }
                    else
                    {
                        emptyKept = true;
                    }
                }
                else if (hasEmptyClause)
                {
#ifdef COLLECT_STAT
                    ourStatistics.addIndividualSubsumptions(1);
#endif //COLLECT_STAT
                    redundand = true;
                }
                else if (useInnerScan)
                {
                    const InnerCandidate& self = innerCandidates[innerPos];
                    for (std::vector<InnerCandidate>::const_iterator candIt =
                                innerCandidates.begin();
                            candIt != innerCandidates.end();
                            ++candIt)
                    {
                        if ((!candIt->alive) ||
                                (candIt->size > self.size) ||
                                (candIt->signature & ~self.signature) ||
                                (candIt->clause.get() == self.clause.get()))
                        {
                            continue;
                        }
                        if (clauseSubsumes(candIt->clause, *p))
                        {
#ifdef COLLECT_STAT
                            ourStatistics.addIndividualSubsumptions(1);
#endif //COLLECT_STAT
                            redundand = true;
                            break;
                        }
                    }
                }

                if (!redundand)
                {
                    // simplification of new clauses by active
                    tmpResult = active.forwardSubsumption(*p);
                    if(tmpResult)
                    {
#ifdef COLLECT_STAT
                        ourStatistics.addForwardSubsumptions(1);
#endif //COLLECT_STAT
                        redundand = true;
                        TRACE(resolutionModule, {
                                std::cerr << "Clause ";
                                current->dump(std::cerr); 
                                std::cerr << " is subsumed by active clause " <<
                                    tmpResult << std::endl;
                                });
                    }
                    else
                    {
                        tmpResult = passive.forwardSubsumption(*p);
                        if(tmpResult)
                        {
#ifdef COLLECT_STAT
                            ourStatistics.addForwardSubsumptions(1);
#endif //COLLECT_STAT
                            redundand = true;
                            TRACE(resolutionModule, {
                                    std::cerr << "Clause ";
                                    current->dump(std::cerr); 
                                    std::cerr << " is subsumed by passive clause " <<
                                        tmpResult << std::endl;
                                    });
                        }
                        else if (myCurrentState)
                        {
                            // Loop search. The main clause set is fixed
                            // and resolution only adds literals to
                            // left-hand sides, so testing each new clause
                            // once is enough.
                            tmpResult =
                                myCurrentState->contradictsLeftHandSide(*p);
                            if(tmpResult)
                            {
#ifdef COLLECT_STAT
                                ourStatistics.addForwardSubsumptions(1);
#endif //COLLECT_STAT
                                redundand = true;
                            }
                        }
                    }
                }

                if (redundand)
                {
                    if (useInnerScan)
                    {
                        innerCandidates[innerPos].alive = false;
                    }
                    p = newlist.erase(p);
                }
                else 
                {
                    ++p;
                }
                ++innerPos;
            }
            // put what rests into passive
//TRACE(resolutionModule, {            
  //std::cerr << "newlist after simplifications:";
  //newlist.dump(std::cerr);
  //std::cerr << endl;
//});
            bool success = false; //is empty clause generated?
            std::list<PClause>::const_iterator cpend = newlist.end();
            for (std::list<PClause>::const_iterator p = newlist.begin();
                    p != cpend;
                    ++p)
            {
                SignalHandling::processPending();
                // only if we put anything new into passive, 
                // we consider that something new was generated
                anythingNew = true;
                if ((*p)->size() == 0)
                    success = true;
                // simplifying Active by the newly generated clauses
                // depricated: it was not here all the time and works 
                // resonably well...
                // active.backwardSubsumption(*p, ourStatistics);
                // 
                //
                //if (((!success) && (f.useFSR)) && (!(f.loopSearch&&((*p)->getLeadingLiteral().getAttribute() == step_now_attr))))
                if (((!success) && (f.useFSR)) && (!f.loopSearch))
                {
                    // SimplifyByFS
                    //
                    // for efficiency
                    for(Clause::iterator tCi = (*p)->begin();
                            tCi != (*p)->end(); )
                    { 
                        SignalHandling::processPending();
                        // if in loop search,
                        // do not allow resolutions in step_now part 
                        // (goes into next loop candidate)
                        //if(f.loopSearch&&(tCi->getAttribute() == step_now_attr))
                        //{
                        //    break;
                        //}
std::string keptTmpStr;
TRACE(FSRModule, {
        std::ostringstream ost;
        (*p)->dump(ost);
        keptTmpStr = ost.str();

        /*std::cerr << "FSR Current literal: ";
        tCi->dump(std::cerr);
        std::cerr << std::endl;*/
        });
                        tCi->negate();
/*
        std::cerr << "FSR negated literal: ";
        tCi->dump(std::cerr);
        std::cerr << std::endl << "*p = ";
        (*p)->dump(std::cerr);
        std::cerr << std::endl;
*/
                        SortedLiteralList tmpSL;
                        for(Clause::const_iterator litIt = (*p)->begin();
                                litIt != (*p)->end();
                                ++litIt)
                        {
                            tmpSL.push_back(*litIt);
                        }
                        PClause tmpClause(new Clause(tmpSL));
/*
TRACE(FSRModule, {
        std::cerr << "tmpclause = ";
        tmpClause -> dump(std::cerr);
        std::cerr << std::endl;
        });
*/
                        tmpResult = active.forwardSubsumption(tmpClause);
                        // changing it back
                        tCi->negate();
                        if(tmpResult)
                        {
                            tCi = (*p)->erase(tCi);
/*
        std::cerr << std::endl << "*p = ";
        (*p)->dump(std::cerr);
        std::cerr << std::endl;
*/
                            (*p)->addInfo(std::string("+FSR(")+itos(tmpResult)+")");
                            if ((*p)->size() == 0)
                                success = true;
TRACE(FSRModule, {
                                    std::cerr << "clause " << keptTmpStr;
                                    //(*p)->dump(std::cerr); 
                                    std::cerr << " simplified by FSR(" << tmpResult <<") to " ;
                                    (*p)->dump(std::cerr);
                                    std::cerr << std::endl;
});
#ifdef COLLECT_STAT
                            ourStatistics.addFSR(1);
#endif //COLLECT_STAT
                        }
                        else
                        {
                            ++tCi;
                        }
                    }
                }

                passive.push_back(*p); // still, we do not want to loos
                                       // the generated clauses (might
                                       // be useful)
            }
            if (success)
                // it is always the case: if empty clause is here, it's a 
                // new information
                return std::make_pair(true, true);
            // the following command would put everything into passive,
            // but we need to ch
            //std::copy(newlist.begin(),newlist.end(),back_inserter(passive));
        } // while(passive.size())
        return std::make_pair(false, anythingNew); // passive is empty, 
                                                   // empty clause not derived
    }
    
    std::ostream& ClauseSet::dump(std::ostream& os) const    
    {
        os << "order(" ;
        Proposition::const_iterator i = Proposition::begin();
        os << (i++)->second;
        for(; i != Proposition::end(); ++i)
        {
            os << ", " << i->second;
        }
        os << ")." << std::endl;
        get_first().dump(os);
        get_second().dump(os);
        return os;
    }

    Statistics ClauseSet::ourStatistics;
}
