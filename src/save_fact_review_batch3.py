import json

AUDIT_FILE = "outputs/fact_audit.jsonl"

decisions = {
    1: "FACT",
    2: "FACT",
    3: "FACT",
    4: "FACT",
    5: "FACT",
    6: "FACT",
    7: "FACT",
    9: "FACT",
    10: "FACT",
    11: "FACT"
}

with open(AUDIT_FILE, "r", encoding="utf-8") as file:
    records = [json.loads(line) for line in file]

for record in records:
    fact_id = record["fact_id"]

    if fact_id in decisions:
        record["reviewed_label"] = decisions[fact_id]
        record["review_status"] = "reviewed"
        record["review_note"] = (
            "Reviewed against surrounding meeting annotations "
            "and annotation guide; original FACT label retained."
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