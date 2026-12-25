"""E376: one of the two lists of 20 programs per task by the 7B (step 1) with another seed, made with the notebook's own cells, so that both lists can be written at the same time on two GPUs. Usage: coder376.py NOTEBOOK PART(0|1); HW4_SEED, HW4_DATA_DIR, HW4_OUTPUT_DIR as for the notebook.
Written with Claude."""
import json, os, sys
nb = json.load(open(sys.argv[1])); part = int(sys.argv[2]); os.environ.pop("HW4_REUSE_DIR", None)
for c in nb["cells"]:
    if c["cell_type"] != "code": continue
    s = "".join(c["source"])
    if "def sample_coder" in s: s = s[:s.index("CODER_A = sample_coder(")]
    exec(compile(s, "cell", "exec"), globals())
    if "sample_coder" in globals(): break
sample_coder(["coder_2026.jsonl", "coder_2027.jsonl"][part], N_CODER, SEED + part)
