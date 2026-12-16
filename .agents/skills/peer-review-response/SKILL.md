---
name: peer-review-response
description: End-to-end journal peer-review revision workflow. Parses reviewer & editor comments, classifies Major/Minor/Methodological/Editorial items, executes empirical re-checks or prose upgrades, tracks manuscript changes cleanly, and compiles a publication-grade `Response_to_Reviewers.docx` via `build_rebuttal_docx.py`.
license: MIT
---

# Peer-Review Response & Manuscript Revision

Activate whenever the researcher receives **Revise and Resubmit (Major / Minor Revision)** letters, thesis committee comments, or editorial feedback to respond to systematically.

---

## 1. Zero-Shortcuts Triage Protocol

1. **Ingest Every Word of the Decision Letter:** Never paraphrase away difficult objections! Split the decision letter verbatim into indexed items (`E1..En` for Editor, `R1.1..R1.k`, `R2.1..R2.k`, etc.).
2. **Classify Action Type:**
   - **A · Empirical / Analytical Check Needed:** Robustness test, alternative estimator, sample filter, VIF/diagnostic table, qualitative coding verification -> run script in `02. Data & Analysis/` first! Never promise *"We ran robustness X"* without actually running it.
   - **B · Literature / Framing Clarification:** Missing seminal paper, unclear theoretical mechanism, overstated causal claim -> verify citations via `search_papers.py` / Zotero, soften causal language where appropriate.
   - **C · Structural / Style / Formatting Fix:** Word limit cut, moving dense tables to Supplementary Appendix, relabeling figure axes -> verify `template_blueprint.json`.
   - **D · Respectful Polite Disagreement (When Evidence Supports Author):** Ground rebuttal politely in empirical evidence, institutional context, or methodological literature rather than defensiveness.

---

## 2. Building the Rebuttal Matrix & Document

Create `03. Drafts/rebuttal_matrix.json` mapping every comment cleanly:
- **Item ID** (`R1.1`)
- **Verbatim Reviewer Comment**
- **Author Response** (calm, appreciative, specific, bilingual `ID`/`EN` matching submission language, polished through `humanizer-english` / `humanizer-indonesia`)
- **Action Taken & Exact Manuscript Location** (e.g., *"Section 3.2, page 9, para. 2; added Table 4 and footnote 3"*)

Compile the formatted response letter cleanly:
```powershell
python scripts/build_rebuttal_docx.py "03. Drafts/rebuttal_matrix.json" --out "04. Output/Response_to_Reviewers.docx"
```
`build_rebuttal_docx.py` enforces `output_guard.py` so manual edits to an existing response letter are never overwritten without `--force`.

---

## 3. Synchronized Manuscript Update

After every item in `rebuttal_matrix.json` is verified:
1. Apply corresponding prose, table, figure, and citation updates to `03. Drafts/` and rebuild `.docx` / `.tex`.
2. Verify all exact page/section/table numbers cited in `Response_to_Reviewers.docx` match the freshly rebuilt manuscript 100%!
