"""E448, known tasks only: comparisons in which the quick judge (J) and the slower look (T) both support the other result while the programs of Coder-7B (P) do not: are the right ones those that differ in form (kind or size of the result) rather than in content? Generative AI usage: written with help from Claude."""
import io, contextlib, os, sys, json, math
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,O+'/night')
buf=io.StringIO()
with contextlib.redirect_stdout(buf): import eval445 as E
from collections import Counter
V,L=E.V,E.L
def shape(v,d=0):
    """Kind of a value: number, text, yes/no, dict, or a list with the kinds of its items (two levels). None and empty lists have no kind of their own."""
    if v is None or v==[]: return None
    if isinstance(v,bool): return 'yes/no'
    if isinstance(v,(int,float)): return 'number'
    if isinstance(v,str): return 'text'
    if isinstance(v,dict): return 'dict'
    if isinstance(v,list): return ('list',)+tuple(sorted({str(s) for x in v if (s:=shape(x,d+1))})) if d<2 else 'list'
    return type(v).__name__
def flat(v): return [y for x in v for y in flat(x)] if isinstance(v,list) else [v]
def kind(a,b):
    """What tells two results of a task apart. form: on every call on which they differ (without the calls where one is None or an empty list) they are of different kinds; order: the same items in another order or nesting; items: lists of another length; else content."""
    a,b=json.loads(a),json.loads(b)
    diff=[(x,y) for x,y in zip(a,b) if x!=y]; told=[(shape(x),shape(y)) for x,y in diff if shape(x) and shape(y)]
    if told and all(x!=y for x,y in told): return 'form'
    if all(isinstance(x,list) and isinstance(y,list) and sorted(map(str,flat(x)))==sorted(map(str,flat(y))) for x,y in diff): return 'order'
    if any(isinstance(x,list) and isinstance(y,list) and len(x)!=len(y) for x,y in diff): return 'items'
    return 'content'
if __name__=='__main__':
    X=[]
    for m in ('orig','short2'):
        for k,c in E.NEW_[m].items():
            t=k.split('|')[0]
            if (m,t) not in E.TASKS: continue
            f=E.F_new[m][k]
            if f['J'] is None or f['T'] is None or f['P'] is None or f['J']<=0 or f['T']<0.5: continue
            X.append((kind(c['old'],c['new']),E.outcome(m,t,c),('' if m=='orig' else 'p')+t[5:],f))
    r=lambda x:'  . ' if x is None else f'{x:+.2f}'
    for name,sel in (('P > 0',lambda f:f['P']>0),('P <= 0',lambda f:f['P']<=0)):
        print('J > 0, T >= 0.5,',name); T=Counter((k,o) for k,o,_,f in X if sel(f))
        for k in ('form','order','items','content'): print('  ',k,{o:T[k,o] for o in ('right','wrong','neither')},{o:' '.join(t for kk,oo,t,f in X if sel(f) and kk==k and oo==o) for o in ('right','wrong')})
    print(); [print(k,o,t,'J',r(f['J']),'P',r(f['P']),'M',r(f['M']),'L',r(f['L']),'T',r(f['T'])) for k,o,t,f in sorted(X,key=lambda x:(x[1],x[0])) if o!='neither']
