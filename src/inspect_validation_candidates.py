import json
from pathlib import Path

FILE = Path("outputs/retrieval/passages.jsonl")
docs = {
    "sc-d49d61fc4803b680",
    "sc-20b8205f2493d30c"
}

rows = [
    json.loads(x)
    for x in FILE.read_text(encoding="utf-8").splitlines()
]

terms = [
    "certificate", "coercion", "pressure", "arbitration",
    "interest", "compound", "capitalisation", "capitalization",
    "section 34", "bank", "limitation"
]

for doc in sorted(docs):
    print("\n" + "=" * 80)
    print("DOCUMENT:", doc)
    selected = [
        p for p in rows
        if p["document_id"] == doc
        and any(term in p["text"].lower() for term in terms)
    ]
    for p in selected[:15]:
        print("\nID:", p["passage_id"])
        print(p["text"])
