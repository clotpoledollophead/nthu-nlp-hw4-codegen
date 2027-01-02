"""Evidence for reading the four answers in which the three final files differ (490 534 22 819): shares of the results per source of programs, judge signals, and similar solved tasks (train/dev references; test tasks with an exact description). For comparing the files by hand only; no answer is changed by it.
Generative AI usage: written with help from Claude."""
import csv, json, os, re, sys
HH = os.path.dirname(os.path.abspath(__file__)); OH = os.path.dirname(HH); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OH}/v89nb"); csv.field_size_limit(10**9)
from score89 import V, signal
KH = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); CH = json.load(open(f"{OH}/v89nb/cache/comp_test_v101.json"))
FH = {f"7B {f} with 8 solved tasks": json.load(open(f"{OH}/e426/shares_{f}.json")) for f in ("header", "page", "middle")}; FH.update({f"{n} quick chat after 12 solved tasks": json.load(open(f"{OH}/e424/shares_quick_{m}.json")) for m, n in (("7b", "7B"), ("q35", "Qwen3.5-9B"), ("q3", "Qwen3-8B"))})
for t in ("MBPP/490", "MBPP/534", "MBPP/22", "MBPP/819"):
    print("=" * 30, t)
    for k, c in CH.items():
        if k.split("|")[0] == t: print(f"  rival {k[5:]}: judge {signal(c, 'J')}, 7B programs {signal(c, 'P')}, slower look {signal(c, 'T')}, reverse {c.get('reverse')}, sources {c['by']} | {str(c['new'])[:150]}")
    for n, S in FH.items():
        d = S.get(f"test|{t}")
        if d: print(f"  {n}:", " | ".join(f"{x:.2f} {r[:75]}" for r, x in sorted(d.items(), key=lambda y: -y[1])[:4]))
