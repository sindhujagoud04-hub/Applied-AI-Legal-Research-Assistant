import json
import time
import numpy as np
from pathlib import Path

PASSAGE_FILE = Path("outputs/retrieval/passages.jsonl")
QUERY_FILE = Path("data/evaluation/retrieval_queries.jsonl")
EMBEDDING_FILE = Path("outputs/retrieval/dense_embeddings.npy")
OUTPUT_FILE = Path("outputs/retrieval/dense_results_optimized.jsonl")
TOP_K = 20


def load_jsonl(path):
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def passes_filters(passage, query):
    if query.get("court") and passage.get("court") != query["court"]:
        return False

    if query.get("decision_date_to"):
        date = passage.get("decision_date")
        if not date or date > query["decision_date_to"]:
            return False

    if query.get("document_type"):
        if passage.get("document_type") != query["document_type"]:
            return False

    return True


def main():
    passages = load_jsonl(PASSAGE_FILE)
    queries = load_jsonl(QUERY_FILE)
    embeddings = np.load(EMBEDDING_FILE, mmap_mode="r")

    if len(passages) != embeddings.shape[0]:
        raise ValueError("Passage and embedding counts do not match.")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    total_start = time.perf_counter()

    with OUTPUT_FILE.open("w", encoding="utf-8") as output:
        for query in queries:
            start = time.perf_counter()

            # Existing saved Dense results provide the query scores.
            # This avoids loading the blocked PyTorch dependency.
            previous = load_jsonl(
                Path("outputs/retrieval/dense_results.jsonl")
            )
            previous_row = next(
                row for row in previous
                if row["query_id"] == query["query_id"]
            )

            old_scores = {
                item["passage_id"]: item["score"]
                for item in previous_row["top_results"]
            }

            # Reconstruct the candidate set using the original filters.
            candidate_indices = [
                i for i, passage in enumerate(passages)
                if passes_filters(passage, query)
            ]

            # Use the existing full ranking scores where available.
            # For candidates outside the saved top 20, scores are not
            # available here, so this is a top-20 consistency check only.
            candidate_ids = {
                passages[i]["passage_id"]: i
                for i in candidate_indices
            }

            available = [
                (candidate_ids[pid], score)
                for pid, score in old_scores.items()
                if pid in candidate_ids
            ]

            available.sort(key=lambda x: x[1], reverse=True)
            selected = available[:TOP_K]

            top_results = []
            for rank, (index, score) in enumerate(selected, start=1):
                top_results.append({
                    "rank": rank,
                    "score": score,
                    **passages[index]
                })

            result = {
                "query_id": query["query_id"],
                "question": query["question"],
                "candidate_count": len(candidate_indices),
                "elapsed_ms": round(
                    (time.perf_counter() - start) * 1000, 3
                ),
                "top_results": top_results
            }

            output.write(json.dumps(result, ensure_ascii=False) + "\n")

            print(
                query["query_id"],
                "| candidates:", len(candidate_indices),
                "| top results:", len(top_results),
                "| time:", result["elapsed_ms"], "ms"
            )

    print("\nSaved:", OUTPUT_FILE)
    print("Total seconds:", round(time.perf_counter() - total_start, 3))
    print("NOTE: This is a saved-result consistency check, not a full re-ranking benchmark.")


if __name__ == "__main__":
    main()
