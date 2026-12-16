# researched-e2e — Universal End-to-End Research & Multi-Template Paper Kit

An end-to-end, **institution-agnostic & template-agnostic** AI research workspace for **Antigravity, Claude Code, Codex CLI, and Cursor**. Engineered so both **first-time paper writers** and **active researchers** can move cleanly from research ideation, literature triage, and empirical/qualitative analysis to submission-ready **Word (`.docx`)**, **LaTeX (`.tex`/`.bib`/PDF)**, **Reviewer Rebuttal**, and **Presentation (`.pptx`/Canva)** outputs in **English** or **Bahasa Indonesia**.

---

## Why Kit Kajian Revamped?

Most AI writing setups trap researchers in generic chatbot prose, fabricate citations, overwrite manual edits, or force one rigid document layout. **Kit Kajian Revamped** separates the **research engine** from **venue formatting**:

1. **Bring Any Template (`00. Templates/`):**
   - Drop one or multiple `.docx` journal/agency templates (Sinta, Elsevier, Springer, Emerald, IEEE, policy brief, grant) OR LaTeX `.tex`/`.cls`/`.bst` bundles OR Author Guidelines PDFs.
   - `inspect_docx_template.py` / `inspect_latex_template.py` reads your exact styles, margins, columns (1 or 2 columns), citation macros, and word budgets into `03. Drafts/template_blueprint.json`.
   - **Template Cloning (`build_paper_docx.py`):** Preserves your journal's native headers, footers, columns, and styles while injecting Booktabs tables, `300 DPI` figures, numbered equations, double-blind `Title_Page.docx` + `Cover_Letter.docx` separation, and citations synced from **Zotero, Mendeley, EndNote, JabRef, Paperpile, or `.bib`/`.ris`/CSL-JSON**.
   - **LaTeX + Overleaf Engine (`build_paper_latex.py`):** Generates `.tex` + synced `references.bib` + Overleaf `.zip` bundle (and compiles PDF automatically if `pdflatex` is present).
   - **Zero-Template Fallback:** No template yet? Builds a crisp `clean_imrad` manuscript configurable in `kajian_config.json`.
2. **Beginner-Friendly Writing + Dual-Language Anti-AI Polish:**
   - First time writing a paper? `academic-paper-writer` walks you step-by-step from raw observation to Research Question, Coherence Matrix, and publication-ready paragraphs.
   - **Bilingual Quality Control:** Pairs `humanizer-english` (`blader/humanizer`, MIT) + `scientific-writing` for English journals with `humanizer-indonesia` (MIT) for Indonesian manuscripts, plus optional personal voice cloning (`00. Voice/` -> `extract_voice_sample.py --lang id|en`).
3. **Multi-Discipline Research Suite (30 Bundled Skills):**
   - **Ideation & Literature:** `gap-to-topic`, `research-ideation`, `research-design-helper`, `literature-review` (PRISMA 2020), `lit-review-assistant`, `literature-triage-matrix`, `paper-summarize`, `research-grants`
   - **Quantitative & Econometrics:** `working-with-data`, `python-panel-data`, `r-econometrics`, `stata-data-cleaning`, `stata-regression`, `statistical-analysis`, `survey-sem-psychometrics`, `econ-visualization`, `scientific-visualization`
   - **Qualitative & Mixed-Methods:** `qualitative-research` (thematic coding trees, Gioia/Braun & Clarke, trustworthiness, COREQ/SRQR)
   - **Peer Review & Rebuttal:** `paper-review`, `peer-review-response` + `build_rebuttal_docx.py` (`Response_to_Reviewers.docx`)
   - **Presentations:** `kajian-pptx-builder` (native editable `.pptx` + `render_pptx_qa.py` PNG audit) + `canva-kajian-studio`
4. **Anti-Overwrite SHA-256 Output Guard (`scripts/output_guard.py`):**
   - Tracks hashes of generated `.docx`, `.tex`, and `.pptx` outputs in `.kit_output_manifest.json`. If you manually edit a file in Word/Overleaf/PowerPoint, builders block overwrite (`exit 2`) until you confirm and auto-save a timestamped backup in `.kit_backup_outputs/`.

---

## Flexible Entry Tracks

You do NOT need to start at Step 1:
- **Track A (From Zero):** Phenomenon -> gap check (`search_papers.py` / Zotero / MCP) -> study design -> analysis -> draft -> submission build.
- **Track B (Data Ready):** Drop dataset in `02. Data & Analysis/` -> run econometrics / SEM / statistical / qualitative coding -> generate charts & draft Results.
- **Track C (Draft Ready / Journal Transfer):** Drop an existing draft + new journal template in `00. Templates/` -> audit, rewrite weak sections, re-template into `.docx` or `.tex`.
- **Track D (Revise & Resubmit):** Paste reviewer comments -> run extra robustness checks -> update manuscript + compile `04. Output/Response_to_Reviewers.docx`.

---

## Quick Start (Zero Experience Required)

1. **Download or clone** this repository into a folder (`git clone https://github.com/adamfadhlurahman/researched-e2e.git`).
2. *(Optional)* Drop your target journal `.docx`/`.tex` template or guidelines into `00. Templates/` and 1-3 prior writing samples into `00. Voice/`.
3. **Open the folder** in **Antigravity (AGY)**, Claude Code, Codex CLI, or Cursor and simply say **"Halo, bantu aku mulai"** or **"I want to write a paper from scratch"**.
   - You do NOT need to know CLI commands, Python, or agent skills. The assistant automatically checks your environment (and offers 1-click dependency setup via `scripts/setup.ps1` / `scripts/setup.sh` if needed), asks short numbered questions, and guides you step-by-step until your submission-ready manuscript, cover letter, slides, or rebuttal is done.

*(Optional manual setup if you prefer running the installer yourself beforehand: `powershell -ExecutionPolicy Bypass -File scripts/setup.ps1` on Windows, or `bash scripts/setup.sh` on macOS/Linux).*

For step-by-step walkthroughs and Zotero/Notion/Canva setup, see:
- [`docs/BEGINNER_GUIDE.md`](./docs/BEGINNER_GUIDE.md)
- [`docs/ECOSYSTEM_SETUP.md`](./docs/ECOSYSTEM_SETUP.md)
- [`docs/SUBMISSION_CHECKLIST.md`](./docs/SUBMISSION_CHECKLIST.md)

---

## Non-Destructive Kit Updates

To pull future improvements without touching your templates, literature, datasets, drafts, or generated outputs:
```powershell
python scripts/update_kit.py
```

---

## Licenses & Attributions

Original kit orchestration, scripts, and custom skills are released under the **MIT License** ([`LICENSE`](./LICENSE)). All bundled upstream skills keep their original permissive licenses (**MIT**, **Apache 2.0**, and **CC0 1.0**) with full credits documented in [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md).
