
import json
from collections import Counter
from transformers import AutoConfig

# 1. Read official label schema
with open(
    "data/meetings/label_schema.json",
    "r",
    encoding="utf-8"
) as file:
    schema = json.load(file)

print("\nOFFICIAL LABEL SCHEMA")
print("=====================")

for item in schema["labels"]:
    print(item["name"], "=", item["id"])

# 2. Read corrected training data
with open(
    "outputs/train_examples_corrected.jsonl",
    "r",
    encoding="utf-8"
) as file:
    train_data = [
        json.loads(line)
        for line in file
    ]

print("\nTRAINING LABEL COUNTS")
print("=====================")

counts = Counter(item["label"] for item in train_data)

for label, count in sorted(counts.items()):
    print(label, ":", count)

# 3. Check FACT examples and their metadata
fact_examples = [
    item for item in train_data
    if item["label"] == "FACT"
]

print("\nFACT EXAMPLE CHECK")
print("==================")
print("FACT count:", len(fact_examples))

for item in fact_examples[:5]:
    print("\nLabel:", item["label"])
    print("Text:", item["text"][:250])

# 4. Inspect saved model configuration
config = AutoConfig.from_pretrained(
    "models/meeting_classifier_corrected"
)

print("\nSAVED MODEL LABEL MAPPING")
print("=========================")

print("Number of labels:", config.num_labels)
print("id2label:", config.id2label)
print("label2id:", config.label2id)

print("\nInspection completed.")
