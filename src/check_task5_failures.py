import json
from pathlib import Path

OUT = Path("outputs/task5")
OUT.mkdir(parents=True, exist_ok=True)

def safe_load_source(path):
    try:
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(f"Source file unavailable: {path}")
        return {"status": "success", "path": str(p)}
    except FileNotFoundError as exc:
        return {
            "status": "limited",
            "error_type": "SOURCE_UNAVAILABLE",
            "message": str(exc),
            "fallback": "Return a structured unavailable-source response. Do not invent evidence."
        }

def safe_load_model(model_path):
    try:
        p = Path(model_path)
        if not p.exists():
            raise FileNotFoundError(f"Preferred model unavailable: {model_path}")
        return {"status": "success", "path": str(p)}
    except FileNotFoundError as exc:
        return {
            "status": "limited",
            "error_type": "MODEL_UNAVAILABLE",
            "message": str(exc),
            "fallback": "Use an explicitly configured fallback or return a limited result. Do not claim the preferred model ran."
        }

results = {
    "unreadable_source_simulation": safe_load_source(
        "data/missing_simulated_source.pdf"
    ),
    "missing_model_simulation": safe_load_model(
        "models/missing_simulated_model"
    )
}

for name, result in results.items():
    print("\n" + name.upper())
    print(json.dumps(result, indent=2))

assert results["unreadable_source_simulation"]["status"] == "limited"
assert results["missing_model_simulation"]["status"] == "limited"

(OUT / "failure_handling_report.json").write_text(
    json.dumps(results, indent=2),
    encoding="utf-8"
)

print("\nFAILURE HANDLING CHECK: PASS")
print("Saved:", OUT / "failure_handling_report.json")
