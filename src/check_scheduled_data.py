import json
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_PATH = "models/meeting_classifier"

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
model.eval()

with open("outputs/train_examples.jsonl", encoding="utf-8") as file:
    records = [json.loads(line) for line in file]

print("\nCURRENT SENTENCE ONLY TEST\n")

for label in ["SCHEDULED_EVENT", "DEADLINE"]:
    count = 0

    for record in records:
        if record["label"] != label:
            continue

        current = record["text"].split("[SPEAKER]")[0]
        current = current.replace("[CURRENT]", "").strip()

        inputs = tokenizer(
            current,
            return_tensors="pt",
            truncation=True,
            max_length=192
        )

        with torch.no_grad():
            logits = model(**inputs).logits

        predicted_id = logits.argmax(dim=1).item()
        predicted = model.config.id2label[predicted_id]

        print("ACTUAL:", label)
        print("PREDICTED:", predicted)
        print("SENTENCE:", current)
        print("-" * 50)

        count += 1
        if count == 5:
            break