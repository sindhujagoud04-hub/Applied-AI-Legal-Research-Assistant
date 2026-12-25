import json
from pathlib import Path

FILE = Path("outputs/retrieval/passages.jsonl")
rows = [json.loads(x) for x in FILE.read_text(encoding="utf-8").splitlines()]

targets = {
    "sc-d49d61fc4803b680": (12000, 23000),
    "sc-20b8205f2493d30c": (15000, 26000)
}

for doc, (low, high) in targets.items():
    print("\n" + "=" * 90)
    print("DOCUMENT:", doc)
    selected = sorted(
        [p for p in rows if p["document_id"] == doc
         and low <= p["offset_start"] <= high],
        key=lambda p: p["offset_start"]
    )
    for p in selected:
        print("\nID:", p["passage_id"])
        print(p["text"])
