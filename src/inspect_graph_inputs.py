import json
from pathlib import Path

files = [
    "data/evaluation/retrieval_queries.jsonl",
    "data/evaluation/retrieval_reference_passages.jsonl",
    "outputs/retrieval/passages.jsonl",
    "outputs/retrieval/hybrid_results.jsonl",
]

for name in files:
    p = Path(name)
    print("\n" + "=" * 75)
    print("FILE:", name, "| EXISTS:", p.exists())
    if not p.exists():
        continue

    with p.open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            if line.strip():
                row = json.loads(line)
                print("ROW", i + 1, "KEYS:", list(row.keys()))
                print("SAMPLE:", json.dumps(row, ensure_ascii=False)[:1800])
                break

print("\nHYBRID SCRIPT")
p = Path("src/hybrid_search.py")
if p.exists():
    print(p.read_text(encoding="utf-8")[:9000])
