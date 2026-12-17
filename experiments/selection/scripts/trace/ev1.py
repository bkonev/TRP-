from evan import load; import collections
N=load('ev/none.log');S=load('ev/largest.log')
def sh(s,i): return '{'+' '.join(sorted(s['C'][i],key=lambda l:(l!=s['sel'][i],l)))+'}'
for nm,X in(('ordered',N),('largest',S)):
    s=X[0]; print('\n##',nm,'main: widths of final',collections.Counter(len(s['C'][i]) for i in s['final']).most_common(12))
    wide=[i for i in s['C'] if len(s['C'][i])>15]
    print('wide clauses',len(wide)); 
    for i in wide[:6]: print('  ',i,s['par'].get(i),'eligible',s['sel'][i],len(s['C'][i]),'children',sum(i in p for p in s['par'].values()),'taut-blocked n/a', sh(s,i)[:420])
    print(' clauses with NVV2:',[sh(s,i)[:90] for i in s['C'] if any(l.strip('@-')=='NVV2' for l in s['C'][i])][:12])
s=S[2]; b=s['init'][0]; print('\nloop start',sh(s,b)); ch=[i for i in s['gen'] if b in s['par'][i]]; print('children of start:',[(i,len(s['C'][i]),s['sel'][i]) for i in ch])
print('kept by width',sorted(collections.Counter(len(s['C'][i]) for i in s['K']).items()))
print('kept: eligible literal positive?',collections.Counter(not s['sel'][i].replace('@','').startswith('-') for i in s['K']))
# depth
d={i:0 for i in s['C'] if i not in s['par']}
for i in s['gen']: d[i]=1+max(d.get(p,0) for p in s['par'][i])
print('gen by depth',sorted(collections.Counter(d[i] for i in s['gen']).items())); K=set(s['K']); print('kept by depth',sorted(collections.Counter(d[i] for i in K).items()))
print('gen by resolved atom',collections.Counter(s['sel'][s['par'][i][0]].strip('-@') for i in s['gen']).most_common(60))
w=ch[0]; print(sh(s,w))
for p in ('NVV87','NVV85','NVV83','NVV81','NVV76','NVV74'):
    print(p,'defs in ordered:',[(sh(N[0],i)) for i in N[0]['final'] if '-'+p in N[0]['C'][i]][:8])
