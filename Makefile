# TagEnPC reproduction pipeline.
#
#   make setup       install the locked environment
#   make reproduce   rebuild every derived file from data/raw + data/interim, then verify checksums
#   make lid         train the word-level language identifier (v2) and run it over the sentence pool
#   make verify      only check checksums
#
# API notebooks (Gemma, Llama, Google) are NOT part of `reproduce`; their outputs are frozen in
# data/interim/. See `make api`.

RUN_NB = uv run jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1

PRE    = notebooks/01-preprocessing
LID    = notebooks/02-language-identification
CORPUS = notebooks/03-corpus-construction
BASE   = notebooks/04-baselines
EVAL   = notebooks/05-evaluation

.PHONY: setup reproduce corpus lid evaluate verify checksums api

setup:
	uv sync --frozen

reproduce: corpus lid evaluate verify

# Raw reviews -> detected sentences -> annotation batch -> adjudicated corpus
corpus:
	$(RUN_NB) $(PRE)/01-preprocessing.ipynb
	$(RUN_NB) $(CORPUS)/02-annotation-batch.ipynb
	$(RUN_NB) $(CORPUS)/03-annotation-adjudication.ipynb

# Word-level language ID: token annotation sheet, model training (PinoyBot + Shopee words), v2 detection
lid:
	$(RUN_NB) $(LID)/01-token-annotation-sample.ipynb
	$(RUN_NB) $(LID)/02-word-lid-training.ipynb
	$(RUN_NB) $(LID)/03-taglish-detection.ipynb

# Detector reliability, reference-free alignment (downloads ~2.3 GB of models once), MT benchmark,
# v1 vs v2 detector comparison and ablation (needs `make lid` first)
evaluate:
	$(RUN_NB) $(EVAL)/01-detection-reliability.ipynb
	$(RUN_NB) $(EVAL)/02-alignment-metrics.ipynb
	$(RUN_NB) $(EVAL)/03-benchmark.ipynb
	$(RUN_NB) $(EVAL)/04-detector-comparison.ipynb

verify:
	uv run python scripts/verify.py

# Re-record checksums after an intentional change to raw, frozen or derived data
checksums:
	uv run python scripts/verify.py --update

api:
	@echo "API steps are opt-in. They cost money and are not deterministic. Copy .env.example to .env, then run:"
	@echo "  $(CORPUS)/01-gemma-translation.ipynb  -> data/interim/gemma_checkpoint.csv"
	@echo "  $(BASE)/01-google-translate-baseline.ipynb     -> data/interim/google_translated.csv"
	@echo "  $(BASE)/02-llama70b-baseline.ipynb             -> data/interim/llama70b_translated.csv"
	@echo "Then run 'make reproduce'; 'make verify' will flag the changed frozen files."
