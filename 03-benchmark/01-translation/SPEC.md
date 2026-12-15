# Phase 4 · Task 3: Taglish→English MT generation

**Status:** draft · **Depends on:** 3 (frozen test split) · **Hardware:** Colab/Kaggle T4 + 3050 · **Human time:** none

## Goal

Produce translations of the 1,500-item test set from open MT systems and open LLMs:
- multilingual seq2seq models
- general LLMs vs their Southeast-Asian-tuned SEA-LION versions

The pairs are matched in size and quantization, so the paper can attribute differences to regional
tuning. The outputs feed the automatic metrics (Phase 6) and the human evaluation (Phase 5).

## Inputs

* `corpus/tagenpc/test.csv` (frozen).
* Prompts in `03-benchmark/01-translation/prompts/*.txt`, version-controlled. Prompt ids: `p1` (main), `p2`
  and `p3`.

## Outputs

| Path | Content | Frozen + hashed |
|---|---|---|
| `data/interim/task3/<system>__<prompt>.jsonl` | `sentence_id`, `system`, `prompt_id`, `output`, `n_tokens`, `seconds` | yes |
| `data/run_manifest.json` | model ids, HF revisions / GGUF SHA-256, quantization, decoding, library versions | no |
| `03-benchmark/01-translation/results/task3_generation_log.csv` | coverage, empty outputs, failures and retries per system | yes |

## Notebooks & code (`03-benchmark/01-translation/`)

* **`01-task3-translate-nllb.ipynb`:**
  * NLLB-200 distilled-600M, 1.3B (fp32) and 3.3B via CTranslate2, with source `tgl_Latn` and
    target `eng_Latn`.
  * Plus opus-mt `Helsinki-NLP/opus-mt-tl-en` via transformers.
  * Beam size 1 (greedy).
* **`02-task3-translate-llm.ipynb`:**
  * llama.cpp (`llama-cpp-python`) GGUF models, run on the Colab/Kaggle T4.
  * `JsonlCheckpoint` with resume, and Drive/Kaggle sync.
  * The same chat template and quantization within each pair.
* **Reused code:** `tagenpc.checkpointing`, `tagenpc.manifest`.

## Method

**Systems.** The exact repos and revisions are pinned at build time.

| Group | Systems |
|---|---|
| Seq2seq | NLLB 600M, NLLB 1.3B, NLLB 3.3B, opus-mt tl→en |
| LLM pair 1 | Llama 3.1 8B Instruct ↔ Llama-SEA-LION-v3-8B-IT |
| LLM pair 2 | Gemma 2 9B IT ↔ Gemma-SEA-LION-v3-9B-IT |

**Quantization.**
* One quantization for all LLMs (Q8_0 if it fits on the T4, otherwise Q6_K).
* Record the GGUF SHA-256 of each file.

**Decoding.**
* Greedy (temperature 0, `top_k = 1`), with `max_tokens = 256` and seed 42.
* Strip everything after the first newline only if the prompt asks for a single line.
* The post-processing rule is logged.

**Prompts.**
* `p1` is the main instruction (natural English, preserve tone and sentiment, output only the
  translation).
* `p2` is minimal ("Translate to English:").
* `p3` is a role and explanation-free variant.
* All LLMs run all three prompts. Seq2seq systems have no prompt.

**Failure handling.**
* An empty or analysis-style output is retried once with the same settings, then recorded as
  empty.
* A regex for commentary prefixes (`Translation:`, `Note:`, `Here is`) is used for detection.

## Human work

None.

## Acceptance criteria

- [ ] Every system × prompt file covers all 1,500 `sentence_id`s exactly once.
- [ ] A resume test passes: interrupt and resume, and the final file is byte-identical to an
  uninterrupted run on the same hardware.
- [ ] The manifest lists every model with its revision or GGUF hash, quantization and library
  versions.
- [ ] The empty / failed rate is reported per system.

## Risks & open questions

* **Model availability and licences.** Confirm the SEA-LION GGUF builds and the gated Llama/Gemma
  access with `HF_TOKEN`. Pin the revisions at build time.
* **T4 memory.** 9B Q8_0 is about 9.5 GB and fits a 16 GB T4. NLLB 3.3B in fp32 does not fit the
  3050's memory, so run it on the T4 (CTranslate2 int8 is an alternative, but it must be
  reported).
* **Gemma pair.** Confirm that Gemma-SEA-LION-v3-9B is based on Gemma 2 9B. Otherwise, pick the
  matching base.
