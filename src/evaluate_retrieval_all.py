import json
from pathlib import Path

ROOT = Path("outputs/retrieval")

FILES = {
    "BM25": ROOT / "bm25_results.jsonl",
    "Dense": ROOT / "dense_results.jsonl",
    "Hybrid": ROOT / "hybrid_results.jsonl"
}

REFERENCE_FILE = Path("data/evaluation/retrieval_reference_passages.jsonl")
OUTPUT_FILE = ROOT / "retrieval_comparison.json"


def load_jsonl(path):
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def normalize_results(method, row):
    if method == "Dense":
        return row["top_results"]
    return row["results"]


def anchor_matches(passage, anchor):
    same_document = passage["document_id"] == anchor["document_id"]

    overlaps = (
        passage["offset_start"] < anchor["offset_end"]
        and passage["offset_end"] > anchor["offset_start"]
    )

    return same_document and overlaps


def evaluate_query(results, anchors):
    # Document-level ranking: first occurrence of each document.
    unique_documents = []
    seen_documents = set()

    for passage in results:
        doc_id = passage["document_id"]

        if doc_id not in seen_documents:
            seen_documents.add(doc_id)
            unique_documents.append(doc_id)

    relevant_documents = {
        anchor["document_id"] for anchor in anchors
    }

    top_documents = unique_documents[:5]

    relevant_document_ranks = [
        rank
        for rank, doc_id in enumerate(unique_documents, start=1)
        if doc_id in relevant_documents
    ]

    document_recall = (
        len(set(top_documents) & relevant_documents)
        / len(relevant_documents)
    )

    document_mrr = (
        1.0 / relevant_document_ranks[0]
        if relevant_document_ranks and relevant_document_ranks[0] <= 5
        else 0.0
    )

    # Passage-anchor ranking: count each anchor only once.
    matched_anchor_ranks = []

    for anchor in anchors:
        for rank, passage in enumerate(results[:5], start=1):
            if anchor_matches(passage, anchor):
                matched_anchor_ranks.append(rank)
                break

    passage_recall = len(matched_anchor_ranks) / len(anchors)

    first_relevant_rank = (
        min(matched_anchor_ranks)
        if matched_anchor_ranks else None
    )

    passage_mrr = (
        1.0 / first_relevant_rank
        if first_relevant_rank is not None
        else 0.0
    )

    return {
        "document_recall_at_5": round(document_recall, 4),
        "document_mrr_at_5": round(document_mrr, 4),
        "passage_anchor_recall_at_5": round(passage_recall, 4),
        "passage_anchor_mrr_at_5": round(passage_mrr, 4),
        "unique_documents_in_top20": len(unique_documents),
        "matched_anchor_count": len(matched_anchor_ranks),
        "total_anchor_count": len(anchors)
    }


def main():
    references = load_jsonl(REFERENCE_FILE)

    reference_by_id = {
        row["query_id"]: row
        for row in references
    }

    all_results = {}
    summary = {}

    for method, path in FILES.items():
        rows = load_jsonl(path)

        results_by_id = {
            row["query_id"]: normalize_results(method, row)
            for row in rows
        }

        if set(results_by_id) != set(reference_by_id):
            raise ValueError(
                f"{method}: query IDs do not match reference IDs."
            )

        method_results = {}

        for query_id in sorted(reference_by_id):
            reference = reference_by_id[query_id]

            if reference["review_status"] != "exact_source_passages_checked":
                raise ValueError(f"Unchecked reference: {query_id}")

            anchors = reference["relevant_passages"]

            metrics = evaluate_query(
                results_by_id[query_id],
                anchors
            )

            method_results[query_id] = metrics

            print(
                method, query_id,
                "| Doc Recall:", metrics["document_recall_at_5"],
                "| Doc MRR:", metrics["document_mrr_at_5"],
                "| Anchor Recall:", metrics["passage_anchor_recall_at_5"],
                "| Anchor MRR:", metrics["passage_anchor_mrr_at_5"]
            )

        metric_names = [
            "document_recall_at_5",
            "document_mrr_at_5",
            "passage_anchor_recall_at_5",
            "passage_anchor_mrr_at_5"
        ]

        summary[method] = {
            metric: round(
                sum(row[metric] for row in method_results.values())
                / len(method_results),
                4
            )
            for metric in metric_names
        }

        all_results[method] = method_results

    output = {
        "evaluation_policy": {
            "document_cutoff": 5,
            "passage_cutoff": 5,
            "document_deduplication": "First occurrence by document_id",
            "passage_anchor_match": "Same document_id and overlapping source offsets",
            "anchor_counting": "Each reference anchor counted once",
            "reference_limitation": "Known positive anchors, not exhaustive relevance judgements",
            "legal_status": "Historical passage relevance only; no current-law certification"
        },
        "per_query": all_results,
        "macro_average": summary
    }

    OUTPUT_FILE.write_text(
        json.dumps(output, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\n========== RETRIEVAL COMPARISON ==========")

    for method, metrics in summary.items():
        print("\n", method)
        for metric, value in metrics.items():
            print(metric, ":", value)

    print("\nSaved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
