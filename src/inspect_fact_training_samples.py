
import json

DATA_FILE = "outputs/train_examples_corrected.jsonl"

with open(DATA_FILE, "r", encoding="utf-8") as file:
    data = [json.loads(line) for line in file]

facts = [item for item in data if item["label"] == "FACT"]

print("TOTAL FACT EXAMPLES:", len(facts))
print("\nFIRST 30 FACT EXAMPLES")
print("=" * 70)

for i, item in enumerate(facts[:30], start=1):
    print(f"\n{i}. FACT")
    print("CURRENT TEXT:", item["text"].split("[SPEAKER]")[0])
    print("SOURCE TEXT:", item.get("source_text", "Not available"))
    print("SOURCE SPAN:", item.get("original_span_id", "Not available"))
    print("-" * 50)
