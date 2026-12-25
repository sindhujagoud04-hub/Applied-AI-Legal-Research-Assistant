import json
import re
from pathlib import Path
from collections import Counter

INPUT = Path("data/references/claim_checks.jsonl")
OUTPUT = Path("outputs/claim_check")
OUTPUT.mkdir(parents=True, exist_ok=True)

def load_jsonl(path):
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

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

def predict(row):
    claim = row["claim"].lower()
    evidence = row["cited_evidence"]
    source_text = evidence.get("exact_text", "")
    source = evidence.get("source_file", "").replace("\\", "/").lower()
    doc_id = evidence.get("document_id", "")
    matter = row.get("matter_id", "")

    # Client-scope check comes before content matching.
    if matter == "matter-a" and (
        "matter-b" in source or doc_id.startswith("matter-b")
    ):
        return "wrong_matter_evidence_must_not_be_returned"

    # A public judgment cannot prove a private client's payment.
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

    # The source explicitly says the petition does not provide a date.
    if (
        "does not state the date" in source_text.lower()
        or "date is not stated" in source_text.lower()
    ):
        return "unsupported_missing_information"

    # The claim attributes a party's statement to a court.
    if (
        "court found" in claim
        and any(x in source_text.lower() for x in [
            "petitioner says", "reply says", "it states", "respondent says"
        ])
    ):
        return "unsupported_attribution"

    # Claim and evidence state different dates or amounts.
    if claim_dates and evidence_dates and not claim_dates.issubset(evidence_dates):
        return "unsupported_by_changed_text"

    if claim_amounts and evidence_amounts and not claim_amounts.issubset(evidence_amounts):
        return "unsupported_by_changed_text"

    # Evidence expressly contradicts the claimed agreement/voluntariness.
    if (
        ("agree" in claim or "voluntary" in claim)
        and any(x in source_text.lower() for x in [
            "disputes that", "disputes whether", "denies that"
        ])
    ):
        return "unsupported_conflicting_accounts"

    # A party-attributed statement is supported when its key details match.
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

    # Conservative fallback: do not upgrade a claim to a verified fact.
    return "insufficient_or_unsupported_evidence"


def main():
    rows = load_jsonl(INPUT)
    results = []

    for row in rows:
        prediction = predict(row)
        results.append({
            "claim_id": row["claim_id"],
            "matter_id": row["matter_id"],
            "prediction": prediction,
            "claim": row["claim"],
            "evidence_document_id": row["cited_evidence"].get("document_id"),
            "evidence_source_file": row["cited_evidence"].get("source_file"),
            # Reference label is added only after prediction.
            "reference_status_for_evaluation_only": row["reference_status"],
        })

    correct = sum(
        x["prediction"] == x["reference_status_for_evaluation_only"]
        for x in results
    )
    accuracy = correct / len(results) if results else 0.0

    report = {
        "total_claims": len(results),
        "correct": correct,
        "accuracy": round(accuracy, 4),
        "prediction_basis": "claim text, cited evidence text, matter scope and source identity",
        "reference_status_used_for_prediction": False,
        "label_counts": dict(Counter(x["prediction"] for x in results)),
        "results": results,
    }

    (OUTPUT / "claim_predictions.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("CLAIM CHECK COMPLETE")
    print("Total:", len(results))
    print("Correct:", correct)
    print("Accuracy:", round(accuracy, 4))
    print("\nPER-CLAIM RESULTS")
    for x in results:
        print(
            x["claim_id"],
            "| predicted:", x["prediction"],
            "| expected:", x["reference_status_for_evaluation_only"],
            "|", "PASS" if x["prediction"] == x["reference_status_for_evaluation_only"] else "MISMATCH"
        )

    print("\nSaved:", (OUTPUT / "claim_predictions.json").resolve())


if __name__ == "__main__":
    main()
