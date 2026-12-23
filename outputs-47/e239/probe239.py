"""E239: probability of every option letter right after "Answer:" in chat format, no reasoning (one forward pass per item; items of one task follow each other, so the common beginning is reused).
Usage: probe239.py IN.jsonl OUT.jsonl MODEL REVISION fp8|none [KIND,KIND,...]. Resumable. Written with Claude."""
import json, math, sys, time
from pathlib import Path


def main():
    source, target, hub, revision, quant = sys.argv[1:6]; kinds = sys.argv[6].split(",") if len(sys.argv) > 6 else None
    rows = [json.loads(line) for line in open(source)]; done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set(); rows = [r for r in rows if r["id"] not in done]
    if kinds: rows = sorted((r for r in rows if r["id"].split("|")[1] in kinds), key=lambda r: kinds.index(r["id"].split("|")[1]))
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}
    sp = SamplingParams(max_tokens=1, temperature=1.0, logprobs=30)
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization=None if quant == "none" else quant, gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=2026, max_model_len=8192, max_logprobs=30, **text_only)
    tok = llm.get_tokenizer(); t0 = time.time(); answer = tok.encode("Answer:", add_special_tokens=False); total = cached = 0
    with open(target, "a") as file:
        for s in range(0, len(rows), 256):
            chunk = rows[s:s + 256]; ids = []
            for r in chunk:
                x = tok.apply_chat_template(r["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False); ids.append((list(x["input_ids"]) if hasattr(x, "keys") else list(x)) + answer)
            outs = llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], sp, use_tqdm=False)
            for r, o in zip(chunk, outs):
                p = {}
                for x in o.outputs[0].logprobs[0].values():
                    c = (x.decoded_token or "").strip()
                    if c in tuple("ABCDEF"): p[c] = p.get(c, 0.0) + math.exp(x.logprob)
                file.write(json.dumps({"id": r["id"], "order": r["order"], "p": p}) + "\n"); total += len(o.prompt_token_ids); cached += o.num_cached_tokens or 0
            file.flush(); print(f"{s + len(chunk)}/{len(rows)}, {(time.time() - t0) / 60:.1f} min, {cached / total:.0%} of the prompt tokens reused", flush=True)


if __name__ == "__main__":
    main()
