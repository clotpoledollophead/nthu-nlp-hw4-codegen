"""E241 (copy of e231/probe231.py that adds the start token of the model): probability of every option letter for raw-text items with many examples (one forward pass each; the common beginning is computed once and reused).
Usage: probe241.py IN.jsonl OUT.jsonl MODEL REVISION fp8|none [MAX_LENGTH]. Resumable. Written with Claude."""
import json, math, sys, time
from pathlib import Path


def main():
    source, target, hub, revision, quant = sys.argv[1:6]; longest = int(sys.argv[6]) if len(sys.argv) > 6 else 24576
    rows = [json.loads(line) for line in open(source)]; done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set(); rows = [r for r in rows if r["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization=None if quant == "none" else quant, gpu_memory_utilization=0.90,
              enable_prefix_caching=True, seed=2026, max_model_len=longest, max_logprobs=30, **text_only)
    tok = llm.get_tokenizer(); start = [] if tok.bos_token_id is None else [tok.bos_token_id]; t0 = time.time(); total = cached = 0
    with open(target, "a") as file:
        for s in range(0, len(rows), 128):
            chunk = rows[s:s + 128]; ids = [start + tok.encode(r["text"], add_special_tokens=False) for r in chunk]
            if s == 0: llm.generate([TokensPrompt(prompt_token_ids=ids[0])], SamplingParams(max_tokens=1), use_tqdm=False)  # fills the cache with the common beginning
            outs = llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], SamplingParams(max_tokens=1, temperature=1.0, logprobs=30), use_tqdm=False)
            for r, o in zip(chunk, outs):
                p = {}
                for x in o.outputs[0].logprobs[0].values():
                    c = (x.decoded_token or "").strip()
                    if c in tuple("ABCDEF"): p[c] = p.get(c, 0.0) + math.exp(x.logprob)
                file.write(json.dumps({"id": r["id"], "order": r["order"], "p": p}) + "\n"); total += len(o.prompt_token_ids); cached += o.num_cached_tokens or 0
            file.flush(); print(f"{s + len(chunk)}/{len(rows)}, {(time.time() - t0) / 60:.1f} min, {cached / total:.0%} of the prompt tokens reused", flush=True)


if __name__ == "__main__":
    main()
