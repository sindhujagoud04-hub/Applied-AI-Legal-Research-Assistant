import json
from pathlib import Path

audit_file = Path("outputs/fact_audit.jsonl")

decisions = {
    166: "FACT",
    167: "MULTI: DOCUMENT_STATUS + RECOMMENDATION",
    168: "FACT",
    170: "FACT",
    173: "FACT",
    174: "FACT",
    176: "FACT",
    177: "FACT",
    178: "DOCUMENT_STATUS",
    179: "FACT",
}

rows = [
    json.loads(line)
    for line in audit_file.open(encoding="utf-8")
]

for row in rows:
    fact_id = row["fact_id"]

    if fact_id in decisions:
        if row["review_status"] == "pending":
            row["reviewed_label"] = decisions[fact_id]
            row["review_status"] = "reviewed"

with audit_file.open("w", encoding="utf-8") as file:
    for row in rows:
        file.write(json.dumps(row, ensure_ascii=False) + "\n")

reviewed = sum(
    row["review_status"] == "reviewed"
    for row in rows
)

pending = sum(
    row["review_status"] == "pending"
    for row in rows
)

print("Saved review decisions.")
print("Total reviewed:", reviewed)
print("Remaining pending:", pending)