"""E382: the inputs for Seed-Coder-8B-Instruct as the second code model: the solved-examples form of step 8 (raw text, as the notebook builds it) and the chat prompt of step 1, for the practice set and the test. The labelled tasks were answered in E233 and E235.
Writes in_plain_prac.jsonl, in_chat_prac.jsonl, in_plain_test.jsonl, in_chat_test.jsonl; the texts are exactly those that Coder-7B got (checked by the hash under which step 8 stored its answers). Written with Claude."""
import ast, hashlib, json, os, sys
sys.argv = ["x"]; HERE = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(HERE); os.chdir(f"{O7}/e233"); sys.path[:0] = [f"{O7}/e233", f"{O7}/e213", f"{O7}/e221", f"{O7}/e216"]
from prep233 import *
lines = lambda p: [json.loads(l) for l in open(f"{O7}/{p}", encoding="utf-8-sig")]
KEPT = json.load(open(f"{O7}/e308/kept308_form.json")); own = json.load(open(f"{O7}/v89nb/own89.json")); PRAC = {r["task_id"]: r for r in lines("e308/data/test.jsonl")}
def save(name, L): open(f"{HERE}/{name}", "w").write("".join(json.dumps(r) + "\n" for r in L)); print(name, len(L))
sha = lambda text: hashlib.sha1((text + "\0").encode()).hexdigest()[:20]; have = {r["id"] for f in ("plain@_x", "plain@_xe") for r in lines(f"v89nb/store/{f}.jsonl")}
plain = [{"id": f"raw|short2|{t}", "text": prompt233(PRAC[t])} for t in KEPT]; print("same text as the 7B's:", sum(sha(r["text"]) in have for r in plain), "of", len(plain)); save("in_plain_prac.jsonl", plain)
chat = {r["id"]: r for r in lines("e308/coder_in.jsonl")}; save("in_chat_prac.jsonl", [{"id": f"short2|{t}", "messages": ast.literal_eval(chat[t]["prompt"]) if isinstance(chat[t]["prompt"], str) else chat[t]["prompt"]} for t in KEPT if t in chat]); print("chat prompts missing:", [t for t in KEPT if t not in chat][:5])
save("in_plain_test.jsonl", [r for r in lines("e233/raw_test_in.jsonl") if own[r["id"].split("|")[-1]]]); save("in_chat_test.jsonl", sorted(lines("e235/coder_test_in.jsonl"), key=lambda r: not own[r["id"].split("|")[-1]]))
