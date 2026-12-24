"""E370: samples continuations of raw text like e240/gen240.py, with a longer limit for the pages with two solutions. Usage: gen370.py IN.jsonl OUT.jsonl MODEL REVISION N TEMPERATURE MAX_TOKENS STOP[|STOP...]. Written with Claude."""
import json, sys, time
from pathlib import Path


def main():
    source, target, hub, revision, n, temp, limit, stops = sys.argv[1:9]
    rows = [json.loads(line) for line in open(source)]; done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set(); rows = [r for r in rows if r["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    sp = SamplingParams(n=int(n), temperature=float(temp), top_p=0.95, max_tokens=int(limit), stop=[s.encode().decode("unicode_escape") for s in stops.split("|")])
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization=None, gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=2026, max_model_len=8192)
    tok = llm.get_tokenizer(); t0 = time.time(); start = [] if tok.bos_token_id is None else [tok.bos_token_id]
    with open(target, "a") as file:
        for s in range(0, len(rows), 64):
            chunk = rows[s:s + 64]; outs = llm.generate([TokensPrompt(prompt_token_ids=start + tok.encode(r["text"], add_special_tokens=False)) for r in chunk], sp, use_tqdm=False)
            for r, o in zip(chunk, outs): file.write(json.dumps({"id": r["id"], "texts": [x.text for x in o.outputs], "cut": [x.finish_reason == "length" for x in o.outputs]}) + "\n")
            file.flush(); print(f"{s + len(chunk)}/{len(rows)}, {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
