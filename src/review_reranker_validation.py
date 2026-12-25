import json
from pathlib import Path

file = Path("data/evaluation/reranker_validation_pairs.jsonl")

for row in map(json.loads, file.read_text(encoding="utf-8").splitlines()):
    print("\n" + "=" * 80)
    print("QUESTION:", row["question_id"], "-", row["question"])
    print("LABEL:", "POSITIVE" if row["label"] == 1 else "NEGATIVE")
    print("DOCUMENT:", row["document_id"])
    print("PASSAGE:", row["passage_id"])
    print("REASON:", row["reason"])
    print("TEXT:")
    print(row["passage_text"])
