# TagEnPC reproduction pipeline.
#
#   make setup       install the locked environment
#   make reproduce   rebuild every derived file from data/raw + data/interim, then verify checksums
#   make verify      only check checksums
#
# API notebooks (Gemma, Llama, Google) are NOT part of `reproduce`; their outputs are frozen in
# data/interim/. See `make api`.

RUN_NB = uv run jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1

PRE    = notebooks/01-preprocessing
CORPUS = notebooks/02-corpus-construction
BASE   = notebooks/03-baselines
EVAL   = notebooks/04-evaluation

.PHONY: setup reproduce corpus evaluate verify checksums api

setup:
	uv sync --frozen

reproduce: corpus evaluate verify

# Raw reviews -> detected sentences -> annotation batches -> adjudicated corpus
corpus:
	$(RUN_NB) $(PRE)/01-preprocessing.ipynb
	$(RUN_NB) $(CORPUS)/02-annotation-batch.ipynb
	$(RUN_NB) $(CORPUS)/03-annotation-adjudication.ipynb

# Detector reliability, reference-free alignment (downloads ~2.3 GB of models once), MT benchmark,
# detector ablation and v1 vs v2
evaluate:
	$(RUN_NB) $(EVAL)/01-detection-reliability.ipynb
	$(RUN_NB) $(EVAL)/02-alignment-metrics.ipynb
	$(RUN_NB) $(EVAL)/03-benchmark.ipynb
	$(RUN_NB) $(EVAL)/04-detector-ablation.ipynb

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
