import json
import re
from pathlib import Path

PUBLIC_FILE = Path("outputs/document_processing/public_documents.jsonl")
MATTER_A_FILE = Path("outputs/document_processing/private/matter-a/documents.jsonl")
MATTER_B_FILE = Path("outputs/document_processing/private/matter-b/documents.jsonl")

OUTPUT_DIR = Path("outputs/document_processing/entities")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PATTERNS = {
    "DATE": re.compile(
        r"\b(?:\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|"
        r"\d{1,2}\s+(?:January|February|March|April|May|June|July|"
        r"August|September|October|November|December)\s+\d{4}|"
        r"(?:January|February|March|April|May|June|July|August|"
        r"September|October|November|December)\s+\d{1,2},?\s+\d{4})\b",
        re.IGNORECASE
    ),
    "MONEY": re.compile(
        r"(?:₹|INR|Rs\.?|USD|\$)\s*"
        r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?",
        re.IGNORECASE
    ),
    "LEGAL_REFERENCE": re.compile(
        r"\b(?:Section|Sec\.?)\s+\d+[A-Za-z]?"
        r"(?:\s+of\s+the\s+[A-Za-z0-9 .()'-]+)?"
        r"|\b(?:Article|Rule|Order)\s+\d+[A-Za-z]?",
        re.IGNORECASE
    ),
    "DOCUMENT_ID": re.compile(
        r"\b(?:INV|TXN|OCR|REF|LOTUS|CEDAR)[-_/A-Z0-9]*\d+[-_/A-Z0-9]*\b",
        re.IGNORECASE
    ),
}

ORGANIZATIONS = {
    "matter-a": [
        "Aster Components",
        "Horizon Assemblies",
    ],
    "matter-b": [
        "Malabar Trading",
        "Coastal Devices",
    ],
    "public": [],
}

def load_jsonl(path):
    if not path.exists():
        raise FileNotFoundError(f"Source file not found: {path}")

    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

def get_pages(document, is_public):
    if is_public:
        return [{
            "page_number": document["page_number"],
            "text": document.get("text", "")
        }]

    return document.get("pages", [])

def extract_page_entities(page_text, page_number, matter_id):
    entities = []

    for entity_type, pattern in PATTERNS.items():
        for match in pattern.finditer(page_text):
            entities.append({
                "entity_type": entity_type,
                "text": match.group(),
                "page_number": page_number,
                "start": match.start(),
                "end": match.end(),
                "extraction_method": "offline_rule_based"
            })

    for organization in ORGANIZATIONS.get(matter_id, []):
        pattern = re.compile(re.escape(organization), re.IGNORECASE)

        for match in pattern.finditer(page_text):
            entities.append({
                "entity_type": "ORGANIZATION",
                "text": match.group(),
                "canonical_name": organization,
                "page_number": page_number,
                "start": match.start(),
                "end": match.end(),
                "extraction_method": "verified_name_dictionary"
            })

    entities.sort(key=lambda item: (item["start"], item["end"]))
    return entities

def process_group(source_file, group_name, is_public=False):
    documents = load_jsonl(source_file)
    output_file = OUTPUT_DIR / f"{group_name}_entities.jsonl"

    total_entities = 0
    entity_counts = {}

    with output_file.open("w", encoding="utf-8") as output:
        for document in documents:
            document_entities = []

            for page in get_pages(document, is_public):
                document_entities.extend(
                    extract_page_entities(
                        page.get("text", ""),
                        page["page_number"],
                        group_name
                    )
                )

            for entity in document_entities:
                entity_counts[entity["entity_type"]] = (
                    entity_counts.get(entity["entity_type"], 0) + 1
                )

            record = {
                "document_id": document["document_id"],
                "matter_id": document.get("matter_id", group_name),
                "version_id": document.get("version_id"),
                "source_file": document.get("path"),
                "source_sha256": document.get("sha256"),
                "entities": document_entities
            }

            output.write(json.dumps(record, ensure_ascii=False) + "\n")
            total_entities += len(document_entities)

            print(
                document["document_id"],
                "|", group_name,
                "| entities:", len(document_entities)
            )

    print(f"\n{group_name}: {len(documents)} documents, {total_entities} entities")
    print("Entity counts:", entity_counts)
    print("Saved:", output_file)

    return len(documents), total_entities, entity_counts

def main():
    groups = [
        (PUBLIC_FILE, "public", True),
        (MATTER_A_FILE, "matter-a", False),
        (MATTER_B_FILE, "matter-b", False)
    ]

    total_documents = 0
    total_entities = 0
    combined_counts = {}

    for source_file, group_name, is_public in groups:
        documents, entities, counts = process_group(
            source_file, group_name, is_public
        )

        total_documents += documents
        total_entities += entities

        for entity_type, count in counts.items():
            combined_counts[entity_type] = (
                combined_counts.get(entity_type, 0) + count
            )

    summary = {
        "documents_processed": total_documents,
        "entities_extracted": total_entities,
        "entity_counts": combined_counts,
        "method": "offline_rule_based_and_verified_name_dictionary",
        "page_level_offsets": True,
        "separate_outputs": True,
        "person_extraction": "not_available_in_verified_source_text"
    }

    (OUTPUT_DIR / "entity_summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8"
    )

    print("\nENTITY EXTRACTION COMPLETE")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
