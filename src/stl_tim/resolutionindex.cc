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
#include "resolutionindex.h"

namespace PropositionalProver
{
    void 
    ResolutionIndex::insert(const PClause& __x)
    {
        index[__x->getEligibleLiteral()].push_back(__x);
    }

    ResolutionIndex::size_type
    ResolutionIndex::remove(const PClause& __x)
    {
        index_t::iterator pos = 
            index.find((__x)->getEligibleLiteral());
        if (pos == index.end())
        {
            return noPosition;
        }
        IndexCarier& list = pos->second;
        // seeking from the end: recently added clauses are removed most
        // often (see Active::rollback)
        for (size_type i = list.size(); i-- > 0; )
        {
            if (list[i] == __x)
            {
                list.erase(list.begin() + i);
                if (list.empty())
                {
                    index.erase(pos);
                }
                return i;
            }
        }
        return noPosition;
    }

    void
    ResolutionIndex::restore(const PClause& __x, size_type position)
    {
        IndexCarier& list = index[__x->getEligibleLiteral()];
        Assert(position <= list.size(), "ResolutionIndex: wrong position");
        list.insert(list.begin() + position, __x);
    }

    std::pair< IndexCarier::const_iterator, 
               IndexCarier::const_iterator >
    ResolutionIndex::getStartingWith(const Literal& l) const
    {
        static const IndexCarier list; // outlives the returned iterators
        IndexCarier::const_iterator lb = list.begin();
        IndexCarier::const_iterator le = list.end();
        index_t::const_iterator pos = index.find(l);
        return (pos != index.end()) ? std::make_pair((pos->second).begin(),(pos->second).end()) : std::make_pair(lb, le);
    }

    std::pair< IndexCarier::const_iterator, 
               IndexCarier::const_iterator >
    ResolutionIndex::getComplementary(Literal l)  const
    {
        l.negate();
        return getStartingWith(l);
    }

    std::ostream&
    ResolutionIndex::dump(std::ostream& os) const
    {
        for (index_t::const_iterator p = index.begin();
                p != index.end();
                ++p)
        {
            os << "   ";
            (p->first).dump(os);
            os << " ----> ";
            for(IndexCarier::const_iterator it = p->second.begin();
                    it != p->second.end();
                    ++it)
                (*it)->dump(os);
            os << std::endl;
        }
        return os;
    }


} // namespace PropositionalProver


