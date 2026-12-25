import json
from pathlib import Path

ROOT = Path(".")
PRIVATE = ROOT / "outputs/document_processing/private"
MEETING_MANIFEST = ROOT / "data/meetings/meeting_manifest.jsonl"
PUBLIC = ROOT / "outputs/retrieval/passages.jsonl"
OUT = ROOT / "outputs/task5"

A_MARKERS = [
    "A-CEDAR-741",
    "matter-a-meeting",
    "client_a_meeting.txt",
    "client_a_minutes.md",
    "client_a_review.json"
]

def read_jsonl(path):
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

def scoped_sources(matter):
    if matter not in ("matter-a", "matter-b"):
        raise ValueError("Unknown matter")

    private_file = PRIVATE / matter / "documents.jsonl"
    private_docs = read_jsonl(private_file)

    for doc in private_docs:
        if doc.get("matter_id") != matter:
            raise ValueError(
                f"Cross-matter document detected: {doc.get('document_id')}"
            )

    meetings = []
    if matter == "matter-a":
        for row in read_jsonl(MEETING_MANIFEST):
            if row.get("matter_id") == matter:
                path = ROOT / row["path"]
                if not path.exists():
                    raise FileNotFoundError(path)
                meetings.append({
                    "document_id": row["document_id"],
                    "matter_id": row["matter_id"],
                    "path": row["path"],
                    "scope": row.get("scope")
                })

    return {
        "matter": matter,
        "private_documents": private_docs,
        "meeting_sources": meetings
    }

def main():
    OUT.mkdir(parents=True, exist_ok=True)

    public_count = sum(1 for _ in PUBLIC.open(encoding="utf-8"))

    a = scoped_sources("matter-a")
    b = scoped_sources("matter-b")

    a_text = json.dumps(a, ensure_ascii=False)
    b_text = json.dumps(b, ensure_ascii=False)

    # Client B must not receive any Client A-only identifiers or paths.
    leaked = [marker for marker in A_MARKERS if marker in b_text]
    if leaked:
        raise AssertionError(f"Client A data leaked into B scope: {leaked}")

    if not a["meeting_sources"]:
        raise AssertionError("Client A meeting source missing")

    if b["meeting_sources"]:
        raise AssertionError("Client B unexpectedly has meeting sources")

    if not b["private_documents"]:
        raise AssertionError("Client B private documents missing")

    # Store only matter-specific private source IDs and allowed paths.
    # Public passages remain in the shared public index.
    for scope in (a, b):
        summary = {
            "matter": scope["matter"],
            "private_document_ids": [
                d["document_id"] for d in scope["private_documents"]
            ],
            "meeting_sources": scope["meeting_sources"],
            "shared_public_index": str(PUBLIC),
            "shared_public_passage_count": public_count
        }

        path = OUT / f"{scope['matter']}_scope.json"
        path.write_text(
            json.dumps(summary, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )
        print("Saved:", path)

    report = {
        "public_passages_shared": public_count,
        "matter_a_private_documents": len(a["private_documents"]),
        "matter_a_meeting_sources": len(a["meeting_sources"]),
        "matter_b_private_documents": len(b["private_documents"]),
        "matter_b_meeting_sources": len(b["meeting_sources"]),
        "client_a_markers_found_in_client_b_scope": leaked,
        "client_a_to_client_b_isolation": "PASS",
        "public_library_shared": "PASS",
        "note": "This validates scope construction, not operating-system access controls."
    }

    (OUT / "scope_isolation_report.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("\nSCOPE ISOLATION REPORT")
    print(json.dumps(report, indent=2))
    print("\nSCOPE CHECK PASSED")

if __name__ == "__main__":
    main()
