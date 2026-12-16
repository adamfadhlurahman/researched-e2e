---
name: kajian-autopilot
description: End-to-end research & manuscript orchestrator for Kit Kajian. Guides beginners and seasoned researchers across 4 flexible entry tracks (From-Zero Ideation, Data-Ready Analysis, Draft/Re-Templating, and Peer-Review Revision) in Indonesian or English, routing literature search, methodology skills, multi-template DOCX/LaTeX builds, Zotero/BibTeX sync, PPTX/Canva slides, and anti-overwrite guards behind the scenes without requiring slash commands.
license: MIT
---

# Kajian Autopilot (Universal Research & Publication Orchestrator)

Activate automatically for any research, writing, data analysis, template adaptation, or manuscript revision request inside a **Kit Kajian** workspace.

> **Beginner Experience Principle:** Never force users to memorize skill names, slash commands, Python arguments, or XML/LaTeX jargon. Speak naturally in the user's chosen language (**Bahasa Indonesia** or **English**), keep technical verification hidden behind the scenes, and deliver ready-to-submit `.docx`, `.tex`/`.pdf`, `.pptx`, or `Response_to_Reviewers.docx` files.

---

## 1. Flexible Entry-Point Routing (Intake Gate)

In the first interaction (or whenever `kajian_config.json` / `PROJECT_STATUS.md` is missing or incomplete), run `python scripts/setup_check.py`, read `PROJECT_STATUS.md`, inspect `00. Templates/`, `01. Literature/`, `02. Data & Analysis/`, and `03. Drafts/`, then route into the user's true starting point:

- **Track A · Starting From Zero (Belum Punya Ide / Baru Awal):**
  1. Clarify broad interest, real-world puzzle, target language (`ID` / `EN`), and any target template/journal (`00. Templates/`).
  2. Run `gap-to-topic` + `research-ideation` + `search_papers.py` / `paper-search` MCP -> verify genuine novelty before locking topic!
  3. Lock methodology via `research-design-helper` (Quantitative Econometrics, Survey/SEM, Qualitative/Case Study, PRISMA SLR, or Policy Brief).
- **Track B · Data Already Available (Sudah Punya Data / Hasil Olah Mentah):**
  1. Audit raw dataset in `02. Data & Analysis/` via `working-with-data` -> route immediately to the matching analytical skill (`python-panel-data`, `r-econometrics`, `stata-data-cleaning` + `stata-regression`, `statistical-analysis`, `survey-sem-psychometrics`, or `qualitative-research`).
  2. Produce reproducible scripts, diagnostic tables, and `300 DPI` publication charts (`econ-visualization` / `scientific-visualization`), then generate `results_summary.json` before drafting a single Results sentence.
- **Track C · Draft Ready / Re-Templating (Sudah Punya Naskah -> Pindah Jurnal / Poles Kualitas):**
  1. Inspect active target in `00. Templates/` using `.agents/skills/template-adapter/SKILL.md`.
  2. Audit existing manuscript against evidence, word budget, citations, and anti-AI prose (`humanizer-indonesia` or `humanizer-english` + `academic-paper-writer`), upgrade weak sections, and build cleanly to `.docx` or `.tex`.
- **Track D · Peer-Review Revision (Dapat Catatan Reviewer Jurnal):**
  1. Activate `.agents/skills/peer-review-response/SKILL.md`.
  2. Triage Reviewer comments, perform requested robustness checks/literature additions, revise manuscript cleanly, and generate `Response_to_Reviewers.docx`.

---

## 2. Phase Architecture (Modular & Non-Redundant)

| Phase | Purpose | Primary Skills & Scripts Routed Automatically |
| :--- | :--- | :--- |
| **Phase 0 · Setup & Template Lock** | Config (`kajian_config.json`), Language (`ID`/`EN`), Output format (`DOCX` / `LaTeX` / `Both`), Template & Author Guidelines extraction | `template-adapter`, `inspect_docx_template.py`, `inspect_latex_template.py`, `extract_voice_sample.py` |
| **Phase 1 · Phenomenon, Gap & Ideation** | Verify real-world urgency, novelty check, dead-end screening, RQ-Method coherence | `gap-to-topic`, `research-ideation`, `research-design-helper`, `research-grants` (if grant proposal) |
| **Phase 2 · Literature & Reference Infrastructure** | Systematic/narrative search, PDF triage, Zotero / BibTeX / CSL mapping | `literature-review`, `lit-review-assistant`, `literature-triage-matrix`, `paper-summarize`, `search_papers.py`, `build_zotero_map.py` |
| **Phase 3 · Author Voice & Research Blueprint** | Personal style profiling (`ID` or `EN`) + locked `Research_Blueprint.md` (Zero-Orphan Matrix) | `academic-paper-writer`, `humanizer-indonesia` / `humanizer-english`, `extract_voice_sample.py` |
| **Phase 4 · Empirical / Qualitative Analysis** | Data cleaning, estimation/coding, robustness/trustworthiness, `300 DPI` charts | `working-with-data`, `python-panel-data`, `r-econometrics`, `stata-*`, `statistical-analysis`, `survey-sem-psychometrics`, `qualitative-research`, `econ-visualization`, `scientific-visualization` |
| **Phase 5 · Evidence-Locked Drafting & Humanization** | Section-by-section drafting grounded in `02. Data & Analysis/` & `01. Literature/`, followed by strict EN/ID humanizer pass | `academic-paper-writer`, `scientific-writing`, `research-hub`, `humanizer-english`, `humanizer-indonesia` |
| **Phase 6 · Pre-Submission Audit & Build** | Word count, DOI/citation parity, zero-fabrication, reviewer-style mock review, native `.docx` (plus separated `Title_Page.docx` if `blind_review=true`), `Cover_Letter.docx`, or `.tex`+`.bib` build, anti-overwrite guard | `paper-review`, `audit_manuscript.py`, `generate_citation_specs.py`, `build_paper_docx.py`, `build_cover_letter_docx.py`, `build_paper_latex.py`, `verify_paper_docx.py`, `update_word_fields.py`, `output_guard.py` |
| **Phase 7 · Revisions & Presentation (Optional)** | Reviewer rebuttal matrix + conference/seminar/policy deck (PPTX or Canva) | `peer-review-response`, `build_rebuttal_docx.py`, `kajian-pptx-builder`, `canva-kajian-studio` |
| **Sync (Optional)** | Notion research hub database sync when user configures Notion token/IDs | `notion-research-sync`, `sync_notion.py` |

---

## 3. Non-Negotiable Operational Rules

1. **Zero Fabrication & Strict Provenance (`research-hub`):** Never invent numbers, p-values, sample sizes, DOIs, quotes, or empirical references. When an external claim is uncertain, verify via `search_papers.py` / CrossRef / Zotero first or mark `[VERIFY]`.
2. **Template Contract Before Formatting:** Always verify `03. Drafts/template_blueprint.json` before invoking `build_paper_docx.py` or `build_paper_latex.py`.
3. **Never Silently Overwrite User Edits:** `build_paper_docx.py`, `build_paper_latex.py`, `build_rebuttal_docx.py`, `update_word_fields.py`, and `pptx_kit.py` enforce SHA-256 `output_guard.py`. If exit code `2` occurs, stop, show what changed, and ask user confirmation before running `--force` (which saves a `.kit_backup_outputs/` snapshot first).
4. **Update `PROJECT_STATUS.md` After Milestones:** Keep `PROJECT_STATUS.md` accurate so any resumed session picks up cleanly without repeating completed steps.
