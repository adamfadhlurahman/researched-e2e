---
name: canva-kajian-studio
description: Integrates Canva Official MCP (`https://mcp.canva.com/mcp`) and `@canva/cli` (`canva api`) into Kit Kajian presentation workflows. Supports editing a researcher's Canva URL directly or exporting Canva designs to PPTX with strict token-efficiency, WCAG contrast, layout variety, bilingual anti-AI prose, and zero institutional lock-in.
license: Apache-2.0
---

# Canva Kajian Studio (Official Canva + Token-Lean + Anti-Slop)

Activate whenever the researcher chooses **Track 3 (Canva Link / Design)** for presentation slides, conference posters, or policy briefing visuals, or shares a Canva link (`canva.com/design/...`, `canva.link/...`).

> **First-Try Craft Playbook (Mandatory):** Always read [`references/canva-craft-playbook.md`](./references/canva-craft-playbook.md) before editing any Canva slide (split bold/regular hierarchy, zero fake `|` pipe tables, real Unicode math `CO₂`/`≤`/`≥`/`≠`, `scripts/snap_canvas_bg.py` seamless illustration blending, `300 DPI` clip-free charts, and art-director thumbnail critic gate). Detailed official Canva MCP & CLI procedures live in `./references/` (`canva-agent-guide.md`, `canva-edit-design.md`, `canva-design-feedback.md`, `canva-brand-check.md`, `canva-cli.md`), read **strictly on demand** only when executed.

---

## 1. Connectivity & Graceful Fallback

1. **Official Canva MCP (`https://mcp.canva.com/mcp`):** Use `canva:*` / `create-design` / `read-design` / `edit-design` tools when active.
2. **Official `@canva/cli` (`canva api`):** Use when `canva --version` works for low-token exports, folder reads, asset uploads, or `--dry-run` checks.
3. **Offline / Zero-MCP Fallback:** If neither Canva MCP nor `@canva/cli` is signed in, invite the researcher to export their Canva deck as `.pptx` into `00. Templates/pptx_reference/` and continue seamlessly via **Track 2 (`kajian-pptx-builder`)**.

---

## 2. Sub-Paths & Standards

- **Sub-Path 3A · Direct Live Canva Edit:** Cache `design_id` / `brand_template_id` once per session; upload `300 DPI` charts from `02. Data & Analysis/figures/`; inspect modified pages via `read-design` thumbnails before finalizing; offer backup `.pptx` / `.pdf` export into `04. Output/pptx/`.
- **Sub-Path 3B · Hybrid Bridge (High-Precision Tables/Equations):** Export Canva design as `.pptx` into `00. Templates/pptx_reference/`, extract design tokens via `scripts/inspect_pptx_design.py`, and compile via `scripts/pptx_kit.py` + `save_presentation_guarded(...)` + `verify_pptx.py`.
- **Mandatory Quality Floor:** Bilingual anti-AI prose (`humanizer-english` / `humanizer-indonesia`; zero em-dash `—` in ID prose), `>= 10.5 pt` body typography (`>= 10.0 pt` floor), WCAG `>= 4.5:1` contrast, no monotonous repeated 3-card layouts, and verified `Source:` / `Sumber:` citations on data slides.
