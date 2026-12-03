# RuleCheck AI
**Saumya Chaudhary** | [LinkedIn](https://www.linkedin.com/in/saumya-chaudhary-5364a030b/)

A local-first **Retrieval-Augmented Generation (RAG)** compliance auditing application that cross-checks organizational policies, technical documentation, and operational evidence (`PDF`, `DOCX`, `TXT`) against structured control checklists (such as **ISO 27001** and **SOC 2**). 

Instead of manual line-by-line reviews, RuleCheck AI retrieves relevant evidence passages for each control, evaluates compliance coverage using structured LLM outputs, flags missing gaps and risks, and exports a clean audit report in CSV format.

---

## Core Capabilities
- **Multi-Format Document Ingestion:** Parses and cleans text from uploaded `PDF`, `DOCX`, and `TXT` files into token-sized chunks.
- **Local Semantic Search (ChromaDB):** Generates vector embeddings and stores them in a persistent local Chroma collection for fast evidence retrieval.
- **Structured Compliance Evaluation:** Evaluates every control requirement and enforces strict JSON responses containing coverage status (`Covered` / `Partially Covered` / `Not Covered`), gap analysis, risk impact, actionable recommendations, and a model confidence score.
- **Interactive Audit Dashboard:** Built with Streamlit to test semantic retrieval queries, run full compliance audits, inspect control-level results, and export findings as a downloadable CSV.

---

## System Pipeline

```text
Policy / Evidence Docs (PDF / DOCX / TXT)
       │
       ▼
[loaders.py] ──► Text Extraction & Token Chunking
       │
       ▼
[rag_client.py & vectorstore.py] ──► Embedding Generation & Local ChromaDB Storage
       │
       ▼
[evaluator.py] ──► Semantic Evidence Retrieval per Control (controls.csv) + Structured LLM Audit
       │
       ▼
[interface.py] ──► Interactive Streamlit Audit Table & One-Click CSV Export
```

---

## Repository Structure

```text
rulecheck-ai/
├── interface.py        # Streamlit web interface (document upload, retrieval tester, audit runner, CSV export)
├── loaders.py          # Document parsing (PDF/DOCX/TXT), text normalization, and chunking logic
├── rag_client.py       # LLM and embedding API client wrapper
├── vectorstore.py      # Local ChromaDB initialization, indexing, and similarity search
├── evaluator.py        # Control-by-control RAG evaluation and structured JSON output parsing
├── test_LLM.py         # Standalone connectivity check for verifying LLM API credentials
├── controls.csv        # Sample compliance control checklist (id, control, question)
└── .env                # Environment variables for API credentials (excluded from Git)
```

---

## Getting Started

### Prerequisites
- **Python 3.10 or higher**
- **API Key** configured in `.env` (supports `gpt-4o-mini` for evaluation and `text-embedding-3-small` for embeddings)

### 1. Clone the Repository
```bash
git clone [https://github.com/ssomssom/rulecheck-ai.git](https://github.com/ssomssom/rulecheck-ai.git)
cd rulecheck-ai
```

### 2. Set Up a Virtual Environment
**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install streamlit openai chromadb pypdf docx2txt python-dotenv pandas tiktoken pydantic
```

### 4. Configure Environment Variables
Create a `.env` file in the project root directory and add your API key:
```env
OPENAI_API_KEY=your_api_key_here
```

### 5. Verify Connectivity & Launch
Run the quick API sanity check, then start the Streamlit server:
```bash
python test_LLM.py
streamlit run interface.py
```
The application will be available locally at `http://localhost:8501`.

---

## Audit Workflow & Schema

### Input Control Format (`controls.csv`)
Each row defines a specific compliance rule or audit question to verify against uploaded documents:
```csv
id,control,question
AC-01,Access Control,"Are role-based access controls and least-privilege policies enforced and periodically reviewed?"
LM-01,Logging & Monitoring,"What mechanisms record system and user activity, and how frequently are logs audited?"
CM-01,Change Management,"Is there a documented peer-review and approval workflow prior to production changes?"
IR-01,Incident Response,"Are incident escalation procedures documented and tested on a regular schedule?"
```

### Generated Audit Report Columns
| Field | Description |
| :--- | :--- |
| **Control ID** | Unique identifier mapped from `controls.csv`. |
| **Control** | Security or operational domain being audited. |
| **Coverage** | Classification of compliance (`Covered`, `Partially Covered`, or `Not Covered`). |
| **Gaps** | Specific requirements missing or unclear in the uploaded documentation. |
| **Risk** | Operational or security exposure caused by the identified gap. |
| **Recommendation** | Concrete steps required to achieve full compliance. |
| **Confidence** | Numerical score (`0.0` – `1.0`) indicating retrieval and assessment certainty. |

---

## Common Troubleshooting
- **Garbled characters in Excel CSV exports:** Open the file in Excel via **Data -> From Text/CSV** and set **File Origin** to `65001: Unicode (UTF-8)`, or encode exports using `utf-8-sig`.
- **Stale vector index between audits:** Use the **Reset Vector Store** option in the Streamlit sidebar to clear the local `chroma/` directory before indexing a new set of documents.

---

## Planned Enhancements
- **Auto-Remediation Diff Engine:** Generate side-by-side policy/config patches using Python's `difflib` for failed controls.
- **SQLite Audit History:** Persist historical audit runs, timestamps, and compliance scores in a local relational database.
- **Automated Evaluation Suite (`eval_test.py`):** Benchmark retrieval precision and structured JSON output accuracy across labeled test cases.