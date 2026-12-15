# TagEnPC v2 pipeline. v1 (the 2,184-pair corpus) is at tag ailric-2026: `git checkout ailric-2026 && make reproduce`.
#
#   make setup       install the locked environment
#   make reproduce   run every built stage's deterministic notebooks in order, then verify checksums
#   make verify      only check checksums
#   make checksums   re-record checksums after an intentional data change
#
# Each stage lists its deterministic notebooks below as they are built. GPU, LLM and annotation-export
# notebooks are not listed: their outputs are frozen in data/interim/ and hashed instead.

RUN_NB = uv run jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1

# One list per pipeline stage folder, in run order; paths are <stage>/<sub-stage>/<notebook>
PREPROCESSING =   # 01-preprocessing/01-candidate-pool/01-candidate-pool.ipynb
CORPUS        =
BENCHMARK     =
EVALUATION    =

STAGES = $(PREPROCESSING) $(CORPUS) $(BENCHMARK) $(EVALUATION)

.PHONY: setup reproduce run verify checksums

setup:
	uv sync --frozen

reproduce: run verify

run:
	@for nb in $(STAGES); do echo "== $$nb"; $(RUN_NB) $$nb || exit 1; done

verify:
	uv run python -m tagenpc.verify

checksums:
	uv run python -m tagenpc.verify --update
