import json
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_PATH = "models/meeting_classifier"
DATA_PATH = "outputs/train_examples.jsonl"

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
model.eval()

selected = {"SCHEDULED_EVENT": 0, "DEADLINE": 0}

print("\nEXACT TRAINING EXAMPLE PREDICTIONS\n")

with open(DATA_PATH, "r", encoding="utf-8") as file:
    for line in file:
        record = json.loads(line)
        actual = record["label"]

        if actual not in selected or selected[actual] >= 3:
            continue

        inputs = tokenizer(
            record["text"],
            return_tensors="pt",
            truncation=True,
            max_length=192
        )

        with torch.no_grad():
            probabilities = model(**inputs).logits.softmax(dim=1)[0]

        predicted_id = probabilities.argmax().item()
        predicted_label = model.config.id2label[predicted_id]

        print("ACTUAL:", actual)
        print("PREDICTED:", predicted_label)
        print("TEXT:", record["text"])
        print("-" * 60)

        selected[actual] += 1

        if all(count == 3 for count in selected.values()):
            break