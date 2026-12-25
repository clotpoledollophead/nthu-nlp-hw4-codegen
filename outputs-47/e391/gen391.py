"""E391: one plain completion of Coder-7B for each prompt (40 prompts with different examples per task). Usage: gen391.py MODEL REVISION NAME[:TEMPERATURE] [...] -> raw_NAME.jsonl from in_NAME.jsonl.
Same sampling as the notebook's step 8 (temperature 0.8 if none is given, top-p 0.95, 512 tokens, same stop strings). Written with Claude."""
import json, sys, time
from pathlib import Path

STOP = ["\n# Task:", "\nprint(", "\nassert ", "\nif __name__"]
HERE = Path(__file__).resolve().parent


def main():
    hub, revision = sys.argv[1:3]; todo = []
    for a in sys.argv[3:]:
        name, _, temp = a.partition(":"); label = name + (f"_t{temp.replace('.', '')}" if temp else ""); target = HERE / f"raw_{label}.jsonl"
        done = {json.loads(l)["id"] for l in open(target)} if target.exists() else set(); rows = [r for r in map(json.loads, open(HERE / f"in_{name}.jsonl")) if r["id"] not in done]
        if rows: todo.append((label, target, float(temp or 0.8), rows))
    if not todo: return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    make = lambda temp: SamplingParams(n=1, temperature=temp, top_p=0.95, max_tokens=512, stop=STOP); [make(x[2]) for x in todo]
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization=None, gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=2026, max_model_len=8192)
    tok = llm.get_tokenizer(); start = [] if tok.bos_token_id is None else [tok.bos_token_id]
    for label, target, temp, rows in todo:
        t0 = time.time()
        with open(target, "a") as file:
            for s in range(0, len(rows), 32):
                chunk = rows[s:s + 32]; outs = iter(llm.generate([TokensPrompt(prompt_token_ids=start + tok.encode(p, add_special_tokens=False)) for r in chunk for p in r["prompts"]], make(temp), use_tqdm=False))
                for r in chunk: X = [next(outs).outputs[0] for _ in r["prompts"]]; file.write(json.dumps({"id": r["id"], "texts": [x.text for x in X], "cut": [x.finish_reason == "length" for x in X]}) + "\n")
                file.flush(); print(f"{label}: {s + len(chunk)}/{len(rows)}, {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
