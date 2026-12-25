import json
from pathlib import Path

audit = [
    json.loads(line)
    for line in open("outputs/fact_audit.jsonl", encoding="utf-8")
]

examples = [
    json.loads(line)
    for line in open("outputs/train_examples.jsonl", encoding="utf-8")
]

meetings = [
    json.loads(line)
    for line in open("data/meetings/train.jsonl", encoding="utf-8")
]

example_by_id = {
    row["fact_id"]: next(
        (
            e for e in examples
            if e["meeting_id"] == row["meeting_id"]
            and e["span_id"] == row["span_id"]
        ),
        None
    )
    for row in []
}

# FACT IDs are positions among FACT-labelled training examples.
fact_examples = [e for e in examples if e["label"] == "FACT"]

meeting_lookup = {m["meeting_id"]: m for m in meetings}

for record in audit:
    if not str(record["reviewed_label"]).startswith("MULTI:"):
        continue

    fact_id = record["fact_id"]
    example = fact_examples[fact_id - 1]
    meeting = meeting_lookup[example["meeting_id"]]

    span = next(
        s for s in meeting["spans"]
        if s["span_id"] == example["span_id"]
    )

    source_path = Path(meeting["source_file"])
    source_text = source_path.read_text(encoding="utf-8")

    start = span["offset_start"]
    end = span["offset_end"]
    extracted = source_text[start:end]

    print("\nFACT ID:", fact_id)
    print("MEETING:", meeting["meeting_id"])
    print("SPAN:", span["span_id"])
    print("OFFSETS:", start, end)
    print("SOURCE MATCH:", extracted == span["text"])
    print("ORIGINAL TEXT:", repr(span["text"]))