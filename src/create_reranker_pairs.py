import json
from pathlib import Path

PASSAGES = Path("outputs/retrieval/passages.jsonl")
OUTPUT = Path("data/evaluation/reranker_checked_pairs.jsonl")

positive_ids = {
    "sc-a2ed0c333c005b26_35843_36842": "Explains that Section 74 compensation requires loss or damage caused by breach.",
    "sc-a2ed0c333c005b26_38234_39231": "Explains reasonable compensation and the requirement of legal injury.",
    "sc-a2ed0c333c005b26_37437_38434": "Explains the reasonable-compensation limit and maximum stipulated amount.",
    "sc-a2ed0c333c005b26_50185_51184": "Explains Sections 73 and 74 and the circumstances in which proof of actual loss is needed.",
}

negative_ids = {
    "sc-2a0201a6338e4e2f_28678_29675": "Discusses revisional jurisdiction under Section 115 CPC, not Section 74 compensation.",
    "sc-2a0201a6338e4e2f_30274_31263": "Discusses limits on High Court revision in arbitration proceedings.",
    "sc-3b7650ffed923dad_41372_42370": "Discusses criminal cheating and breach of trust, not contractual compensation under Section 74.",
    "sc-52db978f071281c1_8758_9715": "Discusses limitation objections in execution of an arbitration award.",
}

question = "Under Section 74 of the Indian Contract Act, how should a court determine reasonable compensation when a contract specifies a sum payable for breach?"

passages = {
    p["passage_id"]: p
    for p in map(json.loads, PASSAGES.read_text(encoding="utf-8").splitlines())
}

split_rows = {
    x["document_id"]: x
    for x in map(json.loads, Path("data/clean_corpus/splits.jsonl").read_text(encoding="utf-8").splitlines())
}

records = []

for label, mapping in [(1, positive_ids), (0, negative_ids)]:
    for passage_id, reason in mapping.items():
        p = passages[passage_id]
        source_split = split_rows[p["document_id"]]["split"]

        if source_split != "train":
            raise ValueError(f"Non-training document used: {passage_id} ({source_split})")

        records.append({
            "question_id": "QTR01",
            "question": question,
            "passage_id": p["passage_id"],
            "document_id": p["document_id"],
            "case_family_id": p["case_family_id"],
            "offset_start": p["offset_start"],
            "offset_end": p["offset_end"],
            "passage_text": p["text"],
            "label": label,
            "reason": reason,
            "split": "train",
            "review_status": "assistant_proposed_pending_user_verification"
        })

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(
    "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in records),
    encoding="utf-8"
)

print("CREATED:", OUTPUT)
print("Question count:", len(set(x["question_id"] for x in records)))
print("Pair count:", len(records))
print("Positive:", sum(x["label"] == 1 for x in records))
print("Negative:", sum(x["label"] == 0 for x in records))
print("Distinct training families:", len(set(x["case_family_id"] for x in records)))
