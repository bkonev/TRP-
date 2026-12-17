import csv,os,collections,glob
O=os.path.expanduser('~/trp-linux')
R=collections.defaultdict(dict)
for f in glob.glob(O+'/rw/reuse_*.csv'):
    for r in csv.reader(open(f)):
        if r[0]!='done' and r[2]=='reuse': R[r[1]][r[0]]=(r[3],float(r[4]),int(r[5]),r[6])
T=[p for p in R if R[p]['default'][0]=='TIMEOUT']
print(len(R),len(T))
c=collections.defaultdict(collections.Counter)
for p in T:
    g='/'.join(p.split('/')[:2]); c[g][(R[p]['default'][3],'sel:'+R[p]['select'][0])]+=1
for g in sorted(c): print(g,dict(c[g]))
print('only sel times out', collections.Counter('/'.join(p.split('/')[:2]) for p in R if R[p]['default'][0]!='TIMEOUT' and R[p]['select'][0]=='TIMEOUT'))
import random; random.Random(1).shuffle(T)
with open(O+'/rw/jobsA.txt','w') as f:
    for p in T: f.write('none\t20\t%s\n'%p)
