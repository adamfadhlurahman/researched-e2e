---
name: academic-paper-writer
description: Comprehensive bilingual (Indonesian & English) academic paper writing skill engineered so even first-time researchers who have never written a paper can produce publication-grade manuscripts. Teaches and executes title engineering, research coherence matrices, IMRaD/Policy Brief/SLR/Qualitative/Case Study structures, paragraph architecture, dual-language voice calibration, and evidence-locked citation weaving.
license: MIT
---

# Academic Paper Writer (Bilingual ID / EN, First-Timer Friendly)

Activate whenever drafting, outlining, coaching, or revising an academic manuscript, journal article, policy paper, working paper, or research report in either **Bahasa Indonesia** or **English**.

> **Beginner Promise:** If the researcher has **never written an academic paper before**, do NOT overwhelm them with jargon (`heteroskedasticity`, `IMRaD`, `epistemology`, `CSL XML`) upfront. Walk them through plain conversational questions, build a clear blueprint first, show them why each paragraph exists, and write publication-ready prose alongside them.

---

## 1. Dual-Language & Personal Voice Gate (Mandatory Before Drafting)

Before writing a single section, confirm two settings in `kajian_config.json` (or ask once in friendly language):
1. **Manuscript Language (`language`):**
   - `en` (International Journal / Scopus / WoS / Working Paper English) -> Pair writing with `.agents/skills/scientific-writing/SKILL.md` and `.agents/skills/humanizer-english/SKILL.md`.
   - `id` (Sinta 1-6 / Kebijakan Publik / Laporan Riset Indonesia) -> Pair writing with `.agents/skills/humanizer-indonesia/SKILL.md`.
   - `bilingual` (e.g., Abstract in EN + ID, or dual-edition outputs).
2. **Author Voice Calibration (`voice_mode`):**
   - **Personal Voice Clone (Recommended if user has prior writing):** Ask the user to drop 1-3 prior articles, essays, or reports into `00. Voice/`. Run `python scripts/extract_voice_sample.py "00. Voice/<file>" --lang <id|en>` to generate `03. Drafts/voice_profile_<id|en>.md`.
   - **High-Craft Journal Neutral (Default if zero sample):** Use crisp, active-voice academic prose tuned to the target discipline (never robotic AI template prose).

---

## 2. First-Timer Socratic Path (When User Has Never Written a Paper)

If the user is starting from scratch and feels unsure how papers work, guide them through 4 plain questions before drafting:
1. **What puzzled you or went wrong in the real world?** *(Turns vague topic into an empirical Phenomenon / Policy Problem).*
2. **What do existing studies or policies still miss, contradict, or leave untested?** *(Turns curiosity into an explicit Research Gap — cross-checked with `gap-to-topic`).*
3. **What exact question can your evidence honestly answer?** *(Locks 1-3 sharp Research Questions without overclaiming causality).*
4. **Who will read this and what venue template applies?** *(Locks `00. Templates/` target — journal Sinta/Scopus, policy brief, working paper, or general clean IMRaD).*

Read [`references/beginner-paper-anatomy.md`](./references/beginner-paper-anatomy.md) when teaching a first-time author how Title, Abstract, Introduction, Methods, Results, Discussion, and Conclusion lock together.

---

## 3. Research Coherence Matrix (Zero Orphan Claims)

Every manuscript MUST maintain strict end-to-end alignment stored in `03. Drafts/Research_Blueprint.md`:
- **Title** <= 15-18 substantive words; signals construct + empirical setting + analytical scope (no filler prefixes like *"A Comprehensive Study on..."* or *"Analisis Komprehensif Terhadap..."*).
- **Every Research Question (RQ)** maps 1-to-1 to:
  1. Specific theoretical mechanism / literature stream in Literature Review.
  2. Exact method, variables/themes, or econometric specification in Methodology.
  3. Concrete table, figure, or qualitative matrix in Results.
  4. Direct interpretation + limitation boundary in Discussion & Conclusion.
- **No Orphan Variables or Stray Citations:** Never introduce a new variable in Results that was never defined in Methods, and never raise a policy recommendation in Conclusion unsupported by Results.

---

## 4. Paragraph Craft Rules (Publication Standard)

Ban "summary dumping" (listing Author A said X, Author B said Y, Author C said Z in isolated one-sentence paragraphs). Enforce the **TESB Paragraph Loop**:
1. **Topic Sentence (Claim / Analytical Point):** One clear idea per paragraph linking back to the section objective.
2. **Evidence & Synthesis (Woven Citations):** Group complementary or contrasting studies around mechanisms (`Author A (2022) and Author B (2023) demonstrate X, whereas Author C (2024) finds Y under Z conditions`).
3. **Analytical Mechanism (Why / So What):** Explain *why* the pattern occurs, what channel drives it, or how it bears on the present study's design.
4. **Bridge / Transition:** Close or open smoothly into the next analytical move without repetitive mechanical openers (*Furthermore*, *Moreover*, *In addition*, *Selain itu*, *Di sisi lain*).

---

## 5. Archetype Structural Blueprints

Adapt section headings to the active `03. Drafts/template_blueprint.json` extracted from `00. Templates/`:
- **Empirical Quantitative (IMRaD):** Title + Abstract + Keywords -> 1. Introduction (Phenomenon, Gap, Contribution) -> 2. Literature & Hypotheses -> 3. Data & Empirical Strategy -> 4. Results & Robustness -> 5. Discussion (Mechanisms, Implications, Limitations) -> 6. Conclusion -> References.
- **Policy Brief / Policy Paper:** Executive Summary -> Context & Problem Magnitude -> Evidence & Analytical Diagnosis -> Policy Options & Trade-off Matrix -> Actionable Recommendations (Who, What, Cost/Risk) -> Sources.
- **Systematic Literature Review (PRISMA 2020):** Use `.agents/skills/literature-review/SKILL.md` (Protocol, Eligibility, Databases/Search Strings, PRISMA Selection Flow, Quality Appraisal, Thematic/Quantitative Synthesis).
- **Qualitative / Case Study:** Use `.agents/skills/qualitative-research/SKILL.md` (Research Paradigm, Purposive Sampling & Saturation, Data Collection & Ethics, Coding Tree / Thematic Analysis, Trustworthiness, Thick Description).
- **Survey / Psychometrics / SEM-PLS:** Use `.agents/skills/survey-sem-psychometrics/SKILL.md` (Instrument & Scale Provenance, Sampling/Power, Measurement Model Assessment, Structural Model & Mediation/Moderation, Predictive Relevance).

---

## 6. Post-Drafting Non-Negotiable Quality Gates

Before converting prose into `.docx` or `.tex`:
1. **Language Humanizer Pass:**
   - If `en`: audit and rewrite against `.agents/skills/humanizer-english/SKILL.md` (eliminate AI buzzwords like *delve, tapestry, pivotal, underscore, showcase, landscape*, inflated significance, forced triads, em-dash overuse, and shallow `-ing` clauses).
   - If `id`: audit and rewrite against `.agents/skills/humanizer-indonesia/SKILL.md` (zero em-dash `U+2014`, zero *dimana/yang mana/hal ini menunjukkan/di tengah era*, natural Indonesian syntax, varied sentence cadence).
2. **Evidence Binding (`research-hub` + `audit_manuscript.py`):** Verify every statistic, regression coefficient, p-value, sample size, and quote matches `02. Data & Analysis/` and `01. Literature/` verbatim.
3. **Word Budget & Template Fit:** Run `python scripts/audit_manuscript.py <draft.md> --lang <id|en>` to verify abstract/body word budgets against `template_blueprint.json`.
