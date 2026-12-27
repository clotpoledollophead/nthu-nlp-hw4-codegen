"""E450: blind reading of the test answers that the form rule changes: description, calls, both results in random order (key in read_form_key.json, opened after the reading). Usage: read_form.py CHANGES.json KEY.json. Generative AI usage: written with help from Claude."""
import csv, json, os, random, sys
csv.field_size_limit(10**9); O=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=json.load(open(sys.argv[1])); K={}
import ast
rows={}
for l in open(f'{O}/../data/test.jsonl'): r=json.loads(l); rows[str(r.get('task_id'))]=r
R=random.SystemRandom()
for t in sorted(D,key=lambda x:int(x[5:])):
    r=rows.get(t) or rows.get(t[5:]) or {}; a,b=D[t]; flip=R.random()<.5; K[t]='X = new' if flip else 'Y = new'; x,y=(b,a) if flip else (a,b)
    print('=====',t); print((r.get('prompt') or r.get('text') or str(r))[:1500]); print('calls:',json.dumps({k:v for k,v in r.items() if k not in ('prompt','text','task_id')})[:900]); print('  X:',x[:600]); print('  Y:',y[:600])
json.dump(K,open(sys.argv[2],'w'))
