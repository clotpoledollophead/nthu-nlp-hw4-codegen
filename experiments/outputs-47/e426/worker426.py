"""E426: 40 continuations per prompt with the prompt's own stop texts (same settings as the plain completions of step 9: temperature 0.8, top-p 0.95, at most 512 new tokens). Usage: worker426.py HUB REVISION N IN OUT [IN OUT ...]. Generative AI usage: written with help from Claude."""
import json, os, sys
def main():
    hub, revision, n, *files = sys.argv[1:]
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    size = dict(max_model_len=16384, gpu_memory_utilization=0.90, enable_prefix_caching=True)
    if "Coder" not in hub: size["quantization"] = "fp8"
    if "Qwen3.5" in hub: size["limit_mm_per_prompt"] = {"image": 0, "video": 0}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", seed=2026, **size); tok = llm.get_tokenizer()
    for source, target in zip(files[::2], files[1::2]):
        done = {json.loads(l)["id"] for l in open(target)} if os.path.exists(target) else set(); rows = [r for r in map(json.loads, open(source)) if r["id"] not in done]; print(source, len(rows), "prompts", flush=True)
        with open(target, "a") as f:
            for i in range(0, len(rows), 64):
                chunk = rows[i:i + 64]; prompts = [TokensPrompt(prompt_token_ids=tok.encode(r["prefix"], add_special_tokens=False)) for r in chunk]
                out = llm.generate(prompts, [SamplingParams(n=int(n), temperature=0.8, top_p=0.95, max_tokens=512, stop=r["stop"]) for r in chunk], use_tqdm=False)
                for r, x in zip(chunk, out): f.write(json.dumps({"id": r["id"], "texts": [y.text for y in x.outputs]}) + "\n")
                f.flush()
if __name__ == "__main__": main()
