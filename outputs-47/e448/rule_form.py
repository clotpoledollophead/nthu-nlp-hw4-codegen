"""E450, known tasks only: the present rule plus "where the two results differ in KIND, the programs of Coder-7B have no veto: judge and slower look must both support the other result, and the sum of the three must reach LIM".
Family: which kinds of difference (none, form, form + order, form + items, all) x limit 3, 10, 20 : 1. Table on all known tasks and a nested check (5 parts, 100 shuffles: the member is chosen on four parts, scored on the fifth). Generative AI usage: written with help from Claude."""
import io, contextlib, os, sys, json, math
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[O+'/night',O+'/e448']
buf=io.StringIO()
with contextlib.redirect_stdout(buf): import eval445 as E
import numpy as np
from form448 import kind
V,L,lo,SAME=E.V,E.L,E.lo,E.SAME
def total(f): return (lo(f['P'])+SAME*(lo(f['J'])+lo(f['T'])))*3/(1+2*SAME)
KIND={(m,k):kind(c['old'],c['new']) for m in ('orig','short2','test') for k,c in E.NEW_[m].items()}
def changes(m,kinds,lim,tasks=None,X=None,F=None):
    X,F=X or E.NEW_,F or E.F_new; best={}
    for k,c in X[m].items():
        t=k.split('|')[0]; f=F[m][k]
        if tasks is not None and (m,t) not in tasks or f['J'] is None or f['T'] is None or f['P'] is None or f['J']<=0 or f['T']<=0: continue
        s=total(f); ok=s>=math.log(3)-1e-9 if f['P']>0 else KIND.get((m,k)) in kinds and s>=math.log(lim)-1e-9
        if ok and s>best.get(t,(-99,))[0]: best[t]=(s,c,k)
    return best
def tally(kinds,lim,tasks):
    r={'right':[],'wrong':[],'neither':[]}
    for m in ('orig','short2'):
        for t,(s,c,k) in changes(m,kinds,lim,tasks).items(): r[E.outcome(m,t,c)].append(('' if m=='orig' else 'p')+t[5:])
    return r
value=lambda r:0.31*len(r['right'])-len(r['wrong'])
FAMILY=[((),3)]+[(k,l) for k in (('form',),('form','order'),('form','items'),('form','order','items','content')) for l in (3,10,20)]
if __name__=='__main__':
    everything=set(E.TASKS)
    for k,l in FAMILY: r=tally(k,l,everything); print(f"{'+'.join(k) or 'present rule':28} {l:2}:1 right {len(r['right'])} wrong {len(r['wrong'])} neither {len(r['neither'])} value {value(r):+.2f} | wrong: {' '.join(r['wrong'])} | right: {' '.join(r['right'])}")
    gain,base,chosen=[],[],{}
    per={(t,i):tally(k,l,{t}) for t in E.TASKS for i,(k,l) in enumerate(FAMILY)}; val={x:value(r) for x,r in per.items()}
    for s in range(100):
        parts=np.random.RandomState(s).permutation(len(E.TASKS))%5; g=b=0
        for p in range(5):
            a=[t for t,q in zip(E.TASKS,parts) if q!=p]; z=[t for t,q in zip(E.TASKS,parts) if q==p]; i=max(range(len(FAMILY)),key=lambda i:(round(sum(val[t,i] for t in a),6),-i)); chosen[i]=chosen.get(i,0)+1; g+=sum(val[t,i] for t in z); b+=sum(val[t,0] for t in z)
        gain.append(g); base.append(b)
    print(f'nested: {np.mean(gain):+.2f} (sd over shuffles {np.std(gain):.2f}), present rule {np.mean(base):+.2f}; chosen:',{('+'.join(FAMILY[i][0]) or 'present')+f' {FAMILY[i][1]}:1':n for i,n in sorted(chosen.items(),key=lambda x:-x[1])})
    # are there comparisons without a slower look that this rule would need?
    for m in ('orig','short2','test'):
        n=[(k,KIND[m,k]) for k,c in E.NEW_[m].items() if (m=='test' or (m,k.split('|')[0]) in everything) and E.F_new[m][k]['T'] is None and (E.F_new[m][k]['J'] or 0)>0]; print(m,'comparisons with J > 0 and no slower look:',len(n),{x:sum(b==x for a,b in n) for x in ('form','order','items','content')})
