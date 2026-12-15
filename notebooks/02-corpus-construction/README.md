# 02-corpus-construction · Corpus construction

Builds the human gold data. Annotation guidelines are written and piloted, the detector is validated on a random human-judged sample (its `not_taglish` judgements gate the corpus), and 5,000 sentences get Qwen-drafted translations that annotators verify or correct and label for sentiment.

**In:** `data/processed/candidate-pool.csv` (from `01-preprocessing`)  
**Out:** `corpus/tagenpc-v2/{train,dev,test}.csv` and `data/processed/detector_gold_v2.csv` → `03-benchmark`, `04-evaluation`

## Sub-stages

Run in order. Each sub-stage's `README.md` lists its notebooks, inputs and outputs.

| Sub-stage | Phase | What it does |
|---|---|---|
| [`01-annotation-guidelines`](01-annotation-guidelines/) | [1](../../docs/specs/phase-1-guidelines.md) | the three guidelines and a 50-item practice round |
| [`02-detector-validation`](02-detector-validation/) | [2](../../docs/specs/phase-2-detector-validation.md) | random sample → human judgements → detector precision and recall |
| [`03-parallel-set`](03-parallel-set/) | [3](../../docs/specs/phase-3-parallel-sentiment-set.md) | silver sentiment → stratified sample → Qwen drafts → annotation → splits |
