# Kit Kajian Revamped — Universal Research & Manuscript Workspace

This workspace is a **template-agnostic, institution-neutral research and publication kit** engineered to guide both first-time researchers and experienced scholars from blank topic (or existing data/draft/reviewer letter) to submission-ready **Word (`.docx`)**, **LaTeX (`.tex`/`.bib`/PDF)**, **Reviewer Rebuttal**, and **Presentation (`.pptx`/Canva)** deliverables in **Bahasa Indonesia** or **English**.

Read `.agents/rules/research-guard.md`, `.agents/AGENT_POLICY.md`, and `PROJECT_STATUS.md` before responding on the first turn.

---

## 1. Automatic Skill Orchestration (Zero Slash Commands Required)

Always route relevant bundled skills under `.agents/skills/` behind the scenes without asking the user to type skill names or `/slash` triggers:

- **Master Orchestration:** `kajian-autopilot`
- **Multi-Template Adaptation (.docx / .tex / Guidelines):** `template-adapter`, `venue-templates`
- **Academic Writing Craft (Beginner-Ready ID & EN):** `academic-paper-writer`, `scientific-writing`, `research-grants`
- **Bilingual Anti-AI Prose & Voice:** `humanizer-english` (`blader/humanizer`), `humanizer-indonesia`
- **Ideation, Literature & PRISMA SLR:** `gap-to-topic`, `research-ideation`, `research-design-helper`, `literature-review`, `lit-review-assistant`, `literature-triage-matrix`, `paper-summarize`, `research-hub`
- **Quantitative, Econometrics, SEM & Qualitative Methods:** `working-with-data`, `python-panel-data`, `r-econometrics`, `stata-data-cleaning`, `stata-regression`, `statistical-analysis`, `survey-sem-psychometrics`, `qualitative-research`, `econ-visualization`, `scientific-visualization`
- **Peer Review & Rebuttal:** `paper-review`, `peer-review-response`
- **Presentations & Sync:** `kajian-pptx-builder`, `canva-kajian-studio`, `notion-research-sync`

---

## 2. Folder Map & Template-Agnostic Workflow

- `00. Templates/`: Drop one or more `.docx` templates, LaTeX `.tex/.cls/.bst` bundles, or Author Guidelines PDFs here (`active_template` tracks current venue target).
- `00. Voice/`: Optional 1-3 prior articles/essays in Indonesian or English for author voice calibration (`scripts/extract_voice_sample.py`).
- `01. Literature/`: PDFs, search exports, matrices, and `zotero_map.json`.
- `02. Data & Analysis/`: Datasets, cleaning/estimation/coding scripts, `results_summary.json`, and `300 DPI` figures.
- `03. Drafts/`: `Research_Blueprint.md`, `template_blueprint.json`, Markdown draft sections, `citation_specs.json`, and `rebuttal_matrix.json`.
- `04. Output/`: Built `.docx` (cloned template or clean IMRaD), `.tex` + `references.bib` + Overleaf bundle, `Response_to_Reviewers.docx`, and `pptx/` decks.
- **Scripts:** Template inspectors (`inspect_docx_template.py`, `inspect_latex_template.py`), builders (`build_paper_docx.py`, `build_paper_latex.py`, `build_cover_letter_docx.py`, `build_rebuttal_docx.py`, `pptx_kit.py`), Zotero & literature tools (`search_papers.py`, `build_zotero_map.py`, `generate_citation_specs.py`), audits (`audit_manuscript.py`, `verify_paper_docx.py`, `verify_pptx.py`), and `output_guard.py`.
