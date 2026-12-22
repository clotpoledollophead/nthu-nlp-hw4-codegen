"""V47 steps 3, 5 (prompt prep), 6 and 7 (REPRODUCE.md) + V45's rule veto (the V31 improvement that raised public).
  route  : step 3 - largest output group of 1.5B (10) + 7B s2026 (20) / 30 (failed count in the denominator) < 0.9
           -> q4_in.jsonl (step-4 prompts, n=4)
  prep5  : step 5 - one self-repair prompt per step-4 candidate (its results on the listed calls) -> q5_in.jsonl
  vote   : step 6 - order 7B s2026, 7B s2027, 1.5B (1 vote each), repaired Qwen3 (10 each); exact-JSON groups,
           all-None groups out unless all are; ties -> earlier group; its first candidate is the answer.
           V45 veto: if some candidate passes, candidates breaking spec_check (test) / rules45 shape rules get 0.
           -> voted.jsonl and the step-7 prompts q7_in.jsonl (4 copies of one prompt per task)
  final  : step 7 - drop checks that fail, keep the same outputs, or are all-None; the largest remaining group (>= 3)
           replaces the answer (V47: not if its outputs break a veto rule the answer passes) -> CSV + dev scores
Usage: python vote47.py route|prep5|vote|final [--canon] [--no-veto] [--csv OUT]"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, csv, json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
from common47 import g, DEV, TEST, TASKS, V47, chat_q3, chat_fix, has_program
import spec_check as _sc, rules45 as _r45, rules58 as _r58

ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["route", "prep5", "vote", "final"])
ap.add_argument("--dir", default=str(V47)); ap.add_argument("--canon", action="store_true",
                help="group with the notebook's canonical() (3 == 3.0, float noise) as V31 did; default exact JSON")
ap.add_argument("--no-veto", action="store_true", help="REPRODUCE.md as written (no V45 rule veto)")
ap.add_argument("--csv"); ap.add_argument("--tag", default="")
# V50 (= V41 on V47): Qwen3's predicted return values (q47 output of PRED prompts, ids = task ids) add LAM votes per
# call a group matches, only where the runner-up has >= PRED_RATIO of the winner's votes
ap.add_argument("--pred"); ap.add_argument("--lam", type=float, default=2); ap.add_argument("--pred-ratio", type=float, default=0.1)
# V51: step 7 may not switch to outputs with more sentinel values (-1 / None / False) than the voted answer
ap.add_argument("--sentinel", action="store_true")
ap.add_argument("--rules58", action="store_true", help="V58: rules58 shape rules + dict-repr normalization")
ap.add_argument("--oracle", help="V62: q47 output of oracle62 prompts (ids = task ids)")
ap.add_argument("--obonus", type=float, default=30); ap.add_argument("--oratio", type=float, default=0.2)
ap.add_argument("--rules61", action="store_true", help="V61: --rules60 plus standalone_list_one")
ap.add_argument("--rules60", action="store_true", help="V60: --rules58b plus add_x_to_y and subset_either_way")
ap.add_argument("--rules58b", action="store_true", help="V58b: --rules58 plus the similar-indices rule")
ap.add_argument("--q3w", type=float, default=10, help="V54: votes per repaired Qwen3 candidate")
args = ap.parse_args()
R58 = ("main", "b", "c", "d") if args.rules61 else ("main", "b", "c") if args.rules60 else ("main", "b") if args.rules58b else ("main",) if args.rules58 else ()
D = Path(args.dir)
BY_ID = {r["task_id"]: r for r in TASKS}
IS_DEV = {r["task_id"] for r in DEV}


def load(name, field="samples", idf="task_id"):
    p = D / name
    out = {}
    for x in (map(json.loads, open(p)) if p.exists() else []):
        out.setdefault(x[idf], []).extend(x[field])
    return out


def key(o):
    return json.dumps(g["canonical"](o) if args.canon else o, sort_keys=True)


def all_none(o):
    return all(v is None for v in o)


def run(r, texts):
    if not r["inputs"]:
        return [g["clean_code"](t, r) for t in texts], [[]] * len(texts)
    return g["run_candidates"](r, texts)


def run_codes(r, codes):
    if not r["inputs"]:
        return [[]] * len(codes)
    u = list(dict.fromkeys(codes))
    res = dict(zip(u, g["sandbox_pool"].map(lambda c: g["collect_outputs"](r, c), u)))
    return [res[c] for c in codes]


def bad_by_rules(r, o):
    if not o:
        return False
    desc = r["prompt"].split("\n\nImplement")[0]
    if R58 and _r58.violations(desc, r["inputs"], o, R58):
        return True
    return bool(_r45.violations(desc, r["inputs"], o)) or (r["task_id"] not in IS_DEV and
                                                           bool(_sc.violations(desc, r["inputs"], o)))


def norm(r, o):
    return _r58.normalize(r["prompt"].split("\n\nImplement")[0], o) if R58 else o


def ckey(v):
    try:
        return json.dumps(g["canonical"](v), sort_keys=True)
    except Exception:
        return None


def parse_pred(text, n):
    """'assert CALL == VALUE' lines -> n canonical keys (all None unless exactly n lines)."""
    import ast
    vals = []
    for line in text.splitlines():
        line = line.strip().strip("`")
        if not line.startswith("assert "):
            continue
        try:
            t = ast.parse(line).body[0].test
            vals.append(ckey(ast.literal_eval(ast.unparse(t.comparators[0]))) if isinstance(t, ast.Compare) else None)
        except Exception:
            vals.append(None)
    return vals if len(vals) == n else [None] * n


PRED = {}
ORC = {x["id"]: x["texts"] for x in map(json.loads, open(args.oracle))} if args.oracle else {}
if args.pred:
    import re as _re
    for x in map(json.loads, open(args.pred)):
        PRED[x["id"]] = _re.sub(r"<think>.*?</think>", "", x["texts"][0], flags=_re.S)


def winner(outs, ws, pk=None, ok=None):
    """Step-6 vote: index of the answer (None if no candidate ran); pk = predicted keys per call (V50)."""
    c, first = Counter(), {}
    for i, (o, w) in enumerate(zip(outs, ws)):
        if o:
            k = key(o); c[k] += w; first.setdefault(k, i)
    if not c:
        return None
    keep = [k for k in c if not all_none(json.loads(k))] or list(c)
    if pk and any(p is not None for p in pk) and len(keep) > 1:
        top = sorted((c[k] for k in keep), reverse=True)
        if top[1] >= args.pred_ratio * top[0]:
            for k in keep:
                c[k] += args.lam * sum(p is not None and ckey(v) == p for v, p in zip(outs[first[k]], pk))
    if ok and ok in keep and len(keep) > 1:  # V62: brute-force oracle majority matches a group
        top = sorted((c[k] for k in keep), reverse=True)
        if top[1] >= args.oratio * top[0]:
            c[ok] += args.obonus
    return first[max(keep, key=lambda k: (c[k], -first[k]))]


def dev_ok(r, code):
    return bool(code) and g["passes_dev"](r, code)


if args.cmd == "route":
    S1, S2A = load("s1.jsonl"), load("s2_2026.jsonl")
    routed, nd = [], 0
    for r in TASKS:
        tid = r["task_id"]
        _, outs = run(r, S1[tid] + S2A[tid])
        c = Counter(key(o) for o in outs if o and not all_none(o))  # V31 too: all-None groups never count as agreement
        if not c or max(c.values()) / 30 < 0.9:
            routed.append(tid); nd += tid in IS_DEV
    with open(D / "q4_in.jsonl", "w") as f:
        for tid in routed:
            f.write(json.dumps({"id": tid, "messages": chat_q3(BY_ID[tid]), "n": 4}) + "\n")
    (D / "routed.txt").write_text("\n".join(routed) + "\n")
    print(f"routed dev {nd}/{len(DEV)}, test {len(routed) - nd}/{len(TEST)} (doc: dev 20/31, test 384/600)")

elif args.cmd == "prep5":
    Q4 = load("q4_out.jsonl", "texts", "id")
    n = 0
    with open(D / "q5_in.jsonl", "w") as f:
        for tid, texts in Q4.items():
            if tid not in BY_ID:
                continue
            r = BY_ID[tid]
            for j, t in enumerate(texts):
                code = g["clean_code"](t, r)
                if code and r["inputs"]:
                    f.write(json.dumps({"id": f"{tid}|{j}", "messages": chat_fix(r, code), "n": 1}) + "\n"); n += 1
    print(f"step-5 prompts: {n} for {len(Q4)} tasks")

elif args.cmd == "vote":
    S1, S2A, S2B = load("s1.jsonl"), load("s2_2026.jsonl"), load("s2_2027.jsonl")
    Q4 = load("q4_out.jsonl", "texts", "id")
    Q5 = {x["id"]: x["texts"][0] for x in map(json.loads, open(D / "q5_out.jsonl"))} if (D / "q5_out.jsonl").exists() else {}
    st, ch = Counter(), Counter()
    with open(D / "voted.jsonl", "w") as fv, open(D / "q7_in.jsonl", "w") as f7:
        for r in TASKS:
            tid = r["task_id"]; dev = tid in IS_DEV
            q4 = [g["clean_code"](t, r) for t in Q4.get(tid, [])]
            q5 = []
            for j, c in enumerate(q4):  # step 5: keep the original if the repaired answer has no usable program
                ok, fixed = has_program(Q5[f"{tid}|{j}"], r) if f"{tid}|{j}" in Q5 else (False, "")
                q5.append(fixed if ok else c)
            texts = S2A[tid] + S2B[tid] + S1[tid]
            codes, outs = run(r, texts)
            o4, o5 = run_codes(r, q4), run_codes(r, q5)
            ch["dev" if dev else "test"] += sum(a != b for a, b in zip(q4, q5))
            ch["dev_out" if dev else "test_out"] += sum(key(a) != key(b) for a, b in zip(o4, o5))
            ch["dev_n" if dev else "test_n"] += len(q4)
            codes, outs = codes + q5, outs + o5
            outs = [norm(r, o) for o in outs]
            ws = [1] * len(texts) + [args.q3w] * len(q5)
            vetoed = []
            if not args.no_veto:
                bad = [bad_by_rules(r, o) for o in outs]
                if any(bad) and any(o and not b for o, b in zip(outs, bad)):
                    vetoed = [i for i, b in enumerate(bad) if b]
                    outs = [[] if b else o for o, b in zip(outs, bad)]
                    st["veto_dev" if dev else "veto_test"] += 1
            pk = parse_pred(PRED[tid], len(r["inputs"])) if tid in PRED and r["inputs"] else None
            st["pred_parsed"] += bool(pk and any(p is not None for p in pk))
            ok = None
            if tid in ORC and r["inputs"]:
                oo = [norm(r, o) for o in run_codes(r, [g["clean_code"](t, r) for t in ORC[tid]])]
                cnt = Counter(key(o) for o in oo if o and not all_none(o))
                if cnt and cnt.most_common(1)[0][1] >= 2:
                    ok = cnt.most_common(1)[0][0]; st["oracle_agree"] += 1
            w = winner(outs, ws, pk, ok)
            if ok and w is not None and w != winner(outs, ws, pk):
                st["oracle_flip"] += 1; print(f"  oracle changed {tid}")
            w0 = winner(outs[:len(texts)], ws[:len(texts)])  # steps 1-2 only (offline report)
            n2a = len(S2A[tid])
            rec = {"task_id": tid, "code": codes[w] if w is not None else "", "outs": outs[w] if w is not None else [],
                   "vetoed": len(vetoed)}
            if dev:
                for name, (a, b) in {"step1_15b": (2 * n2a, len(texts)), "step2_7b_s2026": (0, n2a),
                                     "steps1-2": (0, len(texts))}.items():
                    k = winner(outs[a:b], ws[a:b]); st[name] += k is not None and dev_ok(r, codes[a + k])
                st["step6"] += w is not None and dev_ok(r, codes[w])
                st["cover"] += any(dev_ok(r, c) for c in dict.fromkeys(codes))
            fv.write(json.dumps(rec) + "\n")
            if w is not None and r["inputs"]:
                m = chat_fix(r, codes[w])
                for k in range(4):
                    f7.write(json.dumps({"id": f"{tid}|{k}", "messages": m, "n": 1}) + "\n")
    print(f"step 5 changed code dev {ch['dev']}/{ch['dev_n']}, test {ch['test']}/{ch['test_n']}; changed outputs dev "
          f"{ch['dev_out']}/{ch['dev_n']}, test {ch['test_out']}/{ch['test_n']} (doc: dev 4/80, test 54/1536)")
    print(f"dev 31: " + " | ".join(f"{k} {st[k]}" for k in ("step1_15b", "step2_7b_s2026", "steps1-2", "step6", "cover"))
          + f" (doc: 1.5B 22, 7B 26, 7B+1.5B 26, final 25); veto dev {st['veto_dev']} test {st['veto_test']}"
          + (f"; preds parsed {st['pred_parsed']}" if PRED else "")
          + (f"; oracle agreed {st['oracle_agree']}, changed {st['oracle_flip']}" if ORC else ""))

else:  # final
    V = {x["task_id"]: x for x in map(json.loads, open(D / "voted.jsonl"))}
    Q7 = load("q7_out.jsonl", "texts", "id")
    repl, st = [], Counter()
    final = {}
    for r in TASKS:
        tid = r["task_id"]; v = V[tid]
        code, outs = v["code"], v["outs"]
        checks = [Q7.get(f"{tid}|{k}", [None])[0] for k in range(4)]
        cand = []
        for t in checks:
            if t is None:
                continue
            ok, c = has_program(t, r)
            c = c if ok else g["clean_code"](t, r)
            o = norm(r, run_codes(r, [c])[0])
            if not o or all_none(o) or key(o) == key(outs):
                continue
            cand.append((c, o))
        if cand:
            cnt = Counter(key(o) for _, o in cand)
            best = max(cnt, key=lambda k: (cnt[k], -[key(o) for _, o in cand].index(k)))
            if cnt[best] >= 3:
                c, o = next((c, o) for c, o in cand if key(o) == best)
                sent = lambda xs: sum(x is None or x is False or (type(x) in (int, float) and x == -1) for x in xs)
                if not args.no_veto and bad_by_rules(r, o) and not bad_by_rules(r, outs):
                    st["replace_vetoed"] += 1
                elif args.sentinel and sent(o) > sent(outs):
                    st["replace_vetoed"] += 1; print(f"  sentinel guard kept {tid}")
                else:
                    repl.append(tid); code, outs = c, o
        final[tid] = (code, outs)
        if tid in IS_DEV:
            st["step6"] += dev_ok(r, v["code"]); st["final"] += dev_ok(r, code)
    test_repl = [t for t in repl if t not in IS_DEV]
    print(f"step 7 replaced dev {len(repl) - len(test_repl)}, test {len(test_repl)}: {' '.join(test_repl)} "
          f"(doc: test MBPP/138 684 906 218 452); replacements vetoed {st['replace_vetoed']}")
    print(f"dev 31: step6 {st['step6']} | final {st['final']} (doc final 25)")
    if args.csv:
        with open(args.csv, "w", newline="") as f:
            wr = csv.writer(f); wr.writerow(("task_id", "outputs"))
            for r in TEST:
                wr.writerow((r["task_id"], json.dumps(final[r["task_id"]][1], ensure_ascii=True, allow_nan=False)))
        print(f"wrote {args.csv}")
