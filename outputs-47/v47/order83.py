"""Put the tasks with a stated value for 'nothing found' or with quoted answer words first. order83.py OUT IN... Written with Claude."""
import json, re, sys
import style79 as S
R = [json.loads(l) for f in sys.argv[2:] for l in open(f)]
key = re.compile(r"\bor (-1|None|False)\b|the string '-1'|otherwise (None|\(False)|returning 0\.0|null character|'[A-Za-z][^']*'|UpperCamelCase|single spaces")
d = lambda t: " ".join(S.D(S.test[t]).split()); first = [r for r in R if key.search(d(r["id"]))]; ids = {r["id"] for r in first}
rest = [r for r in R if r["id"] not in ids]; open(sys.argv[1], "w").write("".join(json.dumps(r) + "\n" for r in first + rest)); print(len(first), "tasks first, then", len(rest)); print(" ".join(r["id"][5:] for r in first))
