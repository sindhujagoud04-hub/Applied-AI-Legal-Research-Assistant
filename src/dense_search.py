import json
import time
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

ROOT = Path(".")
PASSAGE_FILE = ROOT / "outputs/retrieval/passages.jsonl"
QUERY_FILE = ROOT / "data/evaluation/retrieval_queries.jsonl"
EMBEDDING_FILE = ROOT / "outputs/retrieval/dense_embeddings.npy"
OUTPUT_FILE = ROOT / "outputs/retrieval/dense_results.jsonl"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 20


def load_jsonl(path):
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def passes_filters(passage, query):
    if query.get("court"):
        if passage.get("court") != query["court"]:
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
    embeddings = np.load(EMBEDDING_FILE)

    if len(passages) != embeddings.shape[0]:
        raise ValueError("Passage and embedding counts do not match.")

    print("Passages:", len(passages))
    print("Queries:", len(queries))
    print("Loading query embedding model:", MODEL_NAME)

    model = SentenceTransformer(MODEL_NAME)
    results = []

    for query in queries:
        start_time = time.perf_counter()

        query_text = query["question"]

        query_embedding = model.encode(
            [query_text],
            convert_to_numpy=True,
            normalize_embeddings=True
        ).astype("float32")[0]

        scores = embeddings @ query_embedding

        candidate_indices = [
            i for i, passage in enumerate(passages)
            if passes_filters(passage, query)
        ]

        ranked_indices = sorted(
            candidate_indices,
            key=lambda i: float(scores[i]),
            reverse=True
        )

        top_results = []

        for rank, index in enumerate(ranked_indices[:TOP_K], start=1):
            passage = passages[index]

            top_results.append({
                "rank": rank,
                "score": round(float(scores[index]), 6),
                **passage
            })

        elapsed_ms = (time.perf_counter() - start_time) * 1000

        results.append({
            "query_id": query["query_id"],
            "question": query_text,
            "candidate_count": len(candidate_indices),
            "elapsed_ms": round(elapsed_ms, 2),
            "top_results": top_results
        })

        top_id = (
            top_results[0]["document_id"]
            if top_results else "NONE"
        )

        print(
            query["query_id"],
            "| candidates:", len(candidate_indices),
            "| top result:", top_id,
            "| time:", round(elapsed_ms, 2), "ms"
        )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for result in results:
            file.write(json.dumps(result, ensure_ascii=False) + "\n")

    print("\nDENSE SEARCH COMPLETE")
    print("Saved:", OUTPUT_FILE)
    print("Top passages per query:", TOP_K)


if __name__ == "__main__":
    main()
