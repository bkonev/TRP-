import sys,collections
def load(fn):
    sets=[];cur=None
    for ln in open(fn):
        t=ln.split()
        k=t[0]
        if k=='S': cur=dict(loop=t[1]=='1',base=[],init=[],C={},par={},act=[],actset=set(),X={},F={},K=[],D={},gen=[],taut=0,sel={},final=set(),ev=[]); sets.append(cur); continue
        if k in 'BPGK':
            i=int(t[1]); parts=ln.split('|'); lits=frozenset(parts[1].split()); cur['C'][i]=lits; L=parts[1].split(); cur['sel'][i]=L[int(parts[2])] if L else None
            if k=='B': cur['base'].append(i)
            elif k=='P': cur['init'].append(i)
            elif k=='G': cur['gen'].append(i); cur['par'][i]=tuple(int(x) for x in t[2].split('+')[0].split('.'))
            else: cur['K'].append(i)
        elif k=='A': cur['act'].append(int(t[1]))
        elif k=='X': cur['X'][int(t[1])]=int(t[2])
        elif k=='F': cur['F'][int(t[1])]=(t[2],int(t[3]))
        elif k=='D': cur['D'][int(t[1])]=int(t[2])
        elif k=='T': cur['taut']=int(t[1])
        elif k=='Z': cur['final'].add(int(t[1]))
        cur['ev'].append((k,t[1:])) if k in 'AXFDGKP' else None
    return sets
if __name__=='__main__':
    for fn in sys.argv[1:]:
        print('==',fn)
        for j,s in enumerate(load(fn)):
            f=collections.Counter(v[0] for v in s['F'].values())
            print('%2d %s base %4d start %3d | tried-taut %5d gen %5d | dead: inner %d byActive %d byPassive %d | kept %d (discarded when picked %d) | activated %d back-subsumed %d (of base %d) | final %d nextfalse %d'%(j,'LOOP' if s['loop'] else 'main',len(s['base']),len(s['init']),s['taut'],len(s['gen']),f['I'],f['A'],f['P'],len(s['K']),len(s['X']),len(s['act']),len(s['D']),sum(i in set(s['base']) for i in s['D']),len(s['final']),sum(bool(s['C'][i]) and not any('@' in l for l in s['C'][i]) for i in s['final'])))
            if s['loop']: print('     starting clause(s):',[' '.join(sorted(s['C'][i])) for i in s['init']][:4])
