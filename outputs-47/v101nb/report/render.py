"""Renders the report cell with a CommonMark parser and lists what stays unrendered. Written with Claude."""
import re, sys, nbformat
from markdown_it import MarkdownIt
s = nbformat.read(sys.argv[1], as_version=4).cells[-1].source
md = MarkdownIt("commonmark").enable("table"); html = md.render(s)
plain = re.sub(r"(?s)<pre>.*?</pre>|<code>.*?</code>", "", html)
left = [m.start() for m in re.finditer(r"\*\*", plain)]
print("raw ** left:", len(left))
for p in left[:40]: print("   ", re.sub(r"<[^>]+>", "", plain[max(0, p - 60):p + 60]).replace("\n", " "))
print("tables", html.count("<table>"), "code blocks", html.count("<pre>"), "lists", html.count("<ul>"), "ordered lists", html.count("<ol"))
for m in list(re.finditer(r"<ol", html))[:5]: print("   ol:", re.sub(r"<[^>]+>", "", html[m.start():m.start() + 200])[:120])
if len(sys.argv) > 2: open(sys.argv[2], "w").write("<meta charset=utf-8><style>body{font:15px/1.6 sans-serif;max-width:1000px;margin:20px}table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:4px 8px}pre{background:#f5f5f5;padding:8px;overflow-x:auto}</style>" + html)
