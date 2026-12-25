
import json

with open(
    "data/meetings/label_schema.json",
    "r",
    encoding="utf-8"
) as file:
    schema = json.load(file)

labels = schema["labels"]

label_to_id = {
    item["name"]: item["id"]
    for item in labels
}

id_to_label = {
    item["id"]: item["name"]
    for item in labels
}

print("LABEL MAPPING:")

for label, label_id in label_to_id.items():
    print(f"{label} = {label_id}")

print("\nTOTAL LABELS:", len(label_to_id))

assert len(label_to_id) == 12
