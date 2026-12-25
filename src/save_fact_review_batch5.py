import json

AUDIT_FILE = "outputs/fact_audit.jsonl"

decisions = {
    24: "FACT",
    26: "FACT",
    27: "FACT",
    28: "FACT",
    31: "FACT",
    32: "FACT",
    34: "FACT",
    35: "FACT",
    38: "MULTI: DOCUMENT_STATUS + RECOMMENDATION",
    39: "FACT"
}

with open(AUDIT_FILE, "r", encoding="utf-8") as file:
    records = [json.loads(line) for line in file]

for record in records:
    fact_id = record["fact_id"]

    if fact_id in decisions:
        record["reviewed_label"] = decisions[fact_id]
        record["review_status"] = "reviewed"

        if fact_id == 38:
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