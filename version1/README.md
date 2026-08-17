# Version 1 Architecture & Design Document

## Executive Summary
Version 0 was designed from the ground up as a **report-agnostic, evidence-grounded safety reporting architecture** rather than a single hardcoded PADER script. 

To expand from PADER to PSUR, PBRER, DSUR, or CSR, **zero core Python analysis code needs to be rewritten**. 

New report types are added purely through declarative YAML configurations and reusable analysis modules.

---

## Key Architectural Highlights

### 1. Section Dependencies & Decoupling
In Version 1, each report section declares its explicit data dependencies in a YAML specification:
```yaml
sections:
  - id: interval_cumulative_case_tabulations
    title: Summary Tabulations of Adverse Drug Reactions
    required_analyses: [reaction_analysis, outcome_analysis]
    prompt_template: prompts/psur_reactions.txt
```
The system inspects required analyses, executes deterministic Python modules on demand, and packages scoped JSON evidence packets for each section.

### 2. Declarative Prompt & Instruction Engine
Different report types carry distinct regulatory tones and structure rules:
- **PADER (FDA 21 CFR 314.80)**: Focuses on 15-day expedited alerts, 1-year interval counts, and US postmarketing safety.
- **PSUR (EU GVP Module VII)**: Emphasizes cumulative benefit-risk evaluation and signal detection.
- **PBRER (ICH E2C(R2))**: Evaluates global benefit-risk ratio and clinical study vs post-marketing exposure.

Section prompts are modular files stored in `prompts/` and configured per report type.

### 3. Reusable Analysis Libraries
The core deterministic Python modules (`case_analysis`, `demographic_analysis`, `reaction_analysis`, `outcome_analysis`, `alert_analysis`, `trend_analysis`) serve all report types identically. A single unique case counting function or age bucketing function serves PADER, PSUR, and PBRER without code duplication.

### 4. Versioning & Lineage Tracking
Every generated report output embeds line-level metadata tracking:
- Exact dataset filename & MD5 hash
- Analysis engine version
- LLM provider & model ID (e.g. `gemini-2.5-flash` / `gpt-4o-mini`)
- Evidence packet snapshot
- Validation pass audit trail

### 5. Automated Claim Verification & Grounding Traceability
Every factual number generated in any section narrative is validated against the source evidence packet. Sentence-level numerical claims link back to the exact JSON field that provided the evidence.

---

## How to Run Version 1 Engine
```bash
python -m version1.multi_report_runner
```
