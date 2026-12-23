"""E282: show two results in a common form. Weakness found in E268 step 3 (859): one result was shown with tuples, the other with lists. The scoring treats both as equal, but the judge decided on this difference and overlooked the
real one (the order). Here every bracket kind that differs between the two results at the same depth is shown as a list in both (a set as its sorted list), so only differences that count stay visible. The same for every pair.
Written with Claude."""
import ast, json
def kinds(value, depth=0, found=None):
    """{depth: kinds of brackets there}; the values of a dictionary are one level deeper."""
    found = {} if found is None else found
    if isinstance(value, (list, tuple, set, frozenset)):
        found.setdefault(depth, set()).add("set" if isinstance(value, (set, frozenset)) else type(value).__name__); [kinds(x, depth + 1, found) for x in value]
    elif isinstance(value, dict): found.setdefault(depth, set()).add("dict"); [kinds(x, depth + 1, found) for x in value.values()]
    return found
def plain_text(x): return json.dumps(sorted(map(plain_text, x)) if isinstance(x, (set, frozenset)) else [plain_text(y) for y in x] if isinstance(x, (list, tuple)) else repr(x))
def as_lists(value, levels, depth=0):
    if isinstance(value, (list, tuple, set, frozenset)):
        items = [as_lists(x, levels, depth + 1) for x in value]
        if depth in levels: return sorted(items, key=lambda x: json.dumps(x, default=str)) if isinstance(value, (set, frozenset)) else items
        return type(value)(items) if not isinstance(value, (set, frozenset)) else value
    if isinstance(value, dict): return {k: as_lists(x, levels, depth + 1) for k, x in value.items()}
    return value
def common_form(a, b):
    """The two results (as Python texts) with the same kind of brackets at every depth where both have brackets of different kinds. Unreadable texts stay as they are."""
    try: x, y = ast.literal_eval(a), ast.literal_eval(b)
    except (ValueError, SyntaxError, MemoryError, RecursionError, TypeError): return a, b
    p, q = kinds(x), kinds(y); levels = {d for d in p if d in q and (p[d] | q[d]) - {"dict"} and p[d] != q[d]}
    if not levels: return a, b
    try: return repr(as_lists(x, levels)), repr(as_lists(y, levels))
    except TypeError: return a, b
if __name__ == "__main__":
    from pathlib import Path
    O = Path(__file__).resolve().parents[1]; lm = json.load(open(O / "e247/split247lm.json")); n = {}
    for k, v in json.load(open(O / "e258/typed258.json")).items():
        w, t, _ = k.split("|"); g = "exact" if w == "test" and lm["test"][t] < lm["cut"] else "own" if w == "test" else w; n.setdefault(g, [0, []])[0] += 1
        new = {i: common_form(v["v87"][i], v["other"][i]) for i in v["v87"] if v["v87"][i] is not None and v["other"][i] is not None}; ch = [i for i, (a, b) in new.items() if (a, b) != (v["v87"][i], v["other"][i])]
        if ch: n[g][1].append(k); i = ch[0]; (g == "exact" or w != "test") and print(k, "|", v["v87"][i][:70], "/", v["other"][i][:70], " -> ", new[i][0][:70], "/", new[i][1][:70])
    print({g: (a, len(b)) for g, (a, b) in n.items()})
