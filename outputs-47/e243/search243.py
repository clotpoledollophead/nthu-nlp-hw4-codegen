"""E243c (user's idea, 12-23): search over the training settings of the small judge (Qwen3.5-2B with LoRA, answers A or B directly). 24 settings (number 0 = the settings of E243, number 1 = the same with the extra
pairs of E245, the others random). E245 = pairs from test tasks on which the 7B and Qwen3-8B agree: the agreed result against wrong results of a few programs; no test answer is used.
  stage 1: every setting on folds 0 and 1; a setting whose log-loss on fold 0 is worse than the median of the settings finished so far (at least 6) is stopped there;
  stage 2: the six best settings on folds 2, 3 and 4 as well. The measure is the mean log-loss on held-out pairs of a right and a wrong result (real results of the two large models only), because the
  number of right answers is too coarse for a search on 128 tasks. pick243.py gives the honest (nested) estimate: the setting for a fold is chosen on the other folds.
Two copies can run at the same time (PART 0 and 1 of 2). Usage: search243.py PART PARTS STAGE. Results: search/ID.json. Written with Claude."""
import json, math, os, random, sys, time
from pathlib import Path
PART, PARTS, STAGE = map(int, sys.argv[1:4]); MODEL, REV = os.environ.get("SMALL", "Qwen/Qwen3.5-2B 15852e8c16360a2fea060d615a32b45270f8a8fc").split(); sys.argv = ["lora243.py", MODEL, REV, "search"]
import lora243 as L; import torch; from peft import LoraConfig, get_peft_model
H = L.H; OUT = H / ("search_tiny" if os.environ.get("TINY") else "search"); OUT.mkdir(exist_ok=True); FORMS = json.load(open(H / "forms243.json")); rf = random.Random(7); FORMS = [p for p in FORMS if p["form"] != "one level more" or rf.random() < 0.3]
SPACE = dict(lr=[3e-5, 1e-4, 2e-4, 4e-4], rank=[8, 16, 32, 64], epochs=[1, 2, 3, 5], dropout=[0.0, 0.05, 0.1], decay=[0.0, 0.01, 0.1], examples=[0, 3, 5], forms=[0, 2, 4], smooth=[0.0, 0.05, 0.1], modules=["all", "attention"], wrong=[4, 8], agreed=[0, 2, 4])
AGREED = json.load(open(H.parent / "e245/data245.json")); L.T.update(AGREED["tasks"]); L.FOLD.update({k.split("|")[1]: -1 for k in AGREED["tasks"]})  # fold -1: never held out, never an example
def settings(n=24):
    r = random.Random(2026); C = [dict(lr=1e-4, rank=16, epochs=3, dropout=0.05, decay=0.01, examples=3, forms=0, smooth=0.0, modules="all", wrong=8, agreed=0)]; C.append(dict(C[0], agreed=4))
    while len(C) < n:
        c = {k: r.choice(v) for k, v in SPACE.items()}
        if c not in C: C.append(c)
    return C
def train(base, out, c, seed):
    torch.manual_seed(seed); rnd = random.Random(seed); ok = lambda key: L.FOLD[key.split("|")[1]] != out; names = {n.split(".")[-1] for n, m in base.named_modules() if isinstance(m, torch.nn.Linear)} - {"lm_head"}
    if c["modules"] == "attention": names = {n for n in names if n in ("q_proj", "k_proj", "v_proj", "o_proj", "in_proj", "out_proj", "q", "k", "v")} or names
    model = get_peft_model(base, LoraConfig(r=c["rank"], lora_alpha=2 * c["rank"], lora_dropout=c["dropout"], task_type="CAUSAL_LM", target_modules=sorted(names))); model.enable_input_require_grads(); model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False}); model.config.use_cache = False
    real, form = {}, {}
    for p in L.PAIRS: real.setdefault(p["task"], []).append(p) if ok(p["task"]) else None
    for p in FORMS: form.setdefault(p["task"], []).append(p) if ok(p["task"]) else None
    real = [p for v in real.values() for p in sorted(v, key=lambda p: -p["weight"])[:c["wrong"]]]; per = {}; [per.__setitem__(p["task"], per.get(p["task"], 0) + 1) for p in real]; tw = lambda p: (len(real) / len(per) / per.get(p["task"], len(real) / len(per))) ** 0.5
    if os.environ.get("TINY"): real, form = real[:6], dict(list(form.items())[:3])
    more = {}; [more.setdefault(p["task"], []).append(p) for p in AGREED["pairs"]]; more = [(p, 0.5 * (2 / min(len(v), c["agreed"])) ** 0.5) for v in more.values() for p in sorted(v, key=lambda p: -p["weight"])[:c["agreed"]]] if c["agreed"] else []; more = more[:3] if os.environ.get("TINY") else more
    n_form = sum(min(c["forms"], len(v)) for v in form.values()); params = [p for p in model.parameters() if p.requires_grad]; opt = torch.optim.AdamW(params, lr=c["lr"], weight_decay=c["decay"]); B = L.BATCH; steps = c["epochs"] * math.ceil((len(real) + n_form + len(more)) / B); at = 0; model.train()
    for e in range(c["epochs"]):
        use = [(p, tw(p)) for p in real] + more + [(p, 0.5) for v in form.values() for p in rnd.sample(v, min(c["forms"], len(v)))]; rnd.shuffle(use)
        for s in range(0, len(use), B):
            b = use[s:s + B]; flip = [rnd.random() < 0.5 for _ in b]; X = [L.ids(p["task"], p["calls"], f, out) for (p, _), f in zip(b, flip)]; y = torch.tensor([int(f) for f in flip], device=L.DEV); v = torch.tensor([w for _, w in b], device=L.DEV)
            for group in opt.param_groups: group["lr"] = c["lr"] * min(1, (at + 1) / 20) * max(0.05, 1 - at / steps)
            for h in range(0, len(b), 4): z = L.logits(model, X[h:h + 4]); loss = (torch.nn.functional.cross_entropy(z, y[h:h + 4], reduction="none", label_smoothing=c["smooth"]) * v[h:h + 4]).sum() / len(b); loss.backward()
            torch.nn.utils.clip_grad_norm_(params, 1.0); opt.step(); opt.zero_grad(set_to_none=True); at += 1
    model.gradient_checkpointing_disable(); return model
def loss_of(S):
    """Mean log-loss and accuracy on held-out pairs with exactly one right result; every task version counts the same."""
    x, a = [], []
    for k, d in S.items():
        y = L.OPT[k]["right"]; z = [v if int(p.split("|")[0]) == y else -v for p, v in d.items() if y is not None and str(y) in p.split("|")]
        if z: x.append(sum(math.log1p(math.exp(-v)) for v in z) / len(z)); a.append(sum(v > 0 for v in z) / len(z))
    return sum(x) / len(x), sum(a) / len(a)
def run(base, i, c, folds):
    path = OUT / f"{i:02d}.json"; R = json.load(open(path)) if path.exists() else {"setting": c, "folds": {}}; L.K = c["examples"]
    for f in folds:
        if str(f) in R["folds"]: continue
        if f == 1:  # stop a setting that is worse than the median on fold 0
            done = sorted(json.load(open(p))["folds"]["0"]["loss"] for p in OUT.glob("*.json") if "0" in json.load(open(p))["folds"])
            if len(done) >= 6 and i and R["folds"]["0"]["loss"] > done[len(done) // 2]: print(f"setting {i}: stopped after fold 0", flush=True); break
        t0 = time.time(); model = train(base, f, c, 2026 + f); keys = sorted(k for k in L.OPT if L.FOLD[k.split("|")[1]] == f)[:4 if os.environ.get("TINY") else None]; S = L.judge(model, keys, f); base = model.unload(); lo, ac = loss_of(S); R["folds"][str(f)] = {"loss": round(lo, 4), "right": round(ac, 4), "pairs": len(L.PAIRS), "scores": S, "minutes": round((time.time() - t0) / 60, 2)}
        tmp = path.with_suffix(".tmp"); json.dump(R, open(tmp, "w")); tmp.replace(path); print(f"setting {i} fold {f}: log-loss {lo:.3f}, right one preferred {ac:.1%}, {(time.time() - t0) / 60:.1f} min | {c}", flush=True)
    return base
if __name__ == "__main__":
    from transformers import AutoConfig, AutoModelForCausalLM
    if os.environ.get("TINY"):
        k = AutoConfig.from_pretrained(MODEL, revision=REV); k = getattr(k, "text_config", k); k.num_hidden_layers = 4; k.hidden_size, k.intermediate_size = 64 * max(1, k.num_attention_heads // 4), 128; k.layer_types = k.layer_types[:4]; base = AutoModelForCausalLM.from_config(k, dtype=torch.float32).to(L.DEV)
    else: base = AutoModelForCausalLM.from_pretrained(MODEL, revision=REV, dtype=torch.bfloat16, attn_implementation="sdpa").to(L.DEV)
    C = settings(int(os.environ.get("SETTINGS", 24)))
    if STAGE == 1: todo = [(i, (0, 1)) for i in range(len(C))][PART::PARTS]
    else: D = {int(p.stem): json.load(open(p))["folds"] for p in OUT.glob("*.json")}; top = sorted((i for i in D if {"0", "1"} <= set(D[i])), key=lambda i: D[i]["0"]["loss"] + D[i]["1"]["loss"])[:6]; todo = [(i, (0, 1, 2, 3, 4)) for i in sorted(set(top) | {0})][PART::PARTS]
    for i, folds in todo: base = run(base, i, C[i], folds)
    print("done", flush=True)
