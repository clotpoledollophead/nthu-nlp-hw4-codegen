"""E213 step 2: the reading guide on the 134 labelled tasks and the 128 vague titles, the same prompts as in E210 with the guide added before the last paragraph. Usage: prep2.py OUT N."""
import json, sys
from common213 import *
out = []
for l in open(O / "e210/in.jsonl"):
    x = json.loads(l); m = x["messages"]; assert len(m) == 1; c = m[0]["content"]; a = "\n\nWrite the complete Python function `"; assert c.count(a) == 1, x["id"]
    out.append({"id": x["id"], "messages": [{"role": "user", "content": c.replace(a, "\n\n" + GUIDE + a)}], "n": int(sys.argv[2])})
open(H / sys.argv[1], "w").write("".join(json.dumps(x) + "\n" for x in out)); print(len(out), "prompts"); print(out[200]["messages"][0]["content"][:900])
