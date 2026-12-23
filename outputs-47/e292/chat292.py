"""E292b: the phrase-by-phrase prompt of E292 answered by Qwen2.5-Coder-7B-Instruct, 40 answers per task without hidden reasoning (temperature 0.8, top-p 0.95 as in step 1). Only a source of new results, no votes.
Usage: chat292.py IN.jsonl OUT.jsonl. Resumable. Written with Claude."""
import json, sys, time
from pathlib import Path


def main():
    source, target = sys.argv[1:3]; done = {json.loads(l)["id"] for l in open(target)} if Path(target).exists() else set(); rows = [r for r in map(json.loads, open(source)) if r["id"] not in done]
    if not rows: return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    llm = LLM(model="Qwen/Qwen2.5-Coder-7B-Instruct", revision="c03e6d358207e414f1eca0bb1891e29f1db0e242", tokenizer_revision="c03e6d358207e414f1eca0bb1891e29f1db0e242", dtype="bfloat16", seed=2026, max_model_len=8192, gpu_memory_utilization=0.90, enable_prefix_caching=True)
    tok = llm.get_tokenizer(); t0 = time.time()
    with open(target, "a") as file:
        for s in range(0, len(rows), 64):
            chunk = rows[s:s + 64]; ids = [tok.apply_chat_template(r["messages"], tokenize=True, add_generation_prompt=True) for r in chunk]; ids = [list(x["input_ids"]) if hasattr(x, "keys") else list(x) for x in ids]
            out = llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], SamplingParams(n=40, temperature=0.8, top_p=0.95, max_tokens=1000), use_tqdm=False)
            for r, o in zip(chunk, out): file.write(json.dumps({"id": r["id"], "texts": [x.text for x in o.outputs]}) + "\n")
            file.flush(); print(f"{s + len(chunk)}/{len(rows)}, {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
