from pathlib import Path

p = Path("src/run_claim_checker_verified.py")
s = p.read_text(encoding="utf-8")

s = s.replace(
    'index[row["document_id"]] = row',
    'index[(row["document_id"], row.get("version_id"))] = row'
)

s = s.replace(
    'source = source_index.get(doc_id)',
    'source = source_index.get((doc_id, evidence.get("version_id")))'
)

s = s.replace(
'''    # Private records must belong to the requested matter.
    if source.get("matter_id"):
        if source["matter_id"] != row["matter_id"]:
            return False, "wrong_matter_source", ""
''',
'''    # Verify source identity and exact text first.
    # Matter isolation is checked separately during classification.
'''
)

s = s.replace(
'''        if not verified:
            prediction = "invalid_or_unverified_citation"
        else:
            prediction = predict(row, original_text)
''',
'''        if not verified:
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
'''
)

p.write_text(s, encoding="utf-8")
print("Updated version-aware citation verification.")
