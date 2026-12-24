"""E334: variant of the notebook source in which the judge may finish: comparison answers may have 2,400 instead of 900 tokens. Reason: 61-69% of the answers were cut before their verdict line, and cut answers are right less often (77-89% against 93-98%). For the saved answers
e334/finish334.py lets the cut ones go on for up to 1,500 more tokens with the same sampling; all of them had stopped at the limit (none ended by itself without a verdict), so the texts are drawn from the same distribution as with the longer limit. Usage: var34.py SOURCE OUT. Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text(); a = '"verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=900)'; assert s.count(a) == 1, s.count(a)
s = s.replace(a, a.replace("900", "2400")); (H / sys.argv[2]).write_text(s); print(len(s), "characters")
