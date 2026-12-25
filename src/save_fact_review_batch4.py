import json

AUDIT_FILE = "outputs/fact_audit.jsonl"

decisions = {
    12: "FACT",
    13: "FACT",
    14: "FACT",
    15: "FACT",
    16: "FACT",
    17: "FACT",
    18: "FACT",
    19: "FACT",
    20: "FACT",
    23: "FACT"
}

with open(AUDIT_FILE, "r", encoding="utf-8") as file:
    records = [json.loads(line) for line in file]

for record in records:
    fact_id = record["fact_id"]

    if fact_id in decisions:
        record["reviewed_label"] = decisions[fact_id]
        record["review_status"] = "reviewed"
        record["review_note"] = (
            "Original FACT label retained after contextual review."
        )

with open(AUDIT_FILE, "w", encoding="utf-8") as file:
    for record in records:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")

reviewed = sum(
    record["review_status"] == "reviewed"
    for record in records
)

print("Saved review decisions.")
print("Total reviewed:", reviewed)
print("Remaining pending:", len(records) - reviewed)