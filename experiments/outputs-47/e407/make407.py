"""E407: the quick comparisons of short descriptions (rules chosen in step 9, up to four differing calls) for a second reader, Coder-7B: exactly the prompts that Qwen3.5-9B answered. Input: the prompts written down by collect89.py (DUMP, tag _e405). Usage: make407.py MODE... -> in407_MODE.jsonl. Written with Claude."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); C = f"{H}/../v89nb/cache"; J = lambda f: [json.loads(l) for l in open(f)] if os.path.exists(f) else []
for m in sys.argv[1:]:
    A = {r["key"]: r for r in J(f"{C}/dump_with_rules_{m}_e405.jsonl")}; n = len(A); own = set(json.load(open(f"{H}/../e405/dup_{m}.json")))
    for r in J(f"{C}/dump_without_rules_{m}_e405.jsonl"): A.setdefault(r["key"], r)
    A = {k: r for k, r in A.items() if k.rsplit("|", 1)[0] in own}; D = {r["id"]: r["messages"] for r in A.values()}
    open(f"{H}/in407_{m}.jsonl", "w").write("".join(json.dumps({"id": i, "messages": x}) + "\n" for i, x in D.items())); json.dump({k: r["id"] for k, r in A.items()}, open(f"{H}/keys407_{m}.json", "w")); print(m, len(own), "comparisons,", len(A), "readings,", len(D), "prompts;", n, "with rules in the dump")
