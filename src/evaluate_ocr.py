import json
from pathlib import Path
from PIL import Image
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

ROOT = Path(".")
REFERENCE_FILE = ROOT / "data/references/ocr_ground_truth.jsonl"
OUTPUT_DIR = ROOT / "outputs/document_processing"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def edit_distance(a, b):
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(
                current[-1] + 1,
                previous[j] + 1,
                previous[j - 1] + (ca != cb)
            ))
        previous = current
    return previous[-1]

def cer(reference, predicted):
    errors = edit_distance(reference, predicted)
    return errors, errors / max(1, len(reference))

results = []

for line in REFERENCE_FILE.read_text(encoding="utf-8").splitlines():
    item = json.loads(line)
    doc_id = item["document_id"]
    lang = "eng" if item["language"] == "en" else "hin"

    image_path = OUTPUT_DIR / f"{doc_id.replace('-', '_')}_page1.png"
    raw_text = pytesseract.image_to_string(
        Image.open(image_path), lang=lang, config="--psm 6"
    ).strip()

    reference = item["reference_text"].strip()

    exact_errors, exact_cer = cer(reference, raw_text)
    ref_normal = "".join(reference.split())
    pred_normal = "".join(raw_text.split())
    norm_errors, norm_cer = cer(ref_normal, pred_normal)

    result = {
        "document_id": doc_id,
        "language": item["language"],
        "raw_ocr_text": raw_text,
        "exact_character_errors": exact_errors,
        "exact_reference_characters": len(reference),
        "exact_CER": round(exact_cer, 6),
        "whitespace_normalised_character_errors": norm_errors,
        "whitespace_normalised_reference_characters": len(ref_normal),
        "whitespace_normalised_CER": round(norm_cer, 6)
    }
    results.append(result)

    print("\nDOCUMENT:", doc_id)
    print("Exact CER:", f"{exact_cer:.2%}")
    print("Whitespace-normalised CER:", f"{norm_cer:.2%}")
    print("Raw OCR saved separately in the result JSON.")

output_file = OUTPUT_DIR / "ocr_evaluation.json"
output_file.write_text(
    json.dumps(results, ensure_ascii=False, indent=2),
    encoding="utf-8"
)
print("\nEvaluation saved to:", output_file)
