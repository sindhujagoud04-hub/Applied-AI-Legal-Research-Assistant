
import json

DATA_FILE = "outputs/train_examples_corrected.jsonl"

with open(DATA_FILE, "r", encoding="utf-8") as file:
    data = [json.loads(line) for line in file]

facts = [item for item in data if item["label"] == "FACT"]

print("FIRST 15 FACT EXAMPLES - FULL CONTEXT")
print("=" * 70)

for i, item in enumerate(facts[:15], start=1):
    print(f"\nFACT {i}")
    print("MEETING:", item.get("meeting_id", "Not available"))
    print("SPAN:", item.get("original_span_id", "Not available"))
    print("SOURCE:", item.get("source_text", "Not available"))
    print("FULL CONTEXT:", item["text"])
    print("-" * 70)
