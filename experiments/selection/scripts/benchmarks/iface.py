import re,sys
sys.path.insert(0,'/private/tmp/claude-501/s/237794622816/scratchpad/mainwt/bench')
import semantic_model as sm
def iface(snf):
    cl=sm.parse_snf(snf); seen=[];S=set();A=set()
    for t,l in cl:
        for k,n,s in l:
            if n not in S: S.add(n); seen.append(n)
            if (t=='step' and k=='now') or k=='sometime': A.add(n)
            if k=='sometime': A.add(('w_' if s else 'w_not_')+n)
    w=sorted(a for a in A if a not in S)
    return [n for n in seen if n in A]+w,[n for n in seen if n not in A]
