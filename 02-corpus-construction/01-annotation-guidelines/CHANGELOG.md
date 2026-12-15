# Guideline changelog

One entry per revision of `taglish_definition.md`, `sentiment_guidelines.md` or
`translation_checklist.md`: what changed and why (usually a practice-round disagreement).

## 1.0 · 2026-12-16 · first draft

* **Taglish definition:** built from the earlier detection-audit codebook (`prior/`). New:
  * `other_lang` label. Any Cebuano or other non-Tagalog Philippine-language word removes the
    sentence: the corpus is Tagalog–English only, and the detector does not detect other languages.
  * Loanwords count as English, absorbed words as Tagalog, affixed English words (`nag-order`) as
    both; names and brands as neither. These match the detector's rules, so human and detector
    labels are comparable.
* **Sentiment:** new. 5-point score, `carrier` and `mixed`, with decision rules for mixed
  delivery/product reviews, sarcasm and neutral facts.
* **Translation checklist:** built from the earlier translation guidelines (`prior/`), adding the
  reason taxonomy and severity. Piloted on Phase 3's first 50 drafts, since no drafts exist in
  Phase 1.
* **Annotators:** two annotate every practice item; a third person adjudicates and may annotate too.
