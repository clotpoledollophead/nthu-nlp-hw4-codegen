"""E336: the verdict of the comparison (step 9) at earlier points of the same answer. Every saved answer is cut after 0, 100, 250 and 500 tokens, "Correct:" is added, and the probabilities of A, B, both and neither are read there (the notebook reads them
after at most 900 tokens). Nothing new is generated. Usage: stop336.py OUT.jsonl DUMP.jsonl [DUMP.jsonl ...] (dumps of collect89.py with DUMP=with_rules,without_rules). Record: {"id": hash of the prompt, "n": number of the answer, "k": tokens, "p": {...}}. Written with Claude."""
import json, math, sys
from pathlib import Path
HUB, REV, STOPS = "Qwen/Qwen3.5-9B", "c202236235762e1c871ad0ccb60c8ee5ba337b9a", (0, 100, 250, 500)


def main():
    out, rows = Path(sys.argv[1]), {}
    for path in sys.argv[2:]:
        for r in map(json.loads, open(path)): rows.setdefault(r["id"], r)
    done = {(r["id"], r["n"], r["k"]) for r in map(json.loads, open(out))} if out.exists() else set()
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    llm = LLM(model=HUB, revision=REV, tokenizer_revision=REV, dtype="bfloat16", quantization="fp8", seed=2026, max_model_len=8192, gpu_memory_utilization=0.90, enable_prefix_caching=True, limit_mm_per_prompt={"image": 0, "video": 0}); tok = llm.get_tokenizer()
    names = {tok.encode(form, add_special_tokens=False)[0]: word.lower() for word in ("A", "B", "both", "Both", "neither", "Neither") for form in (word, " " + word)}
    enc = lambda text: tok.encode(text, add_special_tokens=False)
    def chat(messages):
        ids = tok.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, enable_thinking=False); return list(ids["input_ids"]) if hasattr(ids, "keys") else list(ids)
    rows = sorted(rows.values(), key=lambda r: r["messages"][0]["content"][:200])
    with open(out, "a") as f:
        for i in range(0, len(rows), 256):
            jobs = []
            for r in rows[i:i + 256]:
                start = chat(r["messages"])
                for k in STOPS:
                    for n, text in enumerate(r["texts"][:1 if k == 0 else None]):
                        if (r["id"], n, k) in done: continue
                        part = tok.decode(enc(text)[:k]).rstrip() if k else ""  # an answer that ended earlier with its own verdict keeps its text up to the verdict line
                        if "\nCorrect:" in part: part = part[:part.rindex("\nCorrect:")].rstrip()
                        jobs.append(((r["id"], n, k), start + enc(part + "\n\nCorrect:" if part else "Correct:")))
            if not jobs: continue
            res = llm.generate([TokensPrompt(prompt_token_ids=x[-8100:]) for _, x in jobs], SamplingParams(temperature=0.0, max_tokens=1, logprobs=20), use_tqdm=False)
            for ((a, n, k), _), o in zip(jobs, res):
                p = {"a": 0.0, "b": 0.0, "both": 0.0, "neither": 0.0}
                for token, info in o.outputs[0].logprobs[0].items():
                    if token in names: p[names[token]] += math.exp(info.logprob)
                f.write(json.dumps({"id": a, "n": n, "k": k, "p": p}) + "\n")
            f.flush(); print(f"{min(i + 256, len(rows))}/{len(rows)}", flush=True)


if __name__ == "__main__":
    main()
