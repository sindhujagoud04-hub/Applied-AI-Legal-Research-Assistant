
import json
from pathlib import Path
from collections import Counter

DATA_DIR = Path("data/meetings")

FILES = {
    "train": DATA_DIR / "train.jsonl",
    "dev": DATA_DIR / "dev.jsonl",
    "public_eval": DATA_DIR / "public_eval.jsonl",
}

def load_meetings(file_path):
    meetings = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            meetings.append(json.loads(line))

    return meetings


def main():
    for split, file_path in FILES.items():
        meetings = load_meetings(file_path)

        total_spans = sum(
            len(meeting["spans"]) for meeting in meetings
        )

        labels = Counter(
            span["label"]
            for meeting in meetings
            for span in meeting["spans"]
        )

        print(f"\n{split.upper()} DATASET")
        print("Meetings:", len(meetings))
        print("Total spans:", total_spans)
        print("Labels:", len(labels))

        for label, count in sorted(labels.items()):
            print(f"  {label}: {count}")


if __name__ == "__main__":
    main()
