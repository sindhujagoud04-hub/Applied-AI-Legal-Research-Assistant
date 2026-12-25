import json
from pathlib import Path

p = Path("outputs/document_processing/private/matter-a/documents.jsonl")
rows = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]

for d in rows:
    if d["document_id"] == "matter-a-response":
        print("\nVERSION:", d["version_id"])
        text = d["text"]

        for phrase in ["paid on", "corrects the payment date"]:
            pos = text.find(phrase)
            if pos != -1:
                print("\n", text[max(0, pos-100):pos+250].replace("\n", " "))
