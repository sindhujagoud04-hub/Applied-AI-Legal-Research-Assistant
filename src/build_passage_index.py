import json
from pathlib import Path

INPUT_FILE = Path("data/clean_corpus/documents.jsonl")
OUTPUT_FILE = Path("outputs/retrieval/passages.jsonl")

CHUNK_SIZE = 1000
OVERLAP = 200
STEP_SIZE = CHUNK_SIZE - OVERLAP


def split_into_passages(document):
    text = document["text"]
    passages = []

    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))

        # Avoid cutting a passage in the middle of a word,
        # except when the remaining text is very short.
        if end < len(text):
            boundary = text.rfind(" ", start, end)
            if boundary > start + CHUNK_SIZE // 2:
                end = boundary

        passage_text = text[start:end]

        if passage_text.strip():
            passages.append({
                "passage_id": (
                    f'{document["document_id"]}_{start}_{end}'
                ),
                "document_id": document["document_id"],
                "case_family_id": document["case_family_id"],
                "document_type": document["document_type"],
                "title": document["title"],
                "court": document.get("court"),
                "decision_date": document.get("decision_date"),
                "language": document.get("language"),
                "text": passage_text,
                "offset_start": start,
                "offset_end": end,
                "text_sha256": document["text_sha256"],
            })

        if end >= len(text):
            break

        start = end - OVERLAP

    return passages


def main():
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    total_documents = 0
    total_passages = 0

    with INPUT_FILE.open("r", encoding="utf-8") as source, \
         OUTPUT_FILE.open("w", encoding="utf-8") as output:

        for line in source:
            if not line.strip():
                continue

            document = json.loads(line)
            passages = split_into_passages(document)

            for passage in passages:
                output.write(
                    json.dumps(passage, ensure_ascii=False) + "\n"
                )

            total_documents += 1
            total_passages += len(passages)

    print("PASSAGE INDEX CREATED")
    print("Documents:", total_documents)
    print("Passages:", total_passages)
    print("Chunk size:", CHUNK_SIZE)
    print("Overlap:", OVERLAP)
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    main()

