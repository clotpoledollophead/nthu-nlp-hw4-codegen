"""E421: one more source of rivals for the short descriptions. So far a result needs a reasoning program or a tenth of the plain completions of the first prompt form; the other five forms of step 9 only count as evidence. Here a result that the six forms together
return more often than the answer of step 6 becomes a rival too (at most two per task). Nothing else changes: it still needs the comparison, the completions and the slower look on its side. One rule for all short descriptions; no task named.
Usage: var90.py SOURCE OUT (SOURCE = version 101). Written with Claude."""
import sys
from pathlib import Path
s = Path(sys.argv[1]).read_text()
def swap(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
swap('''             if share >= 0.1 and key != answer and key not in keys][:2]
    return [(key, first[key]) for key in keys], programs
''', '''             if share >= 0.1 and key != answer and key not in keys][:2]
    mean, found, written = Counter(), {}, {}  # short descriptions: results that the six prompt forms of step 9 prefer to the answer
    for codes in [PLAIN_CODES[tid], *RECALLED[tid]] if tid in RECALLED else []:
        results = run_codes(row, codes)
        for key, share in shares(results).items():
            mean[key] += share / (1 + len(RECALLED[tid]))
        for code, outputs in zip(codes, results):
            if outputs and not all_none(outputs):
                found.setdefault(answer_key(outputs), outputs)
                written.setdefault(answer_key(outputs), []).append(code)
    for key in [key for key, share in mean.most_common() if share > mean[answer] and key != answer and key not in keys][:2]:
        keys.append(key)
        first.setdefault(key, found[key])
        programs.setdefault(key, written[key])
    return [(key, first[key]) for key in keys], programs
''')
Path(sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
