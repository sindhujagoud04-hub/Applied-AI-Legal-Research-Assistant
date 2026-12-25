
import json

AUDIT_FILE = "outputs/fact_audit.jsonl"

decisions = {
    112: "FACT",
    114: "FACT",
    116: "FACT",
    117: "FACT",
    120: "MULTI: DOCUMENT_STATUS + RECOMMENDATION",
    121: "FACT",
    124: "FACT",
    126: "FACT",
    127: "FACT",
    129: "FACT",
}

with open(AUDIT_FILE, "r", encoding="utf-8") as f:
    rows = [json.loads(line) for line in f]

for row in rows:
    if row["fact_id"] in decisions:
        row["reviewed_label"] = decisions[row["fact_id"]]
        row["review_status"] = "reviewed"

with open(AUDIT_FILE, "w", encoding="utf-8") as f:
    for row in rows:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

reviewed = sum(r["review_status"] == "reviewed" for r in rows)
pending = sum(r["review_status"] == "pending" for r in rows)

print("Saved review decisions.")
print("Total reviewed:", reviewed)
print("Remaining pending:", pending)
