"""E235: samples answers of a code model in chat format, without reasoning. Usage: gen235.py IN.jsonl OUT.jsonl MODEL REVISION|- fp8|none N TEMPERATURE. Written with Claude."""
import json, sys, time
from pathlib import Path


def main():
    source, target, hub, revision, quant, n, temp = sys.argv[1:]; revision = None if revision == "-" else revision
    rows = [json.loads(line) for line in open(source)]; done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set(); rows = [r for r in rows if r["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    sp = SamplingParams(n=int(n), temperature=float(temp), top_p=0.95, max_tokens=512)
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization=None if quant == "none" else quant, gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=2026, max_model_len=8192); t0 = time.time()
    with open(target, "a") as file:
        for s in range(0, len(rows), 64):
            chunk = rows[s:s + 64]; outs = llm.chat([r["messages"] for r in chunk], sp, use_tqdm=False)
            for r, o in zip(chunk, outs): file.write(json.dumps({"id": r["id"], "texts": [x.text for x in o.outputs], "cut": [x.finish_reason == "length" for x in o.outputs]}) + "\n")
            file.flush(); print(f"{s + len(chunk)}/{len(rows)}, {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
