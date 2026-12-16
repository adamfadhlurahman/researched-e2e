---
name: survey-sem-psychometrics
description: Quantitative survey design, psychometrics, and structural equation modeling (CB-SEM & PLS-SEM) skill covering questionnaire construction, sample size & G*Power / inverse square root checks, EFA/CFA, reliability (Cronbach alpha, CR), validity (AVE, Fornell-Larcker, HTMT), common method bias, and R/Python (seminr, lavaan, semopy) reproducible analysis.
license: MIT
---

# Survey Design, Psychometrics & SEM (PLS-SEM & CB-SEM)

Activate whenever a study collects primary questionnaire/Likert survey data, adapts psychometric scales, or tests latent structural models (PLS-SEM, Covariance-Based SEM, EFA/CFA, Moderation, Mediation, or Multi-Group Analysis).

---

## 1. Instrument & Sampling Integrity
- **Scale Provenance Table:** Document every latent construct, item count, response scale (e.g., 5-point or 7-point Likert), adaptation language (including back-translation if adapted from English into Bahasa Indonesia), and original source citation.
- **A Priori Sample Size & Power:** Compute minimum required sample (`statistical-power` / Cohen f² / Kock & Hadaya inverse-square-root rule for PLS-SEM / 10-times rule flagged strictly as a minimum heuristic rather than sufficient justification).
- **Common Method Bias (CMB) Prevention & Diagnostics:** Document procedural remedies (anonymity, randomized item order, temporal separation) and statistical checks (Harman's single-factor test as baseline + full collinearity VIF <= 3.3 per Kock 2015).

---

## 2. Two-Stage Measurement & Structural Protocol

Always evaluate **Stage 1 (Measurement Model)** BEFORE interpreting **Stage 2 (Structural Paths)**:

### Stage 1A · Reflective Measurement Model (PLS-SEM / CFA)
- **Indicator Reliability:** Outer loadings (`>= 0.708` preferred; evaluate `0.40-0.70` only if deletion improves AVE/CR without harming content validity).
- **Internal Consistency:** Cronbach's alpha and Composite Reliability (`rho_A`, `rho_C` within `0.70-0.95`).
- **Convergent Validity:** `AVE >= 0.50`.
- **Discriminant Validity:** **HTMT < 0.85** (strict) or `< 0.90` (conceptually similar constructs), plus Fornell-Larcker & cross-loadings audit.

### Stage 1B · Formative Measurement Model (if applicable)
- Redundancy analysis (convergent validity `>= 0.70`), collinearity (`VIF < 3.0`), outer weight significance via bootstrapping (`>= 5,000` subsamples).

### Stage 2 · Structural Model & Predictive Power
- Collinearity (`Inner VIF < 3.0`), path coefficients (`beta`), bootstrap t-stats & bias-corrected 95% CI (`>= 5,000` resamples), `R²` / adjusted `R²`, `f²` effect sizes, `Q²` / PLSpredict out-of-sample RMSE comparison against LM benchmark.
- Mediation & Moderation: Explicit indirect vs direct effect classification (complementary, competitive, indirect-only), moderated simple-slope plots (`300 DPI`).

---

## 3. Reproducible Open-Source Execution
- Prefer reproducible scripts in `02. Data & Analysis/` using **R** (`seminr`, `lavaan`, `psych`) or **Python** (`semopy`, `factor_analyzer`, `pingouin`) alongside clean export tables for SmartPLS/AMOS users so every reported statistic traces back to deterministic code and data logs.
