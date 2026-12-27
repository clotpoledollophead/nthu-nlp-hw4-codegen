"""E450, known tasks only: every signal that any earlier experiment stored for the comparisons with J > 0, T >= 0.5 and P <= 0 (judge and slower look for the other result, programs of Coder-7B against it). Generative AI usage: written with help from Claude."""
import io, contextlib, os, sys, json, glob
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[O+'/night',O+'/e448']
buf=io.StringIO()
with contextlib.redirect_stdout(buf): import eval445 as E
from form448 import kind
from collections import defaultdict
want={}
for m in ('orig','short2'):
    for k,c in E.NEW_[m].items():
        t=k.split('|')[0]; f=E.F_new[m][k]
        if (m,t) not in E.TASKS or None in (f['J'],f['T'],f['P']) or f['J']<=0 or f['T']<0.5 or f['P']>0: continue
        o=E.outcome(m,t,c)
        if o!='neither': want[m,t,c['new']]=(o,kind(c['old'],c['new']))
sig=defaultdict(dict); base={'new','old','own','plain','with','without','think','agreed','asked','by','votes','reverse'}
for m in ('orig','short2'):
    for p in sorted(glob.glob(f'{O}/v89nb/cache/comp_{m}_*.json')):
        tag=p.split(f'comp_{m}_')[1][:-5]
        try: D=json.load(open(p))
        except Exception: continue
        for k,c in D.items():
            if not isinstance(c,dict) or 'new' not in c: continue
            x=(m,k.split('|')[0],c['new'])
            if x not in want: continue
            for f,v in c.items():
                if f in base or not isinstance(v,(int,float)) or isinstance(v,bool): continue
                sig[f][x]=round(v,2)
names=lambda x:('' if x[0]=='orig' else 'p')+x[1][5:]
W=sorted(want,key=lambda x:(want[x][1]!='form',want[x][0],x)); print('comparisons:',' '.join(f'{names(x)}:{want[x][1]}:{want[x][0]}' for x in W))
F=[x for x in W if want[x][1]=='form']; auc=lambda a,b:sum((x>y)+(x==y)/2 for x in a for y in b)/(len(a)*len(b)) if a and b else float('nan')
for f,d in sorted(sig.items(),key=lambda z:-len(z[1])):
    if len(d)<0.6*len(W): continue
    a=[d[x] for x in F if want[x][0]=='right' and x in d]; b=[d[x] for x in F if want[x][0]=='wrong' and x in d]; aa=[d[x] for x in W if want[x][0]=='right' and x in d]; bb=[d[x] for x in W if want[x][0]=='wrong' and x in d]
    print(f'{f:14} form {auc(a,b):.2f} all {auc(aa,bb):.2f} |',' '.join(f"{names(x)} {d[x]:+.2f}" for x in F if x in d))
