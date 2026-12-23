"""E233: samples continuations of raw text. Usage: gen233.py IN.jsonl OUT.jsonl MODEL REVISION fp8|none N TEMPERATURE. Written with Claude."""
import json, sys, time
from pathlib import Path

STOP = ["\n# Task:", "\nprint(", "\nassert ", "\nif __name__"]  # vLLM allows four; eval233.py cuts the rarer ones


def main():
    source, target, hub, revision, quant, n, temp = sys.argv[1:]
    rows = [json.loads(line) for line in open(source)]; done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set(); rows = [r for r in rows if r["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    SamplingParams(n=int(n), temperature=float(temp), top_p=0.95, max_tokens=512, stop=STOP)  # fails here, before the model is loaded, if a setting is not allowed
    from vllm.inputs import TokensPrompt
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization=None if quant == "none" else quant, gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=2026, max_model_len=8192, **text_only)
    tok = llm.get_tokenizer(); t0 = time.time(); sp = SamplingParams(n=int(n), temperature=float(temp), top_p=0.95, max_tokens=512, stop=STOP)
    with open(target, "a") as file:
        for s in range(0, len(rows), 64):
            chunk = rows[s:s + 64]; outs = llm.generate([TokensPrompt(prompt_token_ids=([] if tok.bos_token_id is None else [tok.bos_token_id]) + tok.encode(r["text"], add_special_tokens=False)) for r in chunk], sp, use_tqdm=False)
            for r, o in zip(chunk, outs): file.write(json.dumps({"id": r["id"], "texts": [x.text for x in o.outputs], "cut": [x.finish_reason == "length" for x in o.outputs]}) + "\n")
            file.flush(); print(f"{s + len(chunk)}/{len(rows)}, {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
