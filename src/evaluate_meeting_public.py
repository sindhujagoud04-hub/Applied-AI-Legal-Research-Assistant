
import json
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from sklearn.metrics import classification_report, f1_score

MODEL_DIR = "models/meeting_classifier"
DATA_FILE = "outputs/public_eval_examples.jsonl"

tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)
model.eval()

with open(DATA_FILE, "r", encoding="utf-8") as file:
    data = [json.loads(line) for line in file]

actual = [
    model.config.label2id[item["label"]]
    for item in data
]

predictions = []

for i in range(0, len(data), 16):
    texts = [item["text"] for item in data[i:i+16]]

    encoded = tokenizer(
        texts,
        padding="max_length",
        truncation=True,
        max_length=192,
        return_tensors="pt"
    )

    with torch.no_grad():
        outputs = model(**encoded)

    predictions.extend(outputs.logits.argmax(dim=1).tolist())

labels = list(range(model.config.num_labels))
names = [model.config.id2label[i] for i in labels]

print("\nFINAL PUBLIC EVALUATION")
print("=======================")
print("Model:", MODEL_DIR)
print("Examples:", len(data))
print("Macro-F1:", round(
    f1_score(actual, predictions, average="macro", zero_division=0),
    4
))

print("\nPER-CLASS RESULTS")
print("=================")
print(classification_report(
    actual,
    predictions,
    labels=labels,
    target_names=names,
    zero_division=0
))

print("PUBLIC EVALUATION COMPLETED")
