import json
from pathlib import Path

report = {
    "experiment": "JSONL streaming loader optimization",
    "dataset": "outputs/retrieval/passages.jsonl",
    "records": 7472,
    "runs": 5,
    "original": {
        "median_seconds": 0.1885,
        "peak_python_memory_mb": 51.04
    },
    "optimized": {
        "median_seconds": 0.1835,
        "peak_python_memory_mb": 20.81
    },
    "loading_time_improvement_percent": 2.65,
    "peak_python_memory_reduction_percent": 59.21,
    "record_equality": "passed",
    "quality_check": "All 7472 parsed records were identical.",
    "limitation": "Single-machine microbenchmark. tracemalloc measures Python-tracked allocations, not total process RAM. Loading-time improvement is modest."
}

out = Path("outputs/task5")
out.mkdir(parents=True, exist_ok=True)

(out / "loading_benchmark.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8"
)

(out / "loading_benchmark.md").write_text(
    """# Task 5 — Loading Optimization

## Method
Compared the original JSONL loader (`read_text().splitlines()`) with a streaming line-by-line loader.

## Dataset
- File: outputs/retrieval/passages.jsonl
- Records: 7,472
- Repeated runs: 5
- Record equality: Passed

## Results

| Metric | Original | Optimized |
|---|---:|---:|
| Median loading time | 0.1885 s | 0.1835 s |
| Peak Python memory | 51.04 MB | 20.81 MB |

- Loading time improvement: 2.65%
- Peak Python memory reduction: 59.21%

## Quality
Both loaders returned identical records for all 7,472 passages.

## Limitation
This is a single-machine microbenchmark. `tracemalloc` measures Python-tracked allocations, not total process RAM. Loading-time improvement is modest; the main benefit is lower peak memory.
""",
    encoding="utf-8"
)

print("Saved:", out / "loading_benchmark.json")
print("Saved:", out / "loading_benchmark.md")
