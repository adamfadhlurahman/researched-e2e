# Ecosystem Setup (Zotero, Mendeley, EndNote, LaTeX, Paper Search, Notion, Canva)

All core `researched-e2e` features run out-of-the-box with Python 3.10+ (no MCP server or paid API key required). The integrations below support whichever reference manager or writing stack you already use:

1. **Reference Managers (Zotero, Mendeley, EndNote, JabRef, Paperpile):**
   - **Zero-MCP Universal Support (`scripts/build_zotero_map.py`):**
     - **Zotero Desktop:** Auto-connects via Zotero Local API (`http://127.0.0.1:23119`) when Zotero Desktop is open, generating live Word field codes (`ADDIN ZOTERO_ITEM CSL_CITATION`) or BibTeX.
     - **Mendeley (Desktop Legacy & Modern Reference Manager):** Export `.bib` or `.ris` from Mendeley Reference Manager -> pass `--bib` or `--ris` to `build_zotero_map.py` (or use `--mendeley-local` for legacy Mendeley Desktop unencrypted SQLite).
     - **EndNote / JabRef / Paperpile / Google Scholar:** Export `.ris` or `.bib` -> ingest directly via `build_zotero_map.py --ris` / `--bib` into unified CSL-JSON.
   - **Optional External MCP Servers (for live AI library chat/search):**
     - **Zotero MCP:** `54yyyu/zotero-mcp` (MIT)
     - **Mendeley MCP:** `pallaprolus/mendeley-mcp` (MIT, OAuth API for Mendeley Reference Manager)
     - **EndNote MCP:** `gokmengokhan/endnote-mcp` (AGPL-3.0, standalone external install)
2. **Academic Search (`scripts/search_papers.py` v2.0 & Optional `paper-search-mcp`):**
   - Built-in `scripts/search_papers.py` defaults to **Open-Access only + auto-download** of verified `%PDF-` files into `01. Literature/` (`_download_manifest.json`) using a 5-layer legal OA waterfall (OpenAlex `locations[]`, `arXiv`/`Europe PMC`/`bioRxiv`/`medRxiv`/`HAL`/`OJS`, Semantic Scholar, optional Unpaywall, and OJS `citation_pdf_url`), gating `zotero_map.json`/`.ris`/`.bib` exports to verified local PDFs only (**No Local PDF = No Cite** unless approved).
   - Optional `paper-search` MCP adds 20+ scholarly databases (still obey the same Local-First PDF Gate before citing).
3. **LaTeX / Overleaf:**
   - Even without a local TeX installation, `scripts/build_paper_latex.py` builds clean `.tex`, `references.bib`, figures, and an upload-ready `*_overleaf_bundle.zip`.
   - For local PDF compilation, install **MiKTeX** (Windows) or **TeX Live** (macOS/Linux).
4. **PDF Reading for Heavy Multi-Column Papers:**
   - Permissive defaults in `requirements.txt` use `pdfplumber` (MIT) and `pypdf` (BSD-3-Clause). Optional `AGPL-3.0` acceleration (`pymupdf` / `pymupdf4llm==0.3.4`) lives separately in `requirements-agpl-optional.txt`. Pairing with `docsqueeze` saves context tokens on 50+ page appendices or systematic reviews.
5. **Notion & Canva (Optional):**
   - Configure `NOTION_TOKEN` + database IDs in `.env` for `scripts/sync_notion.py`, or connect Official Canva MCP / `@canva/cli` for Track 3 presentation editing.
6. **Quantitative & Qualitative App Bridges:**
   - See [`QUANT_QUAL_APPS.md`](./QUANT_QUAL_APPS.md) for Layer 1 verification exporters (`scripts/export_quant_bundle.py`, `scripts/export_qual_bundle.py` REFI-QDA `.qdpx`/`.qdc`) and Layer 2 license-verified optional MCP servers (**Stata, SPSS, EViews, R/RStudio, Jamovi, JASP, NVivo, ATLAS.ti, QualCoder**).
