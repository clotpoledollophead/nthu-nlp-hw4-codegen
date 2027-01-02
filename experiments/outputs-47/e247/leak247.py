"""E247: does the 7B's wording score depend on near-duplicates among the descriptions (the lists it reads contain random test / own descriptions)? Similarity = shared word pairs (Jaccard). Written with Claude."""
import json, re, sys
sys.argv = ["x", "a", "b", "c"]; src = open("word247.py").read().split("if __name__")[0].replace("import torch\n", "").replace("from transformers import AutoModelForCausalLM, AutoTokenizer, DynamicCache\n", "").replace('DEV = "cuda" if torch.cuda.is_available() else "cpu"', 'DEV = ""').replace("H = Path(__file__).resolve().parent", "H = Path('.').resolve()")
exec(src); R = json.load(open("word_7b.json")); nb = json.load(open("split247.json")); lm = json.load(open("split247lm.json"))
def pairs(d): w = re.findall(r"\w+", d.lower().replace("write a python function", "").replace("write a function", "")); return set(zip(w, w[1:]))
P = {t: pairs(d) for t, d in ALL.items()}; sim = lambda a, b: len(P[a] & P[b]) / max(len(P[a] | P[b]), 1)
near = {t: (max((sim(t, u), u) for u in OWN if u != t), max((sim(t, u), u) for u in TEST if u != t)) for t in ALL}
dup = [t for t in TEST if near[t][1][0] >= 0.5]; dupo = [t for t in TEST if near[t][0][0] >= 0.5]; m = lambda L: sum(L) / max(len(L), 1); f = lambda t: R[t][0] - R[t][1]
own_nb = [t for t in TEST if nb["test"][t] >= nb["cut"]]
print("own wording by word counts:", len(own_nb)); 
for n, S in (("near-duplicate in the test file", set(dup)), ("near-duplicate in train/dev", set(dupo)), ("none", set(TEST) - set(dup) - set(dupo))): L = [t for t in own_nb if t in S]; print(f"   {n}: {len(L)} tasks, mean 7B score {m([f(t) for t in L]):+.3f}, called rewritten by the 7B {sum(f(t) < lm['cut'] for t in L)}")
own = [t for t in OWN]; 
for n, S in (("near-duplicate in train/dev", {t for t in OWN if near[t][0][0] >= .5}), ("near-duplicate in the test file", {t for t in OWN if near[t][1][0] >= .5})): print(f"train/dev, {n}: {len(S)} tasks, mean 7B score {m([f(t) for t in S]):+.3f} (all: {m([f(t) for t in OWN]):+.3f})")
for t in "411 218 899 857".split(): k = f"MBPP/{t}"; print(t, ALL[k][:110], "| 7B", round(f(k), 3), "| nearest test", round(near[k][1][0], 2), ALL[near[k][1][1]][:110])
