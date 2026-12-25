import json
import time
from pathlib import Path

BM25_FILE = Path("outputs/retrieval/bm25_results.jsonl")
DENSE_FILE = Path("outputs/retrieval/dense_results.jsonl")
OUTPUT_FILE = Path("outputs/retrieval/hybrid_results.jsonl")

RRF_K = 60
TOP_K = 20


def load_jsonl(path):
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def main():
    bm25_rows = load_jsonl(BM25_FILE)
    dense_rows = load_jsonl(DENSE_FILE)

    bm25_by_id = {row["query_id"]: row for row in bm25_rows}
    dense_by_id = {row["query_id"]: row for row in dense_rows}

    if set(bm25_by_id) != set(dense_by_id):
        raise ValueError("BM25 and Dense query IDs do not match.")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as output:
        for query_id in sorted(bm25_by_id):
            start_time = time.perf_counter()

            bm25_results = bm25_by_id[query_id]["results"]
            dense_results = dense_by_id[query_id]["top_results"]

            fused = {}

            for method, results in [
                ("BM25", bm25_results),
                ("Dense", dense_results)
            ]:
                for item in results:
                    passage_id = item["passage_id"]

                    if passage_id not in fused:
                        fused[passage_id] = {
                            "passage_id": passage_id,
                            "document_id": item["document_id"],
                            "title": item["title"],
                            "court": item.get("court"),
                            "decision_date": item.get("decision_date"),
                            "offset_start": item["offset_start"],
                            "offset_end": item["offset_end"],
                            "text": item["text"],
                            "rrf_score": 0.0,
                            "bm25_rank": None,
                            "dense_rank": None
                        }

                    fused[passage_id]["rrf_score"] += (
                        1.0 / (RRF_K + item["rank"])
                    )

                    if method == "BM25":
                        fused[passage_id]["bm25_rank"] = item["rank"]
                    else:
                        fused[passage_id]["dense_rank"] = item["rank"]

            ranked = sorted(
                fused.values(),
                key=lambda item: item["rrf_score"],
                reverse=True
            )[:TOP_K]

            for rank, item in enumerate(ranked, start=1):
                item["rank"] = rank
                item["rrf_score"] = round(item["rrf_score"], 8)

            elapsed_ms = (time.perf_counter() - start_time) * 1000

            result = {
                "query_id": query_id,
                "method": "Hybrid_RRF",
                "rrf_k": RRF_K,
                "candidate_pool_size": len(fused),
                "elapsed_ms": round(elapsed_ms, 3),
                "results": ranked
            }

            output.write(
                json.dumps(result, ensure_ascii=False) + "\n"
            )

            print(
                query_id,
                "| fused candidates:", len(fused),
                "| top result:", ranked[0]["document_id"] if ranked else "NONE",
                "| time:", round(elapsed_ms, 2), "ms"
            )

    print("\nHYBRID SEARCH COMPLETE")
    print("Saved:", OUTPUT_FILE)
    print("Top passages per query:", TOP_K)


if __name__ == "__main__":
    main()
