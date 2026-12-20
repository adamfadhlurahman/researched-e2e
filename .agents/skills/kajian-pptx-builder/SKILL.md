---
name: kajian-pptx-builder
description: Builds 100% native editable, editorial-grade research, conference, policy brief, and seminar PowerPoint decks in `04. Output/pptx/`. Supports clean Default Academic Editorial Navy/Slate design, strict Custom User Design Adaptation (`00. Templates/` `.pptx`/PDF/screenshots), and Canva Studio (`canva-kajian-studio`), with bilingual ID/EN support, 300 DPI charts, anti-AI prose, speaker notes, citation parity audit (`verify_pptx.py`), and mandatory PNG visual QA (`render_pptx_qa.py`).
license: MIT
---

# Kajian Editable PPTX Builder (Conference, Seminar & Policy Decks)

Activate whenever the researcher wants presentation slides (`.pptx`) for a **conference talk**, **research seminar**, **policy briefing**, **grant pitch**, or **working-paper presentation**, or shares a custom deck design to adapt.

> **Beginner Rule:** Keep Python scripts and XML internals behind the scenes. Ask plain questions in the researcher's preferred language (Indonesian or English), run verification and PNG inspection automatically, and deliver a clean, 100% natively editable `.pptx`.

---

## 1. Mandatory Design Track Gate (3 Options)

Check `kajian_config.json` (`presentation.design_mode`). If unset, offer 3 clear choices:
1. **Clean Academic Editorial (Default):** Crisp white canvas (`#FFFFFF`), deep slate/indigo palette, high-contrast semantic bands, zero drop shadows, horizontal-rule academic tables, 300 DPI charts, zero hardcoded institutional logos (or inserts user's own affiliation logo from `00. Templates/` if supplied).
2. **Adaptasi Desain Pilihan Sendiri ("Strict Clone & Upgrade"):** Researcher provides a `.pptx` template, PDF slides, or screenshots inside `00. Templates/pptx_reference/`. Extract exact palette, aspect ratio, fonts, and layout geometry via `scripts/inspect_pptx_design.py`, then rebuild natively via `scripts/pptx_kit.py` while upgrading tiny text, poor contrast, or text walls.
3. **Link / Desain Canva (`canva-kajian-studio`):** Researcher shares a Canva URL (`canva.com/design/...`). Load `.agents/skills/canva-kajian-studio/SKILL.md` for direct Canva edit or hybrid export to `.pptx`.

Follow [`references/custom-design-adaptation.md`](./references/custom-design-adaptation.md) whenever Track 2 is chosen.

---

## 2. Hard Craft & Quality Guardrails

1. **100% Native Editable Shapes & Rich Text (`v1.6.2` Cross-Track Craft Floor):** Use `scripts/pptx_kit.py` (`add_cover_slide`, `add_chrome`, `add_textbox`, `add_rect`, `add_tint_band`, `add_dark_card`, `add_circle_num`, `add_arrow_right`, `add_styled_table(..., highlight_rows=...)`, `add_picture_fit(..., snap_bg_hex=theme.canvas_hex)`, `add_closing_slide`, and `save_presentation_guarded`) with native XML superscripts/subscripts (`CO~2~e`, `R^2^`, `^[1,2]^`). Zero fake `|` pipe tables, zero flat all-bold text walls, zero raw ASCII math (`CO2`, `<=`, `>=`, `!=`), and seamless illustration blending via `scripts/snap_canvas_bg.py` (`verify_pptx.py` blocks/flags all four).
2. **Legible Typography & Reviewer-Ready Hygiene (`20-min` Default):** Titles `>= 18 pt`, body/cards `>= 10.0 pt` (`10.5-12 pt` target), tables `>= 8.5 pt`. Keep presentation timing (`20:00` default unless conference specifies otherwise) **strictly inside Speaker Notes — never in visible slide footers**. Never put cover meta pills (`20 Min Talk`, `Draft v6`) or internal audit/AI notes (`88/100`, `0 em-dash`) on slide faces. Include complete **References / Daftar Pustaka** (2-3 clean 2-column slides) before closing, and label extra Q&A slides **`Appendix / Lampiran 1..N`** directly (never `"Backup"`). `verify_pptx.py` flags timer/meta leaks automatically.
3. **WCAG AA Contrast (>= 4.5:1) & Zero Layout Monotony:** Never repeat identical 3-card grids on consecutive slides; alternate split cover -> 300 DPI chart + KPI column -> native diagram -> dark contrast callout -> horizontal-rule table.
4. **Bilingual Anti-AI Copy & Source Traceability:**
   - Polish visible text & oral Speaker Notes using `humanizer-english` (for EN decks) or `humanizer-indonesia` (for ID decks; zero em-dash `—`).
   - Map every `[n]` citation 1-to-1 to `Sources:` / `Sumber:` at the bottom of the slide and ground every figure in `02. Data & Analysis/` & `03. Drafts/`.
5. **Mandatory Audit + Visual PNG QA + Anti-Overwrite Guard:**
   - Run `python scripts/verify_pptx.py "04. Output/pptx/<DeckName>.pptx"`
   - Run `python scripts/render_pptx_qa.py "04. Output/pptx/<DeckName>.pptx" --out-dir "04. Output/pptx/qa_preview"` and visually inspect EVERY `sl_*.png` via `read_file` before delivery.
   - Always save via `save_presentation_guarded(...)` (ask user confirmation before passing `--force` if the deck was manually edited).
