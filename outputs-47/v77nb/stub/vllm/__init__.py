"""A stand-in for vLLM used only by smoke77.py: real tokenizers, made-up answers. Generative AI usage: written with Claude."""
import re, types
class SamplingParams:
    def __init__(self, n=1, max_tokens=None, stop_token_ids=None, **kw):
        self.n, self.max_tokens, self.stop, self.kw = n, max_tokens, stop_token_ids, kw; assert set(kw) == {"temperature", "top_p", "top_k"}, kw
class LLM:
    def __init__(self, model, revision, tokenizer_revision, max_model_len, **kw):
        from transformers import AutoTokenizer
        assert ("limit_mm_per_prompt" in kw) == ("Qwen3.5" in model), kw
        self.tok, self.limit = AutoTokenizer.from_pretrained(model, revision=revision), max_model_len; print("stub", model, revision, max_model_len, kw)
    def get_tokenizer(self): return self.tok
    def generate(self, prompts, params, use_tqdm=False):
        params = params if isinstance(params, list) else [params] * len(prompts); results = []
        for p, s in zip(prompts, params):
            ids = p["prompt_token_ids"]; text = self.tok.decode(ids); assert len(ids) < self.limit, len(ids)
            name = re.findall(r"Python function `(\w+)`", text)[-1]; outs = []
            for k in range(s.n):
                if s.stop:  # reasoning: the first sample is cut off, the others end with </think>
                    end = s.stop[0]; new = self.tok.encode("Let me think.", add_special_tokens=False) + ([] if k == 0 else [end])
                    outs.append(types.SimpleNamespace(token_ids=new, text="", finish_reason="length" if k == 0 else "stop"))
                else:
                    assert "</think>" in text.rsplit("<think>", 1)[-1], text[-300:]
                    outs.append(types.SimpleNamespace(token_ids=[], text=f"Here it is.\n```python\ndef {name}(*args):\n    return len(args)\n```", finish_reason="stop"))
            results.append(types.SimpleNamespace(outputs=outs))
        return results
