"""E389: samples the plain completions of Coder-7B for all settings with one engine. Usage: gen389.py MODEL REVISION SETTING=IN.jsonl:TEMPERATURE [...] -> raw_SETTING.jsonl. Same sampling as the notebook's step 8 (40 samples, top-p 0.95, 512 tokens, same stop strings). Written with Claude."""
import json, sys, time
from pathlib import Path

STOP = ["\n# Task:", "\nprint(", "\nassert ", "\nif __name__"]
HERE = Path(__file__).resolve().parent


def main():
    hub, revision = sys.argv[1:3]; todo = []
    for a in sys.argv[3:]:
        name, rest = a.split("="); source, temp = rest.split(":"); target = HERE / f"raw_{name}.jsonl"
        done = {json.loads(l)["id"] for l in open(target)} if target.exists() else set(); rows = [r for r in map(json.loads, open(HERE / source)) if r["id"] not in done]
        if rows: todo.append((name, target, float(temp), rows))
    if not todo: return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    make = lambda temp: SamplingParams(n=40, temperature=temp, top_p=0.95, max_tokens=512, stop=STOP); [make(x[2]) for x in todo]
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization=None, gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=2026, max_model_len=8192)
    tok = llm.get_tokenizer(); start = [] if tok.bos_token_id is None else [tok.bos_token_id]
    for name, target, temp, rows in todo:
        t0 = time.time()
        with open(target, "a") as file:
            for s in range(0, len(rows), 64):
                chunk = rows[s:s + 64]; outs = llm.generate([TokensPrompt(prompt_token_ids=start + tok.encode(r["text"], add_special_tokens=False)) for r in chunk], make(temp), use_tqdm=False)
                for r, o in zip(chunk, outs): file.write(json.dumps({"id": r["id"], "texts": [x.text for x in o.outputs], "cut": [x.finish_reason == "length" for x in o.outputs]}) + "\n")
                file.flush(); print(f"{name}: {s + len(chunk)}/{len(rows)}, {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
