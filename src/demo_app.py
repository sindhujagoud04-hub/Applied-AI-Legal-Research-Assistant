import json
import re
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent

st.set_page_config(
    page_title="Legal AI Research Assistant",
    page_icon="⚖️",
    layout="wide"
)

def load_json(path):
    p = ROOT / path
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

def load_jsonl(path):
    p = ROOT / path
    if not p.exists():
        return []
    with p.open(encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]

st.title("⚖️ Legal AI Research Assistant")
st.caption("Applied AI Developer Internship | Exploration Lab, IIT Kanpur")
st.warning(
    "Prototype for assessment using synthetic client records and a supplied "
    "public legal-text dataset. Not legal advice."
)

workspace = st.selectbox(
    "Choose workspace",
    ["Select workspace", "Client A", "Client B", "Public Library"]
)

if workspace == "Select workspace":
    st.info("Select a workspace to begin. Private matter data is not displayed by default.")

elif workspace in ["Client A", "Client B"]:
    matter = "matter-a" if workspace == "Client A" else "matter-b"
    docs = load_jsonl(
        f"outputs/document_processing/private/{matter}/documents.jsonl"
    )
    st.header(f"{workspace} — Private Workspace")

    if not docs:
        st.error("No documents found.")
    else:
        st.metric("Documents and versions", len(docs))

        if workspace == "Client A":
            st.subheader("Response version history")
            history = load_json("outputs/task5/version_history_report.json")
            c1, c2 = st.columns(2)
            c1.metric("Version 1 payment-date assertion",
                      history.get("v1_payment_date_assertion", "N/A"))
            c2.metric("Version 2 payment-date assertion",
                      history.get("v2_payment_date_assertion", "N/A"))
            st.info(history.get("newer_version_notice", ""))
            st.warning(history.get("payment_verification", ""))

        st.subheader("Private documents")
        labels = [
            f"{d.get('title')} — {d.get('version_id')}"
            for d in docs
        ]
        selected = st.selectbox(
            "Choose document",
            range(len(docs)),
            format_func=lambda i: labels[i]
        )
        doc = docs[selected]
        st.write("**Document ID:**", doc.get("document_id"))
        st.write("**Version:**", doc.get("version_id"))
        st.write("**SHA-256:**", doc.get("sha256"))
        st.write(
            "**Status:**",
            "Current" if doc.get("active_at_start") else "Historical version"
        )

        for page in doc.get("pages", []):
            with st.expander(f"Page {page.get('page_number', '?')}"):
                st.text(page.get("text", ""))

        if not doc.get("pages"):
            st.text(doc.get("text", "No extracted text available."))

        if workspace == "Client B":
            st.subheader("Generated Client B invoice answer")
            answer = ROOT / "outputs/task5/client_b_invoice_answer.md"
            if answer.exists():
                st.markdown(answer.read_text(encoding="utf-8"))
            else:
                st.info("Answer file not found.")

        st.caption(
            "Application-level scope separation demonstration; "
            "not an operating-system security boundary."
        )

elif workspace == "Public Library":
    st.header("Shared Public Legal Library")
    query = st.text_input(
        "Search public legal passages",
        placeholder="Example: Section 74 reasonable compensation"
    )

    if query:
        passages = load_jsonl("outputs/retrieval/passages.jsonl")
        terms = set(re.findall(r"[a-zA-Z0-9]+", query.lower()))
        stop = {
            "the", "and", "for", "with", "from", "what", "does",
            "this", "that", "about", "under", "which", "when"
        }
        terms -= stop
        results = []

        for p in passages:
            text = p.get("text", "").lower()
            title = p.get("title", "").lower()
            score = sum(text.count(t) for t in terms)
            score += 3 * sum(title.count(t) for t in terms)
            if score:
                results.append((score, p))

        results.sort(key=lambda x: x[0], reverse=True)
        st.write(f"Matching passages: {len(results[:10])}")

        for rank, (score, p) in enumerate(results[:10], 1):
            with st.expander(
                f"{rank}. {p.get('title')} | Score {score}"
            ):
                st.write("Document:", p.get("document_id"))
                st.write("Passage:", p.get("passage_id"))
                st.write("Court:", p.get("court"))
                st.write("Decision date:", p.get("decision_date"))
                st.text(p.get("text", ""))
                st.caption(
                    f"Offsets: {p.get('offset_start')}–{p.get('offset_end')}"
                )

st.divider()
st.header("Task 5 — Validation Results")

report = load_json("outputs/task5/task5_final_report.json")
checks = report.get("checks", {})

if checks:
    cols = st.columns(4)
    for i, (name, status) in enumerate(checks.items()):
        with cols[i % 4]:
            if status == "PASS":
                st.success(f"{name.replace('_', ' ').title()}: PASS")
            else:
                st.error(f"{name.replace('_', ' ').title()}: {status}")
else:
    st.warning("Task 5 report not found.")

benchmark = load_json("outputs/task5/loading_benchmark.json")
if benchmark:
    st.subheader("Loading optimization benchmark")
    a, b, c = st.columns(3)
    a.metric("Records", benchmark.get("records", "N/A"))
    b.metric(
        "Time improvement",
        f"{benchmark.get('loading_time_improvement_percent', 0)}%"
    )
    c.metric(
        "Python memory reduction",
        f"{benchmark.get('peak_python_memory_reduction_percent', 0)}%"
    )

    st.write(
        "Original:",
        benchmark.get("original", {}).get("median_seconds"),
        "seconds;",
        benchmark.get("original", {}).get("peak_python_memory_mb"),
        "MB."
    )
    st.write(
        "Optimized:",
        benchmark.get("optimized", {}).get("median_seconds"),
        "seconds;",
        benchmark.get("optimized", {}).get("peak_python_memory_mb"),
        "MB."
    )
    st.caption(benchmark.get("limitation", ""))

if report.get("limitations"):
    with st.expander("Validation limitations"):
        for item in report["limitations"]:
            st.write("- " + item)

st.divider()
st.caption(
    "Assessment prototype. Party statements are not independently verified. "
    "Do not use this application for real legal decisions."
)
