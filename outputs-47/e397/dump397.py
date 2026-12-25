"""E397, only for the analysis: the notebook source of version 98 with a last line that stores, for every task, the shares of all results among the plain programs of every prompt form. Usage: dump397.py SOURCE OUT. Written with Claude."""
import sys
from pathlib import Path
s = Path(sys.argv[1]).read_text(); a = "write_submission(SUBMISSION_PATH, ANSWERS)\n"; assert s.count(a) == 1
s = s.replace(a, a + '''Path(os.environ["SHARES397"] + "_" + __import__("sys").argv[1] + ".json").write_text(json.dumps({row["task_id"]: {"now": ANSWERS[row["task_id"]] and answer_key(ANSWERS[row["task_id"]]), "forms": [shares(run_codes(row, codes)) for codes in [PLAIN_CODES[row["task_id"]], *RECALLED.get(row["task_id"], [])]]} for row in TEST}))
''')
Path(sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
