import json
from pathlib import Path

PASSAGES = Path("outputs/retrieval/passages.jsonl")
SPLITS = Path("data/clean_corpus/splits.jsonl")
OUTPUT = Path("data/evaluation/reranker_checked_pairs.jsonl")

question = (
    "What is the legal difference between assigning contractual benefits "
    "and assigning a claim for damages arising from breach of contract?"
)

positive = {
    "sc-f779aac6b4d00d4a_34226_35224":
        "Directly distinguishes assignable contractual benefits from non-assignable claims for damages.",
    "sc-f779aac6b4d00d4a_33427_34426":
        "Explains that an arbitration clause does not by itself prevent assignment of an otherwise assignable contract.",
    "sc-f779aac6b4d00d4a_32635_33627":
        "Discusses whether contractual rights under a sale-of-goods agreement are personal or assignable.",
    "sc-f779aac6b4d00d4a_35024_36019":
        "Discusses assignment of the right to receive contractual payment and related obligations."
}

negative = {
    "sc-a2ed0c333c005b26_35843_36842":
        "Discusses reasonable compensation under Section 74, not assignment of contractual rights.",
    "sc-2a0201a6338e4e2f_28678_29675":
        "Discusses revisional jurisdiction under Section 115 CPC.",
    "sc-3b7650ffed923dad_41372_42370":
        "Discusses the distinction between civil breach and criminal cheating.",
    "sc-52db978f071281c1_8758_9715":
        "Discusses limitation objections in execution of an arbitration award."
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
        if ("QTR05", passage_id) in existing_ids:
            raise ValueError(f"Duplicate QTR05 passage: {passage_id}")

        new_rows.append({
            "question_id": "QTR05",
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
print("Appended QTR05 pairs:", len(new_rows))
print("Total pairs:", len(all_rows))
print("Distinct questions:", len(set(x["question_id"] for x in all_rows)))
print("Positive:", sum(x["label"] == 1 for x in all_rows))
print("Negative:", sum(x["label"] == 0 for x in all_rows))
print("Distinct training families:", len(set(x["case_family_id"] for x in all_rows)))
