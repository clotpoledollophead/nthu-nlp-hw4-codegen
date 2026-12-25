"""Reading only: the labelled tasks (original sentences) that version 98 still gets wrong: sentence, first call on which its result differs, its result and the right one, and whether a rival with the right result exists. Written with Claude."""
import os, sys, json; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
ERR = "572 574 581 584 595 603 610 612 615 617 626 630 640 722 738 747 749 756 765 769 773 777".split(); C = json.load(open(f"{O7}/v89nb/cache/comp_orig_dj.json")); rows_ = {json.loads(l)["task_id"] if "task_id" in json.loads(l) else None: json.loads(l) for f in ("train", "dev") for l in open(f"{O7}/../data/{f}.jsonl")}
print(list(next(iter(rows_.values())).keys()))
for t in ERR:
    t = f"MBPP/{t}"; ref = L["orig"][t]["ref"]; mine = [(k, c) for k, c in C.items() if k.startswith(t + "|")]; old = json.loads(mine[0][1]["old"]) if mine else L["orig"][t]["answer"]; right = [k for k, c in mine if V.K(json.loads(c["new"])) == V.K(ref)]
    i = next((i for i, (a, b) in enumerate(zip(old, ref)) if V.K([a]) != V.K([b])), 0); s = L["orig"][t]["prompt"]; s = s if isinstance(s, str) else str(s)
    print(f"{t[5:]} | {s.strip().splitlines()[0][:150]} | V98 {json.dumps(old[i])[:90]} | right {json.dumps(ref[i])[:90]} | wrong on {sum(V.K([a]) != V.K([b]) for a, b in zip(old, ref))} of {len(ref)} | right rival: {'yes' if right else 'no'} | V98 answer right? {V.K(old) == V.K(ref)}")
