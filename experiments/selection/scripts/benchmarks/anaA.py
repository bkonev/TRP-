import csv,glob,os,collections
R=[r for f in glob.glob(os.path.expanduser('~/trp-linux/rw/hA_?.csv')) for r in csv.reader(open(f))]
print(len(R),collections.Counter(r[3] for r in R))
c=collections.defaultdict(list)
for r in R:
    g='/'.join(r[2].split('/')[:2]); ini,ls=float(r[6] or 0),float(r[7] or 0)
    c[g].append((ls/(ini+ls+1e-9),int(r[9] or 0),int(r[10] or 0),int(r[11] or 0),int(r[5]),r[2],r[3]))
for g,v in c.items():
    n=sum(x[0]>.5 for x in v); print(g,len(v),'mostly loop search',n,'some successful search',sum(x[2]>0 for x in v),'max RSS MB',max(x[4] for x in v))
    for x in sorted(v,key=lambda x:(-x[2],-x[3]))[:6]: print('   ',round(x[0],2),x[1:])
