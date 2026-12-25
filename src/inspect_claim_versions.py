import json
from pathlib import Path

for line in Path("data/references/claim_checks.jsonl").read_text(encoding="utf-8").splitlines():
    row = json.loads(line)
    if row["claim_id"] in ("C03", "C07"):
        print("\n", "=" * 65)
        print("CLAIM:", row["claim_id"])
        print(json.dumps(row, ensure_ascii=False, indent=2))

print("\nRESPONSE VERSIONS:")
p = Path("outputs/document_processing/private/matter-a/documents.jsonl")
for line in p.read_text(encoding="utf-8").splitlines():
    row = json.loads(line)
    if row["document_id"] == "matter-a-response":
        print({
            "document_id": row["document_id"],
            "version_id": row.get("version_id"),
            "path": row.get("path"),
            "sha256": row.get("sha256"),
            "active_at_start": row.get("active_at_start"),
            "revision_of": row.get("revision_of"),
            "text_length": len(row["pages"][0]["text"])
        })
