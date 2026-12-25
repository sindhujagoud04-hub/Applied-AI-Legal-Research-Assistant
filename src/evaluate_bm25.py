import json
from pathlib import Path

RESULT_FILE = Path("outputs/retrieval/bm25_results.jsonl")
REFERENCE_FILE = Path("data/evaluation/retrieval_reference_passages.jsonl")
OUTPUT_FILE = Path("outputs/retrieval/bm25_evaluation.json")

def load_jsonl(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]

results = {x["query_id"]: x for x in load_jsonl(RESULT_FILE)}
references = load_jsonl(REFERENCE_FILE)

doc_recalls, doc_mrrs = [], []
passage_recalls, passage_mrrs = [], []
details = []

for ref_item in references:
    qid = ref_item["query_id"]
    result = results.get(qid)

    if result is None:
        continue

    refs = ref_item["relevant_passages"]
    retrieved = result["results"]

    unique_docs = []
    for item in retrieved:
        if item["document_id"] not in unique_docs:
            unique_docs.append(item["document_id"])

    relevant_docs = {r["document_id"] for r in refs}
    doc_ranks = [
        rank for rank, doc in enumerate(unique_docs, 1)
        if doc in relevant_docs
    ]

    doc_recall = len(set(unique_docs[:5]) & relevant_docs) / len(relevant_docs)
    doc_mrr = 1 / doc_ranks[0] if doc_ranks else 0.0

    matched_refs = set()
    passage_ranks = []

    for rank, item in enumerate(retrieved, 1):
        for ref_index, ref in enumerate(refs):
            overlap = (
                item["document_id"] == ref["document_id"]
                and item["offset_start"] < ref["offset_end"]
                and item["offset_end"] > ref["offset_start"]
            )
            if overlap:
                matched_refs.add(ref_index)
                passage_ranks.append(rank)

    passage_recall = len(matched_refs) / len(refs)
    passage_mrr = 1 / min(passage_ranks) if passage_ranks else 0.0

    doc_recalls.append(doc_recall)
    doc_mrrs.append(doc_mrr)
    passage_recalls.append(passage_recall)
    passage_mrrs.append(passage_mrr)

    details.append({
        "query_id": qid,
        "document_recall_at_5": doc_recall,
        "document_mrr_at_5": doc_mrr,
        "passage_anchor_recall_at_5": passage_recall,
        "passage_anchor_mrr_at_5": passage_mrr,
        "matched_reference_count": len(matched_refs),
        "total_reference_count": len(refs)
    })

    print(
        qid,
        "| Document Recall:", round(doc_recall, 3),
        "| Document MRR:", round(doc_mrr, 3),
        "| Passage Anchor Recall:", round(passage_recall, 3),
        "| Passage Anchor MRR:", round(passage_mrr, 3)
    )

def avg(values):
    return sum(values) / len(values) if values else 0.0

summary = {
    "method": "BM25",
    "queries_evaluated": len(details),
    "document_recall_at_5": avg(doc_recalls),
    "document_mrr_at_5": avg(doc_mrrs),
    "passage_anchor_recall_at_5": avg(passage_recalls),
    "passage_anchor_mrr_at_5": avg(passage_mrrs),
    "reference_limitation": "Known positive anchors only; not exhaustive.",
    "per_query": details
}

OUTPUT_FILE.write_text(json.dumps(summary, indent=2), encoding="utf-8")

print("\nCORRECTED BM25 SUMMARY")
for key in [
    "document_recall_at_5",
    "document_mrr_at_5",
    "passage_anchor_recall_at_5",
    "passage_anchor_mrr_at_5"
]:
    print(key, ":", round(summary[key], 4))

print("Saved:", OUTPUT_FILE)
