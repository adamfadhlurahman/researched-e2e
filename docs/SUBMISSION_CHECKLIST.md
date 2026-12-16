# Pre-Submission & Peer-Review Readiness Checklist

Verify every item below before uploading your manuscript to a journal portal (OJS, Editorial Manager, ScholarOne, Manuscript Central):

1. **Template & Venue Contract (`03. Drafts/template_blueprint.json`):**
   - [ ] Target `.docx` styles, column layout (1 vs 2 columns), margins, or `.tex` documentclass match the active venue.
   - [ ] Abstract word count (`<= 150-250` words) and total manuscript word budget obey journal limits (`scripts/audit_manuscript.py`).
   - [ ] Double-blind mode checked: if `blind_review: true`, author names, affiliations, ORCID, acknowledgements, and Word `core.properties.author` are anonymized.
2. **Evidence & Analytical Fidelity (`research-hub`):**
   - [ ] Every coefficient, SE, p-value, sample size, theme count, and verbatim quote in prose matches `02. Data & Analysis/` outputs exactly.
   - [ ] Causal language matches identification strength (descriptive/associational vs DiD/IV/RDD/experimental).
   - [ ] All tables are clean Booktabs formatting (never raw screenshots) and figures are `300 DPI`.
3. **Citations & Literature Integrity:**
   - [ ] In-text citations match reference list 1-to-1; DOIs verified; no placeholder `[VERIFY]` markers remain.
   - [ ] If using Word + Zotero: opened `.docx` in Word, clicked **Zotero -> Refresh** (or `scripts/update_word_fields.py`), and verified live Zotero fields (`verify_paper_docx.py`).
4. **Bilingual Prose & Anti-AI Polish:**
   - [ ] English manuscripts audited with `humanizer-english` + `audit_manuscript.py --lang en`.
   - [ ] Indonesian manuscripts audited with `humanizer-indonesia` + `audit_manuscript.py --lang id` (zero em-dash `—`).
5. **Required Declarations:**
   - [ ] Funding, Conflict of Interest, Data/Code Availability, Ethics/IRB (if human subjects), and CRediT author roles included if required by target venue.
