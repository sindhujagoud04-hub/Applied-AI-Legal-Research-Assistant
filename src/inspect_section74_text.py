import json
from pathlib import Path

with Path("data/clean_corpus/documents.jsonl").open(encoding="utf-8") as f:
    for line in f:
        row = json.loads(line)
        if row.get("document_id") == "statute-contract-extract":
            text = row.get("text", "")
            for term in [
                "When a contract has been broken",
                "reasonable compensation",
                "74."
            ]:
                start = text.lower().find(term.lower())
                print("\nTERM:", term, "| OFFSET:", start)
                if start >= 0:
                    end = min(len(text), start + 1100)
                    print("EXACT TEXT:", repr(text[max(0, start-150):end]))
