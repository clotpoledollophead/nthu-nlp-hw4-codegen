"""E216: known.jsonl = the 24 known test tasks with E, S and ES (n=4); lab.jsonl = the 128 labelled tasks with one kind given as argument. Usage: prep216.py known | lab KIND [ids of e214/v only]. Written with Claude."""
from common216 import *
E = Path(__file__).resolve().parent
if sys.argv[1] == "known": out = [{"id": f"{kind}|{t}", "messages": prompt(ROW[t], kind), "n": 4} for kind in ("E", "S", "ES") for t in KNOWN]; name = "known.jsonl"
else:
    kind = sys.argv[2]; ids = list(VAL) if len(sys.argv) < 4 else list(dict.fromkeys(json.loads(l)["id"].split("|")[1] for l in open(O / "e214/v.jsonl"))); out = [{"id": f"{kind}|{t}", "messages": prompt(VAL[t], kind), "n": 4} for t in ids]; name = f"lab_{kind}.jsonl"
(E / name).write_text("".join(json.dumps(x) + "\n" for x in out)); print(name, len(out), "prompts, average characters", sum(len(x["messages"][0]["content"]) for x in out) // len(out))
if "show" in sys.argv: print(out[48]["messages"][0]["content"]); print("-----"); print(out[10]["messages"][0]["content"])
