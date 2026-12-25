
import json

INPUT_FILE = "outputs/client_a_review.json"
OUTPUT_FILE = "outputs/client_a_review.json"

REVIEWED_ROLES = {
    "S001": "OTHER",
    "S002": "OTHER",
    "S003": "FACT",
    "S004": "DOCUMENT_STATUS",
    "S005": "FACT",
    "S006": "DOCUMENT_STATUS",
    "S007": "ACTION_ITEM",
    "S008": "ACTION_ITEM",
    "S009": "FACT",
    "S010": "FACT",
    "S011": "FACT",
    "S012": "RECOMMENDATION",
    "S013": "OTHER",
    "S014": "DECISION",
    "S015": "ACTION_ITEM",
    "S016": "FACT",
    "S017": "ACTION_ITEM",
    "S018": "DEADLINE",
    "S019": "ACTION_ITEM",
    "S020": "ACTION_ITEM",
    "S021": "FACT",
    "S022": "FACT",
    "S023": "FACT",
    "S024": "RECOMMENDATION",
    "S025": "DECISION",
    "S026": "ACTION_ITEM",
    "S027": "DEADLINE",
    "S028": "ACTION_ITEM",
    "S029": "OTHER",
    "S030": "ACTION_ITEM",
    "S031": "ACTION_ITEM",
    "S032": "ACTION_ITEM",
    "S033": "ACTION_ITEM",
    "S034": "ACTION_ITEM",
    "S035": "ACTION_ITEM",
    "S036": "RECOMMENDATION",
    "S037": "OTHER",
    "S038": "FACT",
    "S039": "RECOMMENDATION",
    "S040": "DECISION",
    "S041": "DECISION",
    "S042": "ACTION_ITEM",
    "S043": "ACTION_ITEM",
    "S044": "OTHER",
    "S045": "DOCUMENT_STATUS"
}

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    records = json.load(file)

if len(records) != 45:
    raise ValueError(f"Expected 45 spans, found {len(records)}")

for record in records:
    span_id = record["span_id"]

    if span_id not in REVIEWED_ROLES:
        raise ValueError(f"Missing reviewed role for {span_id}")

    record["reviewed_role"] = REVIEWED_ROLES[span_id]

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(records, file, indent=2, ensure_ascii=False)

print("Human review labels added.")
print("Total reviewed spans:", len(records))
print("Original model predictions preserved.")
print("Output:", OUTPUT_FILE)
