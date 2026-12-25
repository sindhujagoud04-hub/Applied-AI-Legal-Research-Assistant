import json
from pathlib import Path

checks = {
    "C03": ("matter-a-response", 307, 360),
    "C07": ("matter-b-note", 295, 391),
}

p = Path("outputs/document_processing/private/matter-a/documents.jsonl")
a = {r["document_id"]: r for r in [
    json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()
]}

p = Path("outputs/document_processing/private/matter-b/documents.jsonl")
b = {r["document_id"]: r for r in [
    json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()
]}

sources = {**a, **b}

for claim_id, (doc_id, start, end) in checks.items():
    row = sources[doc_id]
    page = row["pages"][0]["text"]
    print("\n", "=" * 60)
    print(claim_id, "|", doc_id)
    print("LENGTH:", len(page))
    print("EXPECTED OFFSETS:", start, end)
    print("ACTUAL SLICE:", repr(page[start:end]))
    print("AROUND OFFSET:", repr(page[max(0,start-60):end+60]))
    phrase = "INR 480,000 was paid"
    if claim_id == "C07":
        phrase = "INR 160,000 was paid"
    pos = page.find(phrase)
    print("PHRASE POSITION:", pos)
    if pos >= 0:
        print("PHRASE CONTEXT:", repr(page[pos-80:pos+180]))
