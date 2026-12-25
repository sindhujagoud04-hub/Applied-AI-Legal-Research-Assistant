import json
import re
import time
from pathlib import Path

from rank_bm25 import BM25Okapi

PASSAGE_FILE = Path("outputs/retrieval/passages.jsonl")
QUERY_FILE = Path("data/evaluation/retrieval_queries.jsonl")
OUTPUT_FILE = Path("outputs/retrieval/bm25_results.jsonl")


def tokenize(text):
    return re.findall(r"[a-z]+|\d+(?:[./-]\d+)*", text.lower())


def load_jsonl(path):
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def apply_filters(passages, query):
    results = passages

    court = query.get("court")
    if court:
        results = [p for p in results if p.get("court") == court]

    date_to = query.get("decision_date_to")
    if date_to:
        results = [
            p for p in results
            if p.get("decision_date")
            and p["decision_date"] <= date_to
        ]

    document_type = query.get("document_type")
    if document_type:
        results = [
            p for p in results
            if p.get("document_type") == document_type
        ]

    return results


def main():
    passages = load_jsonl(PASSAGE_FILE)
    queries = load_jsonl(QUERY_FILE)

    print("Loading BM25 index...")
    tokenized_corpus = [tokenize(p["text"]) for p in passages]
    bm25 = BM25Okapi(tokenized_corpus)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as output:
        for query in queries:
            start_time = time.perf_counter()

            candidates = apply_filters(passages, query)

            if not candidates:
                print(query["query_id"], "NO CANDIDATES")
                continue

            candidate_indices = [
                i for i, p in enumerate(passages)
                if p in candidates
            ]

            tokens = tokenize(query["question"])
            scores = bm25.get_scores(tokens)

            ranked = sorted(
                candidate_indices,
                key=lambda i: scores[i],
                reverse=True
            )[:20]

            elapsed_ms = (time.perf_counter() - start_time) * 1000

            result = {
                "query_id": query["query_id"],
                "method": "BM25",
                "candidate_count": len(candidates),
                "elapsed_ms": round(elapsed_ms, 3),
                "results": []
            }

            for rank, index in enumerate(ranked, start=1):
                p = passages[index]

                result["results"].append({
                    "rank": rank,
                    "score": float(scores[index]),
                    "passage_id": p["passage_id"],
                    "document_id": p["document_id"],
                    "title": p["title"],
                    "court": p.get("court"),
                    "decision_date": p.get("decision_date"),
                    "offset_start": p["offset_start"],
                    "offset_end": p["offset_end"],
                    "text": p["text"]
                })

            output.write(json.dumps(result, ensure_ascii=False) + "\n")

            print(
                query["query_id"],
                "| candidates:", len(candidates),
                "| top result:", result["results"][0]["document_id"],
                "| time:", round(elapsed_ms, 2), "ms"
            )

    print("\nBM25 SEARCH COMPLETE")
    print("Saved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
