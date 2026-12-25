import json
from pathlib import Path

targets = {
    "sc-d49d61fc4803b680": [
        "coercion",
        "arbitration clause",
        "no demand certificate",
        "voluntary"
    ],
    "sc-20b8205f2493d30c": [
        "principal sum adjudged",
        "compound interest",
        "interest"
    ]
}

docs = {
    d["document_id"]: d
    for d in map(
        json.loads,
        Path("data/clean_corpus/documents.jsonl").read_text(encoding="utf-8").splitlines()
    )
}

for doc_id, terms in targets.items():
    text = docs[doc_id]["text"]
    print("\n" + "=" * 90)
    print("CASE:", docs[doc_id]["title"])

    for term in terms:
        print("\nTERM:", term)
        start = 0
        count = 0

        while True:
            pos = text.lower().find(term.lower(), start)
            if pos == -1 or count == 4:
                break

            end = min(len(text), pos + 850)
            context_start = max(0, pos - 250)

            print("\nOFFSETS:", context_start, end)
            print(text[context_start:end])

            start = pos + len(term)
            count += 1
