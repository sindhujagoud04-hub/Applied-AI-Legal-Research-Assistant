
import json
from pathlib import Path

DATA_DIR = Path("data/meetings")
OUTPUT_DIR = Path("outputs")

FILES = ["train", "dev", "public_eval"]


def load_meetings(filename):
    path = DATA_DIR / f"{filename}.jsonl"

    with open(path, "r", encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def create_examples(meetings):
    examples = []

    for meeting in meetings:
        spans = meeting["spans"]

        for i, span in enumerate(spans):

            previous_text = (
                spans[i - 1]["text"] if i > 0 else ""
            )

            next_text = (
                spans[i + 1]["text"]
                if i + 1 < len(spans) else ""
            )

            speaker = span.get("speaker", "Unknown")

            context_text = (
                f"[CURRENT] {span['text']} "
                f"[SPEAKER] {speaker} "
                f"[PREVIOUS] {previous_text} "
                f"[NEXT] {next_text}"
            )

            examples.append({
                "meeting_id": meeting["meeting_id"],
                "span_id": span["span_id"],
                "text": context_text,
                "label": span["label"]
            })

    return examples


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    for split in FILES:
        meetings = load_meetings(split)
        examples = create_examples(meetings)

        output_file = OUTPUT_DIR / f"{split}_examples.jsonl"

        with open(output_file, "w", encoding="utf-8") as file:
            for example in examples:
                file.write(
                    json.dumps(example, ensure_ascii=False) + "\n"
                )

        print(
            split.upper(),
            "examples:", len(examples),
            "| saved:", output_file
        )


if __name__ == "__main__":
    main()
