# TagEnPC pipeline.
#
#   make setup       install the locked environment
#   make reproduce   run the unit tests, every built stage's deterministic scripts in order, then verify checksums
#   make test        only run the unit tests (tagenpc/tests)
#   make run         only run the scripts
#   make verify      only check checksums
#   make checksums   re-record checksums after an intentional data change
#
# Each stage lists its deterministic scripts below, in run order, as they are built. GPU, LLM and
# annotation-export scripts are not listed: their outputs are frozen in data/interim/ and hashed instead
# (e.g. 02-corpus-construction/03-parallel-set/silver_sentiment.py → data/interim/silver_sentiment.csv).

# One list per pipeline stage folder; paths are <stage>/<sub-stage>/<script>.py
PREPROCESSING = 01-preprocessing/01-candidate-pool/build_pool.py \
                01-preprocessing/01-candidate-pool/plot_cmi.py
# 02-detector-validation/evaluate.py score joins CORPUS once the filled workbooks and the
# adjudication are in data/raw/annotations/detector_validation/ (sample.py and baselines.py are
# export / model scripts: their outputs are hashed instead).
CORPUS        =
BENCHMARK     =
EVALUATION    =

STAGES = $(PREPROCESSING) $(CORPUS) $(BENCHMARK) $(EVALUATION)

.PHONY: setup reproduce test run verify checksums

setup:
	uv sync --frozen

reproduce: test run verify

test:
	uv run pytest -q tagenpc/tests

run:
	@for s in $(STAGES); do echo "== $$s"; uv run python $$s || exit 1; done

verify:
	uv run python -m tagenpc.verify

checksums:
	uv run python -m tagenpc.verify --update
