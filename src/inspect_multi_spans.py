import json

audit = [
    json.loads(line)
    for line in open("outputs/fact_audit.jsonl", encoding="utf-8")
]

train_examples = [
    json.loads(line)
    for line in open("outputs/train_examples.jsonl", encoding="utf-8")
]

original = [
    json.loads(line)
    for line in open("data/meetings/train.jsonl", encoding="utf-8")
]

fact_examples = [
    row for row in train_examples if row["label"] == "FACT"
]

multi_ids = {
    row["fact_id"]
    for row in audit
    if str(row["reviewed_label"]).startswith("MULTI:")
}

print("ORIGINAL MEETING KEYS:")
print(list(original[0].keys()))

print("\nORIGINAL MEETING SAMPLE:")
print(original[0])

print("\nMULTI-LABEL SPAN MAPPING:")

for fact_id in sorted(multi_ids):
    example = fact_examples[fact_id - 1]

    print("\nFACT ID:", fact_id)
    print("MEETING:", example["meeting_id"])
    print("SPAN:", example["span_id"])
    print("TEXT:", example["text"])