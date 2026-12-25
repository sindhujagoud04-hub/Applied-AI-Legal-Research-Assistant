
import json
import torch

from collections import Counter
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)

MODEL_DIR = "models/meeting_classifier_corrected"
DATA_FILE = "outputs/train_examples_corrected.jsonl"

print("Loading corrected model...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_DIR
)

model.eval()

# Load corrected training data
with open(DATA_FILE, "r", encoding="utf-8") as file:
    data = [
        json.loads(line)
        for line in file
    ]

# Select only actual FACT examples
fact_examples = [
    item for item in data
    if item["label"] == "FACT"
]

print("\nActual FACT training examples:", len(fact_examples))

predictions = []

wrong_examples = []

# Predict each FACT example
for item in fact_examples:

    inputs = tokenizer(
        item["text"],
        return_tensors="pt",
        truncation=True,
        padding="max_length",
        max_length=192
    )

    with torch.no_grad():
        outputs = model(**inputs)

    prediction_id = outputs.logits.argmax(dim=1).item()

    predicted_label = model.config.id2label[prediction_id]

    predictions.append(predicted_label)

    if predicted_label != "FACT":
        wrong_examples.append({
            "predicted": predicted_label,
            "text": item["text"]
        })

# Show prediction counts
print("\nPREDICTIONS ON FACT TRAINING EXAMPLES")
print("=====================================")

counts = Counter(predictions)

for label, count in counts.most_common():
    print(label, ":", count)

# Calculate training FACT recall
correct = counts["FACT"]
total = len(fact_examples)

recall = correct / total if total else 0

print("\nFACT TRAINING RECALL:", round(recall, 4))
print("Correct FACT predictions:", correct)
print("Incorrect FACT predictions:", len(wrong_examples))

# Show first 30 incorrect examples
print("\nFIRST 30 INCORRECT FACT EXAMPLES")
print("================================")

for index, item in enumerate(wrong_examples[:30], start=1):

    print("\nERROR:", index)
    print("PREDICTED:", item["predicted"])
    print("TEXT:", item["text"])

print("\nFACT training diagnostic completed.")
