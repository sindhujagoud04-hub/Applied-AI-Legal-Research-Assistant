import json
from pathlib import Path

wanted = {
    "sc-796c056cd27c4167",
    "sc-7e4e483983b04ca5",
    "sc-2438a5933b0f5db1",
    "sc-efbf193a24e75f12",
    "sc-4c4284c9c3e39208",
    "sc-abaf0e20b5b849c1",
    "sc-8fcec41b4f558d04",
    "sc-cda23a965265eca6",
    "sc-ab2a746e4d3deaf9",
    "statute-contract-extract"
}

path = Path("data/clean_corpus/documents.jsonl")
found = {}

with path.open(encoding="utf-8") as f:
    for line in f:
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("document_id") in wanted:
            found[row["document_id"]] = row

print("MATCHED RECORDS:", len(found), "/", len(wanted))

for doc_id in sorted(wanted):
    print("\n" + "=" * 70)
    print("DOCUMENT:", doc_id)
    row = found.get(doc_id)
    if not row:
        print("NOT FOUND")
        continue

    for key, value in row.items():
        if key not in ("text", "content", "full_text"):
            print(f"{key}: {value}")

    body = row.get("text") or row.get("content") or row.get("full_text") or ""
    print("TEXT LENGTH:", len(body))
    print("TEXT PREVIEW:", body[:500].replace("\n", " "))
