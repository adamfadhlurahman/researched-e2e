# Changelog (`researched-e2e`)

All notable changes verified from Git history in `adamfadhlurahman/researched-e2e`.

## `v1.3.0` (2026-12-31) - Quantitative & Qualitative App Bridges (Layer 1 Bundles + Layer 2 MCP Guide)
- **Layer 1: Built-in "Verify-Your-Own-App" Exporters (Zero MCP Required):**
  - Added `scripts/export_quant_bundle.py` (MIT): exports runnable verification bundles for **Stata** (`data.dta` + `verify_stata.do`), **SPSS** (`data.sav` via optional `pyreadstat` + `verify_spss.sps`), **EViews** (`data.xlsx` + `verify_eviews.prg`), **R / RStudio / Jamovi / JASP** (`data.csv` + `verify_r.R`), and **SmartPLS** (`data_smartpls.csv` + `model_spec.md` + R `seminr` note).
  - Added `scripts/export_qual_bundle.py` (MIT, 100% stdlib): exports open-standard **REFI-QDA** packages (`project.qdpx` + `codebook.qdc`) compatible with **NVivo, ATLAS.ti, MAXQDA, and QualCoder** (`Taguette` `.qdc` reference + `coding_matrix.csv` for **Dedoose/Excel**), complete with XML GUID integrity verification, exact character-offset `PlainTextSelection`, and flagged unmatched quotes.
- **Layer 2: Optional Live MCP Guide & Auto-Detection:**
  - Added `docs/QUANT_QUAL_APPS.md` listing license-verified MIT MCP bridges (`hanlulong/stata-mcp`, `kinginsun/spss-mcp`, `merwanroudane/MCP_EVIEWS`, `posit-dev/mcptools`, `wby0506/rstudio-mcp`, `yjm110517/jamovi-mcp`) plus honest license notes for **NVivo / ATLAS.ti / QualCoder (LGPL-3.0)** and **SmartPLS**.
  - Updated `scripts/setup_check.py` to detect locally installed desktop quant/qual apps and optional `pyreadstat`.

## `v1.2.2` (2026-12-28) - Smart PDF Reader v2.0 (Automated Table QA & Page-Split Detection)
- **Upgraded `scripts/read_pdf_smart.py` v2.0 (MIT):**
  - Removed unnecessary `pymupdf` import from `--tables` so table extraction runs purely on `pdfplumber` (MIT, zero AGPL dependency required).
  - Added `validate_table()` running **before** Markdown right-padding: flags `ragged_rows`, `merged_cell_suspect` (header `colspan` / body `rowspan` `None` gaps), `high_empty_ratio`, `numeric_drift` (shifted prose or collapsed adjacent decimal numbers like `"12.4 58.9"`), `empty_header`, and `single_col_table`.
  - Added `detect_page_splits()` to catch consecutive-page continuations (`repeated_header` and `headerless_continuation`).
  - Added opt-in `--stitch-tables` (merges only high-confidence `repeated_header` chains, preserving `[p. X-Y]` anchors), `--json` envelope on `--tables`, and `--strict-tables` (exit code `2` on `TABLE_NEEDS_VISUAL_CHECK`).
  - Verified with 14 unit tests plus a live 48-page PDF run (detected 8 single-column layout boxes, 6 consecutive continuation splits, and 1 flagged table).

## `v1.2.1` (2026-12-26) - Open-Access-First Auto-Download & Local-PDF Citation Gate
- **Upgraded `scripts/search_papers.py` v2.0 (MIT, stdlib-only):**
  - Default behavior now enforces `--oa-only` ON and auto-downloads verified full-text PDFs into `01. Literature/` (`--download` ON by default; pass `--include-paywalled` or `--no-download` only when explicitly requested).
  - Added 5-layer legal OA resolution waterfall: ALL OpenAlex `locations[]` (not just `best_oa_location`), smart repository URL transforms (`arXiv`, `Europe PMC`/`PMC`, `bioRxiv`/`medRxiv`, `HAL`, `OJS` view->download), Semantic Scholar Graph API (`openAccessPdf`), optional Unpaywall (`--unpaywall-email` / `UNPAYWALL_EMAIL`), and OA landing-page `<meta name="citation_pdf_url">` discovery. Zero piracy sites or paywall bypasses.
  - Fixed `NoneType.lower()` crash on OpenAlex `oa_url: null` and added OpenAlex/CrossRef OA enrichment to `--doi` lookups.
  - Enforced strict binary PDF verification (`%PDF-` magic header, `>= 10 KB`, atomic temp-file replace) rejecting paywall HTML/login pages, plus local cache deduplication (`LOCAL_CACHED`).
  - Added `01. Literature/_download_manifest.json` (`DOWNLOADED_OK`, `LOCAL_CACHED`, `FAILED_OA_UNAVAILABLE`, `PAYWALLED`) and gated `zotero_map.json` / `.ris` / `.bib` exports to **verified local PDFs only** by default (override: `--export-unverified`).
- **Strict Local-First Paper Gate (`AGENTS.md`, `.agents/rules/research-guard.md`):** No local PDF = no cite unless the researcher uploads the PDF or explicitly approves a marked `[ABSTRACT_ONLY]` reference; agents must read downloaded PDFs from disk via `read_pdf_smart.py` instead of re-browsing web abstracts.

## `v1.2.0` (2026-12-24) - Smart PDF Reader
- Added MIT-licensed `scripts/read_pdf_smart.py`: TOC/scan-density inspection (`--toc`), 2-column reading order (`pymupdf4llm` -> `pymupdf` -> `pypdf`), ligature/hyphen/running-header cleanup, `[p. N]` anchors, `pdfplumber` Markdown tables (`--tables`), and scanned PDF gate (`[NEEDS_OCR]` + `--render-png`).
- Updated `requirements.txt` (`pdfplumber`, `pypdf`, safe `pymupdf4llm==0.3.4` note for Python 3.14+/3.15+), `AGENTS.md`, `THIRD_PARTY_NOTICES.md`, and `README.md`.

## `v1.1.0` (2026-12-20) - Reviewer-Ready Slides & Canva 2-Click Connect
- Added reviewer-ready slide hygiene (20-min oral notes, References, Appendix naming) and `verify_pptx.py` guards.
- Synced 2-click Canva connect, `scripts/snap_canvas_bg.py` seamless background blending, `pptx_kit.py` (`highlight_rows`, `snap_bg_hex`, `text.parse_math = False`), and `canva-craft-playbook.md`.

## `v1.0.0` (2026-12-16) - Initial Public Release
- End-to-end template-agnostic AI research & publication kit (`31` skills): multi-template DOCX/LaTeX cloning, double-blind Title Page & Cover Letter, Zotero/Mendeley/EndNote bridge, bilingual EN/ID humanizers, econometrics/SEM/qualitative workflows, SHA-256 `output_guard.py`, proactive beginner onboarding, and complete MIT/Apache-2.0/CC0 attribution table.
