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
#ifndef __TIMER_H_
#define __TIMER_H_
#define TIMER_H 


#include <chrono>

// A stopwatch measuring wall-clock time. The clock is monotonic, so changes
// of the system time do not affect it.
class Timer
{
public:
    Timer()
    {
        reset();
    }

    void
    reset()
    {
        stopped = true;
        elapsedSec = 0;
    }

    void
    start()
    {
        if (stopped)
        {
            stopped = false;
            startTime = Clock::now();
        }
    }

    void
    stop()
    {
        if (!stopped)
        {
            stopped = true;
            elapsedSec += secondsSince(startTime);
        }
    }

    double
    elapsedSeconds() const
    {
        return stopped ? elapsedSec : elapsedSec + secondsSince(startTime);
    }

private:
    typedef std::chrono::steady_clock Clock;

    static double
    secondsSince(const Clock::time_point& from)
    {
        return std::chrono::duration<double>(Clock::now() - from).count();
    }

    bool              stopped;
    double            elapsedSec; // in seconds
    Clock::time_point startTime;
}; // class Timer
#endif // __TIMER_H_
