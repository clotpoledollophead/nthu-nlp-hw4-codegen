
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
