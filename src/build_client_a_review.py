
import json

DATA_FILE = "outputs/public_eval_examples_full_context.jsonl"
RESULT_FILE = "outputs/full_context_public_comparison.json"
OUTPUT_FILE = "outputs/client_a_review.json"

with open(DATA_FILE, "r", encoding="utf-8") as file:
    data = [json.loads(line) for line in file]

with open(RESULT_FILE, "r", encoding="utf-8") as file:
    results = json.load(file)

predictions = results["Fine-tuned"]["predictions"]

client_a = []

for item, prediction in zip(data, predictions):

    if item["meeting_id"] != "matter-a-meeting":
        continue

    current_text = (
        item["text"]
        .split("[SPEAKER]")[0]
        .replace("[CURRENT] ", "")
        .strip()
    )

    client_a.append({
        "meeting_id": item["meeting_id"],
        "span_id": item["span_id"],
        "turn_id": item["turn_id"],
        "speaker": item["speaker"],
        "offset_start": item["offset_start"],
        "offset_end": item["offset_end"],
        "text": current_text,
        "predicted_role": prediction,
        "reviewed_role": None
    })

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(client_a, file, indent=2, ensure_ascii=False)

print("Client A review file created.")
print("Total spans:", len(client_a))
print("Output:", OUTPUT_FILE)
