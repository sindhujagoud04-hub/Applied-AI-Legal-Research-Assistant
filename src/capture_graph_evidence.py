import json
import re
from pathlib import Path

wanted = {
    "sc-796c056cd27c4167",
    "sc-7e4e483983b04ca5",
    "sc-2438a5933b0f5db1",
    "sc-efbf193a24e75f12",
    "sc-abaf0e20b5b849c1",
    "sc-ab2a746e4d3deaf9",
    "statute-contract-extract"
}

patterns = {
    "section_74": r"(?:section\s*74|\bs\.\s*74\b)",
    "section_73": r"(?:section\s*73|\bs\.\s*73\b)",
    "fateh_chand": r"Fateh\s+Chand",
    "boghara_polyfab": r"Boghara\s+Polyfab",
    "section_74_statute": r"74\.\s*When a contract has been broken"
}

with Path("data/clean_corpus/documents.jsonl").open(encoding="utf-8") as f:
    for line in f:
        row = json.loads(line)
        doc_id = row.get("document_id")
        if doc_id not in wanted:
            continue

        body = row.get("text") or ""
        print("\n" + "=" * 85)
        print("DOC:", doc_id, "|", row.get("title"))

        labels = (
            ["section_74_statute"] if doc_id == "statute-contract-extract"
            else ["section_74", "section_73", "fateh_chand", "boghara_polyfab"]
        )

        shown = 0
        for label in labels:
            for match in re.finditer(patterns[label], body, flags=re.I):
                start = max(0, match.start() - 140)
                end = min(len(body), match.end() + 260)
                print(f"\nEDGE EVIDENCE: {label}")
                print(f"EXACT OFFSETS: {start}-{end}")
                print(body[start:end].replace("\n", " "))
                shown += 1
                if shown >= 5:
                    break
            if shown >= 5:
                break
