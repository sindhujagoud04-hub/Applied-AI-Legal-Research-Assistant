import json
from pathlib import Path

REFERENCE_FILE = Path("data/evaluation/retrieval_reference_passages.jsonl")
HYBRID_FILE = Path("outputs/retrieval/hybrid_results.jsonl")
A_FILE = Path("outputs/reranker_final/reranker_A_C1_public_candidates.jsonl")
B_FILE = Path("outputs/reranker_final/reranker_B_C0_1_public_candidates.jsonl")
OUTPUT_DIR = Path("outputs/reranker_final")

OVERLAP_THRESHOLD = 0.50
TOP_K = 5


def load_jsonl(path):
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def passage_matches(candidate, reference):
    if candidate["document_id"] != reference["document_id"]:
        return False

    overlap = max(
        0,
        min(candidate["offset_end"], reference["offset_end"])
        - max(candidate["offset_start"], reference["offset_start"])
    )

    reference_length = reference["offset_end"] - reference["offset_start"]

    if reference_length <= 0:
        raise ValueError("Invalid reference span length.")

    return overlap / reference_length >= OVERLAP_THRESHOLD


def evaluate_passages(candidates, references):
    top = candidates[:TOP_K]
    matched_refs = set()
    first_relevant_rank = None

    for rank, candidate in enumerate(top, start=1):
        for ref_index, reference in enumerate(references):
            if ref_index not in matched_refs and passage_matches(candidate, reference):
                matched_refs.add(ref_index)
                if first_relevant_rank is None:
                    first_relevant_rank = rank

    recall = len(matched_refs) / len(references) if references else 0.0
    mrr = 1.0 / first_relevant_rank if first_relevant_rank else 0.0

    return {
        "recall_at_5": recall,
        "mrr_at_5": mrr,
        "matched_reference_count": len(matched_refs),
        "reference_count": len(references),
        "first_relevant_rank": first_relevant_rank
    }


def evaluate_documents(candidates, references):
    relevant_docs = {r["document_id"] for r in references}

    unique_docs = []
    seen = set()

    for candidate in candidates:
        doc_id = candidate["document_id"]
        if doc_id not in seen:
            seen.add(doc_id)
            unique_docs.append(candidate)

    top = unique_docs[:TOP_K]
    matched_docs = set()
    first_relevant_rank = None

    for rank, candidate in enumerate(top, start=1):
        doc_id = candidate["document_id"]
        if doc_id in relevant_docs:
            matched_docs.add(doc_id)
            if first_relevant_rank is None:
                first_relevant_rank = rank

    recall = len(matched_docs) / len(relevant_docs) if relevant_docs else 0.0
    mrr = 1.0 / first_relevant_rank if first_relevant_rank else 0.0

    return {
        "recall_at_5": recall,
        "mrr_at_5": mrr,
        "matched_document_count": len(matched_docs),
        "relevant_document_count": len(relevant_docs),
        "first_relevant_rank": first_relevant_rank
    }


def main():
    references = {
        row["query_id"]: row["relevant_passages"]
        for row in load_jsonl(REFERENCE_FILE)
    }

    hybrid = {
        row["query_id"]: row["results"]
        for row in load_jsonl(HYBRID_FILE)
    }

    model_a = {
        row["query_id"]: row["results"]
        for row in load_jsonl(A_FILE)
    }

    model_b = {
        row["query_id"]: row["results"]
        for row in load_jsonl(B_FILE)
    }

    query_ids = sorted(references)

    if not (
        set(query_ids) == set(hybrid)
        == set(model_a) == set(model_b)
    ):
        raise ValueError("Query IDs differ across references and result files.")

    methods = {
        "Hybrid": hybrid,
        "Reranker_A_C1": model_a,
        "Reranker_B_C0_1": model_b
    }

    report = {
        "experiment": "frozen_public_reranker_evaluation",
        "matching_rule": {
            "same_document_id": True,
            "minimum_reference_span_overlap": OVERLAP_THRESHOLD,
            "overlap_denominator": "reference_span_length",
            "count_each_reference_once": True,
            "document_scoring": "deduplicate document_id before top 5"
        },
        "reference_coverage": "known_positive_anchors_not_exhaustive",
        "top_k": TOP_K,
        "per_query": {},
        "averages": {}
    }

    for query_id in query_ids:
        refs = references[query_id]

        report["per_query"][query_id] = {}

        for method_name, result_map in methods.items():
            candidates = result_map[query_id]

            if len(candidates) != 20:
                raise ValueError(
                    f"{method_name} {query_id}: expected 20 candidates, "
                    f"found {len(candidates)}"
                )

            report["per_query"][query_id][method_name] = {
                "document_level": evaluate_documents(candidates, refs),
                "passage_level": evaluate_passages(candidates, refs),
                "top_5_passage_ids": [
                    c["passage_id"] for c in candidates[:5]
                ]
            }

    for method_name in methods:
        report["averages"][method_name] = {}

        for level in ["document_level", "passage_level"]:
            report["averages"][method_name][level] = {}

            for metric in ["recall_at_5", "mrr_at_5"]:
                values = [
                    report["per_query"][qid][method_name][level][metric]
                    for qid in query_ids
                ]

                report["averages"][method_name][level][metric] = (
                    sum(values) / len(values)
                )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIR / "public_evaluation_metrics.json"
    output_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("Public queries evaluated:", len(query_ids))
    print("Known positive reference anchors:", sum(len(v) for v in references.values()))
    print("Matching rule: same document + at least 50% reference-span overlap")
    print("Candidate pools: 20 per query for all three methods")
    print("\nAVERAGE METRICS")

    for method_name in methods:
        print("\n", method_name)

        for level in ["document_level", "passage_level"]:
            metrics = report["averages"][method_name][level]
            print(
                level,
                "| Recall@5:", round(metrics["recall_at_5"], 4),
                "| MRR@5:", round(metrics["mrr_at_5"], 4)
            )

    print("\nSaved:", output_path)
    print("PUBLIC EVALUATION COMPLETE")


if __name__ == "__main__":
    main()
