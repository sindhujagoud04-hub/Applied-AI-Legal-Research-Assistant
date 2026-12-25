
import json
import torch

from collections import Counter
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)

from sklearn.metrics import (
    confusion_matrix,
    classification_report
)

# --------------------------------
# 1. SETTINGS
# --------------------------------

MODEL_DIR = "models/meeting_classifier_corrected"
DATA_FILE = "outputs/dev_examples.jsonl"

MAX_LENGTH = 192

print("Loading corrected model:", MODEL_DIR)

# --------------------------------
# 2. LOAD MODEL
# --------------------------------

tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_DIR
)

model.eval()

# --------------------------------
# 3. LOAD DEV DATA
# --------------------------------

with open(DATA_FILE, "r", encoding="utf-8") as file:
    data = [
        json.loads(line)
        for line in file
    ]

print("Dev examples:", len(data))

# --------------------------------
# 4. PREDICTIONS
# --------------------------------

actual = []
predicted = []
wrong_examples = []

for item in data:

    inputs = tokenizer(
        item["text"],
        return_tensors="pt",
        truncation=True,
        padding="max_length",
        max_length=MAX_LENGTH
    )

    with torch.no_grad():
        outputs = model(**inputs)

    prediction_id = outputs.logits.argmax(dim=1).item()

    # Correct label mapping: integer keys
    predicted_label = model.config.id2label[prediction_id]

    actual_label = item["label"]

    actual.append(actual_label)
    predicted.append(predicted_label)

    if actual_label != predicted_label:
        wrong_examples.append({
            "actual": actual_label,
            "predicted": predicted_label,
            "text": item["text"]
        })

# --------------------------------
# 5. LABEL ORDER
# --------------------------------

labels = [
    model.config.id2label[i]
    for i in range(model.config.num_labels)
]

# --------------------------------
# 6. PREDICTION COUNTS
# --------------------------------

print("\nPREDICTED LABEL COUNTS")
print("======================")

prediction_counts = Counter(predicted)

for label in labels:
    print(label, ":", prediction_counts[label])

# --------------------------------
# 7. FACT DIAGNOSTICS
# --------------------------------

actual_fact_count = sum(
    label == "FACT"
    for label in actual
)

predicted_fact_count = sum(
    label == "FACT"
    for label in predicted
)

correct_fact_count = sum(
    a == "FACT" and p == "FACT"
    for a, p in zip(actual, predicted)
)

print("\nFACT DIAGNOSTICS")
print("================")

print("Actual FACT examples:", actual_fact_count)
print("Predicted FACT examples:", predicted_fact_count)
print("Correct FACT predictions:", correct_fact_count)

# --------------------------------
# 8. ACTUAL FACT PREDICTIONS
# --------------------------------

print("\nACTUAL FACT PREDICTED AS")
print("========================")

fact_errors = [
    item for item in wrong_examples
    if item["actual"] == "FACT"
]

for label, count in Counter(
    item["predicted"] for item in fact_errors
).most_common():

    print(label, ":", count)

# --------------------------------
# 9. CONFUSION MATRIX
# --------------------------------

print("\nCONFUSION MATRIX")
print("================")

print("Label order:", labels)

print(
    confusion_matrix(
        actual,
        predicted,
        labels=labels
    )
)

# --------------------------------
# 10. CLASSIFICATION REPORT
# --------------------------------

print("\nCLASSIFICATION REPORT")
print("=====================")

print(
    classification_report(
        actual,
        predicted,
        labels=labels,
        zero_division=0
    )
)

# --------------------------------
# 11. MISCLASSIFIED FACT EXAMPLES
# --------------------------------

print("\nALL MISCLASSIFIED FACT EXAMPLES")
print("================================")

for index, item in enumerate(fact_errors, start=1):

    print("\nFACT ERROR:", index)
    print("PREDICTED:", item["predicted"])
    print("TEXT:", item["text"])

print("\nTotal misclassified FACT examples:", len(fact_errors))

print("\nCorrected model diagnostic completed.")
