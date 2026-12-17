# Roadmap

Open work and known limitations. **Status:** ✅ done · 🟡 partly done · ⬜ open. Release tasks are
tracked in issue #1.

## Evaluation

| Item | Status | Where / what |
|---|---|---|
| Candidate pool | ✅ | `01-preprocessing/01-candidate-pool`: 61,478 sentences, 45,897 Taglish at k = 1. Token labels `TL`, `EN`, `MIX`, `NE`, `UNIV`, `UNK`, plus CMI, switch points and mix bins. Other languages are not filtered; Cebuano is left to the human `not_taglish` check. |
| Pipeline flow table | ✅ | `01-preprocessing/01-candidate-pool/results/pipeline_flow.csv`: items in, removed and out at every step from raw reviews to the candidate pool. |
| Detector precision, recall and F1 on a random annotated set | 🟡 | Phase 2 scripts built (`sample.py`, `evaluate.py`); waiting on the controls and annotations. a stratified random sample of about 1,500 pool sentences, stratum-weighted estimates with bootstrap CIs. |
| Inclusion-threshold sensitivity (k = 1, 2, 3) | 🟡 | Counts done: 45,897 / 37,086 / 26,569 sentences, and 39,114 under the ≥ 20%-each ratio rule. Phase 2 adds precision and recall for each rule. |
| Detector ablation | 🟡 | Built in `evaluate.py score` (`tag_tokens` now has `use_mix` / `use_ne`); needs the gold. Phase 2: the detector without the lexicon, the affix rule, `langid`, `MIX` or `NE`, and with and without the 2–3-letter `langid` skip, on the random gold. |
| Agreement reporting | ⬜ | Report raw agreement and PABAK/AC1 alongside κ wherever one label dominates (κ alone is misleading under the prevalence paradox). |
| Human evaluation of meaning and sentiment preservation | ⬜ | Phase 5: humans judge each output's adequacy and give it the same four sentiment labels as the source, blind to the source label; preservation = the labels match. |
| Fair baseline comparison | ⬜ | Phase 3: Qwen drafts the references and humans correct them, and Qwen is never an evaluated system, so no evaluated system has its own output as the reference. |
| Significance tests between systems | ⬜ | Phase 6: paired bootstrap (BLEU/chrF), Wilcoxon signed-rank (cosine), McNemar (sentiment preservation), Holm-corrected. |
| Class imbalance (neutral / negative sentiment) | ⬜ | Phase 3's test set has 500 per sentiment class (silver sentiment used only to over-sample candidates); Phase 6 reports per-class, macro-averaged and reweighted results. |
| Mixed words (Tagalog affixes on English roots, `nag-order`) | ⬜ | Phase 3 puts ≥ 200 `MIX` sentences in the test set and checks every `MIX` word by hand; Phase 6 breaks preservation down by `has_mix`. Future work: a Taglish morphology diagnostic (cf. PACUTE) and gold word-level language labels. |
| Silver Taglish corpus | ⬜ | The 45,897 sentences and their word labels are detector output (silver). Phase 2 measures sentence-level precision and recall; word labels stay silver (gold word-level labels are future work). |
| Extrinsic use of the corpus | ⬜ | Phases 4–6: TagEnPC as a translation test set, plus the extra tasks in Phase 7. |

## Documentation

| Item | Status | Where / what |
|---|---|---|
| Source of the Shopee dataset | ⬜ | The reviews came from a provided dataset (no collection stage). The datasheet (Phase 8) → Collection: name the provider and their collection procedure. |
| Permission and terms of use | ⬜ | The datasheet (Phase 8) → Permission. |
| Release venue and data licence | ⬜ | The datasheet (Phase 8) → Distribution. |
| Lexicon source and size | 🟡 | The detector's Tagalog and English lexicons are small hand-made lists (`tagenpc/detector.py`); words outside them are not removed, only passed to the next tier. Their source still needs documenting in the datasheet. |
| Justification for the Tier 3 short-string cutoff | ✅ | Tokens of 2–3 letters are not sent to `langid`: it returns the same score for every 2–3-letter string, so it would label them all English, Tagalog `di`/`nag` included. They become `UNK`. Phase 2's ablation measures the effect. |
| LID limitation and future work | ⬜ | Paper: Limitations states that token LID uses lexicons + general-purpose `langid` (not a Taglish-trained model), with Phase 2's measured error. Future work points to a Taglish-trained token LID model (the authors' earlier work), which is not used here, to keep the scope. See the Phase 0 spec → Detector freeze. |
| Comparison with existing Taglish resources | ⬜ | Size, domain, parallelism and validation vs TweetTaglish (Herrera, Aich & Parde, LREC 2022), PHINC (Srivastava & Singh, W-NUT 2020) and SentiTaglish / FiReCS (Cosme & De Leon 2024; whose sentiment label set this corpus reuses). Gaps in Filipino LLM benchmarks: Batayan (Montalan et al., ACL 2025) has Taglish only from 2016 election tweets and MT only on translated Tagalog (FLORES-200), with no error analysis; PACUTE (Montalan et al.) tests Filipino word structure but not affixes on English roots; FilBench's Taglish coverage is still to check. |
