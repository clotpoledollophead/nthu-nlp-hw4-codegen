"""E448, known tasks only: how often is the result right that the programs written WITHOUT the sentence (names forms of the three models) agree on, when it is not the present answer? Also the same for every group of forms. Generative AI usage: written with help from Claude."""
import io, contextlib, os, sys, json, math, glob
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,O+'/night')
buf=io.StringIO()
with contextlib.redirect_stdout(buf): import eval445 as E
V,L=E.V,E.L
sh=lambda f: json.load(open(f'{O}/{f}.json')); N=[sh('e430/shares_names'),sh('e444/shares_names35'),sh('e444/shares_names3')]
base={m:E.changes(E.OLD,E.F_old,m,'R0',math.log(3)) for m in ('orig','short2')}
rows=[]
for m,t in E.TASKS:
    if not L[m][t].get('answer'): continue
    ref=V.K(L[m][t]['ref']); ans=V.K(json.loads(base[m][t][1]['new'])) if t in base[m] else V.K(L[m][t]['answer'])
    s=[x.get(f'{m}|{t}',{}) for x in N]; R=set().union(*s); mean={r:sum(x.get(r,0) for x in s)/3 for r in R}
    if not mean: continue
    top=max(mean,key=mean.get)
    if top==ans: continue
    o='right' if top==ref else 'wrong' if ans==ref else 'neither'
    c=[(k,c) for k,c in E.NEW_[m].items() if k.split('|')[0]==t and E.key_(c['new'])==top]; f=E.F_new[m][c[0][0]] if c else {}
    rows.append((mean[top]-mean.get(ans,0),mean[top],o,('' if m=='orig' else 'p')+t[5:],[round(x.get(top,0),2) for x in s],[round(x.get(ans,0),2) for x in s],{k:(None if f.get(k) is None else round(f[k],2)) for k in 'JPMLT'} if f else 'never compared'))
rows.sort(reverse=True)
from collections import Counter
for lim in (0.8,0.7,0.6,0.5,0.4,0.3,0.2,0.1):
    x=[r for r in rows if r[0]>=lim]; al=[r for r in x if min(a-b for a,b in zip(r[4],r[5]))>0]
    print(f'lead >= {lim}:',dict(Counter(r[2] for r in x)),'| all three models for it:',dict(Counter(r[2] for r in al)))
for r in rows[:46]: print(f'{r[0]:+.2f}',r[2],r[3],'new',r[4],'present',r[5],r[6])
