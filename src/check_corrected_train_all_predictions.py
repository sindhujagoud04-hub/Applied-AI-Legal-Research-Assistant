
import json
import torch
from collections import Counter
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)
from sklearn.metrics import classification_report, confusion_matrix

MODEL_DIR = "models/meeting_classifier_corrected"
DATA_FILE = "outputs/train_examples_corrected.jsonl"

tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)
model.eval()

with open(DATA_FILE, "r", encoding="utf-8") as file:
    data = [json.loads(line) for line in file]

texts = [item["text"] for item in data]
actual = [model.config.label2id[item["label"]] for item in data]

predictions = []

for i in range(0, len(texts), 16):
    batch = tokenizer(
        texts[i:i+16],
        padding="max_length",
        truncation=True,
        max_length=192,
        return_tensors="pt"
    )

    with torch.no_grad():
        outputs = model(**batch)

    batch_predictions = outputs.logits.argmax(dim=1).tolist()
    predictions.extend(batch_predictions)

print("\nACTUAL LABEL COUNTS")
print("===================")
for label, count in Counter(actual).items():
    print(model.config.id2label[label], ":", count)

print("\nPREDICTED LABEL COUNTS")
print("======================")
for label, count in Counter(predictions).items():
    print(model.config.id2label[label], ":", count)

print("\nTRAINING CLASSIFICATION REPORT")
print("==============================")
print(classification_report(
    actual,
    predictions,
    labels=list(range(12)),
    target_names=[
        model.config.id2label[i] for i in range(12)
    ],
    zero_division=0
))

print("\nCONFUSION MATRIX")
print("================")
print(confusion_matrix(actual, predictions))

print("\nCHECK COMPLETED")
