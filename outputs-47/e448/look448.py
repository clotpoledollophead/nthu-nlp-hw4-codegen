"""E448, why the new right results lost: every comparison of the second round (_m448) for the tasks whose right result was newly found, with each kind of evidence. Only labelled tasks and practice tasks. Generative AI usage: written with help from Claude."""
import io, contextlib, os, sys, json, math
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,O+'/night')
buf=io.StringIO()
with contextlib.redirect_stdout(buf): import eval445 as E
V,L=E.V,E.L
def show(m,t):
    ref=V.K(L[m][t]["ref"]); print(f"== {m} {t} | wanted {str(ref)[:110]}"); print("   ", (L[m][t].get('prompt') or L[m][t].get('text') or '')[:200])
    for k,c in E.NEW_[m].items():
        if k.split('|')[0]!=t: continue
        f=E.F_new[m][k]; g=[round(x.get(c['new'],0)-x.get(c['old'],0),2) for x in E.GR.get(f'{m}|{t}',[])]
        old=any(k2.split('|')[0]==t and c2['new']==c['new'] for k2,c2 in E.OLD[m].items())
        print('   ',E.outcome(m,t,c),'| J',f['J'],'P',f['P'],'M',None if f['M'] is None else round(f['M'],2),'L',None if f['L'] is None else round(f['L'],2),'T',f['T'],'| groups 7Bsim,7Bother,7Bnames,q35,q3:',g,'| compared before' if old else '| NEW','|',str(c['old'])[:70],'->',str(c['new'])[:70])
for m,t in (("orig","MBPP/574"),("short2","MBPP/275"),("short2","MBPP/375"),("short2","MBPP/916")): show(m,t)
