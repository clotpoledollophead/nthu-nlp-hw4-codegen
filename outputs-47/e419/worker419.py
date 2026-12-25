"""E419 (same as E418, longer prompts): reads the probability of the first answer token ("kept" or "rewritten") for every prompt. Usage: worker419.py HUB REVISION LENGTH IN OUT [IN OUT ...].
Generative AI usage: written with help from Claude."""
import json, math, sys
def main():
    hub, revision, length, *files = sys.argv[1:]
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    size = dict(max_model_len=int(length), gpu_memory_utilization=0.90, enable_prefix_caching=True, quantization="fp8")
    if "Qwen3.5" in hub: size["limit_mm_per_prompt"] = {"image": 0, "video": 0}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", seed=2026, **size); tok = llm.get_tokenizer()
    first = {}
    for word in ("kept", "rewritten"):
        for form in (word, " " + word, word.capitalize(), " " + word.capitalize()): first[tok.encode(form, add_special_tokens=False)[0]] = word
    def chat(row):
        ids = tok.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False)
        return list(ids["input_ids"]) if hasattr(ids, "keys") else list(ids)
    for source, target in zip(files[::2], files[1::2]):
        rows = [json.loads(l) for l in open(source)]; prompts = [chat(r) for r in rows]; print(source, len(rows), "prompts, longest", max(map(len, prompts)), flush=True)
        results = llm.generate([TokensPrompt(prompt_token_ids=p) for p in prompts], SamplingParams(temperature=0.0, max_tokens=1, logprobs=20), use_tqdm=False)
        with open(target, "w") as f:
            for r, x in zip(rows, results):
                p = {"kept": 0.0, "rewritten": 0.0}
                for token, info in x.outputs[0].logprobs[0].items():
                    if token in first: p[first[token]] += math.exp(info.logprob)
                f.write(json.dumps({"id": r["id"], "p": p}) + "\n")
if __name__ == "__main__": main()
