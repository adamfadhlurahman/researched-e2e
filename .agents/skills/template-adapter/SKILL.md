---
name: template-adapter
description: Universal multi-template & Author Guidelines ingestion engine for Kit Kajian. Inspects arbitrary user-supplied `.docx` templates, LaTeX `.tex/.cls/.bst` packages, or PDF/URL Author Guidelines inside `00. Templates/`, compiles a machine-readable `template_blueprint.json`, and builds or re-templates manuscripts across unlimited target journals or institutions without hardcoded formatting.
license: MIT
---

# Universal Template Adapter (Multi-Template & Venue-Agnostic)

Activate whenever the user:
- Adds, updates, or switches a `.docx` or `.tex` template in `00. Templates/`
- Shares a target journal name, conference venue, policy brief guide, or *Author Guidelines* PDF/URL
- Wants to **re-template (*journal transfer*)** an existing draft from Format A into Format B
- Runs manuscript generation without any preset institutional format

---

## 1. Intake & Discovery Rules

1. **Check `00. Templates/` First:** Scan what files exist:
   - Microsoft Word templates (`.docx`, `.dotx` converted/read)
   - LaTeX bundles (`.tex`, `.cls`, `.bst`, `.sty` inside `00. Templates/<venue>/`)
   - Guideline documents (`.pdf`, `.txt`, `.md`) or URLs stored in `kajian_config.json`
2. **Support Unlimited User Templates:** A researcher may keep multiple folders or files inside `00. Templates/` (e.g., `00. Templates/journal_sinta2.docx`, `00. Templates/elsevier_elsarticle/`, `00. Templates/policy_brief.docx`). Track the active target in `kajian_config.json` (`active_template`), while preserving drafts cleanly in `03. Drafts/` so switching targets never deletes substantive writing.
3. **If User Has No Template File:**
   - **If they name a target journal/publisher** (e.g., *Elsevier*, *Springer*, *IEEE*, *Emerald*, *Jurnal Akuntansi & Keuangan Indonesia*, *LPEM Policy Brief*): search official Author Guidelines online (`search_web`) or consult `.agents/skills/venue-templates/SKILL.md` for standard LaTeX/venue conventions, capture word limits + citation style + section rules into `03. Drafts/template_blueprint.json`, and build either via clean IMRaD `.docx` or `.tex`.
   - **If they have zero venue chosen yet:** offer Clean Academic IMRaD (`.docx` or `.tex`, configurable 1 or 2 columns, A4 or Letter, APA 7th / IEEE / Chicago / Harvard / Vancouver).

---

## 2. Extracting the Template Blueprint (`template_blueprint.json`)

Never guess a template's styles, margins, fonts, or column geometry! Always inspect first:

### Case A · User Provided a `.docx` Template
Run:
```powershell
python scripts/inspect_docx_template.py "00. Templates/<template.docx>" --out "03. Drafts/template_blueprint.json"
```
Inspect the generated blueprint to confirm:
- Page size (`A4` vs `Letter`), margins (top/bottom/left/right cm), and **column layout** (`columns: 1` vs `2` or multi-section columns, plus usable content width `content_width_cm`).
- Exact Word style names present in the template mapped to semantic roles (`title`, `subtitle`, `abstract`, `keywords`, `heading_1`, `heading_2`, `heading_3`, `body`, `caption`, `quote`, `reference`, `table_header`).
- Existing headers, footers, journal mastheads, logos, or placeholder blocks that MUST stay untouched during `clone` build (`body_start_index` or anchor markers).

### Case B · User Provided a LaTeX `.tex` / `.cls` Bundle
Run:
```powershell
python scripts/inspect_latex_template.py "00. Templates/<venue_dir_or_main.tex>" --out "03. Drafts/template_blueprint.json"
```
Verify detected `\documentclass`, required companion `.cls`/`.bst` files, citation macros (`\cite`, `\citep`, `\citet`, `\parencite`), bibliography engine (`bibtex` vs `biblatex`/`biber`), and section skeleton.

### Case C · Author Guidelines PDF / Text Overlay
If the user also supplied `Author_Guidelines.pdf` (using `pymupdf4llm` or `docsqueeze` to read economically), merge explicit constraints into `03. Drafts/template_blueprint.json` under `constraints`:
- `language`: `"id"` | `"en"`
- `citation_style`: e.g. `"APA 7th"`, `"IEEE"`, `"Elsevier Harvard"`, `"Vancouver"`, `"Chicago"`
- `max_abstract_words`: e.g. `200` or `250`
- `max_body_words` / `max_pages`
- `blind_review`: `true` | `false` (strip author/affiliation metadata if double-blind!)
- `required_declarations`: e.g. Funding, Conflict of Interest, Data Availability, Ethics/IRB, Author Contributions (CRediT).

---

## 3. Building & Re-Templating Outputs Safely

1. **Word `.docx` Build (`clone` or `clean_imrad`):**
   ```powershell
   python scripts/build_paper_docx.py --config kajian_config.json --blueprint "03. Drafts/template_blueprint.json"
   ```
   - When `template_path` points to a `.docx` file, `build_paper_docx.py` clones the template directly, preserves header/footer/margins/columns/styles, removes sample template text safely, injects structured sections, auto-sizes tables & 300 DPI figures to `content_width_cm`, embeds **native Zotero field codes** (`ADDIN ZOTERO_ITEM CSL_CITATION`), and protects manual Word edits via `scripts/output_guard.py`.
2. **LaTeX `.tex` + `.bib` Build:**
   ```powershell
   python scripts/build_paper_latex.py --config kajian_config.json --blueprint "03. Drafts/template_blueprint.json"
   ```
   - Produces clean `.tex`, `references.bib`, copies companion `.cls`/`.bst`/figures into `04. Output/<slug>_latex/`, compiles PDF if TeX (`pdflatex`/`xelatex`/`latexmk`) is installed, OR packages an Overleaf-ready `.zip` bundle, also guarded by `scripts/output_guard.py`.
3. **Output Overwrite Confirmation Gate:**
   If `output_guard.py` blocks build (exit code `2`) because the user manually edited the output `.docx` or `.tex`, STOP, report which file changed, ask the user whether to preserve manual edits (save as a new versioned filename) or overwrite with `--force` (which auto-saves a timestamped snapshot in `.kit_backup_outputs/`).
