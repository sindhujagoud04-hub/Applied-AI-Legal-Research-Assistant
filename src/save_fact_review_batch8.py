
import json

AUDIT_FILE = "outputs/fact_audit.jsonl"

decisions = {
    72: "FACT",
    76: "FACT",
    79: "FACT",
    81: "FACT",
    82: "FACT",
    83: "FACT",
    87: "MULTI: DOCUMENT_STATUS + RECOMMENDATION",
    88: "FACT",
    92: "FACT",
    93: "FACT",
}

with open(AUDIT_FILE, "r", encoding="utf-8") as f:
    rows = [json.loads(line) for line in f]

for row in rows:
    fact_id = row["fact_id"]

    if fact_id in decisions:
        row["reviewed_label"] = decisions[fact_id]
        row["review_status"] = "reviewed"

with open(AUDIT_FILE, "w", encoding="utf-8") as f:
    for row in rows:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

reviewed = sum(r["review_status"] == "reviewed" for r in rows)
pending = sum(r["review_status"] == "pending" for r in rows)

print("Saved review decisions.")
print("Total reviewed:", reviewed)
print("Remaining pending:", pending)
