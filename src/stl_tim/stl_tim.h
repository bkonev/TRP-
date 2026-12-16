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
#ifndef __STL_TIM_H__    
#define __STL_TIM_H__    

#include <iostream>
#include <string>
#include <unordered_set>
#include <utility>
#include "misc/compound_container.h"
#include "proposition.h"
#include "literal.h"
#include "literallist.h"
#include "clause.h"
#include "clauseset.h"
#include "infer.h"
#include "timstat.h"


namespace PropositionalProver
{
    class ClauseSet : public compound_container<Active, Passive>
    {
    private:
        static Statistics ourStatistics;

        // In loop search: the active clauses of the main clause set (see
        // setCurrentState), otherwise 0.
        const Active* myCurrentState = 0;

        // Progress and the archive of deleted clauses (fix F2 of
        // doc/pdr/TRP_PDR_hybrid_proofs.tex).
        //
        // saturate() reports progress (result.second) whenever a clause
        // enters the active set. Reporting progress only for surviving
        // resolvents is wrong: a loop conclusion can enter the active
        // set without producing any, and the prover then answers
        // "Satisfiable" using loop searches made on the old clause set
        // (see doc/pdr/counterexamples/wrong_sat_{1,2}.in).
        //
        // For termination, a clause must never re-enter the active set.
        // A clause identical to an active one, or subsumed by one, is
        // rejected by forward subsumption. A clause deleted by backward
        // subsumption always has an active subsumer (backward deletion
        // is the only way a clause leaves the active set, and the
        // subsumption relation it uses is transitive), so forward
        // subsumption rejects it too, provided forward subsumption
        // detects every case that backward subsumption deletes.
        //
        // Debug builds check this: every clause deleted by backward
        // subsumption is recorded, keyed by its literals (proposition,
        // sign, attribute type), and an assertion fails if a recorded
        // clause is about to enter the active set again.
#ifdef DEBUG
        std::unordered_set<std::string> myDeletedArchive;

        static std::string
        archiveKey(const PClause& clause);
#endif // DEBUG
    public:
        // this is a way to say to the inference machine what and how to do
        struct Flags
        { 
            // by default, no Forward Subsumption Resolution, normal mode
            Flags()
            : useFSR(false), loopSearch(false)
            { }
            bool useFSR;
            bool loopSearch;
        };
        static PClause 
        make_clause(const LiteralList& ll, const std::string& str)
        {
            return PClause(new Clause(ll, str));
        }
        // Makes saturate() delete step clauses P => next D such that a
        // universal clause of clauseSet contradicts P. clauseSet is not
        // copied: it must not change or be destroyed while this clause
        // set, or a copy of it, is being saturated.
        void
        setCurrentState(const ClauseSet& clauseSet)
        {
            myCurrentState = &clauseSet.get_first();
        }
        // Changes whenever an active clause is added or removed
        unsigned long
        getVersion() const { return get_first().getVersion(); }

        // rollback() undoes all changes made since startRecording(), when
        // there must be no passive clauses (see Active).
        void
        startRecording()
        {
            Assert(get_second().empty(), "ClauseSet: passive clauses left");
            get_first().startRecording();
        }

        void
        rollback()
        {
            get_first().rollback();
            get_second().clear(); // not empty after a contradiction
#ifdef DEBUG
            myDeletedArchive.clear();
#endif // DEBUG
        }

        // saturate the set of clauses..
        std::pair<bool, bool>
        saturate(const Flags& f = Flags());
        // dump kept information
        std::ostream& dump(std::ostream& os) const;

        const Statistics&
        getStatistics() const
        {
            return ourStatistics;
        }
    }; // class ClauseSet
} // namespace PropositionalProver
#endif // __STL_TIM_H__    
