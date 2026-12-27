"""E448: right results that no comparison had, looked up in all continuation files (any share), for the labelled and practice tasks that are still wrong; and how many other results have at least that share. Only known tasks. Generative AI usage: written with help from Claude."""
import io, contextlib, os, sys, json, math, glob
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,O+'/night')
buf=io.StringIO()
with contextlib.redirect_stdout(buf): import eval445 as E
V,L=E.V,E.L
F={os.path.relpath(f,O)[:-5]:json.load(open(f)) for d in ('e426','e430','e444') for f in sorted(glob.glob(f'{O}/{d}/shares_*.json'))}
F={k:v for k,v in F.items() if any(i.startswith('short2|') for i in v)}; print(len(F),'files:',' '.join(sorted(F)))
base={m:E.changes(E.OLD,E.F_old,m,'R0',math.log(3)) for m in ('orig','short2')}; miss=[]
for m,t in E.TASKS:
    if not L[m][t].get('answer'): continue
    ref=V.K(L[m][t]['ref']); ans=V.K(json.loads(base[m][t][1]['new'])) if t in base[m] else V.K(L[m][t]['answer'])
    if ans==ref or any(E.key_(c['new'])==ref for k,c in E.NEW_[m].items() if k.split('|')[0]==t): continue
    s={f:x.get(f'{m}|{t}',{}).get(ref,0) for f,x in F.items()}; top=sorted(s,key=s.get,reverse=True)[:3]; mean=sum(s.values())/len(s); miss.append(((m,t),max(s.values()),mean))
    print(('' if m=='orig' else 'p')+t[5:],'max',round(max(s.values()),3),'mean',round(mean,3),[(f.split('shares_')[1],round(s[f],2)) for f in top if s[f]],'| wanted',str(json.dumps(json.loads(L[m][t]['ref']) if isinstance(L[m][t]['ref'],str) else L[m][t]['ref']))[:80])
print('found at any share:',sum(x[1]>0 for x in miss),'of',len(miss))
# cost: how many results per task that were never compared reach a mean share over all files
for lim in (0.05,0.03,0.02,0.01):
    out={}
    for m in ('orig','short2','test'):
        ids={i for x in F.values() for i in x if i.startswith(m+'|')}; n=0; T=0
        for i in ids:
            t=i.split('|')[1]
            if m!='test' and (m,t) not in E.TASKS: continue
            seen={E.key_(c['new']) for k,c in E.NEW_[m].items() if k.split('|')[0]==t}|{E.key_(c['old']) for k,c in E.NEW_[m].items() if k.split('|')[0]==t}
            if m=='test' or L[m].get(t,{}).get('answer'): seen.add(V.K(json.loads(E.OLD[m][next(k for k in E.OLD[m] if k.split('|')[0]==t)]['old'])) if any(k.split('|')[0]==t for k in E.OLD[m]) else None)
            tot={}
            for x in F.values():
                for r,s in x.get(i,{}).items(): tot[r]=tot.get(r,0)+s/len(F)
            c=[r for r,s in tot.items() if s>=lim and r not in seen]; n+=len(c); T+=bool(c)
        out[m]=(T,n)
    print('mean share >=',lim,'(tasks, new results):',out,'| right ones:',sum(x[2]>=lim for x in miss))
