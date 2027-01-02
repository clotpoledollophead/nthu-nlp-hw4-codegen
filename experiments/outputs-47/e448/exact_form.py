"""E450: is the judge more reliable than the programs of Coder-7B where two results differ in kind? Independent data: exact descriptions with a known result (labelled tasks in their exact wording; pairs of E350; the reading list). For every kind of difference: how well J, P, R and T alone put right above wrong. Generative AI usage: written with help from Claude."""
import os, sys, json, io, contextlib
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.environ['TAG']='_v101'; sys.argv=['x']; sys.path[:0]=[O+'/v89nb',O+'/e448']
buf=io.StringIO()
with contextlib.redirect_stdout(buf):
    import score89 as S
    from form448 import kind
V,L=S.V,S.L; key=lambda v:V.K(json.loads(v)); auc=lambda a,b:sum((x>y)+(x==y)/2 for x in a for y in b)/(len(a)*len(b)) if a and b else float('nan')
D=[]
for k,c in S.C['style'].items():
    t=k.split('|')[0]
    if t in S.BE: continue
    ref=V.K(L['style'][t]['ref']); a,b=key(c['new'])==ref,key(c['old'])==ref
    if a!=b: D.append(('labelled exact',kind(c['old'],c['new']),a,c))
for k,c in S.C['test'].items():
    t=k.split('|')[0]
    if c['own'] or t not in S.READ: continue
    a,b=c['new'] in S.OK[t],c['old'] in S.OK[t]
    if a!=b: D.append(('reading list',kind(c['old'],c['new']),a,c))
f=[x for x in ('comp_pairs2_v101','comp_pairs2_x','comp_pairs2') if os.path.exists(f'{O}/v89nb/cache/{x}.json')]; print('pairs files:',f, [x for x in sorted(os.listdir(O+'/v89nb/cache')) if x.startswith('comp_pairs2')][:12])
if f:
    for k,c in json.load(open(f'{O}/v89nb/cache/{f[0]}.json')).items():
        t=k.split('|')[0]
        if t not in L['pairs2']: continue
        ref=V.K(L['pairs2'][t]['ref']); a,b=key(c['new'])==ref,key(c['old'])==ref
        if a!=b: D.append(('pairs',kind(c['old'],c['new']),a,c))
for src in ('labelled exact','reading list','pairs','all'):
    for kd in ('form','order','items','content'):
        x=[(a,c) for s,q,a,c in D if (s==src or src=='all') and q==kd]; out=[]
        for ev in 'JPRT':
            A=[S.signal(c,ev) for a,c in x if a]; B=[S.signal(c,ev) for a,c in x if not a]; A=[v for v in A if v is not None]; B=[v for v in B if v is not None]; out.append(f'{ev} {auc(A,B):.3f} ({len(A)}/{len(B)})')
        dis=[(a,c) for a,c in x if (S.signal(c,'J') or 0)>0 and (S.signal(c,'P') or 0)<0]; dis2=[(a,c) for a,c in x if (S.signal(c,'J') or 0)<0 and (S.signal(c,'P') or 0)>0]
        print(f'{src:15}{kd:8}',' '.join(out),f'| J for, P against: new right {sum(a for a,c in dis)} of {len(dis)} | J against, P for: new right {sum(a for a,c in dis2)} of {len(dis2)}')
