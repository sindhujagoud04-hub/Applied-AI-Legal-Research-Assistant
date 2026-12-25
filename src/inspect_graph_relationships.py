import json
import re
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

patterns = [
    r"section\s*74", r"\bs\.\s*74\b", r"section\s*73",
    r"fateh\s+chand", r"maula\s+bux", r"saw\s+pipes",
    r"r\.?\s*l\.?\s*kalathia", r"boghara\s+polyfab",
    r"no[\s-]*due\s+certificate", r"full\s+and\s+final"
]

with Path("data/clean_corpus/documents.jsonl").open(encoding="utf-8") as f:
    for line in f:
        row = json.loads(line)
        doc_id = row.get("document_id")
        if doc_id not in wanted:
            continue

        body = row.get("text") or ""
        print("\n" + "=" * 90)
        print(doc_id, "|", row.get("title"))

        count = 0
        seen = set()
        for pattern in patterns:
            for match in re.finditer(pattern, body, flags=re.I):
                start = max(0, match.start() - 180)
                end = min(len(body), match.end() + 220)
                key = (start, end)
                if key in seen:
                    continue
                seen.add(key)
                print(f"\nMATCH: {match.group()}")
                print(f"OFFSETS: {start}-{end}")
                print(body[start:end].replace("\n", " "))
                count += 1
                if count >= 8:
                    break
            if count >= 8:
                break
        print("MATCHES SHOWN:", count)
