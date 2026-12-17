import pickle,subprocess,os,collections
from concurrent.futures import ProcessPoolExecutor
import uni
res=pickle.load(open('ev/broad.pkl','rb'))
def job(r):
    o={}
    for m in('none','largest'):
        p='ev/u_'+r[1].replace('/','_')+m; subprocess.run(['instr4/bin/trp++','--time-limit','60','--select='+m,'bench/snf/'+r[1][:-4]+'.snf'],env={**os.environ,'TRP_EVLOG':p},stdout=subprocess.DEVNULL); o[m]=uni.ana(p); os.unlink(p)
    return r[0],o
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex: Q=list(ex.map(job,res))
    for g in sorted({q[0] for q in Q})+['ALL']:
        for m in('none','largest'):
            R=sum((q[1][m] for q in Q if g in(q[0],'ALL')),collections.Counter()); p=lambda a,b:100*R[a]/max(1,R[b])
            print('%-18s %-8s gen %8d involving impossible LHS %3.0f%% | kept %7d impossible %3.0f%% | base impossible %3.0f%%'%(g,m,R['gen'],p('gen_touching_dead','gen'),R['kept'],p('kept_dead','kept'),p('base_dead','base')))
