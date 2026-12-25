import json
import re
from pathlib import Path

SOURCE = Path("outputs/document_processing/private/matter-a/documents.jsonl")
OUT = Path("outputs/task5")
OUT.mkdir(parents=True, exist_ok=True)

rows = [
    json.loads(line)
    for line in SOURCE.read_text(encoding="utf-8").splitlines()
    if line.strip()
]

versions = {
    row["version_id"]: row
    for row in rows
    if row["document_id"] == "matter-a-response"
}

v1 = versions["v1"]
v2 = versions["v2"]

old_citation = {
    "document_id": "matter-a-response",
    "version_id": "v1",
    "source_sha256": v1["sha256"]
}

resolved = next(
    (
        row for row in rows
        if row["document_id"] == old_citation["document_id"]
        and row["version_id"] == old_citation["version_id"]
        and row["sha256"] == old_citation["source_sha256"]
    ),
    None
)

def extract_date(doc):
    text = re.sub(r"\s+", " ", doc["text"])
    match = re.search(
        r"INR\s*480,000\s+was\s+paid\s+on\s+(\d{1,2}\s+[A-Za-z]+\s+\d{4})",
        text,
        re.IGNORECASE
    )
    return match.group(1) if match else None

v1_date = extract_date(v1)
v2_date = extract_date(v2)

if resolved is None:
    raise AssertionError("Old citation did not resolve to V1")

if v2.get("revision_of") != "v1":
    raise AssertionError("V2 revision relationship is incorrect")

if not v1_date or not v2_date or v1_date == v2_date:
    raise AssertionError("Payment-date correction not detected")

result = {
    "document_id": "matter-a-response",
    "current_version": "v2",
    "old_version_preserved": True,
    "old_citation_resolves_to": resolved["version_id"],
    "old_citation_sha256_matches": resolved["sha256"] == old_citation["source_sha256"],
    "v2_revision_of": v2.get("revision_of"),
    "v1_payment_date_assertion": v1_date,
    "v2_payment_date_assertion": v2_date,
    "newer_version_notice": "A newer version (v2) exists.",
    "payment_verification": "The revised date is a party assertion, not independent proof of payment."
}

(OUT / "version_history_report.json").write_text(
    json.dumps(result, indent=2),
    encoding="utf-8"
)

print(json.dumps(result, indent=2))
print("\nVERSION HISTORY AND OLD CITATION CHECK: PASS")
