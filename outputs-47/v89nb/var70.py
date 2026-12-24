"""E367: for a short description a rival needed the support of every kind of evidence, also of Coder-7B's plain completions. Their evidence is the difference of two shares of 40 programs, with a standard error of about 0.1, so two programs could veto a rival that everything else supports. Now the completions
only count as a veto if they speak against the rival by more than one standard error. Works on the sources with and without the second look (var65.py, var67.py); apply last. Usage: var70.py SOURCE OUT. Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
sub('''def possible(key):
    """A rival of a short description needs the support of every kind of evidence."""
    return key.split("|")[0] not in OWN_WORDING or min(SIGNALS[key]) > 0
''', '''NOISE = 0.1  # 4 of 40 programs, about one standard error of the difference between two shares


def possible(key):
    """A rival of a short description needs the support of every kind of evidence. Coder-7B's completions are a sample:
    they only count against it if they do so by more than their sampling error."""
    compared, plain, *others = SIGNALS[key]
    return key.split("|")[0] not in OWN_WORDING or min([compared, *others]) > 0 and plain > -NOISE
''')
if "def unsure(key):" in s:
    sub("    return plain > 0 and (abs(compared) < 0.5", "    return plain > -NOISE and (abs(compared) < 0.5")
    sub("not in OWN_WORDING or min(SIGNALS[key][:2]) > 0]", "not in OWN_WORDING\n         or SIGNALS[key][0] > 0 and SIGNALS[key][1] > -NOISE]")
    sub("every rival that Coder-7B's completions support, but whose comparison", "every rival that Coder-7B's completions do not speak against, but whose comparison")
a = "There a rival stays in only if every kind of evidence speaks for it."
if a in s: sub(a, a + " The completions of Coder-7B are a sample of 40 programs, so they count as evidence against a rival only if they are against it by more than 0.1, about one standard error of the difference between two shares.")
a = "For a short description the rival also needs the support of every kind of evidence, the slower look included."
if a in s: sub(a, a + " Coder-7B's completions may be against it by at most their sampling error.")
(H / sys.argv[2]).write_text(s); print(len(s), "characters"); compile("\n".join(c.split("\n", 1)[1] for c in s.split("# %%") if c.strip() and not c.startswith(" [markdown]")), "var70", "exec")
