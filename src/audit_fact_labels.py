import json
from pathlib import Path

FILE = Path("outputs/fact_audit.jsonl")

with open(FILE, "r", encoding="utf-8") as f:
    records = [json.loads(line) for line in f]

decisions = {
    8: "MULTI: DOCUMENT_STATUS + RECOMMENDATION",
    21: "MULTI: DOCUMENT_STATUS + RECOMMENDATION",
    22: "DOCUMENT_STATUS"
}

for record in records:
    fact_id = record["fact_id"]

    if fact_id in decisions:
        record["reviewed_label"] = decisions[fact_id]
        record["review_status"] = "reviewed"

with open(FILE, "w", encoding="utf-8") as f:
    for record in records:
        f.write(json.dumps(record) + "\n")

print("Context-based decisions saved:")

for fact_id, label in decisions.items():
    print(f"FACT ID {fact_id}: {label}")

print(
    "\nTotal reviewed:",
    sum(r["review_status"] == "reviewed" for r in records)
)

print(
    "Remaining pending:",
    sum(r["review_status"] == "pending" for r in records)
)