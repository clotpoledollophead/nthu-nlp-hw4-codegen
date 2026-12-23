"""E230: q84.py for any reasoning model (reasoning up to --think tokens, then the written answer; its own chat template and the sampling settings its makers recommend).
Written with Claude."""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, time
from pathlib import Path



def main():  # P65: guard for vLLM's spawn start method (Qwen3.5 starts its engine with spawn)
    ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--long", action="store_true"); ap.add_argument("--part", default="0/1")
    ap.add_argument("--limit", type=int, default=0); ap.add_argument("--think", type=int, default=6144)
    ap.add_argument("--seed", type=int, default=2026, help="V53: other seeds for extra step-7 checks")
    ap.add_argument("--hub", required=True); ap.add_argument("--rev", required=True); ap.add_argument("--quant", default="fp8"); ap.add_argument("--temp", type=float, default=0.6); ap.add_argument("--topp", type=float, default=0.95); ap.add_argument("--topk", type=int, default=-1)
    ap.add_argument("--extra", default="{}", help="more vLLM settings as JSON")
    ap.add_argument("--room", type=int, default=3072, help="tokens for the prompt and the written answer besides the reasoning")
    ap.add_argument("--no-prefix", action="store_true", help="P65: disable prefix caching (hybrid-attention fallback)")
    args = ap.parse_args()

    i, k = map(int, args.part.split("/"))
    rows = [json.loads(l) for l in open(args.inp)][i::k]
    rows = rows[: args.limit] if args.limit else rows
    done = {json.loads(l)["id"] for l in open(args.out)} if Path(args.out).exists() else set()
    rows = [r for r in rows if r["id"] not in done]
    print(f"reader230 {args.hub} {args.inp} part {args.part}: {len(rows)} prompts to do ({len(done)} done)", flush=True)
    if not rows:
        return

    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt

    extra = json.loads(args.extra)
    llm = LLM(model=args.hub, revision=args.rev, tokenizer_revision=args.rev, dtype="bfloat16", quantization=None if args.quant == "none" else args.quant,
              gpu_memory_utilization=0.92, enable_prefix_caching=not args.no_prefix, seed=args.seed,
              max_model_len=args.think + args.room, **extra)  # V49: --think 12288 for cut samples
    tok = llm.get_tokenizer()
    END = tok.encode("</think>", add_special_tokens=False); END = END if len(END) == 1 else []  # as text and, where it is one token, as a token
    BUDGET = tok.encode("\n\nConsidering the limited time, I have to give the solution based on the thinking directly now."
                        "\n</think>\n\n", add_special_tokens=False)
    CLOSE = tok.encode("\n</think>\n\n", add_special_tokens=False)
    KW = dict(temperature=args.temp, top_p=args.topp, top_k=args.topk)

    head = tok.decode(tok.apply_chat_template(rows[0]["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=True, return_dict=False)[-12:]); print("end of the prompt:", repr(head), "| </think> as tokens", END, flush=True)
    t0 = time.time()
    with open(args.out, "a") as f:
        for s in range(0, len(rows), 64):
            chunk = rows[s:s + 64]
            ids = [tok.apply_chat_template(r["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=True)
                   for r in chunk]
            ids = [list(x["input_ids"]) if hasattr(x, "keys") else list(x) for x in ids]
            p1 = [SamplingParams(n=r.get("n", 1), max_tokens=args.think, stop=["</think>"], stop_token_ids=END, **KW) for r in chunk]
            o1 = llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], p1, use_tqdm=False)
            second, meta = [], []
            for j, o in enumerate(o1):
                for c in o.outputs:
                    cut = c.finish_reason == "length"
                    reason = tok.encode(c.text.split("</think>")[0].rstrip(), add_special_tokens=False)
                    second.append(TokensPrompt(prompt_token_ids=ids[j] + reason + (BUDGET if cut else CLOSE)))
                    meta.append((j, cut, len(c.token_ids)))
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
