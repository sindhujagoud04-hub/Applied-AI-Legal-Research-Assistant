import json

AUDIT_FILE = "outputs/fact_audit.jsonl"

decisions = {
    57: "FACT",
    58: "FACT",
    60: "RECOMMENDATION",
    61: "FACT",
    64: "FACT",
    66: "FACT",
    67: "MULTI: DOCUMENT_STATUS + RECOMMENDATION",
    68: "FACT",
    70: "FACT",
    71: "FACT"
}

with open(AUDIT_FILE, "r", encoding="utf-8") as file:
    records = [json.loads(line) for line in file]

for record in records:
    fact_id = record["fact_id"]

    if fact_id in decisions:
        record["reviewed_label"] = decisions[fact_id]
        record["review_status"] = "reviewed"

        if fact_id == 67:
            record["review_note"] = (
                "Split required: legal team has not seen the draft = "
                "DOCUMENT_STATUS; wants to review it first = RECOMMENDATION."
            )
        elif fact_id == 60:
            record["review_note"] = (
                "Precautionary proposed approach; RECOMMENDATION."
            )
        else:
            record["review_note"] = (
                "Reviewed against neighboring annotations and annotation guide."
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