"""E302: variant of the notebook source for the reverse test (step 10): the solved examples in front of the program are no longer short train/dev sentences but the most similar exact test descriptions on whose result all programs
agree, each behind its most common program. They show how such an exact sentence describes a program; no answer key is involved, only the test's own sentences and the models' own programs. In test mode the pool is saved
(cache/pool302.json), the labelled tasks in the test's style use the same pool. Usage: var02.py -> cache/nb89_src_rev2.py. Written with Claude."""
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / "nb89_src.py").read_text()
a = s[s.index("def reverse_examples(row, count=6):"):s.index("REVERSE_PROMPTS = {}")]
b = '''AGREED = {}  # exact descriptions without any rival: (sentence, most common program of the answer)
POOL_FILE = Path(globals().get("POOL_FILE", "pool302.json"))
if not globals().get("POOL_FROM_FILE"):
    disputed = {key.split("|")[0] for key in PAIRS}
    for row in TEST:
        tid = row["task_id"]
        if tid not in OWN_WORDING and tid not in disputed and FINAL[tid][1]:
            codes = QWEN35_CODES[tid] + QWEN3_CODES[tid] + CODER_CODES[tid]
            wanted = answer_key(FINAL[tid][1])
            best = typical_programs([code for code, out in zip(codes, run_codes(row, codes)) if out and answer_key(out) == wanted])
            if best and len(best[0]) < 900:
                AGREED[tid] = (description(row), best[0])
    POOL_FILE.write_text(json.dumps(AGREED))
else:
    AGREED = {tid: tuple(value) for tid, value in json.loads(POOL_FILE.read_text()).items()}
print(len(AGREED), "exact descriptions with one agreed program as examples")


def reverse_examples(row, count=8):
    """The most similar exact descriptions with their agreed programs, the most similar one last."""
    target = words(description(row))
    near = sorted(AGREED, key=lambda tid: (-len(target & words(AGREED[tid][0])) / max(len(target | words(AGREED[tid][0])), 1), int(tid[5:])))
    return REVERSE_INTRO + "".join(f"Program:\\n{fenced(AGREED[tid][1])}\\nDescription: {AGREED[tid][0]}\\n\\n" for tid in near[:count][::-1])


'''
s = s.replace(a, b); (H / "cache/nb89_src_rev2.py").write_text(s); print(len(s), "characters")
