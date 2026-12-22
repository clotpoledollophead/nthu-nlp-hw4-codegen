"""V73+: compare voting rules on the outputs saved by pool73.py. base() repeats V72's vote (7B 1 vote, repaired Qwen3-8B 10
votes, Qwen3.5-9B 10 votes on number / true-false answers, rule vetoes); extra = {source: weight} adds or replaces sources."""
# Generative AI usage: written with help from Claude (Anthropic).
import json
from collections import Counter


def canon(v):
    if isinstance(v, bool) or v is None or isinstance(v, str): return v
    if isinstance(v, (int, float)): return float(f"{v:.9g}") if v == v and abs(v) != float("inf") else str(v)
    if isinstance(v, list): return [canon(x) for x in v]
    return {k: canon(x) for k, x in v.items()}


K = lambda o: json.dumps(canon(o), sort_keys=True)
none = lambda k: all(v is None for v in json.loads(k))
plain = lambda k: all(isinstance(v, (int, float, bool)) for v in json.loads(k))


def winner(items):
    c, first = Counter(), {}
    for i, (k, w) in enumerate(items):
        if k and w: c[k] += w; first.setdefault(k, i)
    if not c: return None, {}
    keep = [k for k in c if not none(k)] or list(c)
    return max(keep, key=lambda k: (c[k], -first[k])), {k: c[k] for k in keep}


def base(e, weights=None, num=None):
    """weights: sources that vote everywhere; num: sources that vote only where the winner without them is all numbers / booleans."""
    weights = weights or {"c7": 1, "q3": 10}; num = {"q35": 10} if num is None else num
    S = [(k, b, w) for n, w in weights.items() for k, b, _ in e.get(n, [])]
    def veto(S):
        return [("" if b else k, w) for k, b, w in S] if any(b for _, b, _ in S) and any(k and not b for k, b, _ in S) else [(k, w) for k, b, w in S]
    w, c = winner(veto(S))
    if w is not None and num and plain(w):
        N = [(k if k and plain(k) and not b else "", b, x) for n, x in num.items() for k, b, _ in e.get(n, [])]
        T = [("" if b and any(k for k, _, _ in N) else k, b, x) for k, b, x in S] if any(k for k, _, _ in N) else [(a, b, x) for (a, x), (_, b, _) in zip(veto(S), S)]
        w, c = winner([(k, x) for k, _, x in T] + [(k, x) for k, _, x in N])
    return w, c


def shape(v):
    """Structure of an answer without its values: nesting and lengths; numbers and booleans alike, None if it contains anything else."""
    if isinstance(v, (bool, int, float)): return "n"
    if isinstance(v, list):
        x = [shape(y) for y in v]
        return None if None in x else [len(v), x if any(y != "n" for y in x) else "n"]
    return None


def base76(e, need_same=True):
    """V76: like base(), but Qwen3.5-9B also votes where the winner's answers are nested lists of numbers, with the samples whose
    answers have exactly the winner's structure: it decides values, never the format."""
    w, c = base(e)
    if w is None or plain(w): return w, c
    S = [(k, b, w_) for n, w_ in {"c7": 1, "q3": 10}.items() for k, b, _ in e.get(n, [])]
    v = [("" if b else k, x) for k, b, x in S] if any(b for _, b, _ in S) and any(k and not b for k, b, _ in S) else [(k, x) for k, b, x in S]
    sh = [shape(x) for x in json.loads(w)]
    if None in sh: return w, c
    N = [(k, 10) for k, b, _ in e.get("q35", []) if k and not b and [shape(x) for x in json.loads(k)] == sh]
    return winner(v + N) if N else (w, c)


def score(P, f):
    ids = [t for t, e in P.items() if e.get("ref")]
    ok = {t for t in ids if (lambda w: w is not None and K(json.loads(w)) == K(P[t]["ref"]))(f(P[t])[0])}
    return ok, ids
