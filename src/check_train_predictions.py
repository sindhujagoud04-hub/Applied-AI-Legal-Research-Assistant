
import json
import torch
from collections import Counter, defaultdict
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_PATH = "models/meeting_classifier"
DATA_PATH = "outputs/train_examples.jsonl"

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
model.eval()

confusion = defaultdict(Counter)
wrong_examples = defaultdict(list)

with open(DATA_PATH, "r", encoding="utf-8") as file:
    records = [json.loads(line) for line in file]

for record in records:
    inputs = tokenizer(
        record["text"],
        return_tensors="pt",
        truncation=True,
        max_length=192
    )

    with torch.no_grad():
        logits = model(**inputs).logits

    predicted_id = logits.argmax(dim=1).item()
    predicted_label = model.config.id2label[predicted_id]
    actual_label = record["label"]

    confusion[actual_label][predicted_label] += 1

    if actual_label == "FACT" and predicted_label != "FACT":
        if len(wrong_examples[predicted_label]) < 3:
            wrong_examples[predicted_label].append(record["text"])

print("\nFACT PREDICTION DISTRIBUTION")
print(confusion["FACT"])

print("\nFACT MISCLASSIFICATION EXAMPLES")

for predicted_label, examples in wrong_examples.items():
    print("\nPredicted as:", predicted_label)
    for example in examples:
        print("-", example)
