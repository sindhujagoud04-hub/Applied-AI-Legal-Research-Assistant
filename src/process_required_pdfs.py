import json
import hashlib
from pathlib import Path

import pymupdf
import pytesseract
from PIL import Image

ROOT = Path(".")
OUT = ROOT / "outputs" / "document_processing"
OUT.mkdir(parents=True, exist_ok=True)

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

with open(ROOT / "data/document_manifest.json", encoding="utf-8") as f:
    manifest = json.load(f)

public_items = manifest["public_raw_documents"]
private_items = manifest["private_matter_documents"]

# Only the pages required for this PDF-processing exercise.
public_pages = {
    "statute-contract-extract-source": 31,
    "statute-contract-source-hi": 2,
    "controlled-ocr-en": 1,
    "controlled-ocr-hi": 1,
}

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save_text(folder, filename, text):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / filename
    path.write_text(text, encoding="utf-8")
    return str(path)

def extract_page(pdf_path, page_number, language, use_ocr=False):
    doc = pymupdf.open(pdf_path)
    page = doc[page_number - 1]

    if use_ocr:
        pix = page.get_pixmap(
            matrix=pymupdf.Matrix(3, 3),
            alpha=False
        )
        image_path = OUT / (
            Path(pdf_path).stem + f"_page{page_number}.png"
        )
        pix.save(image_path)

        lang = "eng" if language == "en" else "hin"
        text = pytesseract.image_to_string(
            Image.open(image_path),
            lang=lang,
            config="--psm 6"
        )
        method = "OCR_Tesseract_5.5.3"
    else:
        text = page.get_text()
        method = "PyMuPDF_native_text"

    doc.close()
    return text.strip(), method

def write_jsonl(path, records):
    with open(path, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

# ---------------- PUBLIC DOCUMENTS ----------------

public_records = []
seen_hashes = {}

for item in public_items:
    doc_id = item["document_id"]
    pdf_path = ROOT / item["path"]

    if item.get("duplicate_of"):
        print("DUPLICATE SKIPPED:", item["path"])
        continue

    if doc_id not in public_pages:
        print("REFERENCE SOURCE NOT EXTRACTED:", doc_id)
        continue

    actual_hash = sha256(pdf_path)
    if actual_hash != item["sha256"]:
        raise ValueError(f"SHA256 mismatch: {item['path']}")

    if actual_hash in seen_hashes:
        print("IDENTICAL CONTENT SKIPPED:", item["path"])
        continue

    seen_hashes[actual_hash] = item["path"]

    page_number = public_pages[doc_id]
    is_ocr = doc_id.startswith("controlled-ocr")

    text, method = extract_page(
        pdf_path,
        page_number,
        item["language"],
        use_ocr=is_ocr
    )

    text_file = save_text(
        OUT / "public",
        f"{doc_id}_page{page_number}_raw.txt",
        text
    )

    record = {
        "document_id": doc_id,
        "version_id": item["version_id"],
        "path": item["path"],
        "language": item["language"],
        "page_number": page_number,
        "sha256": actual_hash,
        "extraction_method": method,
        "text_file": text_file,
        "text": text
    }

    public_records.append(record)
    print("PUBLIC EXTRACTED:", doc_id, "|", method, "|", len(text), "characters")

write_jsonl(OUT / "public_documents.jsonl", public_records)

# ---------------- PRIVATE CLIENT DOCUMENTS ----------------

matter_records = {
    "matter-a": [],
    "matter-b": []
}

for item in private_items:
    matter_id = item["matter_id"]
    pdf_path = ROOT / item["path"]

    actual_hash = sha256(pdf_path)
    if actual_hash != item["sha256"]:
        raise ValueError(f"SHA256 mismatch: {item['path']}")

    doc = pymupdf.open(pdf_path)
    pages = []

    for page_index in range(len(doc)):
        page = doc[page_index]
        text = page.get_text().strip()
        pages.append({
            "page_number": page_index + 1,
            "text": text
        })

    doc.close()

    combined_text = "\n\n".join(
        f"[PAGE {p['page_number']}]\n{p['text']}" for p in pages
    )

    safe_name = (
        item["document_id"].replace("/", "_")
        + "_" + item["version_id"]
    )

    matter_folder = OUT / "private" / matter_id

    text_file = save_text(
        matter_folder,
        safe_name + "_raw.txt",
        combined_text
    )

    record = {
        "document_id": item["document_id"],
        "matter_id": matter_id,
        "version_id": item["version_id"],
        "title": item["title"],
        "path": item["path"],
        "sha256": actual_hash,
        "active_at_start": item["active_at_start"],
        "revision_of": item["revision_of"],
        "language": item["language"],
        "extraction_method": "PyMuPDF_native_text",
        "page_count": len(pages),
        "text_file": text_file,
        "pages": pages,
        "text": combined_text
    }

    matter_records[matter_id].append(record)

    print(
        "PRIVATE EXTRACTED:",
        matter_id,
        "|",
        item["document_id"],
        "|",
        item["version_id"],
        "|",
        len(combined_text),
        "characters"
    )

# Separate files: do not combine Client A and Client B text.
for matter_id, records in matter_records.items():
    write_jsonl(
        OUT / "private" / matter_id / "documents.jsonl",
        records
    )

print("\nPROCESSING COMPLETE")
print("Public records:", len(public_records))
print("Matter A records:", len(matter_records["matter-a"]))
print("Matter B records:", len(matter_records["matter-b"]))
print("Output folder:", OUT)
