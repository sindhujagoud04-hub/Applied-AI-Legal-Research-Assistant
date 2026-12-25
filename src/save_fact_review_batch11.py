
import json

AUDIT_FILE = "outputs/fact_audit.jsonl"

decisions = {
    130: "FACT",
    133: "FACT",
    135: "MULTI: DOCUMENT_STATUS + RECOMMENDATION",
    136: "FACT",
    138: "MULTI: FACT + DOCUMENT_STATUS",
    141: "FACT",
    143: "RECOMMENDATION",
    144: "RECOMMENDATION",
    147: "MULTI: FACT + DOCUMENT_STATUS",
    148: "FACT",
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
