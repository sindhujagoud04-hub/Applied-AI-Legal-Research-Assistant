import json
from pathlib import Path
from collections import Counter

PASSAGES = Path("outputs/retrieval/passages.jsonl")
SPLITS = Path("data/clean_corpus/splits.jsonl")
OUTPUT = Path("data/evaluation/reranker_validation_pairs.jsonl")

questions = {
    "QVAL01": {
        "question": "When can an arbitration clause be invoked despite a signed no-demand certificate and an alleged full-and-final settlement?",
        "positive": {
            "sc-d49d61fc4803b680_21492_22487":
                "Explains that the arbitration clause can be invoked where a genuine dispute remains about pressure and settlement."
        },
        "negative": {
            "sc-20b8205f2493d30c_15117_16112":
                "Discusses the calculation of interest under Section 34 CPC, not the survival of an arbitration clause."
        }
    },
    "QVAL02": {
        "question": "What evidence supported the contractor's claim that a no-demand certificate was signed under pressure rather than voluntarily?",
        "positive": {
            "sc-d49d61fc4803b680_20694_21692":
                "Explains that the contractor had made a contemporaneous written protest about being compelled to sign the certificate."
        },
        "negative": {
            "sc-d49d61fc4803b680_797_1793":
                "Reproduces the no-demand certificate wording but does not establish whether it was signed voluntarily or under pressure."
        }
    },
    "QVAL03": {
        "question": "Under Section 34 CPC, can future interest after institution of a suit be calculated on capitalised pre-suit interest?",
        "positive": {
            "sc-20b8205f2493d30c_15117_16112":
                "Explains that after the suit is filed, the court must separate principal from capitalised interest when calculating subsequent interest."
        },
        "negative": {
            "sc-20b8205f2493d30c_10334_11332":
                "Presents the bank's argument that capitalised interest should be treated as principal, rather than the court's conclusion."
        }
    }
}

passages = {
    p["passage_id"]: p
    for p in map(json.loads, PASSAGES.read_text(encoding="utf-8").splitlines())
}
splits = {
    x["document_id"]: x
    for x in map(json.loads, SPLITS.read_text(encoding="utf-8").splitlines())
}

rows = []

for qid, item in questions.items():
    for label, group in [(1, item["positive"]), (0, item["negative"])]:
        for passage_id, reason in group.items():
            if passage_id not in passages:
                raise ValueError(f"Missing passage: {passage_id}")

            p = passages[passage_id]
            doc_id = p["document_id"]
            split = splits.get(doc_id, {}).get("split")

            if split != "dev":
                raise ValueError(
                    f"Expected dev document, got {split}: {doc_id}"
                )

            rows.append({
                "question_id": qid,
                "question": item["question"],
                "passage_id": passage_id,
                "document_id": doc_id,
                "case_family_id": p["case_family_id"],
                "offset_start": p["offset_start"],
                "offset_end": p["offset_end"],
                "passage_text": p["text"],
                "label": label,
                "reason": reason,
                "split": "dev",
                "review_status": "assistant_proposed_pending_user_verification"
            })

OUTPUT.write_text(
    "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows),
    encoding="utf-8"
)

print("Validation pairs:", len(rows))
print("Questions:", len(set(x["question_id"] for x in rows)))
print("Dev families:", len(set(x["case_family_id"] for x in rows)))
print("Positive:", sum(x["label"] == 1 for x in rows))
print("Negative:", sum(x["label"] == 0 for x in rows))
print("Per-question:", dict(
    (q, dict(Counter(x["label"] for x in rows if x["question_id"] == q)))
    for q in questions
))
print("Saved to:", OUTPUT)
