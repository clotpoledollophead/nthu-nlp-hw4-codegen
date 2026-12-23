"""Writes the choice questions of the two tasks whose options in the notebook differ from the experiment pool (899, 907) to e231/MSx_test_in.jsonl. Usage: extra88.py. Written with Claude."""
import sys; sys.argv = ["check88.py"]; import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): exec(open("check88.py").read().split("ok = lambda name")[0], globals())
want = {x["id"].split("|", 3)[3]: x["text"] for x in map(json.loads, open(O / "e231/MS_test_in.jsonl"))}; new = [{"id": f"let|MS|test|{k}", "text": p, "order": g["ORDERS"][k]} for r in g["DISPUTED"] for k, p in g["pick_prompts"](r).items() if want[k] != p]
(O / "e231/MSx_test_in.jsonl").write_text("".join(json.dumps(x) + "\n" for x in new)); print(len(new), "questions of", sorted({x["id"].split("|")[3] for x in new}))
