"""E450: what the form rule (rule_form.py, 20 : 1) changes on the short test descriptions, compared with version 101. Writes test_form.json {task: [version 101's answer, new answer]}; prints only the number and the task numbers. Generative AI usage: written with help from Claude."""
import io, contextlib, os, sys, json, math
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[O+'/night',O+'/e448']
buf=io.StringIO()
with contextlib.redirect_stdout(buf): import rule_form as R
E,V=R.E,R.V
now=E.changes(E.OLD,E.F_old,'test','R0',math.log(3)); new=R.changes('test',('form',),20); out={}
for t in set(now)|set(new):
    a=now[t][1]['new'] if t in now else (new[t][1]['old']); b=new[t][1]['new'] if t in new else now[t][1]['old']
    if V.K(json.loads(a))!=V.K(json.loads(b)): out[t]=[a,b]
json.dump(out,open(f'{O}/e448/test_form.json','w')); print('changed now by version 101:',' '.join(sorted((t[5:] for t in now),key=int)),'| by the rule:',' '.join(sorted((t[5:] for t in new),key=int)),'| different from version 101:',len(out),' '.join(sorted((t[5:] for t in out),key=int)))
print('P <= 0, kinds differ, J > 0, without a slower look:',[k for k,c in E.NEW_['test'].items() if R.KIND['test',k]=='form' and (E.F_new['test'][k]['J'] or 0)>0 and E.F_new['test'][k]['T'] is None])
