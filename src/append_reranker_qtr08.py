import json
from pathlib import Path

PASSAGES = Path("outputs/retrieval/passages.jsonl")
SPLITS = Path("data/clean_corpus/splits.jsonl")
OUTPUT = Path("data/evaluation/reranker_checked_pairs.jsonl")

question = (
    "When does an arbitration clause become unenforceable because "
    "the underlying contract is void or nonexistent?"
)

positive = {
    "sc-f779aac6b4d00d4a_10354_11347":
        "Explains that when the underlying agreement is invalid, its arbitration clause is also invalid.",
    "sc-f779aac6b4d00d4a_11147_12141":
        "Distinguishes disputes about whether a contract ever existed or was void from disputes under an admitted binding contract."
}

negative = {
    "sc-a2ed0c333c005b26_35843_36842":
        "Discusses reasonable compensation under Section 74, not validity of arbitration clauses.",
    "sc-3b7650ffed923dad_41372_42370":
        "Discusses criminal cheating and dishonest intention at the inception of a transaction."
}

passages = {
    p["passage_id"]: p
    for p in map(json.loads, PASSAGES.read_text(encoding="utf-8").splitlines())
}
splits = {
    x["document_id"]: x
    for x in map(json.loads, SPLITS.read_text(encoding="utf-8").splitlines())
}
existing = [
    json.loads(line)
    for line in OUTPUT.read_text(encoding="utf-8").splitlines()
    if line.strip()
]
existing_ids = {(x["question_id"], x["passage_id"]) for x in existing}

new_rows = []
for label, items in [(1, positive), (0, negative)]:
    for passage_id, reason in items.items():
        if passage_id not in passages:
            raise ValueError(f"Missing passage: {passage_id}")
        p = passages[passage_id]
        doc_id = p["document_id"]
        split = splits[doc_id]["split"]
        if split != "train":
            raise ValueError(f"Not a training document: {doc_id} ({split})")
        if ("QTR08", passage_id) in existing_ids:
            raise ValueError(f"Duplicate QTR08 passage: {passage_id}")

        new_rows.append({
            "question_id": "QTR08",
            "question": question,
            "passage_id": passage_id,
            "document_id": doc_id,
            "case_family_id": p["case_family_id"],
            "offset_start": p["offset_start"],
            "offset_end": p["offset_end"],
            "passage_text": p["text"],
            "label": label,
            "reason": reason,
            "split": split,
            "review_status": "assistant_proposed_pending_user_verification"
        })

with OUTPUT.open("a", encoding="utf-8") as f:
    for row in new_rows:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

all_rows = existing + new_rows
print("Appended QTR08 pairs:", len(new_rows))
print("Total pairs:", len(all_rows))
print("Distinct questions:", len(set(x["question_id"] for x in all_rows)))
print("Positive:", sum(x["label"] == 1 for x in all_rows))
print("Negative:", sum(x["label"] == 0 for x in all_rows))
print("Distinct training families:", len(set(x["case_family_id"] for x in all_rows)))
