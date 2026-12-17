from evan import load
import sys,collections
s=load(sys.argv[1])[int(sys.argv[2])];C=s['C'];neg=lambda l:l[1:] if l.startswith('-') else '-'+l
live=set(s['base']+s['init']);shown=0;n=0; which=collections.Counter()
for k,t in s['ev']:
    i=int(t[0])
    if k=='K':
        L=C[i]
        for j in live:
            o=C[j]-L
            if len(o)==1:
                l=neg(next(iter(o)))
                if l in L and '@' in l and l not in C[j]:
                    n+=1; which[(s['sel'][i].lstrip('-').strip('@')==l.strip('-@'), l.startswith('-'), j in set(s['base']))]+=1
                    if shown<6: shown+=1; print('clause',i,'len',len(L),'eligible',s['sel'][i],'| remove',l,'using',j,sorted(C[j]),'base' if j in s['base'] else '')
        live.add(i)
        if shown>=6 and n>400: break
    elif k in 'DX': live.discard(i)
print(which)
