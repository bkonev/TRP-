# independent check of the lab: random small problems, next-false sets vs brute force, all rules
import random,subprocess,sys,itertools,collections
O=sys.argv[1]; rng=random.Random(3); bad=collections.Counter(); n=0
def lits(c): return [(abs(x)-1,x>0) for x in c]
for t in range(400):
    nv=rng.randint(3,6); rc=lambda k:[(v+1)*rng.choice([1,-1]) for v in rng.sample(range(nv),rng.randint(1,min(k,nv)))]
    U=[rc(3) for _ in range(rng.randint(0,4))]; S=[(rc(2),rc(2)) for _ in range(rng.randint(2,6))]; g=rc(1)[0]
    L=['u '+' '.join(map(str,u))+' 0' for u in U]+['s '+' '.join(map(str,p))+' | '+' '.join(map(str,q))+' 0' for p,q in S]+['g %d'%g]
    open(O+'/lslab/chk2.txt','w').write('%d\n%s\n'%(nv,' '.join(['1']*nv))+'\n'.join(L)+'\n')
    sat=lambda m,c:any(((m>>v)&1)==int(s) for v,s in lits(c)); W=[m for m in range(1<<nv)]
    # states with an infinite path (always part satisfiable): greatest fixpoint
    ok=[m for m in W if all(sat(m,u) for u in U)]; E=lambda a,b: all(sat(a,p) or sat(b,q) for p,q in S)
    live=set(ok)
    # number of BFS steps: H_i = states (satisfying U) with a successor in (H_{i-1} or goal); count distinct iterates
    H=set(); its=0; seq=[]
    while True:
        its+=1; H2={a for a in ok if any(E(a,b) for b in ok if b in H or sat(b,[g]))}; seq.append(H2)
        if H2==H: break
        H=H2
    truth_loop = (set(ok)-H)!=set()   # some U-state can never reach the goal = a loop exists
    for o,c in (('first','none:b'),('first','none:s'),('first','none:bs'),('md','none:bs'),('first','rnd:x'),('first','posS:x'),('first','negL:s')):
        r=subprocess.run([O+'/lslab/lslab2_dump',O+'/lslab/chk2.txt',o,c.split(':')[0],'10',c.split(':')[1],'dump'],capture_output=True,text=True).stdout.split('\n'); st=r[0].split()[0]; n+=1
        F=[l for l in r if l.startswith('FINAL')]
        if st=='unsat-base':
            pass
        elif not F: bad['nofinal '+o+c]+=1
        else:
            body=F[0][5:].strip()
            if body=='LOOPALL': got=set()
            elif body=='NONE': got=set(ok)
            else: cl=[[int(x) for x in d.split()] for d in body.split(';') if d.strip()]; got={m for m in ok if all(sat(m,d) for d in cl)}
            # base may have derived stronger universal facts: compare on states that can reach forever
            core=set(ok)
            while True:
                c2={a for a in core if any(E(a,b) for b in core)}
                if c2==core: break
                core=c2
            Hc=set()
            while True:
                H3={a for a in core if any(E(a,b) for b in core if b in Hc or sat(b,[g]))}
                if H3==Hc: break
                Hc=H3
            if got&core!=Hc: bad[o+' '+c]+=1
print(n,'runs, mismatches',dict(bad))
