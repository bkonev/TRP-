import re
p="src/stl_tim/clause.h"; s=open(p).read()
def r(a,b):
    global s
    assert a in s,a; s=s.replace(a,b,1)
r("        int mySelected; // index of the selected literal, or -1\n","")
r(", mySelected(-1)",""); r("            computeSelection();\n","")
r("return (mySelected >= 0) ? (*this)[mySelected] : front();","return front();")
r("return (mySelected >= 0) ? static_cast<size_type>(mySelected) : 0;","return 0;")
r("return mySelected >= 0;","return false;")
open(p,"w").write(s)
p="src/stl_tim/clause.cc"; s=open(p).read()
i=s.index("    void\n    Clause::computeSelection()"); s=s[:i]+"    void Clause::computeSelection() { }\n} //namespace PropositionalProver\n"; open(p,"w").write(s)
