"""V47 steps 4, 5 and 7: Qwen3-8B (revision b968826) via vLLM, FP8, thinking mode, two phases (REPRODUCE.md).
Input jsonl {id, messages, n}; output jsonl {id, texts, cut} (one answer per sample; cut = reasoning hit the budget).
LLM(dtype=bfloat16, quantization=fp8, gpu_memory_utilization=0.92, enable_prefix_caching=True, seed=2026);
max_model_len 6144+1024+2048 (--long: +4096 for steps 5/7). 64 prompts at a time:
  phase 1 reasoning, n per prompt, <= 6144 tokens, stops at </think>;
  phase 2 prompt + reasoning (+ the budget sentence if cut) + "\\n</think>\\n\\n", n=1, <= 1024 tokens.
T=0.6, top_p 0.95, top_k 20 in both phases. Runs in .venv-vllm. Resumable (done ids skipped).
Usage: python q47.py IN.jsonl OUT.jsonl [--long] [--part 0/2]"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, time
from pathlib import Path



def main():  # P65: guard for vLLM's spawn start method (Qwen3.5 starts its engine with spawn)
    ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--long", action="store_true"); ap.add_argument("--part", default="0/1")
    ap.add_argument("--limit", type=int, default=0); ap.add_argument("--think", type=int, default=6144)
    ap.add_argument("--seed", type=int, default=2026, help="V53: other seeds for extra step-7 checks")
    ap.add_argument("--model", default="qwen3", choices=["qwen3", "qwen3.5", "ornith"], help="P65: Qwen3.5-9B pilot")
    ap.add_argument("--no-prefix", action="store_true", help="P65: disable prefix caching (hybrid-attention fallback)")
    args = ap.parse_args()

    i, k = map(int, args.part.split("/"))
    rows = [json.loads(l) for l in open(args.inp)][i::k]
    rows = rows[: args.limit] if args.limit else rows
    done = {json.loads(l)["id"] for l in open(args.out)} if Path(args.out).exists() else set()
    rows = [r for r in rows if r["id"] not in done]
    print(f"q47 {args.inp} part {args.part}: {len(rows)} prompts to do ({len(done)} done)", flush=True)
    if not rows:
        return

    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt

    HUB, REV = {"qwen3": ("Qwen/Qwen3-8B", "b968826d9c46dd6066d109eabc6255188de91218"),
                "ornith": ("ornith-ai/Ornith-1.5-9B", "489cb97981b8654bcfcf30ce1f94ed1b62e07b53"),
                "qwen3.5": ("Qwen/Qwen3.5-9B", "c202236235762e1c871ad0ccb60c8ee5ba337b9a")}[args.model]
    extra = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if args.model != "qwen3" else {}  # text only
    llm = LLM(model=HUB, revision=REV, tokenizer_revision=REV, dtype="bfloat16", quantization="fp8",
              gpu_memory_utilization=0.92, enable_prefix_caching=not args.no_prefix, seed=args.seed,
              max_model_len=args.think + 1024 + (4096 if args.long else 2048), **extra)  # V49: --think 12288 for cut samples
    tok = llm.get_tokenizer()
    THINK_END = tok.convert_tokens_to_ids("</think>")
    BUDGET = tok.encode("\n\nConsidering the limited time, I have to give the solution based on the thinking directly now."
                        "\n</think>\n\n", add_special_tokens=False)
    CLOSE = tok.encode("\n</think>\n\n", add_special_tokens=False)
    KW = dict(temperature=0.6, top_p=0.95, top_k=20)

    t0 = time.time()
    with open(args.out, "a") as f:
        for s in range(0, len(rows), 64):
            chunk = rows[s:s + 64]
            ids = [tok.apply_chat_template(r["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=True)
                   for r in chunk]
            ids = [list(x["input_ids"]) if hasattr(x, "keys") else list(x) for x in ids]
            p1 = [SamplingParams(n=r.get("n", 1), max_tokens=args.think, stop_token_ids=[THINK_END], **KW) for r in chunk]
            o1 = llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], p1, use_tqdm=False)
            second, meta = [], []
            for j, o in enumerate(o1):
                for c in o.outputs:
                    cut = c.finish_reason == "length"
                    reason = list(c.token_ids)
                    if reason and reason[-1] == THINK_END:
                        reason = reason[:-1]
                    second.append(TokensPrompt(prompt_token_ids=ids[j] + reason + (BUDGET if cut else CLOSE)))
                    meta.append((j, cut, len(reason)))
            o2 = llm.generate(second, SamplingParams(n=1, max_tokens=1024, **KW), use_tqdm=False)
            out = {j: {"id": r["id"], "texts": [], "cut": [], "think_tokens": []} for j, r in enumerate(chunk)}
            for (j, cut, nt), o in zip(meta, o2):
                out[j]["texts"].append(o.outputs[0].text); out[j]["cut"].append(cut); out[j]["think_tokens"].append(nt)
            for j in range(len(chunk)):
                f.write(json.dumps(out[j]) + "\n")
            f.flush()
            print(f"{s + len(chunk)}/{len(rows)} prompts, {(time.time() - t0) / 60:.1f} min, "
                  f"cut {sum(m[1] for m in meta)}/{len(meta)}", flush=True)
    print(f"done in {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
