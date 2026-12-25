
import json
from pathlib import Path

DATA_DIR = Path("data/meetings")
OUTPUT_DIR = Path("outputs")

FILES = ["train", "dev", "public_eval"]

# Characters of surrounding transcript context on each side.
CONTEXT_CHARS = 1200


def load_meetings(split):
    path = DATA_DIR / f"{split}.jsonl"

    with open(path, "r", encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def load_transcript(meeting):
    source_path = Path(meeting["source_file"])

    if not source_path.exists():
        raise FileNotFoundError(
            f"Transcript not found: {source_path}"
        )

    return source_path.read_text(encoding="utf-8")


def create_examples(meetings):
    examples = []

    for meeting in meetings:
        transcript = load_transcript(meeting)

        spans = meeting["spans"]

        for span in spans:
            start = span["offset_start"]
            end = span["offset_end"]

            extracted = transcript[start:end]

            # Verify supplied boundaries against original transcript.
            if extracted != span["text"]:
                raise ValueError(
                    f"Offset mismatch: {meeting['meeting_id']} "
                    f"{span['span_id']}"
                )

            left_start = max(0, start - CONTEXT_CHARS)
            right_end = min(
                len(transcript),
                end + CONTEXT_CHARS
            )

            left_context = transcript[left_start:start]
            right_context = transcript[end:right_end]

            speaker = span.get("speaker", "Unknown")

            # Model input: no reference labels or annotation metadata.
            model_text = (
    f"[CURRENT] {extracted}\n"
    f"[SPEAKER] {speaker}\n"
    f"[PREVIOUS CONTEXT] {left_context}\n"
    f"[FOLLOWING CONTEXT] {right_context}"
)

            examples.append({
                "meeting_id": meeting["meeting_id"],
                "span_id": span["span_id"],
                "turn_id": span["turn_id"],
                "speaker": speaker,
                "offset_start": start,
                "offset_end": end,
                "text": model_text,
                "label": span["label"]
            })

    return examples


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    for split in FILES:
        meetings = load_meetings(split)
        examples = create_examples(meetings)

        output_file = (
            OUTPUT_DIR /
            f"{split}_examples_full_context.jsonl"
        )

        with open(
            output_file, "w", encoding="utf-8"
        ) as file:
            for example in examples:
                file.write(
                    json.dumps(
                        example,
                        ensure_ascii=False
                    ) + "\n"
                )

        print(
            split.upper(),
            "| meetings:", len(meetings),
            "| examples:", len(examples),
            "| saved:", output_file
        )


if __name__ == "__main__":
    main()
