import json
from pathlib import Path
from collections import Counter, defaultdict

pairs_file = Path("data/evaluation/reranker_checked_pairs.jsonl")
passages_file = Path("outputs/retrieval/passages.jsonl")
splits_file = Path("data/clean_corpus/splits.jsonl")

pairs = [json.loads(x) for x in pairs_file.read_text(encoding="utf-8").splitlines() if x.strip()]
passages = {x["passage_id"]: x for x in map(json.loads, passages_file.read_text(encoding="utf-8").splitlines())}
splits = {x["document_id"]: x for x in map(json.loads, splits_file.read_text(encoding="utf-8").splitlines())}

errors = []
seen = set()
question_labels = defaultdict(Counter)
families = set()
statuses = Counter()

for row in pairs:
    key = (row["question_id"], row["passage_id"])
    if key in seen:
        errors.append(f"Duplicate pair: {key}")
    seen.add(key)

    p = passages.get(row["passage_id"])
    if p is None:
        errors.append(f"Missing passage: {row['passage_id']}")
        continue

    for field in ("document_id", "case_family_id", "offset_start", "offset_end"):
        if row[field] != p[field]:
            errors.append(f"{field} mismatch: {row['passage_id']}")

    if row["passage_text"] != p["text"]:
        errors.append(f"Passage text mismatch: {row['passage_id']}")

    split = splits.get(row["document_id"], {}).get("split")
    if split != "train" or row["split"] != "train":
        errors.append(f"Non-training row: {row['passage_id']} ({split})")

    if row["label"] not in (0, 1):
        errors.append(f"Invalid label: {row['passage_id']}")

    question_labels[row["question_id"]][row["label"]] += 1
    families.add(row["case_family_id"])
    statuses[row.get("review_status", "MISSING")] += 1

print("Total pairs:", len(pairs))
print("Distinct questions:", len(question_labels))
print("Positive:", sum(x["label"] == 1 for x in pairs))
print("Negative:", sum(x["label"] == 0 for x in pairs))
print("Training families:", len(families))
print("Review statuses:", dict(statuses))

print("\nPer-question counts:")
for q, counts in sorted(question_labels.items()):
    print(q, "positive:", counts[1], "negative:", counts[0])

print("\nIntegrity errors:", len(errors))
for error in errors[:20]:
    print("ERROR:", error)

if errors:
    print("\nAUDIT FAILED")
else:
    print("\nSTRUCTURAL AUDIT PASSED")
