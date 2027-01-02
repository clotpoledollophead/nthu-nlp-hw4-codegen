# %% [markdown]
## 10. Step 7: which descriptions keep the collection's own wording?

The train and dev descriptions are short sentences such as "Write a function to find the gcd of the given array elements." Many test descriptions have this wording too, but others were rewritten into one exact sentence that also says how the result looks. The two kinds need different evidence. A short description leaves conventions open (which item comes first, one string or a list), and there it helps to know how the authors of the collection usually write such functions. An exact description has to be read closely.

Coder-7B tells the two kinds apart, without a list of tasks and without looking at any answer. It reads 45 random train and dev descriptions as a list and gives the log-probability of the description as the next item; then it does the same after 45 random test descriptions. The score is the difference per token, averaged over six lists of each kind. A description never follows a list that contains it. The border is fixed by the train and dev descriptions themselves: 90% of them have to count as own wording.

# %%
WORDING_WORKER = r'''
# Generative AI usage: written with help from Claude (Anthropic).
import json, random, sys

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, DynamicCache

LISTS, LIST_SIZE, BATCH = 6, 45, 16


def main():
    source, target, name, revision = sys.argv[1:]
    groups = json.load(open(source))  # {"own": {task_id: description}, "test": {task_id: description}}
    everything = {**groups["own"], **groups["test"]}
    tokenizer = AutoTokenizer.from_pretrained(name, revision=revision)
    model = AutoModelForCausalLM.from_pretrained(name, revision=revision, dtype=torch.bfloat16).to("cuda").eval()
    logs = {task_id: {"own": [], "test": []} for task_id in everything}
    for group, pool in groups.items():
        for number in range(LISTS):
            listed = random.Random(f"{group}{number}").sample(sorted(pool), LIST_SIZE)
            head = tokenizer.encode("Task descriptions of one collection:\n"
                                    + "".join(f"- {pool[task_id]}\n" for task_id in listed) + "-",
                                    add_special_tokens=False)
            items = [(task_id, tokenizer.encode(f" {text}\n", add_special_tokens=False))
                     for task_id, text in everything.items() if task_id not in listed]
            items.sort(key=lambda item: len(item[1]))
            with torch.inference_mode():
                past = model(input_ids=torch.tensor([head], device="cuda"), use_cache=True, logits_to_keep=1)
                first = past.logits[0, -1].float().log_softmax(-1).cpu()
                layers = [(layer.keys, layer.values) for layer in past.past_key_values.layers]
                for start in range(0, len(items), BATCH):  # all items of a batch continue the same list
                    batch = items[start:start + BATCH]
                    longest = max(len(ids) for _, ids in batch)
                    cache = DynamicCache()
                    for index, (keys, values) in enumerate(layers):
                        cache.update(keys.expand(len(batch), -1, -1, -1), values.expand(len(batch), -1, -1, -1), index)
                    ids = torch.tensor([x + [x[-1]] * (longest - len(x)) for _, x in batch], device="cuda")
                    mask = torch.ones(len(batch), len(head) + longest, dtype=torch.long, device="cuda")
                    logits = model(input_ids=ids, attention_mask=mask, past_key_values=cache, use_cache=True).logits
                    later = logits[:, :-1].float().log_softmax(-1).gather(-1, ids[:, 1:, None])[..., 0].cpu()
                    for row, (task_id, x) in enumerate(batch):
                        total = first[x[0]].item() + later[row, :len(x) - 1].sum().item()
                        logs[task_id][group].append(total / len(x))
    json.dump(logs, open(target, "w"))


if __name__ == "__main__":
    main()
'''
(OUTPUT_DIR / "wording_worker.py").write_text(WORDING_WORKER)


def description(row):
    text = " ".join(row["prompt"].split("\n\nImplement")[0].split())
    return re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", text)


CODER_REVISION = "c03e6d358207e414f1eca0bb1891e29f1db0e242"
CODER_VLLM = (CODER, CODER_REVISION)
wording_path = OUTPUT_DIR / "wording_out.json"
if not wording_path.exists():
    source = OUTPUT_DIR / "wording_in.json"
    source.write_text(json.dumps({"own": {row["task_id"]: description(row) for row in TRAIN + DEV},
                                  "test": {row["task_id"]: description(row) for row in TEST}}))
    with (OUTPUT_DIR / "wording.log").open("w") as log:
        subprocess.run([VLLM_PYTHON, str(OUTPUT_DIR / "wording_worker.py"), str(source), str(wording_path),
                        *CODER_VLLM], check=True, stdout=log, stderr=subprocess.STDOUT)
WORDING = {task_id: sum(logs["own"]) / len(logs["own"]) - sum(logs["test"]) / len(logs["test"])
           for task_id, logs in json.loads(wording_path.read_text()).items() if logs["own"] and logs["test"]}
labelled_scores = sorted(WORDING[row["task_id"]] for row in TRAIN + DEV if row["task_id"] in WORDING)
BORDER = labelled_scores[len(labelled_scores) // 10]
OWN_WORDING = {row["task_id"] for row in TEST if WORDING[row["task_id"]] >= BORDER}
print(f"Own wording: {len(OWN_WORDING)} of {len(TEST)} test descriptions (border {BORDER:+.3f})")
