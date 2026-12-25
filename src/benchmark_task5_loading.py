import json
import time
import tracemalloc
import statistics
from pathlib import Path

FILE = Path("outputs/retrieval/passages.jsonl")

def original_loader():
    return [
        json.loads(line)
        for line in FILE.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

def streaming_loader():
    rows = []
    with FILE.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows

results = {"Original": [], "Optimized": []}
reference = None

for run in range(5):
    for name, loader in [
        ("Original", original_loader),
        ("Optimized", streaming_loader)
    ]:
        tracemalloc.start()
        start = time.perf_counter()
        rows = loader()
        elapsed = time.perf_counter() - start
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        if reference is None:
            reference = rows
        elif rows != reference:
            raise ValueError("Loaded records do not match!")

        results[name].append((elapsed, peak / 1024 / 1024))

        print(name, "run", run + 1,
              "| records:", len(rows),
              "| seconds:", round(elapsed, 4),
              "| peak MB:", round(peak / 1024 / 1024, 2))

print("\nMEDIAN RESULTS")
for name, values in results.items():
    print(name,
          "| seconds:", round(statistics.median(x[0] for x in values), 4),
          "| peak MB:", round(statistics.median(x[1] for x in values), 2))

print("\nRECORDS IDENTICAL: YES")
