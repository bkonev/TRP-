import csv,sys,os,random,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
O,B=sys.argv[1:3]; sys.path.insert(0,O+'/lslab'); import conv
N=[r for r in csv.DictReader(open(B+'/sel_none.csv'))]; rng=random.Random(11); G=collections.defaultdict(list)
for r in N:
    s=B+'/snf/'+r['file'][:-4]+'.snf'
    if os.path.exists(s) and os.path.getsize(s)<1500000 and float(r['loop_searches'] or 0)>0:
        solved=r['answer'] in('SAT','UNSAT'); g=r['family']+('/'+r['subfamily'] if r['family'] in('alaska','anzu','rozier') else '')
        if solved and float(r['loop_search_resolvents'] or 0)<200: continue
        G[g,solved].append(r['file'])
S=[(g,s,f) for (g,s),fs in sorted(G.items()) for f in rng.sample(sorted(fs),min(len(fs),40 if g=='rozier/formulas' else 20))]
CF=[('first','none:x'),('first','none:b'),('first','none:s'),('first','none:bs'),('md','none:s'),('md','none:bs'),('first','posS:x'),('first','rnd:x')]
os.makedirs(O+'/lslab/in2',exist_ok=True)
def job(t):
    g,s,f=t; p=O+'/lslab/in2/'+f.replace('/','_')+'.txt'
    try: nv,na,ng=conv.conv(B+'/snf/'+f[:-4]+'.snf',p)
    except Exception as e: return [(g,s,f,'*','*','conv-error '+str(e)[:50])]
    out=[]
    for o,c in CF:
        try: r=subprocess.run([O+'/lslab/lslab2',p,o,c.split(':')[0],'10',c.split(':')[1]],capture_output=True,text=True,timeout=40).stdout.strip() or 'crash'
        except subprocess.TimeoutExpired: r='killed'
        out.append((g,s,f,o,c,r))
    return out
w=csv.writer(open(O+'/lslab/res2.csv','w',newline='')); w.writerow(['group','solved','file','order','sel','result'])
print(len(S),'formulas',len(CF),'versions',flush=True)
with ThreadPoolExecutor(6) as ex:
    for rows in ex.map(job,S): w.writerows(rows)
print('done')
