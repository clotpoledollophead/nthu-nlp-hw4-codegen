"""E334: let the judge finish. 61-69% of the comparison answers were cut at 900 tokens before their own verdict line, and cut answers are right less often (77-89% against 93-98%). This worker continues the cut answers from the place where they
stopped, up to 1,500 more tokens with the same sampling, and reads the verdict there; finished answers stay as they are. It is the second phase that the notebook's worker gets (var34.py), so the texts are those of a run with both phases.
Usage: finish334.py OUT IN [IN ...]    IN: records {"id", "messages", "texts", "p"} (cache/dump_*.jsonl of collect89.py) or a pair PROMPTS+ANSWERS (todo file + store file). Written with Claude."""
import json, math, re, sys
from pathlib import Path
LINE = re.compile(r"(?im)^\W*correct\W*(?:result\W*)?(A|B|both|neither|none)\W*$"); MORE = 1500
def load(name):
    if "+" in name:
        a, b = name.split("+"); A = {r["id"]: r for r in map(json.loads, open(b))}; return [{**json.loads(l), **{k: A[json.loads(l)["id"]][k] for k in ("texts", "p")}} for l in open(a) if json.loads(l)["id"] in A]
    return [json.loads(l) for l in open(name)]
def main():
    out, names = Path(sys.argv[1]), sys.argv[2:]; done = {json.loads(l)["id"] for l in open(out)} if out.exists() else set(); rows = {}
    for n in names:
        for r in load(n):
            if r["id"] not in done: rows.setdefault(r["id"], r)
    rows = list(rows.values()); print(len(rows), "prompts,", sum(not LINE.search(x) for r in rows for x in r["texts"]), "cut answers of", sum(len(r["texts"]) for r in rows), flush=True)
    if not rows: return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    hub, revision = "Qwen/Qwen3.5-9B", "c202236235762e1c871ad0ccb60c8ee5ba337b9a"
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", seed=2026, max_model_len=8192, gpu_memory_utilization=0.90, enable_prefix_caching=True, quantization="fp8", limit_mm_per_prompt={"image": 0, "video": 0})
    tok = llm.get_tokenizer(); word = {tok.encode(f, add_special_tokens=False)[0]: w.lower() for w in ("A", "B", "both", "Both", "neither", "Neither") for f in (w, " " + w)}; enc = lambda s: tok.encode(s, add_special_tokens=False)
    def chat(r):
        ids = tok.apply_chat_template(r["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False); return list(ids["input_ids"]) if hasattr(ids, "keys") else list(ids)
    still = 0
    with open(out, "a") as f:
        for s in range(0, len(rows), 512):
            part = rows[s:s + 512]; ids = [chat(r) for r in part]; cut = [(i, j) for i, r in enumerate(part) for j, x in enumerate(r["texts"]) if not LINE.search(x)]
            res = llm.generate([TokensPrompt(prompt_token_ids=ids[i] + enc(part[i]["texts"][j])) for i, j in cut], SamplingParams(n=1, temperature=0.7, top_p=0.8, top_k=20, max_tokens=MORE), use_tqdm=False) if cut else []
            second = []
            for (i, j), o in zip(cut, res):
                x = part[i]["texts"][j] + o.outputs[0].text; part[i]["texts"][j] = x; hit = list(LINE.finditer(x)); still += not hit
                second.append(TokensPrompt(prompt_token_ids=(ids[i] + enc(x[:hit[-1].start(1)].rstrip() if hit else x.rstrip() + "\n\nCorrect:"))[-8100:]))
            tops = llm.generate(second, SamplingParams(temperature=0.0, max_tokens=1, logprobs=20), use_tqdm=False) if second else []
            for (i, j), o in zip(cut, tops):
                p = {"a": 0.0, "b": 0.0, "both": 0.0, "neither": 0.0}
                for t, info in o.outputs[0].logprobs[0].items():
                    if t in word: p[word[t]] += math.exp(info.logprob)
                part[i]["p"][j] = p
            for r in part: f.write(json.dumps({"id": r["id"], "texts": r["texts"], "p": r["p"]}) + "\n")
            f.flush(); print(f"{s + len(part)}/{len(rows)} prompts, {len(cut)} continued in this batch, {still} without a verdict line so far", flush=True)
if __name__ == "__main__": main()
