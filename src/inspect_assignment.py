from pypdf import PdfReader
from pathlib import Path

pdf = Path("Applied_AI_Assignment.pdf")
reader = PdfReader(str(pdf))

print("TOTAL PAGES:", len(reader.pages))

for i, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    print(f"\n{'='*25} PAGE {i+1} {'='*25}\n")
    print(text)
