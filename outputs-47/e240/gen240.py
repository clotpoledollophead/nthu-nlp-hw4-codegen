"""E240: samples continuations of raw text (like e233/gen233.py, with the stop strings of the prompt form and long prompts). Usage: gen240.py KIND IN.jsonl OUT.jsonl MODEL REVISION fp8|none N TEMPERATURE
[SEED]. Written with Claude."""
import json, sys, time
from pathlib import Path

STOPS = {"P2": ["\ndef ", "\nimport ", "\nfrom ", "\n#"]}  # after a docstring only the indented body follows; vLLM allows four stop strings
OTHER = ["\n# Task:", "\nprint(", "\nassert ", "\nif __name__"]


def main():
    kind, source, target, hub, revision, quant, n, temp = sys.argv[1:9]; seed = int(sys.argv[9]) if len(sys.argv) > 9 else 2026
    rows = [json.loads(line) for line in open(source)]; done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set(); rows = [r for r in rows if r["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    sp = SamplingParams(n=int(n), temperature=float(temp), top_p=0.95, max_tokens=512, stop=STOPS.get(kind, OTHER))
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization=None if quant == "none" else quant, gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=seed, max_model_len=24576 if kind == "PM" else 8192, **text_only)
    tok = llm.get_tokenizer(); t0 = time.time(); start = [] if tok.bos_token_id is None else [tok.bos_token_id]
    with open(target, "a") as file:
        for s in range(0, len(rows), 64):
            chunk = rows[s:s + 64]; ids = [start + tok.encode(r["text"], add_special_tokens=False) for r in chunk]
            if kind == "PM": llm.generate([TokensPrompt(prompt_token_ids=ids[0])], SamplingParams(max_tokens=1), use_tqdm=False)  # fills the cache with the common beginning
            outs = llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], sp, use_tqdm=False)
            for r, o in zip(chunk, outs): file.write(json.dumps({"id": r["id"], "texts": [x.text for x in o.outputs], "cut": [x.finish_reason == "length" for x in o.outputs]}) + "\n")
            file.flush(); print(f"{s + len(chunk)}/{len(rows)}, {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
