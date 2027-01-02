"""E463: the layout of a program.  main_function: the text of one function; unusual: which of the six kinds of unusual layout it has; bare: the text without comments, docstring and empty lines.  Generative AI usage: written with help from Claude."""
import io, keyword, re, tokenize
ASSIGN = {"=", "+=", "-=", "*=", "/=", "//=", "%=", "**=", "==", "!=", "<", ">", "<=", ">="}
def main_function(text, name):
    """The lines from "def name(" to the last line that still belongs to the function."""
    lines = text.replace("\r\n", "\n").split("\n"); start = next((i for i, l in enumerate(lines) if re.match(rf"def\s+{re.escape(name)}\s*\(", l)), None)
    if start is None: return None
    end = start + 1
    while end < len(lines) and (not lines[end].strip() or lines[end][0] in " \t"): end += 1
    return "\n".join(lines[start:end]).rstrip()
def tokens(src):
    try: return list(tokenize.generate_tokens(io.StringIO(src + "\n").readline))
    except (tokenize.TokenError, IndentationError, SyntaxError): return None
def bare(src):
    """Without comments, docstring, empty lines and blanks at the end of a line; the layout of the code itself stays."""
    if not src or (T := tokens(src)) is None: return None
    lines = src.split("\n"); drop = set()
    for i, t in enumerate(T):
        if t.type == tokenize.COMMENT: lines[t.start[0] - 1] = lines[t.start[0] - 1][:t.start[1]]
        if t.type == tokenize.STRING and i and T[i - 1].type in (tokenize.INDENT, tokenize.NEWLINE, tokenize.NL, tokenize.DEDENT) and T[i + 1].type in (tokenize.NEWLINE, tokenize.NL, tokenize.COMMENT): drop |= set(range(t.start[0] - 1, t.end[0]))
    return "\n".join(l.rstrip() for i, l in enumerate(lines) if i not in drop and l.strip())
def unusual(src):
    """Letters of the kinds found: i indentation, o blanks at assignments and comparisons, c commas, s blank before a bracket, colon or comma, p a whole expression in brackets, ; several statements in a line.  None: not readable."""
    src = bare(src)
    if not src: return None
    T = tokens(src)
    if T is None: return None
    found, levels, depth, stack = set(), [""], 0, []; body = [t for t in T if t.type not in (tokenize.NL, tokenize.COMMENT)]; head = body[0].start[0] if body else 0
    first_line = True  # the first line of the function was given in the prompt
    for i, t in enumerate(body):
        if t.type == tokenize.INDENT:
            w = t.string[len(levels[-1]):] if t.string.startswith(levels[-1]) else t.string
            if w != "    ": found.add("i")
            levels.append(t.string)
        elif t.type == tokenize.DEDENT: levels = levels[:-1] or [""]
        if t.type == tokenize.NEWLINE: first_line = False
        if first_line: continue
        prev, nxt = body[i - 1] if i else None, body[i + 1] if i + 1 < len(body) else None; same = lambda a, b: a and b and a.end[0] == b.start[0]
        if t.type != tokenize.OP: continue
        if t.string in "([{": depth += 1
        elif t.string in ")]}": depth -= 1
        if t.string in ASSIGN and not (t.string == "=" and depth) and prev and nxt and ((same(prev, t) and prev.end[1] == t.start[1]) or (same(t, nxt) and t.end[1] == nxt.start[1])): found.add("o")
        if t.string == "," and same(t, nxt) and nxt.start[1] == t.end[1] and nxt.string not in ")]}" and nxt.type != tokenize.NEWLINE: found.add("c")
        if t.string == ";": found.add(";")
        gap = same(prev, t) and t.start[1] > prev.end[1]
        if gap and (t.string == "," or (t.string == ":" and not depth) or (t.string == "(" and prev.type == tokenize.NAME and not keyword.iskeyword(prev.string)) or (t.string == "[" and prev.type == tokenize.NAME and not keyword.iskeyword(prev.string))): found.add("s")
        if t.string == "(" and prev and prev.type == tokenize.NAME and prev.string in ("return", "if", "while", "elif"):
            d, j = 1, i + 1
            while j < len(body) and d: d += (body[j].string in "([{" and body[j].type == tokenize.OP) - (body[j].string in ")]}" and body[j].type == tokenize.OP); j += 1
            comma = any(b.string == "," and b.type == tokenize.OP for b in body[i + 1:j])
            if j < len(body) and (body[j].type in (tokenize.NEWLINE, tokenize.ENDMARKER) or body[j].string in (":", ";")) and not comma: found.add("p")
    return "".join(sorted(found))
if __name__ == "__main__":
    tests = {"def f(a, b):\n    return a + b": "", "def f(a, b):\n  return a+b": "i", "def f(a,b):\n    x=a\n    return (x)": "op", "def f(a):\n\tfor i in range (0,a) :\n\t\tprint(i);\n\treturn i": ";cis", "def f(a):\n    # x=1\n    return max(a, key=len)": "", 'def f(a):\n    """doc\n    x=1 """\n    return (a, 1)': "", "def f(a):\n    return (a + 1) // 2": "", "def f(a):\n    if (a==1):\n        return a[1:]\n    return -1": "op", "def f(a):\n    return [x for x in a if x > 0]": "", "def f(a):\n    print (a)\n    return a": "s"}
    for s, want in tests.items(): got = unusual(s); print("ok " if got == want else "BAD", repr(s)[:70], "->", repr(got), "" if got == want else f"expected {want!r}")
