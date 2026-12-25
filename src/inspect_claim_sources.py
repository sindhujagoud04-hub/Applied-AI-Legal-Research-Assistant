import json
from pathlib import Path

checks = [
    ("matter-a-petition", "outputs/document_processing/private/matter-a/documents.jsonl"),
    ("matter-a-response", "outputs/document_processing/private/matter-a/documents.jsonl"),
    ("matter-b-note", "outputs/document_processing/private/matter-b/documents.jsonl"),
    ("sc-796c056cd27c4167", "data/clean_corpus/documents.jsonl"),
]

for doc_id, filename in checks:
    p = Path(filename)
    print("\n", "=" * 70)
    print("LOOKUP:", doc_id, "| FILE EXISTS:", p.exists())
    if not p.exists():
        continue

    for line in p.open(encoding="utf-8"):
        row = json.loads(line)
        if row.get("document_id") == doc_id:
            print("KEYS:", list(row.keys()))
            print("MATCH:", json.dumps(row, ensure_ascii=False)[:1400])
            break
    else:
        print("DOCUMENT ID NOT FOUND")

