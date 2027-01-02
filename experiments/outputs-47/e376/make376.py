"""E376: the final notebook with a free seed (HW4_SEED, default 2026 = unchanged) and steps 8 to 10 on all GPUs instead of one. A complete run with another seed is an independent version of the same quality: a candidate for the second final file, a check that the notebook runs from
scratch, and a second set of evidence. With the saved answers the notebook gives the same file as before. Usage: make376.py NOTEBOOK OUT. No task numbers. Written with Claude."""
import json, sys
nb = json.load(open(sys.argv[1])); cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
def sub(old, new, count=1):
    n = 0
    for c in cells:
        s = "".join(c["source"]); n += s.count(old)
        if old in s: c["source"] = s.replace(old, new).splitlines(True)
    assert n == count, (n, count, old[:90])
sub('SMOKE_TEST = os.environ.get("HW4_SMOKE") == "1"  # a tiny end-to-end check on a few tasks\n', 'SMOKE_TEST = os.environ.get("HW4_SMOKE") == "1"  # a tiny end-to-end check on a few tasks\nSEED = int(os.environ.setdefault("HW4_SEED", "2026"))  # of all steps; the worker processes read the same variable\n')
sub('sample_coder("coder_2026.jsonl", N_CODER, 2026)', 'sample_coder("coder_2026.jsonl", N_CODER, SEED)  # the names of the files stay the same for every seed')
sub('sample_coder("coder_2027.jsonl", N_CODER, 2027)', 'sample_coder("coder_2027.jsonl", N_CODER, SEED + 1)')
sub("seed=2026, ", 'seed=int(os.environ["HW4_SEED"]), ', 2)
sub("# Generative AI usage: written with help from Claude (Anthropic).\nimport json, sys\nfrom pathlib import Path\n", "# Generative AI usage: written with help from Claude (Anthropic).\nimport json, os, sys\nfrom pathlib import Path\n")
sub("import json, math, re, sys\nfrom pathlib import Path\n\nLINE = ", "import json, math, os, re, sys\nfrom pathlib import Path\n\nLINE = ")
# one worker per GPU for both kinds of model calls
sub('''def run_qwen(name, model, prompts, extra_context, required=True):''', '''def run_workers(name, target, command):
    """Starts one worker per GPU and adds their answers to `target`. command(part, parts, path): the command line of one worker."""
    visible = os.environ.get("CUDA_VISIBLE_DEVICES")
    gpus = visible.split(",") if visible else [str(i) for i in range(torch.cuda.device_count())]
    workers = []
    for part, gpu in enumerate(gpus):
        log = (OUTPUT_DIR / f"{name}.{part}.log").open("w")
        workers.append(subprocess.Popen(command(part, len(gpus), f"{target}.{part}"), stdout=log, stderr=subprocess.STDOUT,
                                        env=dict(os.environ, CUDA_VISIBLE_DEVICES=gpu)))
    codes = [worker.wait() for worker in workers]
    assert not any(codes), f"{name}: a worker failed (exit codes {codes}); see {OUTPUT_DIR}/{name}.*.log"
    with target.open("a") as file:
        for part in range(len(gpus)):
            part_path = Path(f"{target}.{part}")
            file.write(part_path.read_text() if part_path.exists() else "")


def run_qwen(name, model, prompts, extra_context, required=True):''')
sub('''    visible = os.environ.get("CUDA_VISIBLE_DEVICES")
    gpus = visible.split(",") if visible else [str(i) for i in range(torch.cuda.device_count())]
    if todo and gpus:
''', '''    if todo:
''')
sub('''        workers = []
        for part, gpu in enumerate(gpus):
            log = (OUTPUT_DIR / f"{name}.{part}.log").open("w")
            command = [VLLM_PYTHON, str(OUTPUT_DIR / "qwen_worker.py"), str(source), str(target) + f".{part}",
                       str(part), str(len(gpus)), str(6144 + 1024 + extra_context), *model]
            workers.append(subprocess.Popen(command, env=dict(os.environ, CUDA_VISIBLE_DEVICES=gpu),
                                            stdout=log, stderr=subprocess.STDOUT))
        codes = [worker.wait() for worker in workers]
        assert not any(codes), f"{name}: a worker failed (exit codes {codes}); see {OUTPUT_DIR}/{name}.*.log"
        with target.open("a") as file:
            for part in range(len(gpus)):
                part_path = Path(str(target) + f".{part}")
                file.write(part_path.read_text() if part_path.exists() else "")
''', '''        run_workers(name, target, lambda part, parts, path: [
            VLLM_PYTHON, str(OUTPUT_DIR / "qwen_worker.py"), str(source), path, str(part), str(parts),
            str(6144 + 1024 + extra_context), *model])
''')
sub('''    source, target, kind, hub, revision = sys.argv[1:]
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [row for row in map(json.loads, open(source)) if row["id"] not in done]
''', '''    source, target, kind, part, parts, hub, revision = sys.argv[1:]
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [row for row in list(map(json.loads, open(source)))[int(part)::int(parts)] if row["id"] not in done]
''')
sub('''        with (OUTPUT_DIR / f"{name}.log").open("w") as log:
            subprocess.run([VLLM_PYTHON, str(OUTPUT_DIR / "compare_worker.py"), str(source), str(target), kind, *model],
                           check=True, stdout=log, stderr=subprocess.STDOUT)
''', '''        run_workers(name, target, lambda part, parts, path: [
            VLLM_PYTHON, str(OUTPUT_DIR / "compare_worker.py"), str(source), path, kind, str(part), str(parts), *model])
''')
for c in cells: compile("".join(c["source"]), "cell", "exec")
json.dump(nb, open(sys.argv[2], "w"), ensure_ascii=False, indent=1); print("wrote", sys.argv[2])
