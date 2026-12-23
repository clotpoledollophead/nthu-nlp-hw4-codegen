"""Adds missing standard-library imports to a program: names that the code uses but never defines are looked up in fixed lists of standard modules and of their usual functions. The same rule for every
program; nothing else in the code changes. Written with Claude."""
import ast, builtins
MODULES = "math re sys os heapq itertools collections functools operator string random datetime bisect copy statistics cmath json time fractions decimal calendar textwrap typing".split()
NAMES_ = {"collections": "Counter defaultdict OrderedDict deque namedtuple ChainMap", "functools": "reduce lru_cache partial cmp_to_key", "itertools": "groupby combinations permutations product chain islice accumulate zip_longest cycle repeat combinations_with_replacement takewhile dropwhile starmap tee count compress filterfalse",
          "math": "sqrt pi gcd ceil floor factorial log log2 log10 sin cos tan atan atan2 asin acos radians degrees hypot exp pow fabs isqrt inf comb perm prod", "operator": "itemgetter attrgetter mul add sub", "heapq": "heappush heappop heapify nlargest nsmallest heapreplace heappushpop merge", "bisect": "bisect_left bisect_right insort insort_left bisect",
          "string": "ascii_lowercase ascii_uppercase ascii_letters digits punctuation", "copy": "deepcopy", "statistics": "mean median mode stdev variance", "typing": "List Tuple Dict Set Any Optional Union Iterable Sequence Callable", "datetime": "timedelta date", "fractions": "Fraction", "decimal": "Decimal", "sys": "maxsize"}
WHERE = {n: m for m, L in NAMES_.items() for n in L.split() if not hasattr(builtins, n)}
def add_imports(code):
    try: tree = ast.parse(code)
    except (SyntaxError, ValueError): return code
    used, defined, attr = set(), set(), {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Name): (used if isinstance(n.ctx, ast.Load) else defined).add(n.id)
        elif isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)): defined.add(n.name)
        elif isinstance(n, ast.arg): defined.add(n.arg)
        elif isinstance(n, (ast.Import, ast.ImportFrom)): defined |= {(a.asname or a.name).split(".")[0] for a in n.names}
        elif isinstance(n, ast.ExceptHandler) and n.name: defined.add(n.name)
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name): attr.setdefault(n.value.id, set()).add(n.attr)
    if any(isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names) for n in ast.walk(tree)): return code
    lines = []
    for x in sorted(used - defined):
        if hasattr(builtins, x): continue
        if x == "datetime": lines.append("from datetime import datetime" if attr.get(x, set()) & {"strptime", "now", "today", "fromtimestamp"} else "import datetime")
        elif x == "bisect": lines.append("import bisect" if x in attr else "from bisect import bisect")
        elif x in MODULES: lines.append(f"import {x}")
        elif x in WHERE: lines.append(f"from {WHERE[x]} import {x}")
    return "\n".join(lines + [code]) if lines else code
