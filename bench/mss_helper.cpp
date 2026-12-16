// Greedy maximal satisfiable subset with an incremental SAT solver.
//
// Input (stdin), one clause per line, literals as non-zero integers:
//   h l1 l2 ... 0     hard clause
//   s l1 l2 ... 0     soft clause (tried in input order)
// Output (stdout):
//   UNSAT                         if the hard clauses are unsatisfiable
//   SAT <kept> <dropped>          otherwise, followed by a line with the
//   <v1> <v2> ... 0               variables true in the final model
//
// Linear-search MSS: each soft clause is tried in turn and kept if it is
// consistent with the hard clauses and the soft clauses kept so far. A
// soft clause already satisfied by the current model is kept without a
// SAT call. The kept clauses form an MSS, the dropped ones an MCS.
//
// Build: c++ -O2 -std=c++17 -I$(brew --prefix cadical)/include \
//          mss_helper.cpp $(brew --prefix cadical)/lib/libcadical.a -o mss_helper
#include <cadical.hpp>
#include <cstdio>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

int main()
{
    CaDiCaL::Solver solver;
    std::vector<std::vector<int> > soft;
    int maxVar = 0;
    std::string line;
    while (std::getline(std::cin, line))
    {
        std::istringstream in(line);
        std::string kind;
        if (!(in >> kind))
        {
            continue;
        }
        std::vector<int> clause;
        int lit;
        while (in >> lit && lit != 0)
        {
            clause.push_back(lit);
            maxVar = std::max(maxVar, std::abs(lit));
        }
        if (kind == "h")
        {
            for (int l : clause) solver.add(l);
            solver.add(0);
        }
        else if (kind == "s")
        {
            soft.push_back(clause);
        }
    }
    if (solver.solve() != 10)
    {
        std::cout << "UNSAT" << std::endl;
        return 0;
    }
    std::vector<int> model(maxVar + 1, 0);
    auto readModel = [&]() {
        for (int v = 1; v <= maxVar; ++v) model[v] = solver.val(v) > 0 ? 1 : 0;
    };
    auto satisfied = [&](const std::vector<int>& c) {
        for (int l : c)
        {
            if ((l > 0 && model[l]) || (l < 0 && !model[-l])) return true;
        }
        return false;
    };
    readModel();
    int next = maxVar;
    std::vector<int> keptSelectors;
    int kept = 0, dropped = 0;
    for (const std::vector<int>& c : soft)
    {
        if (satisfied(c))
        {
            // keep it without a SAT call; enforce it from now on
            for (int l : c) solver.add(l);
            solver.add(0);
            ++kept;
            continue;
        }
        const int sel = ++next; // selector: sel -> c
        solver.add(-sel);
        for (int l : c) solver.add(l);
        solver.add(0);
        for (int s : keptSelectors) solver.assume(s);
        solver.assume(sel);
        if (solver.solve() == 10)
        {
            keptSelectors.push_back(sel);
            readModel();
            ++kept;
        }
        else
        {
            solver.add(-sel); // permanently disable it
            solver.add(0);
            ++dropped;
        }
    }
    std::cout << "SAT " << kept << " " << dropped << "\n";
    for (int v = 1; v <= maxVar; ++v)
    {
        if (model[v]) std::cout << v << " ";
    }
    std::cout << "0" << std::endl;
    return 0;
}
