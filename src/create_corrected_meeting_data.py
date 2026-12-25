
import json
from pathlib import Path
from collections import Counter

DATA_DIR = Path("data/meetings")
OUTPUT_DIR = Path("outputs")

TRAIN_FILE = OUTPUT_DIR / "train_examples.jsonl"
AUDIT_FILE = OUTPUT_DIR / "fact_audit.jsonl"
OUTPUT_FILE = OUTPUT_DIR / "train_examples_corrected.jsonl"


def read_jsonl(path):
    with open(path, "r", encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def make_context(current_text, speaker, previous_text, next_text):
    return (
        f"[CURRENT] {current_text.strip()} "
        f"[SPEAKER] {speaker} "
        f"[PREVIOUS] {previous_text} "
        f"[NEXT] {next_text}"
    )


def main():
    original_examples = read_jsonl(TRAIN_FILE)
    audit_records = read_jsonl(AUDIT_FILE)
    meetings = read_jsonl(DATA_DIR / "train.jsonl")

    # Map each reviewed FACT ID to its original training example.
    original_fact_examples = [
        item for item in original_examples
        if item["label"] == "FACT"
    ]

    if len(original_fact_examples) != len(audit_records):
        raise ValueError(
            "FACT example count does not match audit record count."
        )

    review_by_key = {}

    for fact_id, audit in enumerate(audit_records, start=1):
        if audit["fact_id"] != fact_id:
            raise ValueError(f"Unexpected FACT ID: {audit['fact_id']}")

        reviewed_label = audit.get("reviewed_label")

        if not reviewed_label:
            raise ValueError(f"FACT ID {fact_id} is not reviewed.")

        original = original_fact_examples[fact_id - 1]
        key = (original["meeting_id"], original["span_id"])

        review_by_key[key] = reviewed_label

    # Index raw meeting information.
    meeting_lookup = {
        meeting["meeting_id"]: meeting
        for meeting in meetings
    }

    corrected_examples = []
    offset_checks = 0
    split_count = 0

    for meeting in meetings:
        spans = meeting["spans"]
        source_text = Path(meeting["source_file"]).read_text(
            encoding="utf-8"
        )

        for i, span in enumerate(spans):
            meeting_id = meeting["meeting_id"]
            span_id = span["span_id"]
            key = (meeting_id, span_id)

            previous_text = spans[i - 1]["text"] if i > 0 else ""
            next_text = (
                spans[i + 1]["text"]
                if i + 1 < len(spans) else ""
            )

            speaker = span.get("speaker", "Unknown")
            original_text = span["text"]

            start = span["offset_start"]
            end = span["offset_end"]

            # Verify the original span against the source transcript.
            if source_text[start:end] != original_text:
                raise ValueError(
                    f"Source mismatch: {meeting_id} {span_id}"
                )

            offset_checks += 1

            reviewed_label = review_by_key.get(key)

            # Keep non-FACT examples unchanged.
            if reviewed_label is None:
                corrected_examples.append({
                    "meeting_id": meeting_id,
                    "span_id": span_id,
                    "text": make_context(
                        original_text,
                        speaker,
                        previous_text,
                        next_text
                    ),
                    "label": span["label"],
                    "original_span_id": span_id,
                    "source_start": start,
                    "source_end": end,
                    "source_text": original_text
                })
                continue

            # Apply a reviewed single label.
            if not reviewed_label.startswith("MULTI:"):
                corrected_examples.append({
                    "meeting_id": meeting_id,
                    "span_id": span_id,
                    "text": make_context(
                        original_text,
                        speaker,
                        previous_text,
                        next_text
                    ),
                    "label": reviewed_label,
                    "original_span_id": span_id,
                    "source_start": start,
                    "source_end": end,
                    "source_text": original_text
                })
                continue

            # Split reviewed multi-label spans into two clauses.
            labels = [
                label.strip()
                for label in reviewed_label.replace(
                    "MULTI:", "", 1
                ).split("+")
            ]

            if len(labels) != 2:
                raise ValueError(
                    f"Expected two labels for {key}: {reviewed_label}"
                )

            if labels == [
                "DOCUMENT_STATUS",
                "RECOMMENDATION"
            ]:
                separator = " and "
            elif labels == [
                "FACT",
                "DOCUMENT_STATUS"
            ]:
                separator = " but "
            else:
                raise ValueError(
                    f"Unexpected multi-label combination: {labels}"
                )

            split_position = original_text.find(separator)

            if split_position == -1:
                raise ValueError(
                    f"Could not find separator in {key}: {original_text}"
                )

            # Include the separating space in the first segment.
            first_end = split_position + 1

            segments = [
                (
                    original_text[:first_end],
                    labels[0],
                    start,
                    start + first_end,
                    1
                ),
                (
                    original_text[first_end:],
                    labels[1],
                    start + first_end,
                    end,
                    2
                )
            ]

            for segment_text, label, seg_start, seg_end, part in segments:
                if source_text[seg_start:seg_end] != segment_text:
                    raise ValueError(
                        f"Split offset mismatch: {meeting_id} {span_id}"
                    )

                corrected_examples.append({
                    "meeting_id": meeting_id,
                    "span_id": f"{span_id}__part{part}",
                    "text": make_context(
                        segment_text,
                        speaker,
                        previous_text,
                        next_text
                    ),
                    "label": label,
                    "original_span_id": span_id,
                    "part_index": part,
                    "source_start": seg_start,
                    "source_end": seg_end,
                    "source_text": segment_text
                })

            split_count += 1

    # Check that all reviewed FACT examples were found.
    if len(review_by_key) != len(audit_records):
        raise ValueError("Some reviewed examples were not mapped.")

    if split_count != 15:
        raise ValueError(f"Expected 15 splits, got {split_count}.")

    if len(corrected_examples) != 3908:
        raise ValueError(
            f"Expected 3908 examples, got {len(corrected_examples)}."
        )

    # Save to a NEW file. Original files remain unchanged.
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        for example in corrected_examples:
            file.write(
                json.dumps(example, ensure_ascii=False) + "\n"
            )

    label_counts = Counter(
        item["label"] for item in corrected_examples
    )

    print("\nCORRECTED DATASET CREATED")
    print("=========================")
    print("Original examples:", len(original_examples))
    print("Reviewed FACT examples:", len(audit_records))
    print("Multi-label spans split:", split_count)
    print("Source offset checks:", offset_checks)
    print("Corrected examples:", len(corrected_examples))
    print("\nLABEL COUNTS:")

    for label, count in sorted(label_counts.items()):
        print(f"{label}: {count}")

    print("\nSaved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
