import fitz

pdf = fitz.open("Applied_AI_Assignment.pdf")

for i, page in enumerate(pdf):
    text = page.get_text()
    if any(term in text.lower() for term in ["rerank", "passage scorer", "ablation"]):
        print("\n" + "=" * 80)
        print("PDF PAGE:", i + 1)
        print(text)
