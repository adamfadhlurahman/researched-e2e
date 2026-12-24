# Third-Party Notices & Attributions

**Kit Kajian Revamped** integrates original research orchestration, multi-template DOCX/LaTeX engines, and bilingual academic writing skills alongside curated open-source agent skills licensed permissively under **MIT**, **Apache License 2.0**, and **CC0 1.0 Universal**. Every upstream license file and copyright notice is preserved inside its directory.

---

## 1. Original Kit Kajian Components (MIT License)

Original components authored by Adam Fadhlurahman (`@adamfadhlurahman`):
* Entrypoints & guardrails: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `PROJECT_STATUS.md`, `.gitignore`, `.agents/rules/research-guard.md`, `.cursor/rules/research-guard.mdc`, `docs/`, `kajian_config.example.json`
* Original & revamped skills:
  * `.agents/skills/kajian-autopilot/`
  * `.agents/skills/academic-paper-writer/`
  * `.agents/skills/template-adapter/`
  * `.agents/skills/qualitative-research/`
  * `.agents/skills/survey-sem-psychometrics/`
  * `.agents/skills/peer-review-response/`
  * `.agents/skills/kajian-pptx-builder/`
  * `.agents/skills/notion-research-sync/`
* Scripts: `inspect_docx_template.py`, `build_paper_docx.py`, `inspect_latex_template.py`, `build_paper_latex.py`, `build_cover_letter_docx.py`, `build_rebuttal_docx.py`, `output_guard.py`, `verify_paper_docx.py`, `audit_manuscript.py`, `build_zotero_map.py`, `generate_citation_specs.py`, `extract_voice_sample.py`, `search_papers.py`, `update_word_fields.py`, `update_kit.py`, `pptx_kit.py`, `inspect_pptx_design.py`, `render_pptx_qa.py`, `verify_pptx.py`, `sync_notion.py`, `setup_check.py`, `setup.ps1`, `setup.sh`

---

## 2. Bundled Open-Source Skills

### A. Humanizer English (`humanizer-english`)
* **Author / Copyright Holder:** Siqi Chen (`@blader`)
* **Upstream Repository:** <https://github.com/blader/humanizer>
* **License:** **MIT License** — Copyright (c) 2025 Siqi Chen
* **Location:** `.agents/skills/humanizer-english/` (`LICENSE` preserved)

### B. Humanizer Indonesia (`humanizer-indonesia`)
* **Author / Copyright Holder:** Pribadi Mumpuni Adhi (`@adhiprib`)
* **Upstream Repository:** <https://github.com/adhiprib/humanizer-indonesia>
* **License:** **MIT License** — Copyright (c) 2026 Pribadi Mumpuni Adhi
* **Location:** `.agents/skills/humanizer-indonesia/` (`LICENSE` preserved)

### C. Scientific Agent Skills (`K-Dense-AI/scientific-agent-skills`)
* **Author / Copyright Holder:** K-Dense Inc. (`@K-Dense-AI`)
* **Upstream Repository:** <https://github.com/K-Dense-AI/scientific-agent-skills>
* **License:** **MIT License** — Copyright (c) 2025 K-Dense Inc.
* **Bundled Curated Sub-Skills (`LICENSE` preserved in each directory):**
  * `.agents/skills/scientific-writing/`
  * `.agents/skills/literature-review/`
  * `.agents/skills/statistical-analysis/`
  * `.agents/skills/scientific-visualization/`
  * `.agents/skills/venue-templates/`
  * `.agents/skills/research-grants/`

### D. AI Research Skills (`WenyuChiou/ai-research-skills`)
* **Author / Copyright Holder:** Wenyu Chiou (`@WenyuChiou`)
* **Upstream Repository:** <https://github.com/WenyuChiou/ai-research-skills>
* **License:** **MIT License** — Copyright (c) 2026 Wenyu Chiou
* **Bundled Sub-Skills (`LICENSE` preserved in each directory):**
  * `.agents/skills/gap-to-topic/`
  * `.agents/skills/research-design-helper/`
  * `.agents/skills/literature-triage-matrix/`
  * `.agents/skills/paper-review/`
  * `.agents/skills/paper-summarize/`
  * `.agents/skills/research-hub/references/`

### E. EconAgentSkills (`JonasWeinert/EconAgentSkills`)
* **Author / Copyright Holder:** Jonas Weinert (`@JonasWeinert`) and contributors
* **Upstream Repository:** <https://github.com/JonasWeinert/EconAgentSkills>
* **License:** **CC0 1.0 Universal (Public Domain Dedication)**
* **Bundled Sub-Skills (`LICENSE` preserved in each directory):**
  * `.agents/AGENT_POLICY.md`
  * `.agents/skills/research-ideation/`
  * `.agents/skills/lit-review-assistant/`
  * `.agents/skills/working-with-data/`
  * `.agents/skills/python-panel-data/`
  * `.agents/skills/r-econometrics/`
  * `.agents/skills/stata-data-cleaning/`
  * `.agents/skills/stata-regression/`
  * `.agents/skills/econ-visualization/`

### F. Canva Skills (`canva-sdks/canva-skills`)
* **Author / Copyright Holder:** Canva
* **Upstream Repository:** <https://github.com/canva-sdks/canva-skills>
* **License:** **Apache License 2.0** — Copyright Canva
* **Location:** `.agents/skills/canva-kajian-studio/` (`LICENSE` & `NOTICE` preserved)

---

## 3. Optional External Software & MCP Integrations (Not Bundled)

Optionally works with separately installed user software: Zotero Desktop & `54yyyu/zotero-mcp` (MIT), Mendeley Reference Manager & `pallaprolus/mendeley-mcp` (MIT), EndNote & `gokmengokhan/endnote-mcp` (AGPL-3.0), `paper-search-mcp`, `pymupdf4llm`, `docsqueeze`, `notion-local`, `@canva/cli` / Canva MCP, R/RStudio, Stata, and TeX distributions (`TeX Live` / `MiKTeX` / Overleaf).

## External PDF Dependencies (Installed via pip, Not Bundled)
- `pdfplumber` (MIT License) for structured Markdown table extraction.
- `pypdf` (BSD-3-Clause License) as pure-Python fallback.
- `pymupdf` & optional `pymupdf4llm` (AGPL-3.0, Artifex Software) listed separately in `requirements-agpl-optional.txt` and invoked strictly as optional external user-installed Python packages (no AGPL source code is copied or vendored in this MIT repository).

---

## 4. Academic Integrity Disclaimer

`researched-e2e` is a research orchestration, evidence-grounding, and multi-template formatting toolkit. Researchers remain solely responsible for empirical validity, primary data ethics, original scholarly analysis, proper attribution, and compliance with target journal or institutional policies.
