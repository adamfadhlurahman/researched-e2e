# Changelog (`researched-e2e`)

All notable changes verified from Git history in `adamfadhlurahman/researched-e2e`.

## `v1.2.0` (2026-12-24) - Smart PDF Reader
- Added MIT-licensed `scripts/read_pdf_smart.py`: TOC/scan-density inspection (`--toc`), 2-column reading order (`pymupdf4llm` -> `pymupdf` -> `pypdf`), ligature/hyphen/running-header cleanup, `[p. N]` anchors, `pdfplumber` Markdown tables (`--tables`), and scanned PDF gate (`[NEEDS_OCR]` + `--render-png`).
- Updated `requirements.txt` (`pdfplumber`, `pypdf`, safe `pymupdf4llm==0.3.4` note for Python 3.14+/3.15+), `AGENTS.md`, `THIRD_PARTY_NOTICES.md`, and `README.md`.

## `v1.1.0` (2026-12-20) - Reviewer-Ready Slides & Canva 2-Click Connect
- Added reviewer-ready slide hygiene (20-min oral notes, References, Appendix naming) and `verify_pptx.py` guards.
- Synced 2-click Canva connect, `scripts/snap_canvas_bg.py` seamless background blending, `pptx_kit.py` (`highlight_rows`, `snap_bg_hex`, `text.parse_math = False`), and `canva-craft-playbook.md`.

## `v1.0.0` (2026-12-16) - Initial Public Release
- End-to-end template-agnostic AI research & publication kit (`31` skills): multi-template DOCX/LaTeX cloning, double-blind Title Page & Cover Letter, Zotero/Mendeley/EndNote bridge, bilingual EN/ID humanizers, econometrics/SEM/qualitative workflows, SHA-256 `output_guard.py`, proactive beginner onboarding, and complete MIT/Apache-2.0/CC0 attribution table.
