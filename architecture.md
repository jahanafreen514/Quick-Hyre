# GenAR Safety Reporting System Architecture

## Architecture Flow Diagram

```mermaid
flowchart TD
    subgraph Data Layer [Deterministic Python Data Engine]
        A[Bisoprolol ICSR Dataset .xlsx] --> B[Data Loader & Schema Validator]
        B --> C[Dataset Cleaning & Deduplication]
        C --> D[Deterministic Safety Engine]
        
        subgraph Safety Analyses [Deterministic Python Computations]
            D --> D1[Case & Period Analysis]
            D --> D2[Demographic Analysis: Age/Sex/Country]
            D --> D3[Reaction PT Frequency Ranking]
            D --> D4[Outcome Breakdown]
            D --> D5[15-Day Alert Analysis]
            D --> D6[Monthly Trend Engine]
        end
    end

    subgraph Evidence & Control [Evidence Packets & Prompt Design]
        D1 & D2 & D3 & D4 & D5 & D6 --> E[Evidence Packet Builder]
        E -->|Produces Scoped JSON Packets| F[Prompt Construction & Safety Rules]
    end

    subgraph AI Layer [Evidence-Grounded AI Generation]
        F --> G[LLM Client Abstraction]
        G -->|Gemini / OpenAI / Fallback| H[Section Narrative Generator]
    end

    subgraph Trust & Review [Validation & Control]
        H --> I[Claim & Numerical Fact Validator]
        I -->|Verifies Figures vs Evidence| J[Interactive / Automated Human Review]
        J -->|Approve / Flag| K[Approved Narrative Assembly]
    end

    subgraph Output Layer [Multi-Format Report Generator]
        K --> L[Markdown Generator]
        K --> M[HTML Generator]
        K --> N[PDF Generator]
    end

    classDef pythonEngine fill:#2b6cb0,color:#fff,stroke:#1a365d,stroke-width:2px;
    classDef aiEngine fill:#805ad5,color:#fff,stroke:#4c1d95,stroke-width:2px;
    classDef trustEngine fill:#dd6b20,color:#fff,stroke:#7b341e,stroke-width:2px;

    class A,B,C,D,D1,D2,D3,D4,D5,D6,E,L,M,N pythonEngine;
    class G,H aiEngine;
    class F,I,J,K trustEngine;
```

---

## Detailed Component Responsibilities

### 1. Deterministic Python Engine (Python)
- **Data Loading & Validation**: Inspects columns, checks row count (1,068), deduplicates to unique `safetyreportid` cases (1,024), parses dates safely.
- **Statistical Aggregation**: Computes total cases, serious vs non-serious counts, seriousness criteria flags, age bucketing (0-17, 18-44, 45-64, 65+, Unknown), sex distribution, country mapping, MedDRA Preferred Term frequencies, reaction outcome counts, 15-day expedited alert counts, and monthly time-series trends.
- **Evidence Packet Assembly**: Converts computed statistics into isolated JSON evidence packets per section.
- **Fact & Claim Validation**: Parses generated text narratives and checks every numerical figure against source evidence packets.

### 2. AI Narrative Generation (LLM)
- **Section Interpretation**: Translates approved evidence JSON into professional, neutral regulatory narrative paragraphs.
- **Prompt Safety Guardrails**: Prompts explicitly forbid independent arithmetic, causality inferences, inventing missing data (e.g. SOC, CCDS, history of actions), or altering numbers.
