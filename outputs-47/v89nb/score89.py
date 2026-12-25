"""Scores the single signals of the notebook's comparisons (cache/comp_MODE.json from collect89.py): which combination of evidence, added as log-odds, replaces which answers. Exact test descriptions: my blind reading of 170
disputed tasks (only to compare whole methods) and the 24 affected tasks (V85's answers); labelled tasks: the reference results, also without the 25 tasks behind the rule examples.
Kinds: J comparison (exact: mean of with and without rules, own: with rules, else without), W / F with / without rules only, P plain completions, R reverse test, T thinking (Tr, Tn: with / without rules only), C votes of step 5 (E285), T8 Qwen3-8B as the
thinking judge (E284), TT both judges averaged, B = like J, but short descriptions also with the mean of with and without rules (E287, TAG=_both), D = with the comparisons between rivals (step 12), E = the judge read similar solved tasks instead of rules (E299, TAG=_shots), N = like J with neutral names in the header, only exact descriptions (E315, TAG=_n), JN = mean of J and N, U = short descriptions: a rival counts only if J, P and T all speak for it (E288). PN = like P, but Coder-7B's programs with neutral names, PM = mean of P and PN, only exact descriptions (E323). H = results worked out by hand (E303, TAG=_h), V = short descriptions: a rival counts only if at least three of J, P, T, H speak for it. G = the kinds of evidence of Qwen3.5-9B (J, N, R, T ...) count 0.54 each, and the sum is scaled back to its old total weight (E318). Usage: score89.py [LIMIT as odds, 3] [KINDS, e.g. "J P R T" ...]. Written with Claude."""
import json, math, os, re, sys; ARGS = sys.argv[1:]; HS = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x"]; sys.path.insert(0, f"{HS}/../e248"); from eval248 import V, OK, READ, read, O8
BE = {"MBPP/" + t for t in re.search(r'BEHIND = \{"MBPP/" \+ t for t in "([\d ]+)"', open(f"{O8}/e257/make257.py").read())[1].split()}; KN = ["MBPP/" + t for t in "106 143 651 709 951 490 906 374 26 104 534 391 857 411 387 243 652 218 899 838 907 128 241 452".split()]
TAG = os.environ.get("TAG", ""); C = {m: json.load(open(f"{HS}/cache/comp_{m}{TAG}.json")) for m in ("test", "orig", "style") if os.path.exists(f"{HS}/cache/comp_{m}{TAG}.json")}; L = json.load(open(f"{HS}/cache/lab89.json")); old = read(f"{O8}/submission-v87.csv"); mean = lambda v: sum(v) / len(v) if v else None
def letters(path):
    """{hash of the prompt: letters named by a second judge}."""
    return {r["id"]: [l[-1].upper() for x in r["texts"] if (l := re.findall(r"(?i)answer\W{0,6}(?:result\W{0,3})?([AB])\b", x))] for r in map(json.loads, open(path))} if os.path.exists(path) else {}
N7 = json.load(open(f"{HS}/../e315/shares315.json")) if os.path.exists(f"{HS}/../e315/shares315.json") else {}  # E323: Coder-7B's programs with neutral names
for m_, D_ in C.items():
    for k_, c_ in D_.items():
        if (s_ := N7.get(f"{m_}|{k_.split('|')[0]}")) is not None and not c_["own"]: c_["neutral7"] = s_.get(V.K(json.loads(c_["new"])), 0) - s_.get(V.K(json.loads(c_["old"])), 0)
T8 = letters(f"{HS}/../e284/t8.jsonl")  # E284: Qwen3-8B on the same prompts
def second(c): return [1 if (x == "B") == (i.split("|")[0] == "old first") else -1 for i, h in c.get("asked", {}).items() for x in T8.get(h, [])]
def lo(s): p = min(.98, max(.02, (1 + s) / 2)); return math.log(p / (1 - p))
def signal(c, k):
    """One kind of evidence for the other result (-1 to 1), None if it was not asked."""
    if k == "J": v = [x for x in (c["with"], c["without"]) if x is not None]; return (v[0] if c["own"] else mean(v)) if v else None
    if k == "B": return mean([x for x in (c["with"], c["without"]) if x is not None])
    if k in "WFPRC": return c.get({"W": "with", "F": "without", "P": "plain", "R": "reverse", "C": "votes"}[k])
    if k == "PN": return c.get("neutral7")
    if k == "PM": return mean([x for x in (c.get("plain"), c.get("neutral7")) if x is not None])
    if k == "E": return c.get("shots")
    if k in ("ER8", "ER7"): return c.get({"ER8": "au_q3", "ER7": "au_7b"}[k])  # E385: the author question answered by Qwen3-8B / Coder-7B
    if k in ("ER", "ES", "ET"): return c.get({"ER": "au_room", "ES": "au_code", "ET": "au_think"}[k])  # E333: better versions of the author question
    if k == "H": return c.get("hand")
    if k == "JE": return c.get("easy")  # E352: the same question on easier calls (added by e352/score352.py)
    if k == "JJ": return mean([x for x in (signal(c, "J"), c.get("easy")) if x is not None])
    if k == "JL": return c.get("learned")  # E339: the comparison with a rule that the model learned from its own mistakes on the practice set (added by e339/learn339.py)
    if k in ("EP", "PS", "JM", "EN", "X", "XJ"): return c.get({"EP": "prec", "PS": "ps", "JM": "jm", "EN": "named", "X": "states", "XJ": "jstate"}[k])  # E338 the judge with precedents, E337 plain completions with the larger pool, E336 the comparison's verdict averaged over five points, E343 the judge with precedents it named itself (added by e338/signals338.py), E340 / E342 classifiers on internal states of Coder-7B / of the judge (added by e340)
    if k in ("I35", "I7"): x = c.get({"I35": "inputs35", "I7": "inputs7"}[k]); return None if x is None else math.tanh(x / 8)  # E379 (a): how much more likely the given calls are after the programs of the other result (same scale as R)
    if k == "JI": return c.get("look")  # E379 (b): the comparison that looks at the inputs first
    if k == "FC": return c.get("formcheck")  # E380: the checker for order, nesting, letter case; only for pairs with the same values
    if k == "J0": return c.get("nosent")  # E377: the comparison without the sentence, only name, parameters and calls (added by e377/signals377.py)
    if k == "SS": return c.get("sentence")  # E357: a precise sentence written for a typical program of each result, compared with the given sentence (added by e357/sent357.py)
    if k == "JW": return c["with"] if c["with"] is not None else c["without"]  # E350, use (a'): only the reading with the chosen rules; without rules only if none was chosen
    if k == "HE": return c.get("easy_hand")  # E352, second step: the easier calls worked out by hand, without seeing the results (added by e352/hand352.py)
    if k == "TP": return c.get("tp")  # E354: slower look with the precedents of E338, only for close comparisons of short descriptions
    if k in ("A7", "A35"): return c.get({"A7": "author7", "A35": "author35"}[k])  # E348: programs written down again from the author's sentence (added by e348/eval348.py)
    if k in ("J8", "J7"): m_ = {"J8": "q3", "J7": "7b"}[k]; v = [x for x in (c.get(f"with_{m_}"), c.get(f"without_{m_}")) if x is not None]; return (v[0] if c["own"] else mean(v)) if v else None  # E344: the same comparison answered by Qwen3-8B / Coder-7B
    if k in ("EP8", "EP7"): return c.get({"EP8": "prec_q3", "EP7": "prec_7b"}[k])
    if k in ("M8", "M7"): return mean([x for x in (signal(c, "J" + k[1]), signal(c, "EP" + k[1])) if x is not None])
    if k == "PA": return mean([x for x in (c.get("plain"), c.get("ps")) if x is not None])
    if k in ("C7", "C3", "C35", "P35", "P3"): return c.get("by", {}).get({"C7": "c7", "C3": "q3", "C35": "q35", "P35": "p35", "P3": "p3"}[k])  # E309: every source alone
    if k == "N": return mean([x for x in (c.get("hidden_with"), c.get("hidden_without")) if x is not None])
    if k == "JN": return mean([x for x in (signal(c, "J"), signal(c, "N")) if x is not None])
    t = c["think"]
    if k == "T": return mean([x for y in t.values() for x in y])
    if k == "Tr": return mean(t.get("rules") or t.get("none"))
    if k == "Tn": return mean(t.get("none") or t.get("rules"))
    if k == "T8": return mean(second(c))
    if k == "TT": return mean([mean(w) for w in ([x for y in t.values() for x in y], second(c)) if w])
SAME = 0.54  # E318
UTOL = float(os.environ.get("UTOL", 0))  # E367: with U, the plain completions may speak against a rival of a short description by less than this
def total(c, kinds):
    if "G" not in kinds: return sum(lo(s) for k in kinds if (s := signal(c, k)) is not None)
    ks = [k for k in kinds if k != "G" and not (k == "R" and c["own"])]; w = lambda k: SAME if k in ("J", "JW", "JE", "JJ", "JL", "W", "F", "B", "E", "ER", "ES", "ET", "EP", "EN", "XJ", "JM", "N", "JN", "R", "T", "Tr", "Tn", "TT", "TP", "SS", "HE", "A35") else 1
    return sum(w(k) * lo(s) for k in ks if (s := signal(c, k)) is not None) * len(ks) / sum(map(w, ks))
DU = {m: json.load(open(f"{HS}/cache/duels_{m}{TAG}.json")) if os.path.exists(f"{HS}/cache/duels_{m}{TAG}.json") else {} for m in ("test", "orig", "style")}
def rating(E, m):
    """Step 13 of the notebook: lead of the three strongest rivals in the small tournament with the answer of step 6. A pair that was not asked counts with the difference of the two sums."""
    top = sorted(E, key=E.get, reverse=True)[:3]; odds = {}
    for i, a in enumerate(top):
        for b in top[i + 1:]:
            t, x, y = a.split("|")[0], a.split("|")[1], b.split("|")[1]; d = [(DU[m][k]["votes"], z) for k, z in ((f"{t}|{x}~{y}", 1), (f"{t}|{y}~{x}", -1)) if k in DU[m] and DU[m][k]["votes"]]
            odds[b, a] = lo(mean(d[0][0]) * d[0][1]) if d else E[b] - E[a]; odds[a, b] = -odds[b, a]
    return {a: (E[a] + sum(odds[a, b] for b in top if b != a) + sum(E[b] for b in top)) / (len(top) + 1) for a in top}
def answers(m, kinds, own=None, lim=math.log(3)):
    """{task: new answer} and {task: (best sum, comparison)}."""
    best, G = {}, {}
    for k, c in C[m].items():
        if "U" in kinds and c["own"] and not all((signal(c, x) or 0) > (-UTOL if x == "P" else 0) for x in ("BPT" if "B" in kinds else ("JJ", "P", "T") if "JJ" in kinds else ("JL", "P", "T") if "JL" in kinds else "JPT")): continue
        if "V" in kinds and c["own"] and sum((signal(c, x) or 0) > 0 for x in "JPTH") < 3: continue  # E303, rule 5
        if c.get("agreed") and not all((signal(c, x) or 0) > 0 for x in "JRT"): continue  # E320: exact descriptions on which all programs of steps 1 to 8 agree
        if own is None or c["own"] == own: G.setdefault(k.split("|")[0], {})[k] = total(c, [x for x in kinds if x not in "DUV"])
    for t, E in G.items():
        lead = rating(E, m) if "D" in kinds else E; k = max(lead, key=lead.get); best[t] = (lead[k], C[m][k])
    return {t: json.loads(c["new"]) for t, (s, c) in best.items() if s >= lim}, best
base = {t for t in READ if V.K(old[t]) in OK[t]}
def exact(kinds, lim=math.log(3)):
    """Tasks of the reading list that fit after the replacements of the exact test descriptions, and the replaced answers."""
    A, _ = answers("test", kinds, False, lim); return A, {t for t in READ if V.K(A.get(t, old[t])) in OK[t]}
def labelled(m, kinds, lim=math.log(3)):
    A, _ = answers(m, kinds, None, lim); D = L[m]; r = {t: V.K(x["ref"]) for t, x in D.items()}; return {t for t, x in D.items() if V.K(x["answer"]) == r[t]}, {t for t, x in D.items() if V.K(A.get(t, x["answer"])) == r[t]}
short = lambda s: " ".join(sorted((t[5:] for t in s), key=int)) or "-"
def separation(k):
    """How well one signal alone puts the exact test comparisons in order: P(right other result scores higher than a wrong one)."""
    a, b = [], []
    for key, c in C.get("test", {}).items():
        t = key.split("|")[0]
        if c["own"] or t not in READ or (s := signal(c, k)) is None: continue
        if c["new"] in OK[t] and c["old"] not in OK[t]: a.append(s)
        elif c["old"] in OK[t] and c["new"] not in OK[t]: b.append(s)
    return (sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")), len(a), len(b)
if __name__ == "__main__":
    LIM = math.log(float(ARGS[0]) if ARGS else 3); print("comparisons:", {m: len(c) for m, c in C.items()}, "| asked in thinking mode:", {m: sum(bool(c["think"]) for c in d.values()) for m, d in C.items()}, "| rule sets without letters:", {m: sum(not v for c in d.values() for v in c["think"].values()) for m, d in C.items()})
    if "test" in C: print("separation alone (exact test descriptions):", {k: f"{separation(k)[0]:.3f} ({separation(k)[1]}/{separation(k)[2]})" for k in ["J", "W", "F", "P", "R", "T", "Tr", "Tn"] + ["T8"] * bool(T8) + ["H"] * any("hand" in c for c in C["test"].values()) + ["N", "JN"] * any("hidden_without" in c for c in C["test"].values())})
    for kinds in ARGS[1:] or ["J", "J P", "J P R", "J P T", "J P R T", "J P R T U", "J P R T U D", "J P R Tr", "J P R Tn", "J R T", "P R T", "T"] + ["T8", "J P T8", "J P R T8", "J P R T T8", "J P R TT"] * bool(T8):
        K = kinds.split(); out = []
        if "test" in C:
            A, now = exact(K, LIM); kn = [t for t in KN if t in A]; v = lambda t: V.K(V.V85[t]); out.append(f"exact: {len(A)} replaced, reading {len(base)} -> {len(now)} (+ {short(now - base)} | - {short(base - now)}), affected: V85's {short(t for t in kn if V.K(A[t]) == v(t))}, other {short(t for t in kn if V.K(A[t]) != v(t))}; own: {len(answers('test', K, True, LIM)[0])} replaced")
        for m in ("orig", "style"):
            if m in C: a, b = labelled(m, K, LIM); out.append(f"{m} {len(a)} -> {len(b)} (+ {short(b - a)} | - {short(a - b)}), without the rule tasks {len(a - BE)} -> {len(b - BE)}")
        print(f"{kinds:9}", ("\n" + " " * 10).join(out))
