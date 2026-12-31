# Phase 1 Pipeline Check Plan

The thesis base paper is Structure Tax (Kumar et al., 2026), which released no code. Phase 1 checked the inference pipeline against the released code and results of a later field-order study, SchemaTax (Ashter, 2026), described below. The Structure Tax GSM8K comparison itself is step 1 of `HANDOFF.md` §6.

Reproduce Ali Ashter’s SchemaTax experiments using the author’s code, datasets, prompts, schemas, and scoring rules. Start with Qwen3-1.7B on GSM8K. Then reproduce the other published model and task combinations as hardware allows. The Phase 1 deliverable is a reproduction report with the run configuration, fresh outputs, and a comparison against the archived results. [SchemaTax paper](https://github.com/alleyxd/SchemaTax/blob/main/paper/schematax.pdf) · [Source repository](https://github.com/alleyxd/SchemaTax)

## Published setup and reproduction targets

The paper used Qwen3-1.7B, Qwen3-4B, and Qwen3-8B in BF16 on an RTX 5090. It reports vLLM **0.29.0**, its default structured-output backend, temperature 0, and thinking disabled. The published launcher uses a mutable Docker tag and a machine-specific cache path. Use the paper’s vLLM version and set the cache path for this machine. Record the backend that vLLM selects. [Paper, Section 3](https://github.com/alleyxd/SchemaTax/blob/main/paper/schematax.pdf) · [Published launcher](https://github.com/alleyxd/SchemaTax/blob/6fb4590d4226adbf198794d703ff6163f8271d2c/run_models.sh) · [vLLM 0.29.0](https://github.com/vllm-project/vllm/releases/tag/v0.29.0)

| Task | Published test input | Conditions | Generations per model |
|---|---|---|---:|
| GSM8K | 300 math problems | Free text, prompted JSON, shown and enforced JSON, enforced JSON without the displayed schema, constrained answer-first JSON, constrained answer-only JSON | 1,800 |
| AG News | 300 classification examples | The first four conditions | 1,200 |
| CoNLL-2003 | 300 sentences containing at least one entity | The first four conditions | 1,200 |
| **Full matrix** | **Three models across three tasks** | **4,200 requests per model** | **12,600 total** |

The upstream loaders draw items with seed 0. Use the published request builders and token caps, including the 1,024-token cap for GSM8K. The two constrained GSM8K order conditions change the schema displayed in the prompt and the order enforced during decoding. Preserve both changes when reproducing the paper. [Task loaders, prompts, and schemas](https://github.com/alleyxd/SchemaTax/blob/6fb4590d4226adbf198794d703ff6163f8271d2c/schematax/tasks.py)

### Archived GSM8K targets

The counts below come from the authors’ saved rows at revision `6fb4590d4226adbf198794d703ff6163f8271d2c`. Each cell has 300 unique problem IDs. Use all six conditions in the reproduction and these three conditions for the main comparison table. [Archived result files](https://github.com/alleyxd/SchemaTax/tree/6fb4590d4226adbf198794d703ff6163f8271d2c/results)

| Model | Free text | Reasoning-first constrained | Answer-first constrained |
|---|---:|---:|---:|
| Qwen3-1.7B | 248/300 (82.7%) | 213/300 (71.0%) | 40/300 (13.3%) |
| Qwen3-4B | 277/300 (92.3%) | 269/300 (89.7%) | 72/300 (24.0%) |
| Qwen3-8B | 278/300 (92.7%) | 277/300 (92.3%) | 89/300 (29.7%) |

## 1. Check out the source and audit the archived results

- [x] Make a separate SchemaTax checkout at `6fb4590d4226adbf198794d703ff6163f8271d2c`. Confirm the commit with `git rev-parse HEAD`.
- [x] Create a Python 3.11 or newer virtual environment and install the project with its development dependencies. Save the resolved Python package versions for the run. [Project dependencies](https://github.com/alleyxd/SchemaTax/blob/6fb4590d4226adbf198794d703ff6163f8271d2c/pyproject.toml)
- [x] Run the upstream tests. Resolve dependency or installation failures before running GPU inference.
- [x] Run the upstream analyzer against the three checked-in journals. Save an archived summary and confirm the GSM8K counts above. Verify that each journal contains 4,200 rows, with 300 matching item IDs per task and condition and unique `(task, cond, id)` keys. [Upstream analyzer](https://github.com/alleyxd/SchemaTax/blob/6fb4590d4226adbf198794d703ff6163f8271d2c/schematax/analyze.py)
- [x] Capture the dataset revisions and the selected item IDs. Match the selected IDs to the archived journals and retain the dataset revisions so those IDs continue to identify the same examples.

Run these commands from a Linux shell. Start in a directory where you want the separate checkout.

```bash
git clone https://github.com/alleyxd/SchemaTax.git schematax-repro
cd schematax-repro
git checkout --detach 6fb4590d4226adbf198794d703ff6163f8271d2c
git rev-parse HEAD
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m pytest -q
python -m schematax.analyze results/qwen3-1.7b.jsonl results/qwen3-4b.jsonl results/qwen3-8b.jsonl --json archived_summary.json
```

**Checkpoint.** The upstream tests pass and the analyzer reconstructs the archived targets. This verifies the checkout and scoring path before inference.

## 2. Set up the GPU server

- [x] Use a Linux runtime. Confirm the RTX 4080 is visible and record the OS, GPU, driver, and available VRAM. Store the runtime, caches, and model weights on K:. See [the progress log](../PROGRESS.md) for the dedicated WSL2 environment and disk layout. [WSL GPU support](https://learn.microsoft.com/en-us/windows/wsl/tutorials/gpu-compute)
- [x] Start Qwen3-1.7B using vLLM 0.29.0, BF16, and the default structured-output backend as in the paper. Record the Linux base image digest, server package versions, model and tokenizer revisions, server arguments, and local settings. If the paper’s exact checkpoint revisions are unavailable, log the revisions used in the reproduction. [vLLM 0.29.0 structured outputs](https://docs.vllm.ai/en/v0.29.0/features/structured_outputs/)
- [x] Confirm the server reports the model as `local` at `/v1/models`. Exercise free text and JSON-schema requests through the upstream client. Confirm temperature 0 and thinking disabled, and record the backend from server configuration and schema validation. [Request implementation](https://github.com/alleyxd/SchemaTax/blob/6fb4590d4226adbf198794d703ff6163f8271d2c/schematax/run.py#L29-L37)

The project machine uses a [dedicated WSL2 distribution on K:](../PROGRESS.md#storage-and-runtime). For a Docker installation, set `SCHEMATAX_HF_CACHE` to the absolute cache directory and `SCHEMATAX_MODEL_REV` to the selected Qwen3-1.7B revision, then start the server in its own terminal.

```bash
docker run --rm --name schematax-phase1 --gpus all --ipc=host \
  -p 127.0.0.1:8000:8000 \
  -v "${SCHEMATAX_HF_CACHE}:/root/.cache/huggingface" \
  vllm/vllm-openai:v0.29.0 \
  --model Qwen/Qwen3-1.7B --revision "$SCHEMATAX_MODEL_REV" \
  --tokenizer-revision "$SCHEMATAX_MODEL_REV" \
  --served-model-name local --dtype bfloat16 --max-model-len 8192 \
  --gpu-memory-utilization 0.5
```

In the client terminal, check `curl -fsS http://127.0.0.1:8000/v1/models`. If the server runs out of memory, record the failure and adjust the serving memory or concurrency settings for local hardware. Record every change before restarting the run.

## 3. Run the GSM8K smoke test

- [x] Run 30 GSM8K items under all six conditions for Qwen3-1.7B. Use a fresh label so the upstream resume logic cannot pick up any rows from the authors’ archived journals. [Runner and resume logic](https://github.com/alleyxd/SchemaTax/blob/6fb4590d4226adbf198794d703ff6163f8271d2c/schematax/run.py#L19-L60)
- [x] Check for 180 rows, 30 item IDs in each condition, and zero duplicate keys. Confirm that the two constrained field orders appear correctly in raw outputs that finished normally. Record syntax failures and truncations by condition.
- [x] Verify that the upstream scorer extracts numbers from both output formats. Inspect correct and incorrect responses and review their recorded finish reasons. The fresh smoke run had zero truncated responses.

```bash
python -m schematax.run --label local-qwen3-1.7b-gsm8k-smoke --tasks gsm8k --n 30 --batch 32 --duty 0.5
python -m schematax.analyze results/local-qwen3-1.7b-gsm8k-smoke.jsonl
```

**Checkpoint.** The smoke run validates request construction, output order, and scoring. Treat the 300-item run as the accuracy comparison.

## 4. Reproduce the first 300-item result

- [x] Run Qwen3-1.7B on all six GSM8K conditions with `--n 300`, the published 32-request batch size and 0.5 duty cycle, and a new run label. Keep the upstream prompts and scoring rules for this run.
- [x] Check all 1,800 records. Compare the paired item IDs to the archived Qwen3-1.7B GSM8K rows before calculating per-item agreement. Review parse rate, completion tokens, and truncations alongside accuracy.
- [x] Compute the fresh reasoning-first minus answer-first accuracy gap on the matched IDs and report its paired 95% interval. The fresh gap was **58.0 percentage points** (51.7 to 63.7), and the archived gap was **57.7 points** (51.7 to 63.3). See [the progress log](../PROGRESS.md#fresh-qwen3-17b-gsm8k-reproduction) for the condition results.
- [x] Review score differences to decide whether to examine discordant outputs in depth. The largest fresh-versus-archive accuracy difference across the six conditions was one percentage point. The checks for item IDs, key order, parsing and local runtime settings are recorded in the progress log.

```bash
python -m schematax.run --label local-qwen3-1.7b-gsm8k-300 --tasks gsm8k --n 300 --batch 32 --duty 0.5
python -m schematax.analyze results/local-qwen3-1.7b-gsm8k-300.jsonl --json local_qwen3_1_7b_gsm8k_summary.json
```

The upstream summary compares each condition with free text. Use its paired bootstrap helper for the direct comparison between the two constrained orders.

```bash
python - <<'PY'
from pathlib import Path
from schematax.analyze import load, paired_ci

rows = load(Path("results/local-qwen3-1.7b-gsm8k-300.jsonl"))
reasoning_first = rows[("gsm8k", "json_constrained")]
answer_first = rows[("gsm8k", "json_constrained_answer_first")]
assert len(reasoning_first) == 300 and set(reasoning_first) == set(answer_first)
estimate, low, high = paired_ci(reasoning_first, answer_first)
print(f"Paired gap: {estimate * 100:.1f} pp [95% CI {low * 100:.1f}, {high * 100:.1f}]")
PY
```

**Checkpoint.** The first reproduction milestone is a complete, paired Qwen3-1.7B GSM8K report. Use the same run label to resume an interrupted run with identical inputs and settings, and a new label whenever those settings change.

## 5. Complete the published matrix

- [x] Add AG News and CoNLL-2003 for Qwen3-1.7B. Use `--tasks agnews,conll` with the completed 300-item run label to append the remaining 2,400 requests to the existing journal. The 4,200-row journal matches the archived item IDs per condition for all three tasks.
- [x] Repeat the smoke check, then run GSM8K, AG News, and CoNLL-2003 at `--n 300` on Qwen3-4B in BF16. Use a fresh journal for the new model.
- [ ] Schedule Qwen3-8B BF16 on a GPU with enough room for the weights and serving overhead. The paper used an RTX 5090, and on the project’s 16 GB RTX 4080 the 8B BF16 weights alone occupy about 16 GB. Keep the 8B result marked pending until suitable hardware is available. [SchemaTax paper, Section 3](https://github.com/alleyxd/SchemaTax/blob/main/paper/schematax.pdf)
- [x] Check 4,200 unique rows for each completed model and compare GSM8K numeric accuracy, AG News classification accuracy, and CoNLL entity F1. Verified 8,400 fresh rows across Qwen3-1.7B and Qwen3-4B. [Scoring implementation](https://github.com/alleyxd/SchemaTax/blob/6fb4590d4226adbf198794d703ff6163f8271d2c/schematax/tasks.py) · [Analyzer](https://github.com/alleyxd/SchemaTax/blob/6fb4590d4226adbf198794d703ff6163f8271d2c/schematax/analyze.py)
- [ ] Verify 12,600 fresh rows for the full three-model matrix once Qwen3-8B has run.

## 6. Package and verify the reproduction report

- [x] Record the upstream commit, model and tokenizer revisions, dataset snapshots, selected IDs, environment versions, device, precision, server arguments, and run commands for the two completed models.
- [x] Retain the raw upstream-format journals and generated summaries. Report sample counts, fresh and archived scores, paired differences where applicable, parse rate, truncations, and completion tokens per condition.
- [x] Document configuration differences and incomplete cells. The fresh GSM8K gaps for both completed models reproduce the published direction and are within 0.3 percentage points of the archived estimates.
- [x] Verify the reported tables against the fresh journals and the archived summary. The first milestone and both locally runnable matrices are complete.
- [ ] Extend the report to the full three-model matrix after fresh Qwen3-8B BF16 inference is verified.
