import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

PASSAGE_FILE = Path("outputs/retrieval/passages.jsonl")
OUTPUT_DIR = Path("outputs/retrieval")
EMBEDDING_FILE = OUTPUT_DIR / "dense_embeddings.npy"
INFO_FILE = OUTPUT_DIR / "dense_index_info.json"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    passages = [
        json.loads(line)
        for line in PASSAGE_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    print("Passages loaded:", len(passages))
    print("Loading model:", MODEL_NAME)

    model = SentenceTransformer(MODEL_NAME)

    texts = [p["text"] for p in passages]

    print("Generating passage embeddings...")

    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    embeddings = embeddings.astype("float32")

    np.save(EMBEDDING_FILE, embeddings)

    info = {
        "model": MODEL_NAME,
        "passage_count": len(passages),
        "embedding_dimension": int(embeddings.shape[1]),
        "normalized": True,
        "passage_order": "Same order as passages.jsonl"
    }

    INFO_FILE.write_text(
        json.dumps(info, indent=2),
        encoding="utf-8"
    )

    print("\nDENSE INDEX CREATED")
    print("Shape:", embeddings.shape)
    print("Saved:", EMBEDDING_FILE)
    print("Info:", INFO_FILE)


if __name__ == "__main__":
    main()
