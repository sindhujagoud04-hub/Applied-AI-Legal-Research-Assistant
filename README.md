# Applied AI Developer Internship Assignment
## Legal AI Research Assistant — Exploration Lab, IIT Kanpur

**Submission deadline:** 25 December 2026, 11:00 AM IST  
**Application:** Streamlit prototype  
**Python:** 3.12  
**Environment:** Windows, CPU-only

## 1. Project overview

This project implements a prototype legal research assistant using the supplied public legal-text corpus and synthetic private client records.

The system includes:
- PDF text extraction and OCR.
- Rule-based entity extraction with source offsets.
- Passage indexing and BM25, dense and hybrid retrieval.
- Graph-based retrieval experiment.
- A trained passage reranker and evaluation.
- Meeting-role classification and Client A meeting minutes.
- Evidence-based claim checking.
- Client A / Client B workspace separation.
- Version history, failure handling and loading optimization.
- A Streamlit demonstration interface.

This is an assessment prototype, not a production legal system or legal advice service.

## 2. Project structure

| Path | Purpose |
|---|---|
| `data/` | Supplied corpus, PDFs, synthetic client records, meetings and evaluation data |
| `src/` | Processing, retrieval, training, evaluation and application scripts |
| `models/` | Trained model artifacts |
| `outputs/` | Generated indexes, predictions, reports and evaluation results |
| `reports/` | Technical reports |
| `requirements.txt` | Python dependencies |
| `Applied_AI_Assignment.pdf` | Original assignment instructions |
| `DATA_FORMAT.md` | Dataset format documentation |

## 3. Installation

Use Python 3.12.

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### OCR requirement

Tesseract OCR is a separate system application and is not installed by `pytesseract`.

Install Tesseract OCR for Windows and ensure the executable is available. The tested environment used:

`C:\Program Files\Tesseract-OCR\tesseract.exe`

English and Hindi language data were used.

### Hardware

The implementation was tested on a Windows CPU-only environment with Python 3.12.

- CUDA was unavailable.
- PyTorch CPU was used.
- Model downloads may require an internet connection on the first run.
- The scikit-learn DLL was blocked by Windows Application Control in the tested environment. Native PyTorch training was used for the passage reranker; meeting-model execution should be checked on the target machine.

## 4. Run the demonstration application

From the project root:

```powershell
python -m streamlit run .\src\demo_app.py
```

The application provides three workspaces:

1. **Client A:** Private documents, response versions, selected document text and version correction notice.
2. **Client B:** Private documents and a generated invoice answer.
3. **Public Library:** Search across the shared public passage index.

The Public Library interface currently uses a lightweight lexical term-frequency search for demonstration. It is not the BM25, dense or hybrid evaluation pipeline.

The interface also displays Task 5 validation results and benchmark information.

Stop the application with `Ctrl+C` in the terminal.

## 5. Task implementation and results

### Task 1 — Document processing and entity extraction

Implemented:
- Processing of the required public PDF pages and private client PDFs.
- Native PDF text extraction and OCR for synthetic scanned documents.
- SHA-256 document identity checks.
- Separate public, Matter A and Matter B outputs.
- Version-aware private document records.
- Rule-based extraction of dates, money, document IDs and organizations.
- Source offsets and traceability verification.

Generated outputs are under:

- `outputs/document_processing/`
- `outputs/document_processing/entities/`

Entity traceability:
- Documents processed: 9
- Entities extracted: 64
- Exact source traceability checks passed: 64
- Traceability failures: 0

OCR evaluation:

| Language | Exact CER | Whitespace-normalized CER |
|---|---:|---:|
| English | 1.57% | 0.00% |
| Hindi | 2.28% | 1.59% |

The Hindi OCR output contains a verified invoice/document identifier recognition error. The original OCR text is retained rather than silently overwritten.

Entity extraction is rule-based and dictionary-assisted. It should not be interpreted as a general-purpose NER model.

### Task 2 — Legal retrieval and GraphRAG experiment

The passage index contains:
- 244 source corpus records.
- 7,472 generated passages.
- 1,000-character chunks with 200-character overlap.
- Verified source text, offsets and hashes.

Implemented retrieval approaches:
- BM25 sparse retrieval.
- MiniLM-L6-v2 dense retrieval.
- Reciprocal Rank Fusion hybrid retrieval.
- Court, date and document-type filtering.

Evaluation on the supplied ten queries:

| Method | Document Recall@5 | Document MRR@5 | Passage Recall@5 | Passage MRR@5 |
|---|---:|---:|---:|---:|
| BM25 | 0.9500 | 0.8833 | 0.8000 | 0.5733 |
| Dense | 1.0000 | 0.9333 | 0.8000 | 0.5283 |
| Hybrid | 1.0000 | 0.8500 | 0.8000 | 0.6250 |

Reference passages are known positive anchors, not an exhaustive relevance judgment set.

#### Graph experiment

A fixed set of ten public legal records was used to create evidence-backed graph relationships. Every generated edge stores its supporting text, source offsets and hash.

| Query | Hybrid MRR@5 | Graph MRR@5 |
|---|---:|---:|
| Q01 | 0.25 | 0.25 |
| Q03 | 0.50 | 0.50 |
| Q09 | 0.00 | 0.00 |

The graph experiment did not improve the measured ranking results. Q09 did not produce a graph expansion. This is reported as an experimental limitation rather than an improvement.

Outputs are under `outputs/retrieval/` and `outputs/graphrag/`.

### Task 3 — Passage reranker

Training data:
- 60 checked relevance pairs.
- 10 training questions.
- 6 training case families.
- 30 positive and 30 negative pairs.
- Three validation questions from two separate validation families.

Two PyTorch reranker configurations were trained using fixed MiniLM embeddings. The regularization setting was changed between configurations.

Validation MRR@5:
- Configuration A: 0.8333
- Configuration B: 0.8333

Configuration B was selected using the validation tie-break rule and frozen before public evaluation.

Public evaluation used the same Hybrid candidate pool of up to 20 passages per query.

| Method | Document Recall@5 | Document MRR@5 | Passage Recall@5 | Passage MRR@5 |
|---|---:|---:|---:|---:|
| Hybrid | 1.0000 | 0.8500 | 0.8000 | 0.4833 |
| Reranker A | 1.0000 | 0.8083 | 0.5000 | 0.2117 |
| Reranker B | 1.0000 | 0.8083 | 0.6000 | 0.2317 |

The rerankers did not outperform Hybrid retrieval. Configuration B performed better than A on passage-level metrics, but both had lower public ranking metrics than the Hybrid baseline.

Model artifacts are under `models/reranker_final/`.

### Task 4 — Meeting intelligence and claim checking

#### Meeting-role classification

The meeting classifier uses twelve labels:

`OTHER`, `FACT`, `LEGAL_REFERENCE`, `LEGAL_INTERPRETATION`, `DOCUMENT_STATUS`, `ACTION_ITEM`, `DECISION`, `RECOMMENDATION`, `OPEN_QUESTION`, `RISK`, `SCHEDULED_EVENT`, `DEADLINE`.

Dataset split:
- Train: 80 meetings.
- Dev: 10 meetings.
- Public evaluation: 10 meetings.

Original context model:
- Dev macro-F1: 0.7048
- Public macro-F1: 0.6468
- Public accuracy: 0.6400

Full-context model:
- Dev macro-F1: 0.5000
- Public macro-F1: 0.4490
- Public accuracy: 0.4985

The full-context experiment performed worse than the original context model. The original model's results are retained for comparison. Public evaluation results were not used for further tuning.

Client A review and minutes are generated under:
- `outputs/client_a_review.json`
- `outputs/client_a_minutes.md`

The minutes preserve source offsets and distinguish party assertions, open questions and proposed actions.

#### Claim checking

The verified claim checker independently validates evidence quotations against source documents and checks matter scope before evaluation.

Results on the supplied nine synthetic test cases:
- Claims evaluated: 9
- Citation verification successes: 9
- Citation verification failures: 0
- Correct predictions: 9
- Accuracy: 100%

This is a small synthetic test set and does not establish general claim-checking accuracy.

Predictions are saved under `outputs/claim_check/`.

### Task 5 — Isolation, versioning and optimization

The Task 5 final validation report records PASS for:

- Loading optimization.
- Client A / Client B scope isolation.
- Shared public library.
- Old citation resolution.
- Version correction.
- Failure handling.
- Client B answer isolation.

#### Loading benchmark

Same 7,472 records, five runs:

| Measurement | Original | Optimized |
|---|---:|---:|
| Median load time | 0.1885 s | 0.1835 s |
| Python-tracked peak memory | 51.04 MB | 20.81 MB |

- Loading-time improvement: 2.65%.
- Python-tracked memory reduction: 59.21%.

`tracemalloc` measures Python-tracked allocations, not total process RAM. The timing improvement is modest and measured on one machine.

#### Version correction

The Client A response v1 and v2 are both preserved. The old citation resolves to v1, and the current version is v2.

The response date assertion changes from 28 March 2026 to 30 March 2026. This is a party assertion and does not independently prove payment.

#### Isolation and failure handling

Matter A and Matter B source scopes are constructed separately, while the public passage library is shared.

The Client B invoice answer was checked for configured Client A-only markers. No such markers were found.

Missing-source and missing-model scenarios return limited results with structured diagnostics rather than invented evidence.

These checks validate application-level source selection and selected outputs. They do not establish operating-system security boundaries or test every possible cache and failure state.

Reports are under `outputs/task5/`.

## 6. Important limitations

- This is a prototype, not a production legal research system.
- Supplied legal text is not independently certified as current law.
- Client documents and meeting records are synthetic.
- Party statements are not independent proof of facts.
- OCR and rule-based extraction can contain errors.
- Retrieval reference passages are not exhaustive relevance judgments.
- GraphRAG did not improve the tested ranking metrics.
- Rerankers performed worse than Hybrid on public evaluation.
- Full-context meeting classification performed worse than the original context model.
- Claim-checking accuracy is based on only nine supplied synthetic cases.
- The Streamlit Public Library search is lexical demo search, not the evaluated Hybrid pipeline.
- Client isolation checks are application-level checks, not operating-system access controls.
- The CPU-only environment and Windows DLL restriction may affect reproduction of some model experiments.

## 7. Reproduction and validation

Run commands from the project root with the virtual environment activated.

Useful validation commands:

```powershell
python -m py_compile .\src\demo_app.py
python .\src\verify_entity_traceability.py
python .\src\check_task5_scope.py
python .\src\check_task5_versions.py
python .\src\check_task5_failures.py
python .\src\build_task5_final_report.py
python .\src\run_claim_checker_verified.py
```

To regenerate the PDF extraction and entity outputs:

```powershell
python .\src\process_required_pdfs.py
python .\src\extract_entities.py
```

To regenerate the passage index and retrieval artifacts, inspect the relevant script configuration and run:

```powershell
python .\src\build_passage_index.py
python .\src\bm25_search.py
python .\src\build_dense_index.py
python .\src\dense_search.py
python .\src\hybrid_search.py
```

Training and evaluation scripts are in `src/`. Existing model artifacts and evaluation outputs are included for inspection. Some experiments require downloading pretrained models and may need a compatible PyTorch environment.

Do not run training or index-building scripts unnecessarily when only demonstrating the existing application.

## 8. Submission checklist

The submission package should contain:
- Source code.
- `requirements.txt`.
- This README.
- Required data and evaluation examples.
- Model artifacts.
- Logs, predictions and evaluation outputs.
- A technical report of at most two pages.
- A 3–4 minute demo video.
- One scanned PDF containing all ten handwritten answers from page 12 of the assignment.

Do not include `.venv`, Python cache files, credentials, access tokens or unrelated temporary files in the ZIP.

**Submission deadline:** 25 December 2026, 11:00 AM IST.

