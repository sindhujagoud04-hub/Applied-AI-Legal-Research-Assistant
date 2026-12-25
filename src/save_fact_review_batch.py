import json

AUDIT_FILE = "outputs/fact_audit.jsonl"

decisions = {
    36: "DOCUMENT_STATUS",
    51: "DOCUMENT_STATUS",
    74: "DOCUMENT_STATUS",
    85: "FACT",
    90: "FACT",
    94: "DOCUMENT_STATUS",
    99: "DOCUMENT_STATUS"
}

with open(AUDIT_FILE, "r", encoding="utf-8") as file:
    records = [json.loads(line) for line in file]

for record in records:
    fact_id = record["fact_id"]

    if fact_id in decisions:
        record["reviewed_label"] = decisions[fact_id]
        record["review_status"] = "reviewed"
        record["review_note"] = (
            "Reviewed against original neighboring annotations "
            "and the supplied annotation guide."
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