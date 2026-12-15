# TagEnPC v2 pipeline. v1 (the 2,184-pair corpus) is at tag v1.0: `git checkout v1.0 && make reproduce`.
#
#   make setup       install the locked environment
#   make reproduce   run every built stage's deterministic notebooks in order, then verify checksums
#   make verify      only check checksums
#   make checksums   re-record checksums after an intentional data change
#
# Each stage lists its deterministic notebooks below as they are built. GPU, LLM and annotation-export
# notebooks are not listed: their outputs are frozen in data/interim/ and hashed instead.

RUN_NB = uv run jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1
NB = notebooks

STAGE_00 =   # $(NB)/00-candidate-pool/01-candidate-pool.ipynb
STAGE_01 =
STAGE_02 =
STAGE_03 =
STAGE_04 =
STAGE_05 =
STAGE_06 =
STAGE_07 =

STAGES = $(STAGE_00) $(STAGE_01) $(STAGE_02) $(STAGE_03) $(STAGE_04) $(STAGE_05) $(STAGE_06) $(STAGE_07)

.PHONY: setup reproduce run verify checksums

setup:
	uv sync --frozen

reproduce: run verify

run:
	@for nb in $(STAGES); do echo "== $$nb"; $(RUN_NB) $$nb || exit 1; done

verify:
	uv run python scripts/verify.py

checksums:
	uv run python scripts/verify.py --update
