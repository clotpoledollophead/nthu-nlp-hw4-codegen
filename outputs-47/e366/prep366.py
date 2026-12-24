"""E366: the slower looks that stop before their final line: question and own text of every answer without a choice -> in366.jsonl {"id": "PROMPT.NUMBER", messages, text}. Reads v89nb/cache/dump_think_MODE{TAG}.jsonl (collect89.py with DUMP=think). Usage: prep366.py TAG [TAG ...]. Written with Claude."""
import json, re, sys; from pathlib import Path
H = Path(__file__).resolve().parent; V = H.parent / "v89nb"; LETTER = re.compile(r"(?i)answer\W{0,6}(?:result\W{0,3})?([AB])\b"); R = {}
for tag in sys.argv[1:]:
    for m in ("test", "style", "orig"):
        f = V / f"cache/dump_think_{m}{tag}.jsonl"; L = [json.loads(l) for l in open(f)]; R.update({r["id"]: r for r in L}); print(tag, m, len(L), "prompts with answers")
out = [{"id": f"{i}.{n}", "messages": r["messages"], "text": t} for i, r in sorted(R.items()) for n, t in enumerate(r["texts"]) if not LETTER.findall(t)]
(H / "in366.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out)); print(len(R), "prompts,", sum(len(r["texts"]) for r in R.values()), "answers, without a choice:", len(out))
