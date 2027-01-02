"""E448, second look: every labelled task (without the rule tasks) and practice task that version 101 still gets wrong: is the right result among the results that were compared, and what does each kind of evidence say about it? Generative AI usage: written with help from Claude."""
import io, contextlib, os, sys, json, math
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,O+'/night')
buf=io.StringIO()
with contextlib.redirect_stdout(buf): import eval445 as E
V,L=E.V,E.L; r=lambda x: '  . ' if x is None else f'{x:+.2f}'
base={m:E.changes(E.OLD,E.F_old,m,'R0',math.log(3)) for m in ('orig','short2')}
n={'right now':0,'wrong, right result compared':0,'wrong, never found':0}; rows=[]
for m,t in E.TASKS:
    if not L[m][t].get('answer'): continue
    ref=V.K(L[m][t]['ref']); ans=V.K(json.loads(base[m][t][1]['new'])) if t in base[m] else V.K(L[m][t]['answer'])
    if ans==ref: n['right now']+=1; continue
    c=[(k,c) for k,c in E.NEW_[m].items() if k.split('|')[0]==t and E.key_(c['new'])==ref]
    if not c: n['wrong, never found']+=1; rows.append((9,f"{'' if m=='orig' else 'p'}{t[5:]} never found")); continue
    n['wrong, right result compared']+=1; k,c=c[0]; f=E.F_new[m][k]; g=[x.get(c['new'],0)-x.get(c['old'],0) for x in E.GR.get(f'{m}|{t}',[])]
    d=(L[m][t].get('prompt') or L[m][t].get('text') or '').split('\n')[0][:95]
    rows.append((-(f['M'] or 0),f"{'' if m=='orig' else 'p'}{t[5:]:4} J{r(f['J'])} P{r(f['P'])} M{r(f['M'])} L{r(f['L'])} T{r(f['T'])} | {' '.join(r(x) for x in g)} | {str(c['old'])[:44]} -> {str(c['new'])[:44]} | {d}"))
print(n); [print(x[1]) for x in sorted(rows,key=lambda x:x[0]) if x[0]!=9]; print('never found:',' '.join(x[1].split()[0] for x in rows if x[0]==9))
