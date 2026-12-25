
import json
import torch
import torch.nn.functional as F

from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_DIR = "models/meeting_classifier_corrected"
DATA_FILE = "outputs/train_examples_corrected.jsonl"

tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)
model.eval()

with open(DATA_FILE, "r", encoding="utf-8") as file:
    data = [json.loads(line) for line in file]

fact_examples = [
    item for item in data if item["label"] == "FACT"
]

print("TOTAL FACT EXAMPLES:", len(fact_examples))
print("\nFACT PREDICTION PROBABILITIES")
print("=" * 60)

for item in fact_examples[:15]:
    encoded = tokenizer(
        item["text"],
        return_tensors="pt",
        max_length=192,
        truncation=True,
        padding="max_length"
    )

    with torch.no_grad():
        outputs = model(**encoded)

    probabilities = F.softmax(outputs.logits, dim=1)[0]

    top_values, top_indices = torch.topk(probabilities, 3)

    print("\nTEXT:", item["text"].split("[SPEAKER]")[0])

    for value, index in zip(top_values, top_indices):
        label = model.config.id2label[index.item()]
        print(f"{label}: {value.item():.4f}")

    print("FACT probability:", round(probabilities[1].item(), 4))

print("\nINSPECTION COMPLETED")
