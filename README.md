# GenAR AI Engineering Challenge — Regulatory Safety Reporting System (PADER Engine)

An autonomous, evidence-grounded, traceable AI safety reporting prototype for post-marketing pharmacovigilance data (`Bisoprolol ICSR dataset`).

The core architectural principle of this system is:
> **PYTHON computes.**  
> **AI interprets and writes.**  
> **Evidence controls what AI is allowed to say.**  
> **Human reviews before finalization.**

---

## 1. Project Overview

Pharmaceutical companies continuously receive Individual Case Safety Reports (ICSRs) of adverse events. Periodically, these reports must be validated, analyzed, aggregated, and compiled into structured regulatory submissions (e.g. FDA PADER under 21 CFR 314.80).

This system ingests raw safety datasets, executes 100% deterministic Python analyses, builds structured evidence packets, uses AI to write grounded section narratives, validates every numeric claim against evidence, and enforces human safety review prior to outputting multi-format reports (`Markdown`, `HTML`, `PDF`).

---

## 2. Quick Installation & Setup

### Prerequisites
- Python 3.10+ (Tested on Python 3.14)
- `pip`

### Step 1: Clone / Extract Repository
```bash
git clone <repo_url>
cd genar-challenge
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables (Optional)
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
To enable live AI generation using Gemini or OpenAI, set:
```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key_here
# OR
# LLM_PROVIDER=openai
# OPENAI_API_KEY=your_openai_api_key_here
```
*Note: If no API key is provided, the system automatically runs the 100% deterministic local fallback engine, generating complete evidence-grounded reports without requiring external network calls.*

---

## 3. How to Run

### Command to Regenerate the Entire PADER Report
```bash
python -m src.main
```

### Command Options
- Specify a custom dataset path:
  ```bash
  python -m src.main --data path/to/dataset.xlsx
  ```
- Run interactive CLI human review mode:
  ```bash
  python -m src.main --interactive
  ```
- Override AI provider (e.g. `deterministic`, `gemini`, `openai`):
  ```bash
  python -m src.main --provider deterministic
  ```

### Command to Run Unit & Integration Tests
```bash
python -m pytest tests/
```

---

## 4. System Architecture & Data Flow

```
Raw ICSR Data (.xlsx)
        │
        ▼
Data Validation & Schema Engine
        │
        ▼
Deterministic Python Safety Engine ─── (Case, Age, Sex, Country, RX, Alerts, Trends)
        │
        ▼
Evidence Packet Builder ───────────── (Produces 8 Scoped JSON Evidence Packets)
        │
        ▼
Section-Specific AI Generator ──────── (LLM Abstraction with Grounding Rules)
        │
        ▼
Claim & Evidence Validator ────────── (Extracts Numbers & Checks vs Evidence)
        │
        ▼
Human Safety Review System ────────── (Approve / Flag Audit Trail)
        │
        ▼
Multi-Format Report Generator ─────── (Markdown, HTML, PDF Outputs)
```

---

## 5. Deterministic Python vs AI Split

| Task / Responsibility | Handling Engine | Rationale |
| --- | --- | --- |
| Raw Data Ingestion & Cleaning | **Deterministic Python** | Guarantees schema validation and duplicate row detection. |
| Case Deduplication (`safetyreportid`) | **Deterministic Python** | 1,068 rows contain 1,024 unique cases; LLMs hallucinate counts. |
| Serious vs Non-Serious Calculation | **Deterministic Python** | Exact percentage calculation (1,023 serious / 1 non-serious). |
| Age Group Bucketing (0-17, 18-44, 45-64, 65+, Unknown) | **Deterministic Python** | Derived deterministically from numeric `patient_patientonsetage`. |
| Sex & Country Breakdown | **Deterministic Python** | Resolves `occurcountry` with fallback to `reportercountry`. |
| Preferred Term (PT) Reaction Rankings | **Deterministic Python** | Counts unique cases per MedDRA PT (top reaction: Acute kidney injury = 80 cases). |
| 15-Day Expedited Alert Analysis | **Deterministic Python** | Filters `fulfillexpeditecriteria == 'yes'` (1,023 cases, 67 fatal). |
| Monthly Time-Series Trends | **Deterministic Python** | Groups 13 monthly periods (peak: July 2025 with 109 cases). |
| Evidence Packet Assembly | **Deterministic Python** | Assembles scoped JSON context for LLM calls. |
| Controlled Narrative Generation | **AI Layer (LLM / Fallback)** | Converts pre-computed JSON evidence into professional regulatory prose. |
| Numerical Claim Validation | **Deterministic Python** | Regex/NLP claim extraction verified against evidence packet. |
| Human Review Supervision | **Deterministic Python & CLI** | Interactive Approve / Flag workflow. |

---

## 6. Deterministic Safety Statistics Produced (Bisoprolol Dataset)

- **Total Dataset Rows:** 1,068
- **Total Unique Cases (`safetyreportid`):** 1,024
- **Reporting Period:** `2024-12-27` to `2025-12-26`
- **Serious Cases:** 1,023 (99.9%) | **Non-Serious Cases:** 1 (0.1%)
- **15-Day Expedited Alert Cases:** 1,023 (99.9%)
- **Age Bucketing:**
  - `65+`: 675 cases (65.92%)
  - `45-64`: 204 cases (19.92%)
  - `18-44`: 45 cases (4.39%)
  - `0-17`: 16 cases (1.56%)
  - `Unknown`: 84 cases (8.2%)
- **Sex Distribution:** Female: 503 (49.12%) | Male: 493 (48.14%) | Unknown: 28 (2.73%)
- **Top 5 MedDRA Preferred Terms:**
  1. `Acute kidney injury`: 80 cases (7.81%)
  2. `Drug ineffective`: 54 cases (5.27%)
  3. `Hypotension`: 46 cases (4.49%)
  4. `Drug interaction`: 43 cases (4.2%)
  5. `Dyspnoea`: 38 cases (3.71%)
- **Fatal Cases:** 67 fatal cases (`seriousnessdeath == 'yes'`), 132 fatal reaction outcomes.
- **Peak Monthly Reporting:** July 2025 (109 cases).

---

## 7. Grounding & Safety Guardrails

To prevent AI hallucinations, the LLM NEVER sees raw dataset files. Instead, it receives scoped JSON evidence packets containing only the required figures.

Every prompt contains explicit system instructions:
- *Summarize ONLY the figures provided in the evidence packet.*
- *Do NOT perform independent arithmetic.*
- *Do NOT infer medical causality or claim an observation is a confirmed safety signal.*
- *Use neutral, objective regulatory tone suitable for FDA 21 CFR 314.80.*

---

## 8. Claim & Evidence Validation Engine

After generation, `src/validation/claim_validator.py` extracts all numerical claims (case counts, percentages, dates, reaction numbers) from the generated text and matches them against the source JSON evidence packet.

- **Status PASS**: All numbers match evidence or standard constants.
- **Status REVIEW_RECOMMENDED**: Any unverified or conflicting number is flagged for human review.

*Test Suite Verification:* Current automated test suite achieves **100% PASS** across all 102 validated claims.

---

## 9. Human Review Workflow

The pipeline includes a human safety review step (`src/review/human_review.py`):
1. Safety reviewer can run `python -m src.main --interactive`.
2. Interactive CLI displays generated text alongside evidence packets and validation status.
3. Reviewer issues `Approve` or `Flag` commands with audit feedback.
4. Final report is generated ONLY when approved. An audit trail is logged to `outputs/human_review_audit.json`.

---

## 10. Known System Limitations

1. **No History of Actions Data Supplied:** The challenge dataset does not contain regulatory actions, labeling changes, or safety studies. The system explicitly states that no history of actions information was provided for this period.
2. **No Product Label / CCDS Supplied:** Expectedness (labelled vs unlabelled status) requires a CCDS reference. As specified in Appendix B, expectedness classification is out of scope for Version 0.
3. **No System Organ Class (SOC) Field:** The dataset provides MedDRA Preferred Terms (PT) only. Per challenge guidelines, the system reports reactions strictly at the PT level without manufacturing unverified SOC classifications.

---

## 11. Version 1 Extensibility

The system is designed for multi-report extensibility (PADER, PSUR, PBRER, DSUR, CSR).
Declarative YAML configs (`configs/pader.yaml`, `version1/configs/psur.yaml`, etc.) define required sections and analysis dependencies.

To test Version 1 dynamic report processing:
```bash
python -m version1.multi_report_runner
```
See [`version1/README.md`](file:///c:/Users/hairt/Downloads/QUICKHYRE/version1/README.md) for the complete design document.

---

## Output Files Summary
- **Markdown Report:** `outputs/report_output.md`
- **HTML Report:** `outputs/report_output.html`
- **PDF Report:** `outputs/report_output.pdf`
- **Analysis Data:** `outputs/analysis_summary.json`
- **Data Quality Report:** `outputs/data_quality_report.md`
- **Validation Audit:** `outputs/claim_validation_summary.json`
- **Human Review Log:** `outputs/human_review_audit.json`
