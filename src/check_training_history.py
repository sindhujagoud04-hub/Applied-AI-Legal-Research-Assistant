import json

path = "outputs/meeting_training/checkpoint-1461/trainer_state.json"

with open(path, "r", encoding="utf-8") as file:
    data = json.load(file)

print("\nTRAINING HISTORY\n")

for item in data["log_history"]:
    if "loss" in item:
        print("Step:", item.get("step"))
        print("Training loss:", item.get("loss"))

    if "eval_loss" in item:
        print("Validation loss:", item.get("eval_loss"))
        print("Validation macro F1:", item.get("eval_macro_f1"))

    if "loss" in item or "eval_loss" in item:
        print("-" * 40)