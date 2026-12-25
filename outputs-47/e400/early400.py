"""E400, GPU part: the quick judge's verdict at earlier points of the texts it has already written. Every stored text (the comparison with rules = J, and the one with 12 solved examples = EP) is cut after 0, 300 and 600 tokens, "Correct:" is added as the notebook does for a text that was cut off at 900 tokens, and the
probabilities of the four verdicts are read. Nothing new is written by the model. Idea: Hammoud et al. 2025, "Beyond the Last Answer" (arXiv 2504.20708). Usage: early400.py OUT ASK.json SETS ("short2 orig" or "test") [dry]. Written with Claude."""
import json, math, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; CACHE = H.parent / "v89nb" / "cache"; POINTS = (0, 300, 600)
LINE = re.compile(r"(?im)^\W*correct\W*(?:result\W*)?(A|B|both|neither|none)\W*$"); FILES = {"J": {m: [f"dump_with_rules_{m}_dj.jsonl", f"dump_without_rules_{m}_dj.jsonl"] for m in ("short2", "orig", "test", "style")}, "EP": {"style": [], "short2": ["dump_with_precedents_short2_xpr.jsonl"], "orig": ["dump_with_precedents_orig_pr.jsonl"], "test": ["dump_with_precedents_test_pr.jsonl"]}}
QWEN35 = ("Qwen/Qwen3.5-9B", "c202236235762e1c871ad0ccb60c8ee5ba337b9a")
def main():
    out, ask, sets = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()), sys.argv[3].split(); dry = len(sys.argv) > 4
    done = {tuple(json.loads(l)["id"]) for l in out.open()} if out.exists() else set()
    if dry:
        from transformers import AutoTokenizer; tok = AutoTokenizer.from_pretrained(QWEN35[0], revision=QWEN35[1])
    else:
        from vllm import LLM, SamplingParams; from vllm.inputs import TokensPrompt
        llm = LLM(model=QWEN35[0], revision=QWEN35[1], tokenizer_revision=QWEN35[1], dtype="bfloat16", seed=2026, max_model_len=8192, gpu_memory_utilization=0.90, enable_prefix_caching=True, quantization="fp8", limit_mm_per_prompt={"image": 0, "video": 0}); tok = llm.get_tokenizer()
    encode = lambda s: tok.encode(s, add_special_tokens=False); names = {encode(f)[0]: w.lower() for w in ("A", "B", "both", "Both", "neither", "Neither") for f in (w, " " + w)}
    def chat(messages):
        ids = tok.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, enable_thinking=False); return list(ids["input_ids"]) if hasattr(ids, "keys") else list(ids)
    first, later = encode("Correct:"), encode("\n\nCorrect:"); rows, seen = [], set()
    for m in sets:
        want = set(ask[m])
        for kind in ("J", "EP"):
            for f in FILES[kind][m]:
                for l in (CACHE / f).open():
                    r = json.loads(l); key, order = r["key"].rsplit("|", 1)
                    if key not in want: continue
                    base = chat(r["messages"])
                    for n, text in enumerate(r["texts"]):
                        hit = list(LINE.finditer(text)); ids = encode((text[:hit[-1].start()] if hit else text).rstrip())
                        for k in POINTS:
                            i = (m, kind, f.split("_" + m)[0], key, order, n, k)
                            if (k == 0 and n) or k >= len(ids) and k or i in done or i in seen: continue
                            seen.add(i); rows.append((i, base + (ids[:k] + later if k else first)))
    print(len(rows), "readings,", sum(len(p) for _, p in rows) // max(1, len(rows)), "tokens on average", flush=True)
    if dry: [print("=" * 20, i, "\n", tok.decode(p)[-420:]) for i, p in rows[:: max(1, len(rows) // 4)]]; return
    with out.open("a") as file:
        for s in range(0, len(rows), 1024):
            part = rows[s:s + 1024]
            for (i, _), result in zip(part, llm.generate([TokensPrompt(prompt_token_ids=p[-8100:]) for _, p in part], SamplingParams(temperature=0.0, max_tokens=1, logprobs=20), use_tqdm=False)):
                q = {"a": 0.0, "b": 0.0, "both": 0.0, "neither": 0.0}
                for token, info in result.outputs[0].logprobs[0].items():
                    if token in names: q[names[token]] += math.exp(info.logprob)
                file.write(json.dumps({"id": i, "p": q}) + "\n")
            file.flush(); print(__import__("time").strftime("%H:%M:%S"), s + len(part), flush=True)
if __name__ == "__main__": main()
