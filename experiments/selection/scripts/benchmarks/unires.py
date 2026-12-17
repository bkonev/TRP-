# after removing impossible-LHS work: how much of selection's excess remains? (resolvent counts, broad sample)
import pickle,subprocess,os,re,math,collections
from concurrent.futures import ThreadPoolExecutor
res=pickle.load(open('ev/broad.pkl','rb'))
def go(r):
    o=[]
    for m in('none','largest'):
        for off in(1,0):
            e=dict(os.environ); e.pop('TRP_NOUNOW',None)
            if off: e['TRP_NOUNOW']='1'
            t=subprocess.run(['instr5/bin/trp++','--profile','--time-limit','60','--select='+m,'bench/snf/'+r[1][:-4]+'.snf'],capture_output=True,text=True,env=e).stdout
            o.append((t.split()[0],int(re.search(r'loop-search-resolvents (\d+)',t).group(1))))
    return r[0],o
with ThreadPoolExecutor(3) as ex: Q=list(ex.map(go,res))
print('answers differ:',sum(len({x[0] for x in o})>1 for _,o in Q))
gm=lambda l:math.exp(sum(map(math.log,l))/len(l))
for g in sorted({q[0] for q in Q})+['ALL']:
    X=[o for a,o in Q if g in(a,'ALL')]; r=lambda i,j:gm([(o[i][1]+10)/(o[j][1]+10) for o in X])
    print('%-18s n=%3d  fix on ordered x%.2f (total %d -> %d) | fix on selection x%.2f (%d -> %d) | selection/ordered before x%.2f after x%.2f'%(g,len(X),r(1,0),sum(o[0][1] for o in X),sum(o[1][1] for o in X),r(3,2),sum(o[2][1] for o in X),sum(o[3][1] for o in X),r(2,0),r(3,1)))
