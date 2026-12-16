---
name: qualitative-research
description: End-to-end qualitative & mixed-methods research methodology skill covering Case Study, Phenomenology, Grounded Theory, Ethnography, Policy/Document Analysis, interview protocol design, ethical anonymization, inductive/deductive thematic coding trees, triangulation, trustworthiness checks, and COREQ/SRQR reporting.
license: MIT
---

# Qualitative & Mixed-Methods Research

Activate whenever the study relies on interviews, focus group discussions (FGD), observation, policy/legal documents, open-ended texts, or qualitative case comparisons, either standalone or paired with quantitative data (Mixed-Methods).

---

## 1. Design Alignment & Reporting Standards
- **Methodological Traditions:** Case Study (Yin / Stake), Thematic Analysis (Braun & Clarke 6-phase reflexive or codebook), Grounded Theory (Strauss & Corbin / Charmaz open -> axial -> selective coding), Phenomenology (IPA), Policy/Content Analysis.
- **Reporting Standards:** Follow **COREQ** (for interview/FGD studies) or **SRQR** (Standards for Reporting Qualitative Research) so Methods sections survive strict Sinta/Scopus peer review.
- **Zero-Exposure Ethics:** Always anonymize informants (`Informant P1`, `Regulator R2`, `Firm Manager F3`) in raw exports, coding logs, quotes, and tables; never include real personal names, taxpayer IDs, or private contact metadata unless explicitly public figures speaking on public record.

---

## 2. Systematic Qualitative Workflow

1. **Sampling & Saturation Logic:**
   - Document *why* informants/documents were selected (purposive, maximum variation, theoretical, or snowball sampling) and state the explicit saturation criterion (e.g., zero new first-order codes after consecutive interview rounds).
2. **Data Inventory & Coding Ledger (`02. Data & Analysis/coding/`):**
   - Store interview/document transcripts or coded excerpts cleanly, building a structured **Coding Tree / Data Structure** (`First-order codes` -> `Second-order themes` -> `Aggregate theoretical dimensions` à la Gioia methodology when suitable).
   - Provide reproducible Python/JSON or spreadsheet thematic frequency + co-occurrence matrices when quantifying code prevalence without falsely treating qualitative themes as statistical probability.
3. **Trustworthiness (4 Criteria of Lincoln & Guba):**
   - **Credibility:** Triangulation (source, method, or investigator), member checking, negative case analysis.
   - **Transferability:** Thick contextual description of the setting.
   - **Dependability:** Clear audit trail from raw transcript ID -> code -> theme.
   - **Confirmability:** Researcher reflexivity note and verbatim evidence anchoring every claim.
4. **Writing Findings Without "Quote-Dumping":**
   - Never string together block quotes without interpretation! Follow: **Analytical Theme Claim -> Mechanism Explanation -> Brief Illustrative Verbatim Excerpt (`[Informant P2, Senior Analyst]`) -> Link to Theory/Literature**.
