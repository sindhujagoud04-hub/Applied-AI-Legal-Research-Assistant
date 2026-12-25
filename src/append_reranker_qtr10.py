import json
from pathlib import Path

PASSAGES = Path("outputs/retrieval/passages.jsonl")
SPLITS = Path("data/clean_corpus/splits.jsonl")
OUTPUT = Path("data/evaluation/reranker_checked_pairs.jsonl")

question = (
    "Can an executing court reopen matters that should have been "
    "challenged before an arbitration award was made a rule of court?"
)

items = {
    "sc-52db978f071281c1_7964_8958": (
        1,
        "Explains that an executing court cannot go behind the decree or reopen objections that should have been raised before the award became a court decree."
    ),
    "sc-a2ed0c333c005b26_35843_36842": (
        0,
        "Discusses reasonable compensation under Section 74, not the finality or execution of an arbitration award decree."
    )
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
]
existing_ids = {(x["question_id"], x["passage_id"]) for x in existing}

new_rows = []
for passage_id, (label, reason) in items.items():
    if passage_id not in passages:
        raise ValueError(f"Missing passage: {passage_id}")
    p = passages[passage_id]
    doc_id = p["document_id"]
    split = splits[doc_id]["split"]
    if split != "train":
        raise ValueError(f"Not a training document: {doc_id} ({split})")
    if ("QTR10", passage_id) in existing_ids:
        raise ValueError(f"Duplicate QTR10 passage: {passage_id}")

    new_rows.append({
        "question_id": "QTR10",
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
print("Appended QTR10 pairs:", len(new_rows))
print("Total pairs:", len(all_rows))
print("Distinct questions:", len(set(x["question_id"] for x in all_rows)))
print("Positive:", sum(x["label"] == 1 for x in all_rows))
print("Negative:", sum(x["label"] == 0 for x in all_rows))
print("Distinct training families:", len(set(x["case_family_id"] for x in all_rows)))
