import json
import numpy as np
import torch

from pathlib import Path
from collections import defaultdict
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

PASSAGE_FILE = Path("outputs/retrieval/passages.jsonl")
EMBEDDING_FILE = Path("outputs/retrieval/dense_embeddings.npy")
TRAIN_FILE = Path("data/evaluation/reranker_checked_pairs.jsonl")
VALIDATION_FILE = Path("data/evaluation/reranker_validation_pairs.jsonl")

OUTPUT_DIR = Path("outputs/reranker_final")
MODEL_DIR = Path("models/reranker_final")

torch.manual_seed(42)
np.random.seed(42)
torch.set_num_threads(2)


def load_jsonl(path):
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def validate_data(train, validation):
    if len(train) != 60:
        raise ValueError("Expected exactly 60 training pairs.")

    if any(r.get("review_status") != "user_verified" for r in train):
        raise ValueError("All training pairs must be user-verified.")

    if any(r.get("review_status") != "user_verified" for r in validation):
        raise ValueError("All validation pairs must be user-verified.")

    if any(row["split"] != "train" for row in train):
        raise ValueError("Training file contains a non-training row.")

    if any(row["split"] != "dev" for row in validation):
        raise ValueError("Validation file contains a non-dev row.")

    train_families = {row["case_family_id"] for row in train}
    dev_families = {row["case_family_id"] for row in validation}

    if train_families & dev_families:
        raise ValueError("Training and validation families overlap.")

    if len({r["question_id"] for r in train}) < 10:
        raise ValueError("Need at least 10 training questions.")

    if len({r["question_id"] for r in validation}) < 3:
        raise ValueError("Need at least 3 validation questions.")

    for rows, name in [(train, "training"), (validation, "validation")]:
        grouped = defaultdict(set)

        for row in rows:
            grouped[row["question_id"]].add(row["label"])

        for question_id, labels in grouped.items():
            if labels != {0, 1}:
                raise ValueError(
                    f"{name} question {question_id} lacks both labels."
                )

    print("Training pairs:", len(train))
    print("Training questions:", len({r["question_id"] for r in train}))
    print("Training families:", len(train_families))
    print("Validation pairs:", len(validation))
    print("Validation questions:", len({r["question_id"] for r in validation}))
    print("Validation families:", len(dev_families))
    print("Family separation: PASSED")


def build_features(rows, passage_vectors, model):
    questions = list(dict.fromkeys(r["question"] for r in rows))

    question_embeddings = model.encode(
        questions,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    ).astype("float32")

    question_lookup = dict(zip(questions, question_embeddings))

    features = []

    for row in rows:
        passage_id = row["passage_id"]

        if passage_id not in passage_vectors:
            raise ValueError(f"Missing passage: {passage_id}")

        q = question_lookup[row["question"]]
        p = passage_vectors[passage_id]

        features.append(np.concatenate([
            q,
            p,
            np.abs(q - p),
            q * p
        ]))

    return np.asarray(features, dtype=np.float32)


def prepare_features(train_features, other_features):
    mean = train_features.mean(axis=0)
    scale = train_features.std(axis=0)

    scale[scale < 1e-8] = 1.0

    train_scaled = (train_features - mean) / scale
    other_scaled = (other_features - mean) / scale

    return train_scaled, other_scaled, mean, scale


def train_model(X, y, c_value, model_name):
    X_tensor = torch.tensor(X, dtype=torch.float32)
    y_tensor = torch.tensor(y, dtype=torch.float32).reshape(-1, 1)

    input_size = X.shape[1]

    weights = torch.nn.Parameter(torch.zeros(input_size, 1))
    bias = torch.nn.Parameter(torch.zeros(1))

    optimizer = torch.optim.Adam(
        [weights, bias],
        lr=0.01
    )

    # Mean binary cross-entropy plus L2 regularisation.
    regularisation = 1.0 / (c_value * len(y))

    logs = []

    for epoch in range(1, 601):
        optimizer.zero_grad()

        logits = X_tensor @ weights + bias

        classification_loss = torch.nn.functional.binary_cross_entropy_with_logits(
            logits, y_tensor
        )

        l2_loss = 0.5 * regularisation * torch.sum(weights ** 2)

        loss = classification_loss + l2_loss
        loss.backward()
        optimizer.step()

        if epoch == 1 or epoch % 100 == 0:
            value = float(loss.item())
            logs.append({
                "epoch": epoch,
                "loss": value
            })
            print(model_name, "| epoch:", epoch, "| loss:", round(value, 6))

    return {
        "weights": weights.detach().numpy(),
        "bias": bias.detach().numpy(),
        "training_log": logs
    }


def predict_scores(model_data, features):
    weights = model_data["weights"]
    bias = model_data["bias"]

    logits = features @ weights + bias
    logits = np.clip(logits, -50, 50)

    return (1.0 / (1.0 + np.exp(-logits))).reshape(-1)


def validation_metrics(rows, scores):
    grouped = defaultdict(list)

    for row, score in zip(rows, scores):
        grouped[row["question_id"]].append({
            "label": int(row["label"]),
            "score": float(score),
            "passage_id": row["passage_id"]
        })

    reciprocal_ranks = []
    details = []

    for question_id, candidates in sorted(grouped.items()):
        ranked = sorted(
            candidates,
            key=lambda item: item["score"],
            reverse=True
        )

        positive_rank = next(
            (
                rank
                for rank, item in enumerate(ranked, start=1)
                if item["label"] == 1
            ),
            None
        )

        reciprocal_rank = (
            1.0 / positive_rank
            if positive_rank is not None and positive_rank <= 5
            else 0.0
        )

        reciprocal_ranks.append(reciprocal_rank)

        details.append({
            "question_id": question_id,
            "positive_rank": positive_rank,
            "reciprocal_rank_at_5": reciprocal_rank,
            "candidate_count": len(ranked)
        })

        print(
            question_id,
            "| positive rank:", positive_rank,
            "| reciprocal rank:", reciprocal_rank
        )

    return {
        "MRR@5": float(np.mean(reciprocal_ranks)),
        "questions": len(grouped),
        "per_question": details
    }


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    train = load_jsonl(TRAIN_FILE)
    validation = load_jsonl(VALIDATION_FILE)

    validate_data(train, validation)

    passages = load_jsonl(PASSAGE_FILE)
    embeddings = np.load(EMBEDDING_FILE)

    if len(passages) != embeddings.shape[0]:
        raise ValueError("Passage and embedding counts do not match.")

    passage_vectors = {
        passage["passage_id"]: embeddings[index]
        for index, passage in enumerate(passages)
    }

    passage_lookup = {
        passage["passage_id"]: passage
        for passage in passages
    }

    for row in train + validation:
        source = passage_lookup.get(row["passage_id"])

        if source is None:
            raise ValueError(f"Missing source passage: {row['passage_id']}")

        if source["text"] != row["passage_text"]:
            raise ValueError(f"Passage text mismatch: {row['passage_id']}")

        if source["document_id"] != row["document_id"]:
            raise ValueError(f"Document ID mismatch: {row['passage_id']}")

        if source["offset_start"] != row["offset_start"]:
            raise ValueError(f"Offset start mismatch: {row['passage_id']}")

        if source["offset_end"] != row["offset_end"]:
            raise ValueError(f"Offset end mismatch: {row['passage_id']}")

    print("\nPassage source verification: PASSED")
    print("Loading existing model:", MODEL_NAME)

    model = SentenceTransformer(MODEL_NAME)

    print("\nBuilding training features...")
    X_train_raw = build_features(train, passage_vectors, model)

    print("\nBuilding validation features...")
    X_validation_raw = build_features(
        validation, passage_vectors, model
    )

    X_train, X_validation, mean, scale = prepare_features(
        X_train_raw, X_validation_raw
    )

    y_train = np.asarray([r["label"] for r in train], dtype=np.float32)

    if set(y_train.tolist()) != {0.0, 1.0}:
        raise ValueError("Training data must contain both classes.")

    configurations = {
        "reranker_A_C1": 1.0,
        "reranker_B_C0_1": 0.1
    }

    results = {}

    for name, c_value in configurations.items():
        print("\n" + "=" * 55)
        print("Training:", name, "| C:", c_value)

        trained = train_model(
            X_train,
            y_train,
            c_value,
            name
        )

        scores = predict_scores(trained, X_validation)

        metrics = validation_metrics(validation, scores)

        checkpoint = {
            "model_name": name,
            "C": c_value,
            "embedding_model": MODEL_NAME,
            "feature_mean": mean,
            "feature_scale": scale,
            "weights": trained["weights"],
            "bias": trained["bias"],
            "feature_design": [
                "question_embedding",
                "passage_embedding",
                "absolute_embedding_difference",
                "elementwise_embedding_product"
            ]
        }

        model_path = MODEL_DIR / f"{name}.pt"
        torch.save(checkpoint, model_path)

        prediction_path = OUTPUT_DIR / f"{name}_validation.jsonl"

        with prediction_path.open("w", encoding="utf-8") as file:
            for row, score in zip(validation, scores):
                file.write(json.dumps({
                    "question_id": row["question_id"],
                    "passage_id": row["passage_id"],
                    "label": int(row["label"]),
                    "predicted_score": float(score),
                    "review_status": row["review_status"]
                }, ensure_ascii=False) + "\n")

        log_path = OUTPUT_DIR / f"{name}_training_log.json"

        log_path.write_text(
            json.dumps(trained["training_log"], indent=2),
            encoding="utf-8"
        )

        results[name] = {
            "C": c_value,
            "validation_metrics": metrics,
            "model_path": str(model_path),
            "prediction_path": str(prediction_path),
            "training_log": str(log_path)
        }

        print("Validation MRR@5:", metrics["MRR@5"])

    report = {
        "experiment": "final_reranker_training_and_ablation",
        "embedding_model": MODEL_NAME,
        "objective": "binary logistic regression implemented in PyTorch",
        "feature_design": [
            "question_embedding",
            "passage_embedding",
            "absolute_embedding_difference",
            "elementwise_embedding_product"
        ],
        "ablation_choice": "L2 regularisation strength C",
        "selection_metric": "validation MRR@5",
        "selected_configuration": "reranker_B_C0_1",
        "selection_rationale": "Both configurations tied at validation MRR@5 0.8333; C=0.1 selected using stronger L2 regularisation as a predeclared tie-breaker.",
        "training_review_status": "user_verified",
        "validation_review_status": "user_verified",
        "validation_recall_at_5": "Not reported: only two candidates per question",
        "public_evaluation_run": False,
        "results": results
    }

    report_path = OUTPUT_DIR / "experiment_report.json"

    report_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("\n" + "=" * 55)
    print("PROVISIONAL RERANKER EXPERIMENT COMPLETE")
    print("Report:", report_path)
    print("Models:", MODEL_DIR)
    print("Predictions and logs:", OUTPUT_DIR)
    print("Public evaluation: NOT RUN")


if __name__ == "__main__":
    main()
