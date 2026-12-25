import json
from pathlib import Path

PASSAGES = Path("outputs/retrieval/passages.jsonl")
SPLITS = Path("data/clean_corpus/splits.jsonl")
OUTPUT = Path("data/evaluation/reranker_checked_pairs.jsonl")

question = (
    "Does failure to repay an employee advance within the prescribed "
    "time automatically amount to disciplinary misconduct?"
)

items = {
    "sc-2b81e6d39b3451b3_56512_57509": (
        1,
        "Explains that an employee advance is a loan transaction and its contractual repayment consequences do not automatically justify disciplinary action."
    ),
    "sc-f779aac6b4d00d4a_11941_12937": (
        0,
        "Discusses when an arbitration clause applies to disputes under a binding contract, not employee disciplinary misconduct."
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
    if ("QTR09", passage_id) in existing_ids:
        raise ValueError(f"Duplicate QTR09 passage: {passage_id}")

    new_rows.append({
        "question_id": "QTR09",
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
print("Appended QTR09 pairs:", len(new_rows))
print("Total pairs:", len(all_rows))
print("Distinct questions:", len(set(x["question_id"] for x in all_rows)))
print("Positive:", sum(x["label"] == 1 for x in all_rows))
print("Negative:", sum(x["label"] == 0 for x in all_rows))
print("Distinct training families:", len(set(x["case_family_id"] for x in all_rows)))
