
import json
import torch
import numpy as np

from pathlib import Path
from collections import Counter
from torch.utils.data import Dataset
from torch.nn import CrossEntropyLoss

from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    Trainer,
    TrainingArguments,
    set_seed
)

from sklearn.metrics import (
    f1_score,
    precision_recall_fscore_support
)

# --------------------------------
# 1. SETTINGS
# --------------------------------

MODEL_NAME = "prajjwal1/bert-tiny"
NUM_LABELS = 12
MAX_LENGTH = 192
SEED = 42

INITIAL_DIR = "models/meeting_classifier_initial_full_context"
MODEL_DIR = "models/meeting_classifier_full_context"
OUTPUT_DIR = "outputs/meeting_training_full_context"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

Path("models").mkdir(exist_ok=True)
Path("outputs").mkdir(exist_ok=True)

print("Device:", DEVICE)


# --------------------------------
# 2. LOAD DATA
# --------------------------------

def load_data(filename):
    records = []

    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            records.append(json.loads(line))

    return records


train_data = load_data(
    "outputs/train_examples_full_context.jsonl"
)

dev_data = load_data(
    "outputs/dev_examples_full_context.jsonl"
)

print("Training examples:", len(train_data))
print("Development examples:", len(dev_data))


# --------------------------------
# 3. OFFICIAL LABEL MAPPING
# --------------------------------

with open(
    "data/meetings/label_schema.json",
    "r",
    encoding="utf-8"
) as file:
    schema = json.load(file)

label_to_id = {
    item["name"]: item["id"]
    for item in schema["labels"]
}

id_to_label = {
    item["id"]: item["name"]
    for item in schema["labels"]
}

assert len(label_to_id) == NUM_LABELS

for item in train_data + dev_data:
    assert item["label"] in label_to_id, (
        f"Unknown label: {item['label']}"
    )


# --------------------------------
# 4. TOKENIZER
# --------------------------------

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)


# --------------------------------
# 5. DATASET
# --------------------------------

class MeetingDataset(Dataset):

    def __init__(self, records):
        self.records = records

    def __len__(self):
        return len(self.records)

    def __getitem__(self, index):

        record = self.records[index]

        encoded = tokenizer(
            record["text"],
            max_length=MAX_LENGTH,
            padding="max_length",
            truncation=True,
            return_tensors="pt"
        )

        return {
            "input_ids": encoded["input_ids"].squeeze(0),
            "attention_mask": encoded["attention_mask"].squeeze(0),
            "labels": torch.tensor(
                label_to_id[record["label"]],
                dtype=torch.long
            )
        }


train_dataset = MeetingDataset(train_data)
dev_dataset = MeetingDataset(dev_data)


# --------------------------------
# 6. CLASS WEIGHTS
# --------------------------------

class_counts = Counter(
    label_to_id[item["label"]]
    for item in train_data
)

assert len(class_counts) == NUM_LABELS

class_weights = torch.tensor(
    [
        len(train_data) / (NUM_LABELS * class_counts[i])
        for i in range(NUM_LABELS)
    ],
    dtype=torch.float
)

print("\nCLASS WEIGHTS")

for i in range(NUM_LABELS):
    print(
        id_to_label[i],
        ":",
        round(class_weights[i].item(), 4)
    )


# --------------------------------
# 7. CREATE INITIAL BASELINE
# --------------------------------

set_seed(SEED)

print("\nCreating initial untrained baseline...")

initial_model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_NAME,
    num_labels=NUM_LABELS,
    ignore_mismatched_sizes=True
)

initial_model.config.id2label = id_to_label
initial_model.config.label2id = label_to_id

Path(INITIAL_DIR).mkdir(parents=True, exist_ok=True)

initial_model.save_pretrained(INITIAL_DIR)
tokenizer.save_pretrained(INITIAL_DIR)

del initial_model

print("Initial baseline saved:", INITIAL_DIR)


# --------------------------------
# 8. LOAD SAME INITIAL WEIGHTS
# --------------------------------

print("\nLoading the same initial weights for training...")

set_seed(SEED)

model = AutoModelForSequenceClassification.from_pretrained(
    INITIAL_DIR
)

model.config.id2label = id_to_label
model.config.label2id = label_to_id


# --------------------------------
# 9. WEIGHTED TRAINER
# --------------------------------

class WeightedTrainer(Trainer):

    def __init__(self, *args, class_weights=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.class_weights = class_weights

    def compute_loss(
        self,
        model,
        inputs,
        return_outputs=False,
        num_items_in_batch=None
    ):

        labels = inputs.pop("labels")

        outputs = model(**inputs)

        weights = self.class_weights.to(
            outputs.logits.device
        )

        loss_function = CrossEntropyLoss(
            weight=weights
        )

        loss = loss_function(
            outputs.logits,
            labels
        )

        return (loss, outputs) if return_outputs else loss


# --------------------------------
# 10. METRICS
# --------------------------------

def compute_metrics(eval_prediction):

    predictions, labels = eval_prediction

    predictions = np.argmax(predictions, axis=1)

    macro_f1 = f1_score(
        labels,
        predictions,
        average="macro",
        zero_division=0
    )

    return {
        "macro_f1": macro_f1
    }


# --------------------------------
# 11. TRAINING SETTINGS
# --------------------------------

training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,
    num_train_epochs=8,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    learning_rate=2e-5,
    weight_decay=0.01,
    eval_strategy="epoch",
    save_strategy="epoch",
    save_total_limit=1,
    load_best_model_at_end=True,
    metric_for_best_model="macro_f1",
    greater_is_better=True,
    logging_steps=50,
    report_to="none",
    use_cpu=(DEVICE == "cpu"),
    seed=SEED,
    data_seed=SEED
)


# --------------------------------
# 12. TRAIN
# --------------------------------

trainer = WeightedTrainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=dev_dataset,
    compute_metrics=compute_metrics,
    class_weights=class_weights
)

print("\nStarting full-context weighted training...")

trainer.train(
    resume_from_checkpoint="outputs/meeting_training_full_context/checkpoint-974"
)


# --------------------------------
# 13. SAVE FINE-TUNED MODEL
# --------------------------------

trainer.save_model(MODEL_DIR)
tokenizer.save_pretrained(MODEL_DIR)

print("\nFine-tuned model saved:", MODEL_DIR)


# --------------------------------
# 14. DEVELOPMENT EVALUATION
# --------------------------------

results = trainer.predict(dev_dataset)

predictions = np.argmax(
    results.predictions,
    axis=1
)

true_labels = results.label_ids

precision, recall, f1, support = precision_recall_fscore_support(
    true_labels,
    predictions,
    labels=list(range(NUM_LABELS)),
    zero_division=0
)

macro_f1 = f1_score(
    true_labels,
    predictions,
    average="macro",
    zero_division=0
)

print("\nFULL-CONTEXT DEV RESULTS")
print("Macro-F1:", round(macro_f1, 4))

print("\nPER-CLASS METRICS")

for i in range(NUM_LABELS):

    print(
        id_to_label[i],
        "| Precision:", round(precision[i], 4),
        "| Recall:", round(recall[i], 4),
        "| F1:", round(f1[i], 4),
        "| Support:", support[i]
    )


# --------------------------------
# 15. SAVE DEV PREDICTIONS
# --------------------------------

prediction_file = (
    "outputs/full_context_dev_predictions.jsonl"
)

with open(
    prediction_file,
    "w",
    encoding="utf-8"
) as file:

    for record, prediction in zip(dev_data, predictions):

        result = {
            "meeting_id": record["meeting_id"],
            "span_id": record["span_id"],
            "true_label": record["label"],
            "predicted_label": id_to_label[int(prediction)]
        }

        file.write(json.dumps(result) + "\n")


print("\nDev predictions saved:", prediction_file)
print("\nFull-context training pipeline finished.")
