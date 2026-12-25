
import json

LABELS = {
    0: "OTHER",
    1: "FACT",
    2: "LEGAL_REFERENCE",
    3: "LEGAL_INTERPRETATION",
    4: "DOCUMENT_STATUS",
    5: "ACTION_ITEM",
    6: "DECISION",
    7: "RECOMMENDATION",
    8: "OPEN_QUESTION",
    9: "RISK",
    10: "SCHEDULED_EVENT",
    11: "DEADLINE"
}

DATA_FILE = "outputs/public_eval_examples_full_context.jsonl"
RESULT_FILE = "outputs/full_context_public_comparison.json"

with open(DATA_FILE, "r", encoding="utf-8") as file:
    data = [json.loads(line) for line in file]

with open(RESULT_FILE, "r", encoding="utf-8") as file:
    results = json.load(file)

predictions = results["Fine-tuned"]["predictions"]

print("CLIENT A - MODEL PREDICTIONS")
print("=" * 70)

for item, prediction in zip(data, predictions):

    if item["meeting_id"] != "matter-a-meeting":
        continue

    current_text = item["text"].split("[SPEAKER]")[0]
    current_text = current_text.replace("[CURRENT] ", "").strip()

    print("\n" + "-" * 70)
    print("SPAN:", item["span_id"], "| TURN:", item["turn_id"])
    print("SPEAKER:", item["speaker"])
    print("PREDICTED ROLE:", LABELS[prediction])
    print("TEXT:", current_text)

print("\nINSPECTION COMPLETED")
