"""E229: single forward passes, no reasoning. let items: probability of every option letter right after "Answer:"; rev items: log-probability of the description after a program.
Usage: probe229.py IN.jsonl OUT.jsonl MODEL REVISION fp8|none. Resumable. Written with Claude."""
import json, sys, time
from pathlib import Path


def main():
    source, target, hub, revision, quant = sys.argv[1:]
    rows = [json.loads(line) for line in open(source)]; done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set(); rows = [r for r in rows if r["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization=None if quant == "none" else quant, gpu_memory_utilization=0.78, max_num_batched_tokens=2048,  # room for the logits of all prompt tokens
             
              enable_prefix_caching=True, seed=2026, max_model_len=8192, max_logprobs=30, **text_only)
    tok = llm.get_tokenizer(); t0 = time.time(); answer = tok.encode("Answer:", add_special_tokens=False)
    with open(target, "a") as file:
        for kind, params in (("let", SamplingParams(max_tokens=1, temperature=1.0, logprobs=30)), ("rev", SamplingParams(max_tokens=1, temperature=1.0, prompt_logprobs=1))):
            part = [r for r in rows if r["id"].startswith(kind)]
            for s in range(0, len(part), 256):
                chunk = part[s:s + 256]; ids = []
                for r in chunk:
                    if kind == "let":
                        x = tok.apply_chat_template(r["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False); ids.append((list(x["input_ids"]) if hasattr(x, "keys") else list(x)) + answer)
                    else:
                        head = tok.encode(r["prefix"], add_special_tokens=False); r["start"] = len(head); ids.append(head + tok.encode(r["target"], add_special_tokens=False))
                outs = llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], params, use_tqdm=False)
                for r, x, o in zip(chunk, ids, outs):
                    if kind == "let":
                        p = {}
                        for lp in o.outputs[0].logprobs[0].values():
                            c = (lp.decoded_token or "").strip()
                            if c in list("ABCDEF"): p[c] = p.get(c, 0.0) + 2.718281828459045 ** lp.logprob
                        file.write(json.dumps({"id": r["id"], "p": p}) + "\n")
                    else:
                        file.write(json.dumps({"id": r["id"], "lp": sum(o.prompt_logprobs[i][x[i]].logprob for i in range(r["start"], len(x))), "n": len(x) - r["start"]}) + "\n")
                file.flush(); print(f"{kind} {s + len(chunk)}/{len(part)}, {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
