import json

AUDIT_FILE = "outputs/fact_audit.jsonl"

decisions = {
    41: "FACT",
    42: "FACT",
    44: "FACT",
    46: "FACT",
    48: "FACT",
    49: "FACT",
    52: "MULTI: DOCUMENT_STATUS + RECOMMENDATION",
    53: "FACT",
    54: "FACT",
    56: "FACT"
}

with open(AUDIT_FILE, "r", encoding="utf-8") as file:
    records = [json.loads(line) for line in file]

for record in records:
    fact_id = record["fact_id"]

    if fact_id in decisions:
        record["reviewed_label"] = decisions[fact_id]
        record["review_status"] = "reviewed"

        if fact_id == 52:
            record["review_note"] = (
                "Split required: legal team has not seen the draft = "
                "DOCUMENT_STATUS; wants to review it first = RECOMMENDATION."
            )
        else:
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