"""V73+: vLLM runner for the many-shot prompts of ms73.py (or any {id, pre, tail} / {id, messages} rows).
  --mode think   : like q47.py: reasoning up to --think tokens (stop at </think>, budget sentence if cut), then the answer
                   (<= 1024 tokens); T=0.6, top_p 0.95, top_k 20
  --mode raw     : no chat format: the model continues pre + tail as plain text up to the closing ``` (ms73raw.py)
  --mode nothink : the answer directly (<= --max tokens), T=0.8, top_p 0.95 (as the 7B in step 2)
Models: 7b = Qwen2.5-Coder-7B-Instruct (bf16), qwen3 = Qwen3-8B (FP8), qwen3.5 = Qwen3.5-9B (FP8). Resumable; writes
{id, texts, cut, think_tokens} per prompt. --until HH:MM: do not start another chunk after that time.
Usage: python q73.py IN.jsonl OUT.jsonl --model M --mode think|nothink --n N [--pre PRE.json] [--ids FILE] [--ctx 28672]"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, time
from datetime import datetime, timedelta
from pathlib import Path

MODELS = {"7b": ("Qwen/Qwen2.5-Coder-7B-Instruct", None, None),
          "qwen3": ("Qwen/Qwen3-8B", "b968826d9c46dd6066d109eabc6255188de91218", "fp8"),
          "qwen3.5": ("Qwen/Qwen3.5-9B", "c202236235762e1c871ad0ccb60c8ee5ba337b9a", "fp8")}
SYSTEM_7B = ("Return only concise Python source. Define the requested function with its exact name. Include any "
             "required standard-library imports. Follow all rules and edge cases. Do not include a docstring, test or "
             "explanation.")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--model", choices=list(MODELS), required=True); ap.add_argument("--mode", choices=["think", "nothink", "raw"], required=True)
    ap.add_argument("--n", type=int, required=True); ap.add_argument("--pre"); ap.add_argument("--ids")
    ap.add_argument("--think", type=int, default=6144); ap.add_argument("--max", type=int, default=1024)
    ap.add_argument("--ctx", type=int, default=0); ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--chunk", type=int, default=64); ap.add_argument("--until"); ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.inp)]
    if a.ids:
        keep = set(Path(a.ids).read_text().split()); rows = [r for r in rows if r["id"] in keep]
    rows = rows[: a.limit] if a.limit else rows
    pre = json.loads(Path(a.pre).read_text()) if a.pre else {}
    done = {json.loads(l)["id"] for l in open(a.out)} if Path(a.out).exists() else set()
    rows = [r for r in rows if r["id"] not in done]
    end = None
    if a.until:
        h, m = map(int, a.until.split(":")); now = datetime.now(); end = now.replace(hour=h, minute=m, second=0)
        end += timedelta(days=1) if end < now - timedelta(hours=12) else timedelta(0)
    print(f"q73 {a.inp} {a.model} {a.mode} n={a.n}: {len(rows)} prompts to do ({len(done)} done)", flush=True)
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    hub, rev, quant = MODELS[a.model]
    extra = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if a.model == "qwen3.5" else {}
    if quant:
        extra["quantization"] = quant
    llm = LLM(model=hub, revision=rev, tokenizer_revision=rev, dtype="bfloat16", gpu_memory_utilization=0.92,
              enable_prefix_caching=True, seed=a.seed, max_model_len=a.ctx or (a.think + 3072 if a.mode == "think" else 4096), **extra)
    tok = llm.get_tokenizer()

    def ids(r):
        if a.mode == "raw":
            return tok.encode(pre[r["pre"]] + r["tail"], add_special_tokens=False)
        msgs = r.get("messages") or [{"role": "user", "content": pre[r["pre"]] + r["tail"]}]
        if a.model == "7b" and msgs[0]["role"] != "system":
            msgs = [{"role": "system", "content": SYSTEM_7B}] + msgs
        kw = {} if a.model == "7b" else {"enable_thinking": a.mode == "think"}
        x = tok.apply_chat_template(msgs, tokenize=True, add_generation_prompt=True, **kw)
        return list(x["input_ids"]) if hasattr(x, "keys") else list(x)

    t0, KW = time.time(), dict(temperature=0.6, top_p=0.95, top_k=20)
    if a.mode == "think":
        END = tok.convert_tokens_to_ids("</think>")
        BUDGET = tok.encode("\n\nConsidering the limited time, I have to give the solution based on the thinking directly now."
                            "\n</think>\n\n", add_special_tokens=False)
        CLOSE = tok.encode("\n</think>\n\n", add_special_tokens=False)
    with open(a.out, "a") as f:
        for s in range(0, len(rows), a.chunk):
            if end and datetime.now() >= end:
                print(f"stopped at {a.until}: {len(rows) - s} prompts not done", flush=True); break
            chunk = rows[s:s + a.chunk]; P = [ids(r) for r in chunk]
            if a.mode in ("nothink", "raw"):
                SP = {"stop": ["\n```", "\n## Exercise"]} if a.mode == "raw" else {}
                o = llm.generate([TokensPrompt(prompt_token_ids=p) for p in P], SamplingParams(n=a.n, max_tokens=a.max, temperature=0.8, top_p=0.95, **SP), use_tqdm=False)
                for r, x in zip(chunk, o):
                    f.write(json.dumps({"id": r["id"], "texts": [c.text for c in x.outputs], "cut": [c.finish_reason == "length" for c in x.outputs]}) + "\n")
                ncut = sum(c.finish_reason == "length" for x in o for c in x.outputs); tot = a.n * len(chunk)
            else:
                o1 = llm.generate([TokensPrompt(prompt_token_ids=p) for p in P], SamplingParams(n=a.n, max_tokens=a.think, stop_token_ids=[END], **KW), use_tqdm=False)
                second, meta = [], []
                for j, o in enumerate(o1):
                    for c in o.outputs:
                        cut, reason = c.finish_reason == "length", list(c.token_ids)
                        reason = reason[:-1] if reason and reason[-1] == END else reason
                        second.append(TokensPrompt(prompt_token_ids=P[j] + reason + (BUDGET if cut else CLOSE))); meta.append((j, cut, len(reason)))
                o2 = llm.generate(second, SamplingParams(n=1, max_tokens=a.max, **KW), use_tqdm=False)
                out = {j: {"id": r["id"], "texts": [], "cut": [], "think_tokens": []} for j, r in enumerate(chunk)}
                for (j, cut, nt), o in zip(meta, o2):
                    out[j]["texts"].append(o.outputs[0].text); out[j]["cut"].append(cut); out[j]["think_tokens"].append(nt)
                for j in range(len(chunk)):
                    f.write(json.dumps(out[j]) + "\n")
                ncut, tot = sum(m[1] for m in meta), len(meta)
            f.flush(); print(f"{s + len(chunk)}/{len(rows)} prompts, {(time.time() - t0) / 60:.1f} min, prompt {max(map(len, P))} tokens, cut {ncut}/{tot}", flush=True)
    print(f"done in {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
