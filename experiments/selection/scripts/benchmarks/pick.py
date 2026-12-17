import csv,glob,os,collections,random
O=os.path.expanduser('~/trp-linux/rw/')
R=[r for f in glob.glob(O+'hA_?.csv') for r in csv.reader(open(f))]
c=collections.defaultdict(list)
for r in R:
    ini,ls=float(r[6] or 0),float(r[7] or 0)
    if r[3].startswith('Time limit') and int(r[9] or 0)>0 and ls>.5*float(r[4]): c['/'.join(r[2].split('/')[:2])].append(r[2])
print(len(R),{g:len(v) for g,v in c.items()})
N={'rozier/formulas':20,'alaska/lift':12,'anzu/genbuf':6,'anzu/amba':5,'schuppan/O2formula':3,'schuppan/phltl':2}
rng=random.Random(17); P=[]
for g in sorted(c): v=sorted(c[g]); P+=rng.sample(v,min(len(v),N.get(g,0)))
rng.shuffle(P); print(len(P)); print('\n'.join(P))
with open(O+'jobsB.txt','w') as f:
    for i in range(0,len(P),4):
        q=P[i:i+4]; m=['none','largest']; rng.shuffle(m)
        for e in m:
            for p in q: f.write('%s\t3600\t%s\n'%(e,p))
