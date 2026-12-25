import json
from pathlib import Path

PASSAGES = Path("outputs/retrieval/passages.jsonl")
SPLITS = Path("data/clean_corpus/splits.jsonl")
OUTPUT = Path("data/evaluation/reranker_checked_pairs.jsonl")

question = (
    "When does an arbitration clause remain enforceable despite a dispute "
    "about breach or performance, and when does it fail because the "
    "underlying contract is challenged?"
)

positive = {
    "sc-f779aac6b4d00d4a_10354_11347":
        "Explains why an arbitration clause generally falls with an invalid underlying agreement.",
    "sc-f779aac6b4d00d4a_11147_12141":
        "Explains why a challenge that the contract never existed or was void from the beginning can invalidate its arbitration clause.",
    "sc-f779aac6b4d00d4a_11941_12937":
        "Distinguishes challenges to contract existence from disputes about breach or further performance.",
    "sc-f779aac6b4d00d4a_12737_13735":
        "Discusses challenges based on fraud, duress, essential error and the scope of arbitration."
}

negative = {
    "sc-a2ed0c333c005b26_35843_36842":
        "Discusses compensation under Section 74, not enforceability of an arbitration clause.",
    "sc-2a0201a6338e4e2f_28678_29675":
        "Discusses revisional jurisdiction under Section 115 CPC, not the validity of an arbitration clause.",
    "sc-3b7650ffed923dad_41372_42370":
        "Discusses criminal cheating and breach of contract, not arbitration-clause enforceability.",
    "sc-52db978f071281c1_8758_9715":
        "Discusses limitation objections during execution of an arbitration award, not whether the arbitration clause survives."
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
        if ("QTR02", passage_id) in existing_ids:
            raise ValueError(f"Passage already exists: {passage_id}")

        new_rows.append({
            "question_id": "QTR02",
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
print("Appended QTR02 pairs:", len(new_rows))
print("Total pairs:", len(all_rows))
print("Distinct questions:", len(set(x["question_id"] for x in all_rows)))
print("Positive:", sum(x["label"] == 1 for x in all_rows))
print("Negative:", sum(x["label"] == 0 for x in all_rows))
print("Distinct training families:", len(set(x["case_family_id"] for x in all_rows)))
