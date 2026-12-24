---
name: canva-kajian-studio
description: Integrates Canva Official MCP (`https://mcp.canva.com/mcp`) and `@canva/cli` (`canva api`) into Kit Kajian presentation workflows. Supports editing a researcher's Canva URL directly or exporting Canva designs to PPTX with strict token-efficiency, WCAG contrast, layout variety, bilingual anti-AI prose, and zero institutional lock-in.
license: Apache-2.0
---

# Canva Kajian Studio (Official Canva + Token-Lean + Anti-Slop)

> **Apache-2.0 Modification Notice (Section 4(b)) & Trademark Disclaimer (Section 6):** Modified from [`canva-sdks/canva-skills`](https://github.com/canva-sdks/canva-skills) on **2026-12-24** to add template-agnostic research presentation guardrails, bilingual prose checks, and `canva-craft-playbook.md`. Original `LICENSE` and `NOTICE` are preserved inside this directory. This project is independent and **not affiliated with, endorsed by, or sponsored by Canva**.

Activate whenever the researcher chooses **Track 3 (Canva Link / Design)** for presentation slides, conference posters, or policy briefing visuals, or shares a Canva link (`canva.com/design/...`, `canva.link/...`).

> **First-Try Craft Playbook (Mandatory):** Always read [`references/canva-craft-playbook.md`](./references/canva-craft-playbook.md) before editing any Canva slide (split bold/regular hierarchy, zero fake `|` pipe tables, real Unicode math `CO₂`/`≤`/`≥`/`≠`, `scripts/snap_canvas_bg.py` seamless illustration blending, `300 DPI` clip-free charts, and art-director thumbnail critic gate). Detailed official Canva MCP & CLI procedures live in `./references/` (`canva-agent-guide.md`, `canva-edit-design.md`, `canva-design-feedback.md`, `canva-brand-check.md`, `canva-cli.md`), read **strictly on demand** only when executed.

---

## 1. Easy 2-Click Connect & Graceful Fallback

1. **Official Canva MCP (`https://mcp.canva.com/mcp`) — Recommended Easiest Path:**
   - Look for exposed `create-design` / `read-design` / `edit-design` / `resolve-shortlink` tools (or check `list_plugin_accounts`).
   - **If not installed/enabled yet inside Antigravity (AGY):** enable the official `canva` plugin (`agy.exe plugin enable canva`) or search the Agent Marketplace for **`canva`** (`antigravity-plugins-partners/plugin/canva`) and show `<plugin-card catalog-id="canva"></plugin-card>` right in chat so the researcher clicks **Install / Sign In** directly in the Plugins Manager — zero terminal, zero API keys, and zero OAuth JSON config!
   - **Do NOT confuse MCP login with `@canva/cli` login:** Once Official Canva MCP is authenticated, skip `canva login` completely unless the researcher explicitly requests scripted bulk REST exports.
2. **Official `@canva/cli` (`canva api`) — Optional Scripted Path:** Use when `canva --version` works for low-token exports, folder reads, asset uploads, or `--dry-run` checks.
3. **Offline / Zero-MCP Fallback:** If neither Canva MCP nor `@canva/cli` is signed in, invite the researcher to export their Canva deck as `.pptx` into `00. Templates/pptx_reference/` and continue seamlessly via **Track 2 (`kajian-pptx-builder`)**.

---

## 2. Sub-Paths & Standards

- **Sub-Path 3A · Direct Live Canva Edit:** Cache `design_id` / `brand_template_id` once per session; snap illustration exterior backgrounds with `scripts/snap_canvas_bg.py --hex "<slide_hex>"`; upload `300 DPI` charts (`plt.rcParams["text.parse_math"] = False`) & seamless assets via `create-upload-url` + `curl.exe --data-binary`; run the **Art-Director Critic Gate** on thumbnails of every modified page before asking approval to `commit`; offer backup `.pptx` / `.pdf` export into `04. Output/pptx/`.
- **Sub-Path 3B · Hybrid Bridge (High-Precision Tables/Equations):** Export Canva design as `.pptx` into `00. Templates/pptx_reference/`, extract design tokens via `scripts/inspect_pptx_design.py`, and compile via `scripts/pptx_kit.py` + `save_presentation_guarded(...)` + `verify_pptx.py`.
- **Mandatory Reviewer-Ready Quality Floor:** Default `20-min` talk pacing **inside Speaker Notes only** (zero visible footer timers, zero cover meta pills, zero internal audit jargon), complete **References / Daftar Pustaka** (2-3 clean 2-column slides), extra Q&A slides labeled **`Appendix / Lampiran 1..N`** (never `"Backup"`), split bold/regular hierarchy, zero fake `|` tables, Unicode math, bilingual anti-AI prose (`humanizer-english` / `humanizer-indonesia`; zero em-dash `—` in ID prose), `>= 10.5 pt` body typography (`>= 10.0 pt` floor), WCAG `>= 4.5:1` contrast, no monotonous repeated 3-card layouts, and verified `Source:` / `Sumber:` citations on data slides.
