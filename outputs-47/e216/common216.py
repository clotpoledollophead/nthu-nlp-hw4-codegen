"""E216 (12-23): general additions to the prompt of the two thinking models, the same for every task, no hand-written text about a single task:
  E = the k most similar solved tasks of the homework's train/dev files, as description + calls with their results (they show the collection's conventions: what is returned, form, order),
  S = a shorter reading guide than E213's (that one made Qwen3.5-9B think until its limit in 87 of 96 samples). ES = both. Written with Claude."""
import sys
sys.path.insert(0, "../e213"); from common213 import *
import ast
SHORT = """How to read these descriptions: they are short, and every phrase matters. No phrase may be ignored or be without effect.
- Return everything that is asked for, in the order in which it is mentioned. A plural means a list of all of them.
- A format written with names or brackets is literal, with the values in place of the names: for a=1, b=2, c=3 the format {a:(b,c)} is {1: (2, 3)}. "..." means that more items follow on the same level, without extra brackets.
- If the description lists the arguments, the calls pass them in that order, whatever the parameters are called.
- "String representation" means str() of a plain list, dict or set.
- The function must return its result, not only change its input.
Settle each point once, then write the code."""
def solved_calls(row, most=2):
    """Calls of a solved task with their results, read from its assertions."""
    out = []
    for test in row["test_list"]:
        try: x = ast.parse(test).body[0].test
        except (SyntaxError, IndexError): continue
        value = None
        if isinstance(x, ast.Compare) and len(x.ops) == 1 and isinstance(x.ops[0], (ast.Eq, ast.Is)): call, value = x.left, ast.unparse(x.comparators[0])
        elif isinstance(x, ast.UnaryOp) and isinstance(x.op, ast.Not): call, value = x.operand, "False"
        else: call, value = x, "True"
        if isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == row["entry_point"]: out.append(g["shorten"](f"{ast.unparse(call)} -> {value}", 260))
    return out[:most]
def examples(row, k):
    lines = []
    for e in g["similar_examples"](row, 40):
        calls = solved_calls(e)
        if calls: d = re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", " ".join(RAW[e["task_id"]]["prompt"].split("\n\nImplement")[0].split())); lines.append(f"{len(lines) + 1}. {d}\n   " + "\n   ".join(calls))
        if len(lines) == k: break
    return "Similar tasks from the same collection, with the results of some calls. They show its conventions: what is returned, in which form and in which order.\n" + "\n".join(lines)
def prompt(row, kind, k=5):
    parts = [g["with_calls"](row)]
    if "E" in kind: parts.append(examples(row, k))
    if "S" in kind: parts.append(SHORT)
    return [{"role": "user", "content": "\n\n".join(parts + [g["QWEN3_TASK"].format(entry=row["entry_point"])])}]
