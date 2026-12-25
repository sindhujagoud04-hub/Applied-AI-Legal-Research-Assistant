import json
from pathlib import Path

for name in [
    "outputs/graphrag/graph_paths.jsonl",
    "outputs/graphrag/graph_metrics.jsonl",
    "data/references/claim_checks.jsonl",
    "data/scenario_checks.json",
]:
    p = Path(name)
    print("\n" + "=" * 80)
    print("FILE:", name, "| EXISTS:", p.exists())
    if not p.exists():
        continue

    if p.suffix == ".json":
        print(json.dumps(json.loads(p.read_text(encoding="utf-8")),
                         ensure_ascii=False, indent=2)[:12000])
    else:
        for i, line in enumerate(p.open(encoding="utf-8")):
            if line.strip():
                row = json.loads(line)
                print("ROW", i + 1)
                print(json.dumps(row, ensure_ascii=False, indent=2)[:5000])

