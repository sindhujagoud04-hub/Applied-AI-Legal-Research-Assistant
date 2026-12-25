import json
import hashlib
import numpy as np
import torch

from pathlib import Path
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

QUERY_FILE = Path("data/evaluation/retrieval_queries.jsonl")
HYBRID_FILE = Path("outputs/retrieval/hybrid_results.jsonl")
PASSAGE_FILE = Path("outputs/retrieval/passages.jsonl")
EMBEDDING_FILE = Path("outputs/retrieval/dense_embeddings.npy")

OUTPUT_DIR = Path("outputs/reranker_final")
MODEL_DIR = Path("models/reranker_final")

torch.set_num_threads(2)


def load_jsonl(path):
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def make_features(q, p):
    return np.concatenate([q, p, np.abs(q-p), q*p]).astype("float32")


def score_candidates(checkpoint_path, queries, hybrid, passage_vectors, encoder):
    checkpoint = torch.load(
        checkpoint_path,
        map_location="cpu",
        weights_only=False
    )

    query_texts = [q["question"] for q in queries]
    query_embeddings = encoder.encode(
        query_texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    ).astype("float32")

    query_lookup = {
        q["query_id"]: emb
        for q, emb in zip(queries, query_embeddings)
    }

    output = []

    for query in queries:
        query_id = query["query_id"]
        candidates = hybrid[query_id]["results"]
        q_vector = query_lookup[query_id]

        features = np.stack([
            make_features(
                q_vector,
                passage_vectors[candidate["passage_id"]]
            )
            for candidate in candidates
        ])

        mean = np.asarray(checkpoint["feature_mean"], dtype="float32")
        scale = np.asarray(checkpoint["feature_scale"], dtype="float32")
        scale[scale < 1e-8] = 1.0

        features = (features - mean) / scale

        weights = checkpoint["weights"]
        bias = checkpoint["bias"]

        logits = features @ weights + bias
        scores = (
            1.0 / (1.0 + np.exp(-np.clip(logits, -50, 50)))
        ).reshape(-1)

        ranked = []

        for candidate, score in zip(candidates, scores):
            item = dict(candidate)
            item["hybrid_original_rank"] = candidate["rank"]
            item["reranker_score"] = float(score)
            ranked.append(item)

        ranked.sort(
            key=lambda x: (-x["reranker_score"], x["hybrid_original_rank"])
        )

        for rank, item in enumerate(ranked, start=1):
            item["reranker_rank"] = rank

        output.append({
            "query_id": query_id,
            "method": checkpoint["model_name"],
            "candidate_pool_size": len(ranked),
            "results": ranked
        })

    return output


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    queries = load_jsonl(QUERY_FILE)
    hybrid_rows = load_jsonl(HYBRID_FILE)
    passages = load_jsonl(PASSAGE_FILE)
    embeddings = np.load(EMBEDDING_FILE)

    hybrid = {row["query_id"]: row for row in hybrid_rows}

    if len(queries) != 10 or len(hybrid) != 10:
        raise ValueError("Expected exactly 10 queries and 10 Hybrid result rows.")

    if set(q["query_id"] for q in queries) != set(hybrid):
        raise ValueError("Query IDs do not match Hybrid result IDs.")

    passage_vectors = {
        row["passage_id"]: embeddings[i]
        for i, row in enumerate(passages)
    }

    for query_id, row in hybrid.items():
        if len(row["results"]) != 20:
            raise ValueError(f"{query_id} does not have exactly 20 candidates.")

        for candidate in row["results"]:
            if candidate["passage_id"] not in passage_vectors:
                raise ValueError(
                    f"Missing embedding: {candidate['passage_id']}"
                )

    print("Queries:", len(queries))
    print("Hybrid candidate pools:", sum(len(x["results"]) for x in hybrid.values()))
    print("Candidate pool verification: PASSED")
    print("Loading encoder:", MODEL_NAME)

    encoder = SentenceTransformer(MODEL_NAME)

    configurations = [
        ("reranker_A_C1", MODEL_DIR / "reranker_A_C1.pt"),
        ("reranker_B_C0_1", MODEL_DIR / "reranker_B_C0_1.pt")
    ]

    for name, model_path in configurations:
        if not model_path.exists():
            raise FileNotFoundError(model_path)

        print("\nScoring with:", name)

        results = score_candidates(
            model_path, queries, hybrid, passage_vectors, encoder
        )

        output_path = OUTPUT_DIR / f"{name}_public_candidates.jsonl"

        with output_path.open("w", encoding="utf-8") as f:
            for row in results:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

        print("Saved:", output_path)
        print("Queries:", len(results))
        print("Candidates:", sum(len(r["results"]) for r in results))

    manifest = {
        "experiment": "frozen_reranker_candidate_scoring",
        "public_metrics_computed": False,
        "models": {
            name: sha256(path)
            for name, path in configurations
        },
        "hybrid_candidate_file_sha256": sha256(HYBRID_FILE),
        "query_file_sha256": sha256(QUERY_FILE),
        "candidate_pool": "Same 20 Hybrid passages per query for both models",
        "total_candidates_per_model": 200
    }

    manifest_path = OUTPUT_DIR / "frozen_scoring_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8"
    )

    print("\nFROZEN CANDIDATE SCORING COMPLETE")
    print("Manifest:", manifest_path)
    print("Public evaluation metrics: NOT COMPUTED")


if __name__ == "__main__":
    main()
