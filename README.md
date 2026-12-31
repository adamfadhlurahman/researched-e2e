# researched-e2e — End-to-End Template-Agnostic AI Research & Publication Kit

[![CI](https://github.com/adamfadhlurahman/researched-e2e/actions/workflows/ci.yml/badge.svg)](https://github.com/adamfadhlurahman/researched-e2e/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/adamfadhlurahman/researched-e2e?color=brightgreen)](https://github.com/adamfadhlurahman/researched-e2e/releases/latest)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

> **Zero institution lock-in. Zero rigid templates. Bilingual (`English` & `Bahasa Indonesia`).**  
> Guide complete beginners who have never written a paper — and accelerate senior researchers — from blank observation or raw data all the way to submission-ready **Word (`.docx`)**, **LaTeX (`.tex`/`.bib`/PDF)**, **Double-Blind Title Page & Cover Letter**, **Reviewer Rebuttal (`Response_to_Reviewers.docx`)**, and **Editable Presentation (`.pptx`/Canva)** outputs formatted to **your own target journal or agency template**.

---

## Quick Start for Complete Beginners (Zero Terminal Required)

You do **not** need to know Python, Git, LaTeX, slash commands, or AI skill names:

1. **Install an AI coding agent on your laptop:** [Antigravity (AGY)](https://antigravity.google/), [Claude Code](https://docs.anthropic.com/), [Codex CLI](https://openai.com/), or [Cursor](https://cursor.com/) *(Pro plan recommended so long literature & data sessions do not hit frustrating rate limits).*
2. **Download or clone this folder:**
   ```powershell
   git clone https://github.com/adamfadhlurahman/researched-e2e.git
   ```
   *(Or tell your agent in chat: `"Clone https://github.com/adamfadhlurahman/researched-e2e into a new folder and check if everything is ready."`)*
3. *(Optional)* Drop one or more target journal `.docx` templates, LaTeX `.tex/.cls/.bst` bundles, or Author Guidelines PDFs into `00. Templates/`, plus 1-3 samples of your own prior writing into `00. Voice/`.
4. **Open the folder in your agent and talk normally** — e.g., *"Halo, bantu aku mulai riset dari nol"* or *"Here is my dataset and Elsevier template, let's build the paper."* The assistant automatically checks Python readiness, asks short numbered onboarding questions, and runs every verification loop behind the scenes.

*(Optional manual setup if you prefer running the installer yourself beforehand: `powershell -ExecutionPolicy Bypass -File scripts/setup.ps1` on Windows, or `bash scripts/setup.sh` on macOS/Linux).*

---

## What Makes `researched-e2e` Original (Added Engineering Value)

Rather than bundling raw third-party prompts unmodified, `researched-e2e` builds an original, tested Python & agent engineering layer on top of permissive open-source research skills:

| Original Component | What It Solves | Key Files |
| :--- | :--- | :--- |
| **Multi-Template `.docx` Cloner** | Reads arbitrary journal Word templates (1 or 2 columns, continuous section breaks, custom styles, auto-numbered headings), preserves publisher headers/footers/columns, and injects Booktabs tables, `300 DPI` charts, equations, JEL codes, & live Zotero XML citations. | [`inspect_docx_template.py`](./scripts/inspect_docx_template.py), [`build_paper_docx.py`](./scripts/build_paper_docx.py), [`verify_paper_docx.py`](./scripts/verify_paper_docx.py) |
| **LaTeX + Overleaf Engine** | Inspects `.tex/.cls/.bst` bundles (including `elsarticle`/`acmart`/`revtex` frontmatter order and `natbib`/`biblatex`), converts drafts while protecting underscores in BibTeX keys, syncs `references.bib`, and packages upload-ready `*_overleaf_bundle.zip` (plus local PDF compile). | [`inspect_latex_template.py`](./scripts/inspect_latex_template.py), [`build_paper_latex.py`](./scripts/build_paper_latex.py) |
| **Double-Blind & Submission Bundle** | When `blind_review: true`, automatically strips author metadata from the manuscript (`Author = Anonymous`) and emits a companion un-redacted `Title_Page.docx` plus formal `Cover_Letter.docx` and `Response_to_Reviewers.docx`. | [`build_paper_docx.py`](./scripts/build_paper_docx.py), [`build_cover_letter_docx.py`](./scripts/build_cover_letter_docx.py), [`build_rebuttal_docx.py`](./scripts/build_rebuttal_docx.py) |
| **SHA-256 Anti-Overwrite Output Guard** | Tracks checksums of every generated `.docx`, `.tex`, and `.pptx` in `.kit_output_manifest.json`. Blocks overwrites (`exit 2`) if you manually edited a file in Word/Overleaf/PowerPoint until you confirm, and saves timestamped snapshots in `.kit_backup_outputs/`. | [`output_guard.py`](./scripts/output_guard.py) |
| **Universal Reference Manager Bridge** | Unifies Zotero Desktop Local API, legacy Mendeley SQLite, Mendeley Reference Manager / EndNote / JabRef / Paperpile exports (`.bib`, `.ris`, CSL-JSON), and built-in CrossRef/OpenAlex lookup into one `zotero_map.json` + inline citation matcher (`APA 7th`, `Harvard`, `IEEE`, `Vancouver`). | [`build_zotero_map.py`](./scripts/build_zotero_map.py), [`generate_citation_specs.py`](./scripts/generate_citation_specs.py), [`search_papers.py`](./scripts/search_papers.py) |
| **Bilingual Beginner Writing & Voice System** | Teaches first-timers step-by-step (Research Coherence Matrix, TESB paragraph craft), clones author prose in Indonesian or English (`--lang id|en`), and audits word limits + AI tells across both languages. | [`academic-paper-writer`](./.agents/skills/academic-paper-writer/SKILL.md), [`template-adapter`](./.agents/skills/template-adapter/SKILL.md), [`kajian-autopilot`](./.agents/skills/kajian-autopilot/SKILL.md), [`extract_voice_sample.py`](./scripts/extract_voice_sample.py), [`audit_manuscript.py`](./scripts/audit_manuscript.py) |
| **Multi-Discipline Methodology & Slides** | Adds qualitative thematic coding/COREQ/SRQR, survey/psychometrics/PLS-SEM, peer-review rebuttal workflows, and reviewer-ready native editable `.pptx`/Canva slides (`20-min` default in Speaker Notes only, complete `References`, `Appendix/Lampiran 1..N`, zero footer timers/meta jargon, PNG visual QA). | [`qualitative-research`](./.agents/skills/qualitative-research/SKILL.md), [`survey-sem-psychometrics`](./.agents/skills/survey-sem-psychometrics/SKILL.md), [`peer-review-response`](./.agents/skills/peer-review-response/SKILL.md), [`kajian-pptx-builder`](./.agents/skills/kajian-pptx-builder/SKILL.md), [`pptx_kit.py`](./scripts/pptx_kit.py) |

---

## 4 Flexible Entry Tracks

You do **not** have to start from scratch:

1. **Track A — Starting From Zero:** Phenomenon discovery -> literature search (`search_papers.py` / CrossRef / OpenAlex) -> research gap verification -> study design -> analysis -> drafting -> formatted submission bundle.
2. **Track B — Data Already Ready:** Drop datasets into `02. Data & Analysis/` -> run Python/R/Stata econometrics, statistical tests, PLS-SEM/CFA, or qualitative coding -> export `300 DPI` charts -> draft & format manuscript.
3. **Track C — Draft Ready / Journal Transfer (Re-Templating):** Bring an existing report, draft, or rejected manuscript + new target template in `00. Templates/` -> audit claims, humanize ID/EN prose, re-map citations, and rebuild cleanly to the new `.docx` or `.tex` template.
4. **Track D — Revise & Resubmit (Peer Review):** Paste Reviewer 1..N decision comments -> execute any requested extra robustness checks -> update manuscript sections -> generate `04. Output/Response_to_Reviewers.docx`.

---

## Workspace Architecture (`31` Skills · `27` Scripts)

```text
researched-e2e/
├── AGENTS.md / CLAUDE.md / GEMINI.md    # Zero-jargon onboarding & orchestration instructions
├── .agents/rules/research-guard.md      # Bilingual EN/ID quality, zero-fabrication & output guard rules
├── .agents/skills/                      # 31 bundled modular skills (with upstream LICENSE files kept intact)
├── 00. Templates/                       # Drop target .docx / .tex/.cls/.bst / Author Guidelines PDFs
├── 00. Voice/                           # Optional 1-3 prior papers/essays (ID or EN) for voice cloning
├── 01. Literature/                      # PDFs, .bib/.ris exports, zotero_map.json
├── 02. Data & Analysis/                 # Datasets, Python/R/Stata/SEM/coding scripts, 300 DPI charts
├── 03. Drafts/                          # Research_Blueprint.md, template_blueprint.json, section drafts
├── 04. Output/                          # Manuscript_Ready.docx, Title_Page.docx, Cover_Letter.docx, LaTeX/Overleaf ZIP, Rebuttal, PPTX
├── docs/                                # BEGINNER_GUIDE.md, ECOSYSTEM_SETUP.md, SUBMISSION_CHECKLIST.md
└── scripts/                             # 27 tested Python & shell automation, verification, & guard scripts
```

### Reference Manager & Ecosystem Support
* **Built-in Zero-MCP Support:** Zotero Desktop Local API, Mendeley Desktop legacy SQLite, plus `.bib` / `.ris` / CSL-JSON imports covering **Mendeley Reference Manager, EndNote, JabRef, Paperpile, and Google Scholar** (`scripts/build_zotero_map.py`).
* **Optional External MCPs:** Compatible with `54yyyu/zotero-mcp` (MIT), `pallaprolus/mendeley-mcp` (MIT), `gokmengokhan/endnote-mcp` (AGPL-3.0, separate install), `paper-search-mcp`, `notion-local`, and Canva Official MCP / `@canva/cli`. See [`docs/ECOSYSTEM_SETUP.md`](./docs/ECOSYSTEM_SETUP.md).
* **Quant & Qual App Bridges (Layer 1 + Layer 2):** Built-in exporters (`scripts/export_quant_bundle.py` for **Stata/SPSS/EViews/R/Jamovi/SmartPLS** and `scripts/export_qual_bundle.py` REFI-QDA `.qdpx`/`.qdc` for **NVivo/ATLAS.ti/MAXQDA/QualCoder/Dedoose**) plus verified MIT MCP guide in [`docs/QUANT_QUAL_APPS.md`](./docs/QUANT_QUAL_APPS.md).

---

## Non-Destructive Kit Updates

Pull future script, skill, and template-engine updates without touching your templates, literature, data, drafts, or generated outputs:
```powershell
python scripts/update_kit.py
```

---

## Credits, Upstream Licenses & Compliance

`researched-e2e` strictly respects open-source copyright law and community attribution norms. Every third-party skill bundled in `.agents/skills/` carries an **explicit permissive license (`MIT`, `Apache License 2.0`, or `CC0 1.0`)** with original copyright headers and `LICENSE` / `NOTICE` files preserved untouched inside each component folder, as fully itemized in [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md):

| Upstream Project | Author / Maintainer | License | Bundled Modules |
| :--- | :--- | :--- | :--- |
| [`blader/humanizer`](https://github.com/blader/humanizer) | Siqi Chen (`@blader`) | **MIT License** | `.agents/skills/humanizer-english/` (`LICENSE` preserved) |
| [`adhiprib/humanizer-indonesia`](https://github.com/adhiprib/humanizer-indonesia) | Pribadi Mumpuni Adhi (`@adhiprib`) | **MIT License** | `.agents/skills/humanizer-indonesia/` (`LICENSE` preserved) |
| [`K-Dense-AI/scientific-agent-skills`](https://github.com/K-Dense-AI/scientific-agent-skills) | K-Dense Inc. (`@K-Dense-AI`) | **MIT License** | Curated subset: `scientific-writing`, `literature-review`, `statistical-analysis`, `scientific-visualization`, `venue-templates`, `research-grants` (`LICENSE` preserved in each) |
| [`WenyuChiou/ai-research-skills`](https://github.com/WenyuChiou/ai-research-skills) | Wenyu Chiou (`@WenyuChiou`) | **MIT License** | `gap-to-topic`, `research-design-helper`, `literature-triage-matrix`, `paper-review`, `paper-summarize`, `research-hub/references/` (`LICENSE` preserved in each) |
| [`JonasWeinert/EconAgentSkills`](https://github.com/JonasWeinert/EconAgentSkills) | Jonas Weinert (`@JonasWeinert`) | **CC0 1.0 Universal** | `.agents/AGENT_POLICY.md`, `research-ideation`, `lit-review-assistant`, `working-with-data`, `python-panel-data`, `r-econometrics`, `stata-data-cleaning`, `stata-regression`, `econ-visualization` (`LICENSE` preserved in each) |
| [`canva-sdks/canva-skills`](https://github.com/canva-sdks/canva-skills) | Canva | **Apache License 2.0** | `.agents/skills/canva-kajian-studio/` (`LICENSE` & `NOTICE` preserved) |

Original workflow orchestration, multi-template DOCX/LaTeX cloning scripts, double-blind submission generators, SHA-256 `output_guard.py`, multi-discipline qualitative/SEM skills, and bilingual documentation authored by Adam Fadhlurahman (`@adamfadhlurahman`) are licensed under the **MIT License** ([`LICENSE`](./LICENSE)).

*Academic Integrity Disclaimer:* This repository automates workflow orchestration, literature verification scaffolding, and formatting. Authors remain solely responsible for data accuracy, methodological rigor, ethical compliance, and adherence to target publication policies.

## Upgraded Smart PDF Reader (`scripts/read_pdf_smart.py`)

All PDF workflows route through an MIT-licensed, layout-aware PDF reader instead of raw text dumping:
- **TOC & Scan Density First (`--toc`):** Inspects bookmarks, page count, and character density before reading large 50-300+ page guidelines or regulations.
- **Multi-Column & Layout Fidelity (`--pages "1-5,12"`):** Priority waterfall (`pymupdf4llm` -> 2-column block-sorted `pymupdf` -> `pypdf`) with ligature cleanup, broken-hyphen rejoining, running header/footer stripping, and `[p. N]` citation anchors.
- **Precision Tables + Automated QA (`--tables`, `--stitch-tables`, `--strict-tables`, `--json`):** Extracts regression, financial, and regulatory tables purely via `pdfplumber` (MIT, zero `pymupdf` needed), validates pre-padding row widths, merged-cell `colspan`/`rowspan` gaps, sparse fill, numeric-column drift, collapsed multi-number cells, and consecutive-page splits (`repeated_header` / `headerless_continuation`), and exits `2` on `TABLE_NEEDS_VISUAL_CHECK` under `--strict-tables`.
- **Scanned PDF Safety Gate:** Automatically flags image-only PDFs with `[NEEDS_OCR]` and exports PNG pages (`--render-png <dir>`) for vision inspection instead of guessing from empty text.

*(Permissive defaults in `requirements.txt`: `pdfplumber` (MIT) & `pypdf` (BSD-3-Clause). Optional `pymupdf` / `pymupdf4llm==0.3.4` (AGPL-3.0) live separately in `requirements-agpl-optional.txt` so commercial operators can avoid AGPL exposure. See `THIRD_PARTY_NOTICES.md`.)*

---

## Support (Optional)

This kit is 100% free & MIT-licensed. If it streamlines your research workflow or submission prep, optional creator support for AI token & testing costs is always appreciated via [Saweria](https://saweria.co/adamfadhlurahman).

