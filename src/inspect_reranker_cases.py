import json
from pathlib import Path

wanted = {
    "sc-2a0201a6338e4e2f",
    "sc-2b81e6d39b3451b3",
    "sc-f779aac6b4d00d4a",
    "sc-a2ed0c333c005b26",
    "sc-1b274f17b9d58518",
    "sc-053834f2b5372087"
}

docs = {
    d["document_id"]: d
    for d in map(
        json.loads,
        Path("data/clean_corpus/documents.jsonl").read_text(encoding="utf-8").splitlines()
    )
}

splits = {
    d["document_id"]: d
    for d in map(
        json.loads,
        Path("data/clean_corpus/splits.jsonl").read_text(encoding="utf-8").splitlines()
    )
}

for doc_id in sorted(wanted):
    d = docs.get(doc_id)
    if not d:
        print("NOT FOUND:", doc_id)
        continue

    print("\n" + "=" * 90)
    print("TITLE:", d["title"])
    print("ID:", doc_id)
    print("FAMILY:", splits[doc_id]["case_family_id"])
    print("SPLIT:", splits[doc_id]["split"])
    print("DATE:", d.get("decision_date"))
    print("TEXT LENGTH:", len(d["text"]))
    print("\nTEXT PREVIEW:\n")
    print(d["text"][:3500])
