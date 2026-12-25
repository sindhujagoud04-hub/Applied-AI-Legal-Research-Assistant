import json

DATA_FILE = "outputs/fact_audit.jsonl"

with open(DATA_FILE, "r", encoding="utf-8") as file:
    records = [json.loads(line) for line in file]

print("\nREMAINING PENDING FACT EXAMPLES")
print("=" * 70)

count = 0

for record in records:
    if record["review_status"] == "pending":
        count += 1
        text = record["text"].split("[SPEAKER]")[0]
        print(f"\nFACT ID: {record['fact_id']}")
        print("TEXT:", text)

print("\nTotal pending examples:", count)