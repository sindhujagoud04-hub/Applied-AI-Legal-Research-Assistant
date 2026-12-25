
import json
import torch

from transformers import AutoTokenizer, AutoModelForSequenceClassification
from sklearn.metrics import (
    classification_report,
    f1_score,
    accuracy_score
)

DATA_FILE = "outputs/public_eval_examples_full_context.jsonl"

MODELS = {
    "Initial baseline": "models/meeting_classifier_initial_full_context",
    "Fine-tuned": "models/meeting_classifier_full_context"
}

BATCH_SIZE = 8
MAX_LENGTH = 192

with open(DATA_FILE, "r", encoding="utf-8") as file:
    data = [json.loads(line) for line in file]

texts = [item["text"] for item in data]
actual_labels = [item["label"] for item in data]

results = {}

for model_name, model_dir in MODELS.items():

    print(f"\nEvaluating: {model_name}")

    tokenizer = AutoTokenizer.from_pretrained(model_dir)
    model = AutoModelForSequenceClassification.from_pretrained(model_dir)
    model.eval()

    predictions = []

    for i in range(0, len(texts), BATCH_SIZE):
        batch_texts = texts[i:i + BATCH_SIZE]

        encoded = tokenizer(
            batch_texts,
            padding="max_length",
            truncation=True,
            max_length=MAX_LENGTH,
            return_tensors="pt"
        )

        with torch.no_grad():
            outputs = model(**encoded)

        predictions.extend(
            outputs.logits.argmax(dim=1).tolist()
        )

    label_ids = list(range(model.config.num_labels))
    label_names = [
        model.config.id2label[i] for i in label_ids
    ]

    actual_ids = [
        model.config.label2id[label]
        for label in actual_labels
    ]

    macro_f1 = f1_score(
        actual_ids,
        predictions,
        labels=label_ids,
        average="macro",
        zero_division=0
    )

    accuracy = accuracy_score(actual_ids, predictions)

    results[model_name] = {
        "model_dir": model_dir,
        "macro_f1": macro_f1,
        "accuracy": accuracy,
        "predictions": predictions,
        "report": classification_report(
            actual_ids,
            predictions,
            labels=label_ids,
            target_names=label_names,
            zero_division=0,
            output_dict=True
        )
    }

    print("Macro-F1:", round(macro_f1, 4))
    print("Accuracy:", round(accuracy, 4))

    print("\nPer-class results:")
    print(classification_report(
        actual_ids,
        predictions,
        labels=label_ids,
        target_names=label_names,
        zero_division=0
    ))

    model.cpu()
    del model

print("\nFINAL COMPARISON")
print("================")

for name, result in results.items():
    print(
        name,
        "| Macro-F1:", round(result["macro_f1"], 4),
        "| Accuracy:", round(result["accuracy"], 4)
    )

# Save evaluation predictions and metrics.
output = {}

for name, result in results.items():
    output[name] = {
        "model_dir": result["model_dir"],
        "macro_f1": result["macro_f1"],
        "accuracy": result["accuracy"],
        "per_class_metrics": result["report"],
        "predictions": result["predictions"]
    }

with open(
    "outputs/full_context_public_comparison.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(output, file, indent=2)

print("\nSaved: outputs/full_context_public_comparison.json")
print("PUBLIC EVALUATION COMPLETED")
