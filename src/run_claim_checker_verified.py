import json
import re
import hashlib
from pathlib import Path
from collections import Counter

INPUT = Path("data/references/claim_checks.jsonl")
PUBLIC = Path("data/clean_corpus/documents.jsonl")
PRIVATE_FILES = [
    Path("outputs/document_processing/private/matter-a/documents.jsonl"),
    Path("outputs/document_processing/private/matter-b/documents.jsonl"),
]
OUTPUT = Path("outputs/claim_check")
OUTPUT.mkdir(parents=True, exist_ok=True)


def load_jsonl(path):
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def build_source_index():
    index = {}
    for path in [PUBLIC, *PRIVATE_FILES]:
        for row in load_jsonl(path):
            index[(row["document_id"], row.get("version_id"))] = row
    return index


def verify_evidence(row, source_index):
    evidence = row["cited_evidence"]
    doc_id = evidence["document_id"]
    source = source_index.get((doc_id, evidence.get("version_id")))

    if source is None:
        return False, "source_document_not_found", ""

    # Verify source identity and exact text first.
    # Matter isolation is checked separately during classification.

    start = evidence["offset_start"]
    end = evidence["offset_end"]

    if "pages" in source:
        pages = source["pages"]
        page_number = evidence.get("page", 1)
        page = next(
            (p for p in pages if p["page_number"] == page_number),
            None
        )
        if page is None:
            return False, "source_page_not_found", ""
        original = page["text"]
    else:
        original = source.get("text", "")

    if not (0 <= start < end <= len(original)):
        return False, "invalid_source_offsets", ""

    extracted = original[start:end]
    expected = evidence.get("exact_text", "")

    # Normalize only whitespace; do not alter words or numbers.
    norm = lambda s: re.sub(r"\s+", " ", s).strip()
    if norm(extracted) != norm(expected):
        return False, "source_text_offset_mismatch", extracted

    return True, "verified", extracted


def amounts(text):
    return {
        int(x.replace(",", ""))
        for x in re.findall(r"INR\s*([\d,]+)", text, flags=re.I)
    }


def dates(text):
    found = re.findall(
        r"\b(\d{1,2}\s+[A-Za-z]+\s+\d{4})\b", text
    )
    return {re.sub(r"\s+", " ", x).lower() for x in found}


def predict(row, source_text):
    claim = row["claim"].lower()
    evidence = row["cited_evidence"]
    doc_id = evidence.get("document_id", "")
    source = evidence.get("source_file", "").replace("\\", "/").lower()
    matter = row.get("matter_id", "")

    if matter == "matter-a" and (
        "matter-b" in source or doc_id.startswith("matter-b")
    ):
        return "wrong_matter_evidence_must_not_be_returned"

    if (
        matter.startswith("matter-")
        and not doc_id.startswith(matter)
        and ("paid" in claim or "payment" in claim)
        and doc_id.startswith("sc-")
    ):
        return "unsupported_genuine_authority_does_not_establish_private_payment"

    claim_amounts = amounts(row["claim"])
    evidence_amounts = amounts(source_text)
    claim_dates = dates(row["claim"])
    evidence_dates = dates(source_text)

    if (
        "does not state the date" in source_text.lower()
        or "date is not stated" in source_text.lower()
    ):
        return "unsupported_missing_information"

    if (
        "court found" in claim
        and any(x in source_text.lower() for x in [
            "petitioner says", "reply says", "it states", "respondent says"
        ])
    ):
        return "unsupported_attribution"

    if claim_dates and evidence_dates and not claim_dates.issubset(evidence_dates):
        return "unsupported_by_changed_text"

    if claim_amounts and evidence_amounts and not claim_amounts.issubset(evidence_amounts):
        return "unsupported_by_changed_text"

    if (
        ("agree" in claim or "voluntary" in claim)
        and any(x in source_text.lower() for x in [
            "disputes that", "disputes whether", "denies that"
        ])
    ):
        return "unsupported_conflicting_accounts"

    party_attribution = any(x in claim for x in [
        "petitioner asserts", "petitioner says", "reply says",
        "respondent says", "note says", "documents state"
    ])

    if party_attribution:
        if claim_amounts and not claim_amounts.issubset(evidence_amounts):
            return "unsupported_by_changed_text"
        if claim_dates and not claim_dates.issubset(evidence_dates):
            return "unsupported_by_changed_text"
        return "supported_as_party_assertion"

    return "insufficient_or_unsupported_evidence"


def main():
    rows = load_jsonl(INPUT)
    source_index = build_source_index()
    results = []

    for row in rows:
        verified, verification_status, original_text = verify_evidence(
            row, source_index
        )

        if not verified:
            prediction = "invalid_or_unverified_citation"
        elif (
            source_index[(row["cited_evidence"]["document_id"],
                          row["cited_evidence"].get("version_id"))].get("matter_id")
            and source_index[(row["cited_evidence"]["document_id"],
                              row["cited_evidence"].get("version_id"))].get("matter_id")
                != row["matter_id"]
        ):
            prediction = "wrong_matter_evidence_must_not_be_returned"
        else:
            prediction = predict(row, original_text)

        results.append({
            "claim_id": row["claim_id"],
            "matter_id": row["matter_id"],
            "prediction": prediction,
            "citation_verified": verified,
            "citation_verification": verification_status,
            "evidence_document_id": row["cited_evidence"]["document_id"],
            "claim": row["claim"],
        })

    # Expected labels are used only after predictions for evaluation.
    expected = {r["claim_id"]: r["reference_status"] for r in rows}
    correct = sum(
        x["prediction"] == expected[x["claim_id"]]
        for x in results
    )

    report = {
        "total_claims": len(results),
        "verified_citations": sum(x["citation_verified"] for x in results),
        "citation_failures": [
            x for x in results if not x["citation_verified"]
        ],
        "correct": correct,
        "accuracy": round(correct / len(results), 4) if results else 0,
        "reference_labels_used_for_prediction": False,
        "label_counts": dict(Counter(x["prediction"] for x in results)),
        "results": results,
    }

    target = OUTPUT / "claim_predictions_verified.json"
    target.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("SOURCE-VERIFIED CLAIM CHECK")
    print("Claims:", len(results))
    print("Citations verified:", report["verified_citations"])
    print("Citation failures:", len(report["citation_failures"]))
    print("Correct:", correct)
    print("Accuracy:", report["accuracy"])

    for x in results:
        print(
            x["claim_id"],
            "| citation:", x["citation_verification"],
            "| prediction:", x["prediction"],
            "| expected:", expected[x["claim_id"]],
            "|", "PASS" if x["prediction"] == expected[x["claim_id"]] else "MISMATCH"
        )

    print("\nSaved:", target.resolve())


if __name__ == "__main__":
    main()
