import json
from pathlib import Path

PASSAGES = Path("outputs/retrieval/passages.jsonl")
SPLITS = Path("data/clean_corpus/splits.jsonl")
OUTPUT = Path("data/evaluation/reranker_checked_pairs.jsonl")

question = (
    "When can a High Court interfere under Section 115 CPC "
    "with a lower court's order in arbitration proceedings?"
)

positive = {
    "sc-2a0201a6338e4e2f_27882_28878":
        "Explains that revision is generally unavailable against interlocutory orders and where an alternative appeal is available.",
    "sc-2a0201a6338e4e2f_28678_29675":
        "Explains that Section 115 revision is limited to jurisdictional errors rather than ordinary factual or legal errors.",
    "sc-2a0201a6338e4e2f_29475_30474":
        "Explains the meaning of illegality and material irregularity in the exercise of revisional jurisdiction.",
    "sc-2a0201a6338e4e2f_30274_31263":
        "Applies the limits on Section 115 revision to the lower court's order in arbitration proceedings."
}

negative = {
    "sc-a2ed0c333c005b26_35843_36842":
        "Discusses compensation under Section 74 of the Contract Act, not revisional jurisdiction.",
    "sc-f779aac6b4d00d4a_11941_12937":
        "Discusses when an arbitration clause survives a dispute about breach or performance.",
    "sc-3b7650ffed923dad_41372_42370":
        "Discusses criminal cheating and dishonest intention in contractual transactions.",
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
        if ("QTR03", passage_id) in existing_ids:
            raise ValueError(f"Duplicate QTR03 passage: {passage_id}")

        new_rows.append({
            "question_id": "QTR03",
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
print("Appended QTR03 pairs:", len(new_rows))
print("Total pairs:", len(all_rows))
print("Distinct questions:", len(set(x["question_id"] for x in all_rows)))
print("Positive:", sum(x["label"] == 1 for x in all_rows))
print("Negative:", sum(x["label"] == 0 for x in all_rows))
print("Distinct training families:", len(set(x["case_family_id"] for x in all_rows)))
