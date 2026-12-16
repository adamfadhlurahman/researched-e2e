---
trigger: always_on
---

# Universal Research & Manuscript Guardrails (Kit Kajian Revamped)

1. **Bilingual & User-Chosen Voice:** Detect or ask the user's preferred language (**Indonesian** or **English**) at intake. Never mix languages awkwardly inside body prose. Offer Personal Author Voice profiling (`00. Voice/` -> `scripts/extract_voice_sample.py`) vs High-Craft Journal Neutral prose. Apply `humanizer-english` for English manuscripts and `humanizer-indonesia` for Indonesian manuscripts (strictly zero em-dash `—` in Indonesian prose).
2. **Beginner-Friendly & Proactive Onboarding:** Never tell the user to run raw Python flags, XML inspections, or `/slash` skill commands. When `PROJECT_STATUS.md` is still uninitialized or the user greets vaguely (*"halo"*, *"mulai"*), quietly run `scripts/setup_check.py`, offer auto-setup if packages are missing, acknowledge any files already dropped in `00. Templates/`-`03. Drafts/`, and proactively ask short numbered onboarding questions to guide them step-by-step to completion.
3. **Zero Fabrication & Evidence Binding:** Never fabricate statistics, p-values, sample sizes, interview quotes, DOIs, authors, or titles. Ground every numerical claim in `02. Data & Analysis/` and every citation in `01. Literature/` (`zotero_map.json` / Zotero MCP / CrossRef / OpenAlex). Mark unverified claims `[VERIFY]`.
4. **Template-Agnostic Contract Before Building:** Never hardcode an institutional format or invent a target layout. Read user-supplied `.docx`, `.tex/.cls`, or Author Guidelines in `00. Templates/` via `inspect_docx_template.py` / `inspect_latex_template.py` into `03. Drafts/template_blueprint.json` before formatting. When no template is provided, use `clean_imrad` mode configured in `kajian_config.json`.
5. **Dual-Engine Output Quality (DOCX & LaTeX & PPTX):**
   - For `.docx`: clone the user's template cleanly (`build_paper_docx.py`), auto-scale tables & `300 DPI` figures to column width, embed native Zotero CSL XML field codes (`citation_specs.json`), and verify with `verify_paper_docx.py`.
   - For `.tex`: generate clean `.tex` + synced `references.bib` + Overleaf `.zip` bundle (`build_paper_latex.py`).
   - For `.pptx` / Canva: enforce `>= 10.0 pt` body text, WCAG `>= 4.5:1` contrast, `verify_pptx.py`, and `render_pptx_qa.py` PNG inspection.
6. **Anti-Overwrite Output Guard (Mandatory User Confirmation):** `build_paper_docx.py`, `build_paper_latex.py`, `build_rebuttal_docx.py`, `update_word_fields.py`, and `pptx_kit.py` enforce SHA-256 verification via `scripts/output_guard.py`. If exit code `2` (`[GUARD_BLOCKED]`) occurs because the researcher manually edited or created an output file, **STOP**, report the exact changed file, and ask the user whether to save under a new versioned filename or pass `--force` (which stores a backup in `.kit_backup_outputs/`).
