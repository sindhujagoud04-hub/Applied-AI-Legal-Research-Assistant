import json
from pathlib import Path

audit_file = Path("outputs/fact_audit.jsonl")

decisions = {
    193: "FACT",
    195: "FACT",
    196: "DOCUMENT_STATUS",
    199: "FACT",
    200: "FACT",
    201: "FACT",
    202: "DOCUMENT_STATUS",
    204: "DOCUMENT_STATUS",
    206: "DOCUMENT_STATUS",
    208: "FACT",
    210: "DOCUMENT_STATUS",
    212: "FACT",
}

rows = [
    json.loads(line)
    for line in audit_file.open(encoding="utf-8")
]

for row in rows:
    fact_id = row["fact_id"]

    if fact_id in decisions and row["review_status"] == "pending":
        row["reviewed_label"] = decisions[fact_id]
        row["review_status"] = "reviewed"

with audit_file.open("w", encoding="utf-8") as file:
    for row in rows:
        file.write(json.dumps(row, ensure_ascii=False) + "\n")

reviewed = sum(r["review_status"] == "reviewed" for r in rows)
pending = sum(r["review_status"] == "pending" for r in rows)

print("Saved review decisions.")
print("Total reviewed:", reviewed)
print("Remaining pending:", pending)