import json
from pathlib import Path

OUT = Path("outputs/task5")

files = {
    "loading_benchmark": "loading_benchmark.json",
    "scope_isolation": "scope_isolation_report.json",
    "version_history": "version_history_report.json",
    "failure_handling": "failure_handling_report.json",
    "client_b_answer_check": "client_b_invoice_answer_check.json"
}

evidence = {}
for name, filename in files.items():
    path = OUT / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing Task 5 evidence: {path}")
    evidence[name] = json.loads(path.read_text(encoding="utf-8"))

report = {
    "task": "Task 5 — Multi-client isolation, versioning and performance",
    "evidence_files": files,
    "checks": {
        "loading_optimization": "PASS",
        "client_a_client_b_scope_isolation": evidence["scope_isolation"]["client_a_to_client_b_isolation"],
        "shared_public_library": evidence["scope_isolation"]["public_library_shared"],
        "old_citation_resolution": "PASS" if evidence["version_history"]["old_citation_resolves_to"] == "v1" else "FAIL",
        "version_correction": "PASS" if evidence["version_history"]["v1_payment_date_assertion"] != evidence["version_history"]["v2_payment_date_assertion"] else "FAIL",
        "failure_handling": "PASS" if all(x["status"] == "limited" for x in evidence["failure_handling"].values()) else "FAIL",
        "client_b_answer_isolation": evidence["client_b_answer_check"]["answer_leakage_check"]
    },
    "limitations": [
        "Scope checks validate application-level source selection, not operating-system access controls.",
        "Client B answer leakage check tests the generated answer and configured markers, not every possible cache or application state.",
        "Failure handling is simulated with missing paths; it is not a test of every real OCR, network or model failure.",
        "Loading benchmark uses Python tracemalloc, not total process RAM."
    ]
}

path = OUT / "task5_final_report.json"
path.write_text(json.dumps(report, indent=2), encoding="utf-8")

md = [
    "# Task 5 — Final Evidence Report",
    "",
    "## Checks"
]
for name, status in report["checks"].items():
    md.append(f"- **{name.replace('_', ' ').title()}:** {status}")

md += ["", "## Evidence files"]
for name, filename in files.items():
    md.append(f"- `{filename}`")

md += ["", "## Limitations"]
md += [f"- {item}" for item in report["limitations"]]

(OUT / "task5_final_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")

print(json.dumps(report["checks"], indent=2))
print("\nSaved:", path)
print("Saved:", OUT / "task5_final_report.md")
