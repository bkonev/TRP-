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
#include "clause.h"

namespace PropositionalProver
{
    clauseid_t Clause::id_unused = Clause::init_unused;
    Clause::ClausePool Clause::ourPool(sizeof(Clause));
    Clause::SelectionMode Clause::ourSelectionMode = Clause::selectNone;
    unsigned long Clause::ourSelectionSeed = 0;
    std::set<std::string> Clause::ourModelTrue;
    std::vector<signed char> Clause::ourModelCache;

    void
    Clause::computeSelection()
    {
        mySelected = -1;
        if (ourSelectionMode == selectNone || this->empty())
        {
            return;
        }
        // a step clause: some literal is a next-state literal
        bool hasNext = false;
        for (const_iterator i = this->begin(); i != this->end(); ++i)
        {
            if (i->getAttribute().getType() == Attribute::step_next)
            {
                hasNext = true;
                break;
            }
        }
        if (ourSelectionMode == selectModel)
        {
            // semantic selection: the largest literal true in the model
            for (size_type k = 0; k < this->size(); ++k)
            {
                const Literal& l = (*this)[k];
                if (hasNext && l.getAttribute().getType() != Attribute::step_next)
                {
                    continue;
                }
                if (isTrueInModel(l))
                {
                    mySelected = static_cast<int>(k);
                    return;
                }
            }
            return;
        }
        // Candidates, in clause order (from the largest to the smallest)
        int first = -1, last = -1, count = 0;
        unsigned long long hash = 0x9e3779b97f4a7c15ULL ^ ourSelectionSeed;
        for (size_type k = 0; k < this->size(); ++k)
        {
            const Literal& l = (*this)[k];
            if (l.isPositive() ||
                    (hasNext && l.getAttribute().getType() != Attribute::step_next))
            {
                continue;
            }
            if (first < 0)
            {
                first = static_cast<int>(k);
            }
            last = static_cast<int>(k);
            ++count;
            // splitmix64 step over the proposition ids of the candidates
            hash += 0x9e3779b97f4a7c15ULL + l.getProposition().getId();
            hash = (hash ^ (hash >> 30)) * 0xbf58476d1ce4e5b9ULL;
            hash = (hash ^ (hash >> 27)) * 0x94d049bb133111ebULL;
            hash ^= hash >> 31;
        }
        if (count == 0)
        {
            return;
        }
        switch (ourSelectionMode)
        {
            case selectLargest:
                mySelected = first;
                break;
            case selectSmallest:
                mySelected = last;
                break;
            case selectRandom:
            {
                int pick = static_cast<int>(hash % static_cast<unsigned long long>(count));
                for (size_type k = 0; k < this->size(); ++k)
                {
                    const Literal& l = (*this)[k];
                    if (l.isPositive() ||
                            (hasNext && l.getAttribute().getType() != Attribute::step_next))
                    {
                        continue;
                    }
                    if (pick-- == 0)
                    {
                        mySelected = static_cast<int>(k);
                        break;
                    }
                }
                break;
            }
            default:
                break;
        }
    }
} //namespace PropositionalProver
