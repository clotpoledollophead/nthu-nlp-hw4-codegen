"""E437: translates in_trans.jsonl with Qwen3.5-9B (no reasoning, temperature 0) -> zh.jsonl. Resumable. Generative AI usage: written with help from Claude."""
import json, os, time
def main():
    here = os.path.dirname(os.path.abspath(__file__)); target = f"{here}/zh.jsonl"; done = {json.loads(l)["id"] for l in open(target)} if os.path.exists(target) else set(); rows = [r for r in map(json.loads, open(f"{here}/in_trans.jsonl")) if r["id"] not in done]
    if not rows: return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    rev = "c202236235762e1c871ad0ccb60c8ee5ba337b9a"; llm = LLM(model="Qwen/Qwen3.5-9B", revision=rev, tokenizer_revision=rev, dtype="bfloat16", quantization="fp8", seed=2026, max_model_len=4096, gpu_memory_utilization=0.90, limit_mm_per_prompt={"image": 0, "video": 0})
    tok = llm.get_tokenizer(); ids = [tok.apply_chat_template(r["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False) for r in rows]; ids = [list(x["input_ids"]) if hasattr(x, "keys") else list(x) for x in ids]; t0 = time.time()
    out = llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], SamplingParams(temperature=0.0, max_tokens=400), use_tqdm=False)
    with open(target, "a") as f:
        for r, o in zip(rows, out): f.write(json.dumps({"id": r["id"], "text": o.outputs[0].text}, ensure_ascii=False) + "\n")
    print(len(rows), "translations,", round(time.time() - t0), "s")
if __name__ == "__main__": main()
