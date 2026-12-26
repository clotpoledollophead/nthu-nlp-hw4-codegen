"""Stand-in for vLLM: gives the recorded model answers back through the notebook's own worker scripts, so the from-scratch path of the notebook can be run without a GPU.
Every other part is real: prompts, tokenizers, worker files, sandbox, votes. Written with Claude."""
import json, math, os, sys
from pathlib import Path
from types import SimpleNamespace as NS
SAVED = Path(os.environ["REPLAY_DIR"])


class SamplingParams:
    def __init__(self, **k):
        self.__dict__.update({"n": 1, "max_tokens": 16, "logprobs": None, "prompt_logprobs": None, "stop_token_ids": None}); self.__dict__.update(k)


class LLM:
    def __init__(self, model=None, revision=None, max_model_len=0, **k):
        from transformers import AutoTokenizer
        self.t = AutoTokenizer.from_pretrained(model, revision=revision); a = sys.argv; self.limit = max_model_len
        self.think = Path(a[0]).name == "qwen_worker.py"; source, target = Path(a[1]), Path(a[2]); self.kind = "think" if self.think else a[3]
        rows = [json.loads(line) for line in open(source)]
        if self.think: rows = rows[int(a[3])::int(a[4])]
        done = {json.loads(line)["id"] for line in open(target)} if target.exists() else set()
        self.rows = [row for row in rows if row["id"] not in done]; self.at = 0; self.chunk = None
        name = source.name[:-len("_in.jsonl")]
        self.saved = {r["id"]: r for r in map(json.loads, open(SAVED / f"{name}_out.jsonl"))}
        missing = [row["id"] for row in self.rows if row["id"] not in self.saved]
        print("STAND-IN", name, self.kind, model, str(revision)[:7], len(self.rows), "prompts;", len(missing), "without a recorded answer", missing[:5], flush=True)
        assert not missing

    def get_tokenizer(self): return self.t

    def first(self, word): return self.t.encode(" " + word, add_special_tokens=False)[0]

    def table(self, p): return NS(outputs=[NS(text="", logprobs=[{self.first(w): NS(logprob=math.log(v)) for w, v in p.items() if v > 0}])])

    def words(self, p): return {{"a": "A", "b": "B"}.get(k, k): v for k, v in p.items()}

    def generate(self, prompts, sampling, use_tqdm=True):
        longest = max(len(p["prompt_token_ids"]) for p in prompts); assert longest < self.limit, (longest, self.limit)
        if self.chunk is not None:  # second call for the same prompts
            chunk, self.chunk = self.chunk, None
            if self.think: flat = [NS(outputs=[NS(text=t)]) for row in chunk for t in self.saved[row["id"]]["texts"]]
            else: flat = [self.table(self.words(p)) for row in chunk for p in self.saved[row["id"]]["p"]]
            assert len(flat) == len(prompts), (len(flat), len(prompts)); return flat
        chunk = self.rows[self.at:self.at + len(prompts)]; self.at += len(prompts); assert len(chunk) == len(prompts); out = []
        for i, (row, prompt) in enumerate(zip(chunk, prompts)):
            rec, s = self.saved[row["id"]], sampling[i] if isinstance(sampling, list) else sampling
            if self.kind == "reverse":
                b = len(self.t.encode(row["target"], add_special_tokens=False)); ids = prompt["prompt_token_ids"]
                out.append(NS(prompt_logprobs=[None] + [{x: NS(logprob=rec["ll"] / b)} for x in ids[1:]]))
            elif self.kind == "choices": out.append(self.table(self.words(rec["p"])))
            elif self.think:
                assert s.n == len(rec["texts"]) == len(rec["cut"]), (row["id"], s.n, len(rec["texts"]))
                out.append(NS(outputs=[NS(token_ids=[1] if cut else [1, s.stop_token_ids[0]], finish_reason="length" if cut else "stop") for cut in rec["cut"]]))
            else:
                assert s.n == len(rec["texts"]), (row["id"], s.n, len(rec["texts"])); out.append(NS(outputs=[NS(text=t) for t in rec["texts"]]))
        if self.think or self.kind.endswith("verdicts"): self.chunk = chunk
        return out
