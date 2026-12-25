import json
from pathlib import Path

groups = [
    ("public", Path("outputs/document_processing/public_documents.jsonl"),
     Path("outputs/document_processing/entities/public_entities.jsonl"), True),
    ("matter-a", Path("outputs/document_processing/private/matter-a/documents.jsonl"),
     Path("outputs/document_processing/entities/matter-a_entities.jsonl"), False),
    ("matter-b", Path("outputs/document_processing/private/matter-b/documents.jsonl"),
     Path("outputs/document_processing/entities/matter-b_entities.jsonl"), False),
]

total = passed = 0
failures = []

for name, source_path, entity_path, is_public in groups:
    sources = [
        json.loads(x) for x in source_path.read_text(encoding="utf-8").splitlines()
        if x.strip()
    ]
    records = [
        json.loads(x) for x in entity_path.read_text(encoding="utf-8").splitlines()
        if x.strip()
    ]

    source_map = {
        (d["document_id"], d.get("version_id")): d for d in sources
    }

    for record in records:
        key = (record["document_id"], record.get("version_id"))
        source = source_map.get(key)

        if source is None:
            failures.append((name, key, "SOURCE NOT FOUND"))
            continue

        pages = (
            [{"page_number": source["page_number"], "text": source.get("text", "")}]
            if is_public else source.get("pages", [])
        )
        page_map = {p["page_number"]: p.get("text", "") for p in pages}

        for entity in record["entities"]:
            total += 1
            page_text = page_map.get(entity["page_number"])

            if page_text is None:
                failures.append((name, key, entity, "PAGE NOT FOUND"))
            elif page_text[entity["start"]:entity["end"]] != entity["text"]:
                failures.append((name, key, entity, "OFFSET MISMATCH"))
            else:
                passed += 1

    print(name, "| documents:", len(records))

print("\nTOTAL ENTITIES:", total)
print("EXACT MATCHES:", passed)
print("FAILURES:", len(failures))

for failure in failures[:10]:
    print("FAIL:", failure)

print("\nTRACEABILITY:", "PASSED" if not failures and passed == total else "NEEDS FIX")
