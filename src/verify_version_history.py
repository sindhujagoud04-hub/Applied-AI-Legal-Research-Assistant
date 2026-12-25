import json
from pathlib import Path

p = Path("outputs/document_processing/private/matter-a/documents.jsonl")
rows = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]

versions = {
    d["version_id"]: d
    for d in rows
    if d["document_id"] == "matter-a-response"
}

for version in ["v1", "v2"]:
    doc = versions[version]
    print("\nVERSION:", version)
    print("Revision of:", doc.get("revision_of"))
    print("SHA256:", doc.get("sha256"))
    print("Payment statement:")

    for line in doc["text"].splitlines():
        if "paid on" in line:
            print(line.strip())

print("\nVERSION HISTORY CHECK:")
print("Both versions preserved:", set(versions) == {"v1", "v2"})
print("V2 revises V1:", versions["v2"].get("revision_of") == "v1")
