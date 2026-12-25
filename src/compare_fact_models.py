
import json
import torch
from collections import Counter
from transformers import AutoTokenizer, AutoModelForSequenceClassification

DATA_FILE = "outputs/train_examples_corrected.jsonl"

MODEL_DIRS = {
    "ORIGINAL": "models/meeting_classifier",
    "CORRECTED": "models/meeting_classifier_corrected"
}

with open(DATA_FILE, "r", encoding="utf-8") as file:
    data = [json.loads(line) for line in file]

facts = [item for item in data if item["label"] == "FACT"]

print("FACT EXAMPLES:", len(facts))

for model_name, model_dir in MODEL_DIRS.items():

    print("\n", "=" * 60)
    print(model_name, "MODEL")
    print("=" * 60)

    tokenizer = AutoTokenizer.from_pretrained(model_dir)
    model = AutoModelForSequenceClassification.from_pretrained(model_dir)
    model.eval()

    predictions = []

    for i in range(0, len(facts), 16):
        texts = [item["text"] for item in facts[i:i+16]]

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

    counts = Counter(
        model.config.id2label[prediction]
        for prediction in predictions
    )

    for label, count in counts.items():
        print(label, ":", count)

    print("FACT predictions:", counts.get("FACT", 0))

print("\nCOMPARISON COMPLETED")
