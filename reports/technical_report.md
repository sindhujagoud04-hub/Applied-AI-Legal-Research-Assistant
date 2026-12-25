# Technical Report — Legal AI Research Assistant
**Applied AI Developer Internship | Exploration Lab, IIT Kanpur**  
**Environment:** Python 3.12, Windows, CPU-only

## 1. System design

The prototype processes the supplied public legal corpus and synthetic private client records. Its pipeline includes PDF text extraction/OCR, rule-based entity extraction, passage indexing, retrieval, reranking, meeting classification, claim checking and a Streamlit interface.

Public legal passages are stored in a shared index. Client A and Client B documents are stored and loaded through separate matter-specific scopes. Document identifiers, versions, hashes, source offsets and evidence quotations are retained to support traceability. The interface provides separate Client A, Client B and Public Library workspaces.

The retrieval experiments include BM25, MiniLM dense retrieval and Reciprocal Rank Fusion. A graph experiment uses a fixed set of ten public records and stores source-supported relationships. The passage reranker uses fixed MiniLM embeddings and a PyTorch scoring model. Meeting classification uses twelve role labels.

## 2. Evaluation and results

**Document processing:** Nine documents were processed. Rule-based extraction produced 64 entities, all passing exact source traceability checks. OCR character error rate was 1.57% for English and 2.28% for Hindi; whitespace-normalized CER was 0.00% and 1.59%, respectively.

**Retrieval:** On ten supplied queries, BM25 achieved document Recall@5 0.95 and MRR@5 0.8833; Dense achieved 1.00 and 0.9333; Hybrid achieved 1.00 and 0.8500. Passage Recall@5 was 0.80 for all three. Passage MRR@5 was 0.5733, 0.5283 and 0.6250, respectively.

**Graph experiment:** On Q01, Q03 and Q09, Hybrid and Graph MRR@5 were 0.25/0.25, 0.50/0.50 and 0.00/0.00. No measured ranking improvement was observed.

**Reranker:** Sixty checked training pairs covered ten questions and six training families. Validation used three questions from two separate families. Both configurations achieved validation MRR@5 of 0.8333. On public evaluation, Hybrid document Recall@5/MRR@5 was 1.00/0.85; rerankers A and B each achieved 1.00/0.8083. Passage Recall@5/MRR@5 was 0.80/0.4833 for Hybrid, 0.50/0.2117 for A and 0.60/0.2317 for B. Neither reranker outperformed Hybrid.

**Meeting intelligence:** The original-context classifier achieved dev macro-F1 0.7048 and public macro-F1 0.6468 (accuracy 0.64). The full-context experiment achieved dev macro-F1 approximately 0.50 and public macro-F1 0.4490 (accuracy 0.4985). The full-context model performed worse.

**Claim checking:** The verified checker independently matched evidence quotations to source documents and matter scope. It achieved 9/9 correct predictions on the supplied synthetic test cases. This small test set does not establish general accuracy.

**Isolation and optimization:** All seven Task 5 validation checks passed. Streaming passage loading reduced Python-tracked peak memory from 51.04 MB to 20.81 MB (59.21% reduction) and median load time from 0.1885 s to 0.1835 s (2.65% improvement).

## 3. Engineering decisions and limitations

Source quotations and offsets are validated against original extracted text. Version history preserves both the old and corrected response, and the old citation resolves to its original version. Party statements are labelled as assertions rather than verified facts.

The graph and reranker experiments did not improve the Hybrid baseline, and the full-context meeting model performed worse than the original-context model. These results are reported without presenting them as improvements. The claim checker was evaluated on only nine supplied synthetic cases.

The Streamlit Public Library search is a lightweight lexical demonstration and is not the evaluated BM25/Dense/Hybrid pipeline. Isolation checks verify application-level source selection and selected outputs; they do not establish operating-system security boundaries or cover every possible cache state. Failure tests simulate missing resources rather than every real runtime failure.

The supplied legal text is not independently certified as current law. OCR, regex extraction and synthetic evaluation data have limitations. The tested environment was CPU-only, and Windows Application Control affected the scikit-learn DLL. Tesseract OCR must be installed separately from the Python package.

## 4. Reproduction

Install dependencies with `pip install -r requirements.txt`, install Tesseract OCR with the required language data, and launch the interface using:

`python -m streamlit run src/demo_app.py`

The source scripts, model artifacts, evaluation outputs and detailed reproduction notes are included in the project. Existing outputs can be inspected without retraining. Pretrained model downloads may be required when reproducing model experiments.

**Conclusion:** The prototype demonstrates document processing, traceable retrieval, matter-scoped workspaces, evaluation workflows and version-aware evidence handling. Its measured limitations are documented and should be considered before any real-world use.
