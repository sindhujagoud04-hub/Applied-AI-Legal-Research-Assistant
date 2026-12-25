import json

TARGETS = [166, 167, 168, 170, 173, 174, 176, 177, 178, 179]

with open("outputs/train_examples.jsonl", encoding="utf-8") as f:
    examples = [json.loads(line) for line in f]

facts = [x for x in examples if x["label"] == "FACT"]

with open("data/meetings/train.jsonl", encoding="utf-8") as f:
    meetings = [json.loads(line) for line in f]

meeting_map = {m["meeting_id"]: m for m in meetings}

for fact_id in TARGETS:
    item = facts[fact_id - 1]
    meeting = meeting_map[item["meeting_id"]]

    spans = sorted(
        meeting["spans"],
        key=lambda x: x["offset_start"]
    )

    index = next(
        i for i, span in enumerate(spans)
        if span["span_id"] == item["span_id"]
    )

    print("\n" + "=" * 70)
    print("FACT ID:", fact_id)
    print("MEETING:", item["meeting_id"])

    for i in range(max(0, index - 2), min(len(spans), index + 3)):
        s = spans[i]
        print(
            f"\n{s['span_id']} | {s['turn_id']} | "
            f"{s['label']}\n{s['text']}"
        )