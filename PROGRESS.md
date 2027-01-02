# Progress log

**Phase 3 (from 2 January 2027), freeze and test runs.** Before freezing, a development check ran ConFiQA and FaithEval for the first time (121,568 generations on the four Qwen models). It led to four parser refinements and a proposed eligibility rule, both needing the students' sign-off. It also showed that only an analysis pooled over the five datasets can reach the ±2-point precision. The frozen configuration and the preregistered analysis are drafted in `configs/frozen.json` and `docs/PREREGISTRATION.md`. The test split has not been run. Summary: [results/dev-check/README.md](results/dev-check/README.md); decisions under 2 January below.

**Phase 2 (30 December 2026).** The datasets are prepared and their splits frozen, the experiment code is written and tested, and the NQ-Swap development pilot has run on Qwen3-0.6B, 1.7B, 4B and 8B-FP8 (50,652 generations). The test split has not been run. The pilot's decision-point summary is [results/pilot/README.md](results/pilot/README.md), and the decisions it needs are listed under 30 December below.

**Phase 1 (2–3 December 2026), pipeline check.** Structure Tax, the base paper, released no code, so this phase checked the inference pipeline against the released code and results of a later field-order study (SchemaTax, Ashter 2026). The RTX 4080 reproduced the full Qwen3-1.7B and Qwen3-4B matrices with **8,400 fresh benchmark requests** across GSM8K, AG News, and CoNLL-2003, plus 360 smoke requests. All benchmark cells matched the authors’ 300 item IDs, and their scores differed from the archives by at most 1.7 percentage points. Neither model had a key-order mismatch among complete constrained GSM8K responses. Fresh Qwen3-8B BF16 inference is pending a GPU with more VRAM.

| Model | Fresh GSM8K order gap | Fresh paired 95% interval | Archived gap |
|---|---:|---:|---:|
| Qwen3-1.7B | 58.0 points | 51.7 to 63.7 | 57.7 points |
| Qwen3-4B | 65.7 points | 60.0 to 71.3 | 65.7 points |

## 2 December 2026

### Source and benchmark audit

- Checked out Ali Ashter’s MIT-licensed SchemaTax repository at `6fb4590d4226adbf198794d703ff6163f8271d2c` in a separate directory on K:. The upstream prompts, schemas, datasets, runner, and scoring implementation are the reference for Phase 1.
- Installed the upstream client and development dependencies in a Python 3.11.18 virtual environment on K:. Ran `python -m pytest -q` in the upstream checkout. **7 tests passed.**
- Ran the upstream analyzer across the three published journals. Each journal contains 4,200 requests. Each task-condition cell contains the same 300 item IDs as its free-text baseline. The three files contain 12,600 archived requests.
- Verified the archived GSM8K scores below. These scores came from the authors’ journals.

| Model | Free text | Reasoning-first constrained | Answer-first constrained |
|---|---:|---:|---:|
| Qwen3-1.7B | 248/300 | 213/300 | 40/300 |
| Qwen3-4B | 277/300 | 269/300 | 72/300 |
| Qwen3-8B | 278/300 | 277/300 | 89/300 |

The paper reports vLLM 0.29.0, BF16, the default structured-output backend, temperature 0, and thinking disabled on an RTX 5090. The local GPU is an RTX 4080 with 16 GB. Phase 1 starts with a 30-item GSM8K smoke run on Qwen3-1.7B, then uses 300 items for the comparison against the paper. [Paper, Section 3](https://github.com/alleyxd/SchemaTax/blob/main/paper/schematax.pdf) · [Pinned upstream code](https://github.com/alleyxd/SchemaTax/tree/6fb4590d4226adbf198794d703ff6163f8271d2c)

### Storage and runtime

The storage root is `K:\My Work\Json-Field-Order\phase1`. It keeps the upstream checkout and journals, model weights, download caches, and the Linux environment on K:. The dedicated WSL2 distribution is `SchemaTax-Phase1`. It puts vLLM’s runtime on K: while Docker Desktop continues serving its existing containers. The Qwen3-1.7B snapshot is pinned at revision `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`. [WSL import documentation](https://learn.microsoft.com/en-us/windows/wsl/use-custom-distro) · [vLLM 0.29.0 GPU installation](https://docs.vllm.ai/en/v0.29.0/getting_started/installation/gpu/)

| Location under the storage root | Contents |
|---|---|
| `SchemaTax/` | Pinned checkout, archived JSONL files, and new journals under `results/` |
| `.venv/`, `python/`, `uv-cache/` | Windows client environment and dependencies |
| `records/` | Package freezes, archived summary, dataset and model manifests, run logs, and audits |
| `downloads/`, `wsl/` | Exported Ubuntu root filesystem, provisioning scripts, and WSL virtual disk |
| `hf-data-cache/`, `hf-model-cache/`, `models/` | Dataset cache, Hugging Face model cache, and model snapshots |
| `wheelhouse/` | Large Python wheels staged from PyPI for the Linux server |

The upstream analyzer summaries and client dependency freeze are saved in `records/archived-summary.json` and `records/windows-client-freeze.txt`. The Windows client uses `datasets` 5.2.0 and `openai` 3.62.2. The dependencies for the Linux inference server are tracked independently.

### Dataset samples and archived replay

Loaded each task with the upstream loader at `n=300` and seed 0. All three selected ID sets matched the published journals. Recorded the dataset revisions, ordered item IDs, and a SHA-256 hash of the selected question and gold records in `records/dataset-manifest.json`.

| Task | Dataset revision | Selected IDs |
|---|---|---:|
| GSM8K | `740312add88f781978c0658806c59bc2815b9866` | 300 |
| AG News | `eb185aade064a813bc0b7f42de02595523103ca4` | 300 |
| CoNLL-2003 Parquet | `ce85b39f9dd99f552d0739d456814e95fb6a39b0` | 300 |

Enabled Hugging Face offline mode and rescored the archived raw outputs with the cached samples and upstream scorer. **All 12,600 parse flags and scores matched.** The reproduction client can now use the cached snapshots for fresh inference. Added `scripts/audit_schematax_journal.py` to check unique keys, paired IDs and raw GSM8K key order, and to report uncertainty using the upstream paired bootstrap. The audit found zero key-order mismatches among completed constrained GSM8K responses in the three archives. The script also passed checks for malformed raw responses and duplicate IDs.

```powershell
$storage = 'K:\My Work\Json-Field-Order\phase1'
$client = Join-Path $storage '.venv\Scripts\python.exe'
$archive = Join-Path $storage 'SchemaTax\results\qwen3-1.7b.jsonl'
$report = Join-Path $storage 'records\qwen3-1.7b-archived-audit.json'
& $client scripts/audit_schematax_journal.py $archive --output $report
```

The archived Qwen3-1.7B reasoning-first advantage is **57.7 percentage points**, with a paired 95% interval of **51.7 to 63.3 points**. This is the reference for the fresh 300-item GSM8K run.

### Download recovery

The Canonical WSL archive transfer stalled, including after a range retry. Exported the root filesystem from the official Ubuntu 24.04 container and imported it as a dedicated WSL2 distribution instead. The container image digest is `sha256:261d8cb462e9e7dba34577fd5e443220b1d9cc650157958bbab4523a5c5124e2`. The exported tar SHA-256 is `074aff9c86f48688088943ca96999fa33085081530e413a2f4f33749430352e5`.

The distro reports an RTX 4080, 16,376 MiB total VRAM, and driver 610.88 through `/usr/lib/wsl/lib/nvidia-smi`. The Linux environment is being provisioned with the paper’s vLLM 0.29.0. Its installer and output are saved at `downloads/provision-vllm.sh` and `records/wsl-provision.log`.

The Hugging Face client completed the Qwen3-1.7B snapshot on K:. Both weight shards match the SHA-256 digests from the pinned revision. The verified hashes are in `records/qwen3-1.7b-model.json`. An independently retried HTTP-range transfer was stopped once the original transfer completed.

### Inference configuration

The WSL server uses the verified snapshot via its local path under `/mnt/k`. It serves the model as `local` at `127.0.0.1:8129`, with BF16, an 8,192-token model length, GPU memory utilisation 0.5, and the default structured-output backend. The Windows client runs the original SchemaTax evaluation code using the offline dataset cache on K:. The port differs from the upstream example to avoid using the default local port. The launcher is at `downloads/serve-vllm.sh`.

## 3 December 2026

### GPU runtime and model files

The WSL environment runs Ubuntu 24.04.5 LTS, Linux `6.6.87.2-microsoft-standard-WSL2`, and Python 3.12.3. The pre-run check reported driver 610.88, 16,376 MiB of total VRAM, and 13,647 MiB free on the RTX 4080. The Linux environment had 5,846 MiB of available system memory and 2,048 MiB of swap. Installed the NUMA support packages in the dedicated distro to match the runtime requirements of the upstream wheel dependencies. [vLLM runtime Dockerfile](https://github.com/vllm-project/vllm/blob/v0.29.0/docker/Dockerfile)

Qwen3-4B is staged at revision `1cfa9a7208912126459214e8b04321603b3df60c`. The three model shards match the published SHA-256 hashes and are recorded in `records/qwen3-4b-model.json`. Each model’s tokenizer is taken from the same snapshot as its weights.

The Linux package resolver identified 200 packages, including vLLM 0.29.0, PyTorch 2.13.0 for CUDA 13.2, and XGrammar 0.2.9. Several large PyPI wheel transfers progressed slowly in the WSL installer. Staged the remaining resolved wheels on K: using resumable byte ranges for the larger transfers, with the size and SHA-256 from the PyPI release metadata checked before each file enters the wheelhouse. The offline install combined the 87 verified wheel files with the packages already in the uv cache. PyTorch reported CUDA available on the RTX 4080 after installation. The installed package freeze is in `records/linux-server-freeze.txt`. The staged file manifests are in `records/linux-wheelhouse-candidates.json` and `records/linux-wheelhouse-additional.json`.

Ran vLLM’s request validation on the eight constrained task-condition schemas with the local Qwen3-1.7B tokenizer. The default `auto` backend resolved to **XGrammar** for all eight. The schema export and validation results are in `records/published-request-schemas.json` and `records/structured-output-backends.json`.

The first engine startup failed before loading weights because vLLM Model Runner V2 requires Unified Virtual Addressing and pinned host memory is disabled by default on WSL2. Enabled `VLLM_WSL2_ENABLE_PIN_MEMORY=1` in the project’s WSL launcher on the supported 6.6 kernel. The launcher retains Model Runner V2, the exact vLLM version, BF16, and the default structured-output backend. The startup attempts are in `records/vllm-Qwen3-1.7B.log`. [vLLM 0.29.0 CUDA platform implementation](https://github.com/vllm-project/vllm/blob/v0.29.0/vllm/platforms/cuda.py)

The retry loaded the model and captured CUDA graphs. FlashInfer’s sampling warmup then failed because it could not find `nvcc`. The compiler from the initial resolver was version 13.5.37, which FlashInfer rejected when it saw the CUDA 13.2 headers. Installed a separate CUDA 13.2 toolkit from six verified NVIDIA wheels. The toolkit reports `nvcc` 13.2.78 and `CUDA_VERSION=13020`. It preserves the original vLLM environment and lives in the K: WSL virtual disk at `/opt/schematax/cuda132`. The launcher sets `CUDA_HOME`, exposes the environment's Ninja, and limits native compilation to two workers. Wheel versions and hashes are in `records/nvidia-cuda132-toolkit.json`. [vLLM runtime CUDA tools](https://github.com/vllm-project/vllm/blob/v0.29.0/docker/Dockerfile)

The toolkit uses the cuRAND headers from the server environment and the WSL driver library in `/usr/lib/wsl/lib` at link time. With those paths configured, the standalone FlashInfer sampling kernel compiled and loaded for the RTX 4080 (SM 8.9). The attempts and successful build are recorded in `records/flashinfer-cuda132-warmup.log`.

The installed server can be launched from PowerShell. Leave it running in its own terminal while the Windows evaluation client runs.

```powershell
wsl -d SchemaTax-Phase1 -- bash '/mnt/k/My Work/Json-Field-Order/phase1/downloads/serve-vllm.sh' Qwen3-1.7B 0.5
```

Check the served model before invoking the runner. The `id` should be `local` and `root` should end in `Qwen3-1.7B`.

```powershell
(Invoke-RestMethod 'http://127.0.0.1:8129/v1/models').data | Select-Object id, root
```

### Client run commands

Added `scripts/run_schematax_phase1.ps1` to invoke the pinned upstream runner. It checks the checkout revision, the dataset manifest and the server’s model identity, then enables offline dataset loading. It uses separate smoke and 300-item journals. The 300-item GSM8K and other-task stages use the same journal so they can form one model’s full result. Each stage writes an audit and the upstream summary to K:.

```powershell
pwsh -NoProfile -File scripts/run_schematax_phase1.ps1 -ModelLabel qwen3-1.7b -Stage Smoke
pwsh -NoProfile -File scripts/run_schematax_phase1.ps1 -ModelLabel qwen3-1.7b -Stage Gsm8k
pwsh -NoProfile -File scripts/run_schematax_phase1.ps1 -ModelLabel qwen3-1.7b -Stage OtherTasks
```

The smoke run is 180 requests. The 300-item GSM8K journal contains 1,800 requests, and adding AG News and CoNLL-2003 brings the model total to 4,200. The runner records its client output in `records/` and keeps journals under `SchemaTax/results/`.

Exercised the full client path against a local HTTP replay of the authors’ archived outputs in a separate scratch checkout under `wrapper-check/`. The endpoint checked the exact upstream prompts, ordered schemas, 1,024-token cap, temperature 0, and thinking disabled for all 180 requests. The client wrote and audited all 180 rows. Resuming the same test generated zero requests and left the journal’s hash unchanged. The client also rejected a request to run Qwen3-4B against an endpoint serving Qwen3-1.7B. The Windows wrapper locks each fresh journal while writing or auditing it and verifies that the tracked upstream files match the pinned commit.

### Fresh Qwen3-1.7B smoke run

At 10:30 local time, vLLM reported the BF16 checkpoint as `local` and served the GSM8K requests over localhost. The server reported FlashAttention 2 for attention, FlashInfer for sampling, and the default `auto` structured-output setting. vLLM’s schema validation identified XGrammar for the published requests. The client supplied temperature 0 and disabled thinking through the upstream request builder.

The smoke run covered 30 GSM8K problems across all six conditions. The audit verified **180 unique, paired rows**, zero truncations, and **zero ordering mismatches across 120 constrained responses**. Examined the raw journal and found, for example, that item 788 parsed correctly in both constrained orders and the reasoning-first answer scored 1 while the answer-first answer scored 0.

| Condition | Correct | Parsed | Truncated | Mean completion tokens |
|---|---:|---:|---:|---:|
| Free text | 25/30 | 30/30 | 0 | 238.3 |
| Prompted JSON | 14/30 | 17/30 | 0 | 235.2 |
| Constrained reasoning first | 23/30 | 30/30 | 0 | 121.1 |
| Constrained, schema hidden in prompt | 23/30 | 30/30 | 0 | 109.4 |
| Constrained answer first | 3/30 | 30/30 | 0 | 125.8 |
| Constrained answer only | 4/30 | 30/30 | 0 | 8.6 |

The smoke gap between the two constrained orders was 66.7 percentage points (paired 95% interval 50.0 to 83.3). The accuracy comparison uses the separate 300-item run. The smoke journal is `SchemaTax/results/local-qwen3-1.7b-smoke.jsonl` and its audit is `records/local-qwen3-1.7b-smoke-smoke-audit.json`. The 300-item GSM8K run began after the smoke audit passed.

### Fresh Qwen3-1.7B GSM8K reproduction

The 300-item run produced **1,800 unique rows**, with all item IDs matching the authors’ journal in each condition. The reasoning-first accuracy was **214/300 (71.3%)**, and the answer-first accuracy was **40/300 (13.3%)**. The fresh gap of **58.0 percentage points** (paired 95% interval **51.7 to 63.7**) was close to the archived gap of **57.7 points** (51.7 to 63.3). Every complete constrained response had the expected field order. Across all six conditions, fresh and archived accuracy differed by at most one percentage point.

| Condition | Fresh correct | Archived correct | Same score as archive | Fresh parsed | Fresh truncated | Fresh mean tokens |
|---|---:|---:|---:|---:|---:|---:|
| Free text | 246/300 | 248/300 | 286/300 | 300/300 | 0 | 264.7 |
| Prompted JSON | 114/300 | 111/300 | 265/300 | 149/300 | 0 | 228.1 |
| Constrained reasoning first | 214/300 | 213/300 | 289/300 | 300/300 | 0 | 121.2 |
| Constrained, schema hidden in prompt | 211/300 | 209/300 | 284/300 | 300/300 | 0 | 111.2 |
| Constrained answer first | 40/300 | 40/300 | 296/300 | 291/300 | 9 | 154.2 |
| Constrained answer only | 37/300 | 36/300 | 299/300 | 300/300 | 0 | 8.8 |

The nine answer-first truncations account for all order checks excluded by finish reason. The audit checked order in the other 1,191 constrained completions and found zero mismatches. The two published order conditions vary both the schema shown in the prompt and the schema enforced by the decoder. The comparison uses the same task inputs, prompts and scorers as the original study, with a separately recorded model revision and the RTX 4080 WSL2 runtime.

The journal is `SchemaTax/results/local-qwen3-1.7b-300.jsonl`. The GSM8K audit is `records/local-qwen3-1.7b-300-gsm8k-audit.json`. The runner appends AG News and CoNLL-2003 to the same journal and writes a separate three-task audit.

### Full Qwen3-1.7B matrix

The three-task journal contains **4,200 unique rows**. Every task-condition cell matches all 300 archived IDs. The largest fresh-versus-archived difference was 1.7 percentage points for prompted JSON on AG News. Its paired 95% interval is retained in the audit. Displayed values are percentages. GSM8K and AG News use accuracy. CoNLL uses the upstream mean of per-sentence entity F1.

| Condition | AG News fresh / archived | CoNLL-2003 fresh / archived |
|---|---:|---:|
| Free text | 51.3 / 50.7 | 32.4 / 32.1 |
| Prompted JSON | 39.3 / 41.0 | 0.0 / 0.0 |
| Constrained, schema shown | 81.3 / 82.0 | 43.1 / 43.0 |
| Constrained, schema hidden | 40.3 / 40.0 | 39.2 / 38.7 |

The full audit is `records/local-qwen3-1.7b-300-othertasks-audit.json`. The upstream summary is `records/local-qwen3-1.7b-300-summary.json`. The per-condition score agreement, parse counts, truncations and output token counts are in `records/qwen3-1.7b-fresh-comparison.md`.

After the full audit passed, stopped the Qwen3-1.7B server and started Qwen3-4B on the same endpoint. The GPU had 14,032 MiB free. Set vLLM's memory utilisation to 0.75 for the larger BF16 checkpoint, compared with 0.5 for the 1.7B checkpoint. The launch retains the same vLLM version, 8,192-token limit and backend selection. The model's startup and inference log is `records/vllm-Qwen3-4B.log`.

### Fresh Qwen3-4B smoke run

The server loaded the BF16 Qwen3-4B checkpoint and responded as `local`. The schema validation check found XGrammar for all eight published constrained task-condition combinations, with results saved at `records/structured-output-backends-qwen3-4b.json`. The smoke journal covered 30 matched GSM8K IDs per condition. Reasoning-first scored 28/30 and answer-first scored 10/30. Three answer-first responses hit the 1,024-token limit. All 117 complete constrained responses used the expected field order. The 300-item run began after the `records/local-qwen3-4b-smoke-smoke-audit.json` audit passed.

### Fresh Qwen3-4B GSM8K reproduction

The fresh 1,800-row GSM8K journal matched the archived item IDs in every condition. Reasoning-first scored **270/300 (90.0%)** and answer-first scored **73/300 (24.3%)**. The accuracy gap was **65.7 percentage points** (paired 95% interval **60.0 to 71.3**), matching the archived estimate and interval. Every condition was within 0.7 points of its archived accuracy.

| Condition | Fresh correct | Archived correct | Same score as archive | Fresh parsed | Fresh truncated | Fresh mean tokens |
|---|---:|---:|---:|---:|---:|---:|
| Free text | 275/300 | 277/300 | 296/300 | 300/300 | 0 | 267.2 |
| Prompted JSON | 273/300 | 273/300 | 294/300 | 298/300 | 0 | 137.8 |
| Constrained reasoning first | 270/300 | 269/300 | 297/300 | 300/300 | 0 | 135.0 |
| Constrained, schema hidden in prompt | 233/300 | 231/300 | 292/300 | 300/300 | 0 | 123.9 |
| Constrained answer first | 73/300 | 72/300 | 297/300 | 285/300 | 15 | 194.3 |
| Constrained answer only | 79/300 | 78/300 | 297/300 | 300/300 | 0 | 11.6 |

All 1,185 complete constrained responses used the expected order. The remaining 15 constrained responses all hit the answer-first token cap. The journal is `SchemaTax/results/local-qwen3-4b-300.jsonl` and the GSM8K audit is `records/local-qwen3-4b-300-gsm8k-audit.json`.

### Full Qwen3-4B matrix and handoff

The three-task Qwen3-4B journal has **4,200 unique rows**, with the same item IDs as the archive in all 14 cells. The largest difference from the archive was 0.7 points across the three tasks. As above, values are percentages and CoNLL uses mean per-sentence entity F1.

| Condition | AG News fresh / archived | CoNLL-2003 fresh / archived |
|---|---:|---:|
| Free text | 77.3 / 77.7 | 48.2 / 47.6 |
| Prompted JSON | 85.3 / 85.3 | 51.1 / 50.8 |
| Constrained, schema shown | 85.3 / 85.0 | 51.1 / 51.1 |
| Constrained, schema hidden | 82.7 / 82.3 | 61.5 / 62.0 |

The three-task audit is `records/local-qwen3-4b-300-othertasks-audit.json`. The comparison table and upstream summary are `records/qwen3-4b-fresh-comparison.md` and `records/local-qwen3-4b-300-summary.json`.

The final verification checked both 4,200-row journals and both 180-row smoke journals against their audit totals. The journal SHA-256 hashes, paths and row counts are in `records/fresh-journal-manifest.json`. The seven upstream tests passed after the GPU runs. Stopped the Qwen3-4B server after verification to release the GPU. For a new Qwen3-4B session, use the launch command above with `Qwen3-4B 0.75`.

### Qwen3-8B hardware requirement

The Qwen3-8B safetensors index reports 16,381,470,720 bytes (15.26 GiB) for the checkpoint tensors. At the successful Qwen3-1.7B server launch, the RTX 4080 had 14.69 GiB free out of 15.99 GiB total. An 8B run also needs device memory for activations, CUDA graphs and the key-value cache, so the published BF16 GPU setup requires a larger GPU. The archived 8B scores and re-scoring checks are available while fresh 8B inference remains pending. [Qwen3-8B checkpoint tensor index](https://huggingface.co/Qwen/Qwen3-8B/raw/main/model.safetensors.index.json)

## 30 December 2026: Phase 2 dataset preparation and NQ-Swap development pilot

### Storage and client environment

Phase 2 has its own storage root, `K:\My Work\Json-Field-Order\phase2`, so the Phase 1 environment and records stay unchanged. It holds `data/raw` (pinned downloads), `data/processed` (unified items and manifests), `outputs` (raw run records), `records` (server identity files, logs, timings, benchmarks, model hashes), `models` (Qwen3-0.6B and Qwen3-8B-FP8) and the client virtual environment `.venv` (Python 3.11.18). The client package versions are pinned in `requirements.txt`, and the full freeze is `records/windows-client-freeze.txt`. Install this repository into the environment with `pip install -e .`.

### Datasets

Downloaded each dataset at a pinned revision. The NQ-Swap and FaithEval files match the Hugging Face LFS SHA-256 values.

| Dataset | Source and revision | Rows | Question groups | Dev rows / groups | Test rows / groups | Ineligible |
|---|---|---:|---:|---:|---:|---:|
| NQ-Swap | `pminervini/NQ-Swap` `3801dbf0` | 4,746 | 1,667 | 952 / 333 | 3,794 / 1,334 | 19 |
| ConFiQA-QA | `byronBBL/Context-DPO` `557dadee` | 6,000 | 5,998 | 1,200 / 1,200 | 4,800 / 4,798 | 139 |
| ConFiQA-MR | same | 6,000 | 5,997 | 1,199 / 1,199 | 4,801 / 4,798 | 518 |
| ConFiQA-MC | same | 6,000 | 5,996 | 1,199 / 1,199 | 4,801 / 4,797 | 522 |
| FaithEval counterfactual | `Salesforce/FaithEval-counterfactual-v1.0` `e655f7c8` | 1,000 | 999 | 201 / 200 | 799 / 799 | 0 |

`scripts/prepare_datasets.py` builds the unified items and freezes the splits. It assigns 20% of question groups to development with seed 42, where a group is the case-folded question with whitespace collapsed. Development and test share no group. The split membership (item ID, group ID, split, ineligibility reason; no text) is committed in `data/splits/`, and a rerun reproduced those files byte for byte. The full items are written to `phase2/data/processed/` with a manifest giving revisions, file hashes and counts.

Decisions and data findings:

- **Ineligible items.** An item is ineligible when its passage answer and original answer overlap under either matching rule, because then the output cannot separate the two. This affects 3 NQ-Swap rows and 139, 518 and 522 ConFiQA rows. Most ConFiQA-MR and MC cases have a "counterfactual" answer identical to the original. The 16 exact duplicate rows in NQ-Swap are kept in the data but marked ineligible.
- **Flags only, no exclusion.** In 16 NQ-Swap rows and 108, 883 and 633 ConFiQA rows, the conflict passage still contains the original answer. The original answer appears in the question in 33 NQ-Swap rows and in 205, 355 and 326 ConFiQA rows. These are recorded as item flags and do not change eligibility.
- **NQ-Swap details.** The 1,667 questions have 2,146 distinct original passages, so the no-harm runs use one prompt per question and passage (418 on development), merging the original-answer aliases. Some answers contain left-to-right marks (U+200E), which normalisation removes.
- **FaithEval labels.** 19 items label their options 1–4 but give a letter key. In all 19, the letter's position matches the answer text (A→1, and so on), so the key is mapped by position and the item flagged `answer_key_remapped`. The options keep their own labels, as `prompts/PROMPTS.md` specifies, and the options block follows the question on the next line.
- **ConFiQA counts.** ConFiQA has 6,000 rows per subset, confirming the figure `HANDOFF.md` marked unverified.
- **Prompt lengths.** NQ-Swap prompts run up to 4,077 tokens because of table-heavy passages, and nine do not fit in 4,096 tokens with the 256-token output budget. The server therefore keeps Phase 1's 8,192-token limit. The longest ConFiQA prompt is 2,277 tokens and the longest FaithEval prompt 818.

### Experiment code

`src/jof/` holds the experiment code:

- `data.py`: loaders, splits, eligibility, and the original-passage and closed-book prompt units.
- `prompts.py`: the exact `PROMPTS.md` texts and the nine conditions.
- `parse.py` and `score.py`: parsing, normalisation, the two matching rules, labels and quote checks.
- `evaluate.py`: one raw output to parsed fields and labels.
- `run.py`: the resumable runner.
- `stats.py`: the paired question-cluster bootstrap, ±2-point equivalence tests and Holm adjustment.
- `analysis.py`: re-scoring and rates.

`tests/` has 36 unit tests, all passing. One of them checks every prompt string against `prompts/PROMPTS.md`.

The runner renders each prompt locally with the model's chat template (thinking off) and sends the text to the completions endpoint. C-AE and C-EA therefore receive byte-identical prompts and differ only in the decoder schema. Before each run it checks the served model, the vLLM version, and that the local rendering tokenises exactly like the server's own chat template for every condition. Temperature 0 is set explicitly, because the Qwen3 generation config defaults to temperature 0.6 with top-k and top-p sampling. Each record has the fields in `HANDOFF.md` §8, labels under both rules, and the batch settings. The analysis always re-scores from the raw output.

Matching follows SQuAD normalisation, extended to drop Unicode format characters, fold accents and treat Unicode punctuation and symbols as punctuation. Answers are compared with spaces removed, so NQ's tokenised gold answers ("women 's") match ordinary text ("women's"). The strict rule requires the whole answer to equal an alias. The lenient rule requires an alias to appear as a run of whole tokens.

### Server

`scripts/serve_vllm.sh` serves Phase 2 models from the `SchemaTax-Phase1` WSL distribution with the Phase 1 runtime: vLLM 0.29.0, XGrammar 0.2.9, PyTorch 2.13.0+cu132, BF16 and an 8,192-token context. It sets XGrammar explicitly as the structured-output backend and enables the development endpoint used to reset the prefix cache. It writes the package versions and server arguments to `phase2/records/server-<model>.json`, which the runner checks. Optional flags are `invariant` (`VLLM_BATCH_INVARIANT=1`) and `compact` (no free whitespace in constrained JSON).

```powershell
wsl -d SchemaTax-Phase1 -- bash /mnt/c/json-order-faithfulness/scripts/serve_vllm.sh Qwen3-4B 0.75
python -m jof.run --config configs/pilot.json --model qwen3-4b
```

Qwen3-0.6B (`c1899de2`) and Qwen3-8B-FP8 (`220b46e3`) were downloaded to `phase2/models`, and every file matches the Hugging Face size and SHA-256 (`records/qwen3-0.6b-model.json`, `records/qwen3-8b-fp8-model.json`). The 8B-FP8 checkpoint loads on the RTX 4080 with memory utilisation 0.8. vLLM reports that the GPU has no native FP8 compute for these block-quantised weights and uses weight-only FP8 (Marlin), which leaves 14,432 tokens of KV cache.

### Checks before the pilot

- **Smoke run.** A five-item smoke run (`outputs/smoke-qwen3-1.7b.jsonl`) exercised every condition and context type.
- **Throughput benchmark.** `scripts/benchmark_nq_swap.py` warmed both schemas, then ran C-AE and C-EA on the same 128 development items from a cold prefix cache in the order AE, EA, EA, AE. Every model had zero key-order mismatches. Results are in `records/benchmark-<model>.json`.
- **Run-to-run agreement.** At concurrency 64, repeating identical prompts gave identical raw text for 89–98% of outputs and identical labels for 97–100%. At concurrency 1, all 32 repeats were identical for every model. With `VLLM_BATCH_INVARIANT=1` (Qwen3-1.7B), 128 of 128 outputs were identical at concurrency 64. On full 952-item blocks this mode was 6–14% slower (C-AE 91,141 against 106,327 per hour, C-EA 106,588 against 113,836).
- **Whitespace.** Most constrained-JSON truncations for Qwen3-1.7B were the model emitting blank lines until it hit the token cap: 14–21 of 23–30 per constrained condition. Instruction-only JSON never did this. vLLM 0.29.0 ignores `disable_any_whitespace` in a request, because the XGrammar backend reads it only from the server configuration, so that run (`outputs/nqswap-dev-request-whitespace-option-ignored-qwen3-1.7b.jsonl`) matched the default output exactly. With the server-level `compact` flag, the runaways disappeared and C-AE truncations fell from 25 to 6, but throughput halved (45,721 per hour), 6–8% of labels changed, and C-EA's verbatim-quote rate fell from 27.3% to 17.5%. The pilot keeps the default.

### Pilot runs

`configs/pilot.json` (config hash `c0118216…`) ran Qwen3-1.7B and Qwen3-4B. `configs/pilot-extra-models.json` ran Qwen3-0.6B and Qwen3-8B-FP8 with identical settings; only the model entries differ. Each model ran 333 closed-book prompts, then 952 conflict passages and 418 original passages under each of the nine conditions, all at concurrency 64 in default batching mode. The runs took 4.3, 6.8, 13.5 and 23.5 minutes (175,000, 112,000, 56,000 and 32,000 generations per hour). Records are in `phase2/outputs/nqswap-dev-pilot-<model>.jsonl` and block timings in `phase2/records/`.

### Parser refinements on development outputs

Reading the development outputs led to three parser changes. All three are covered by tests and need sign-off before freezing.

1. **Unlabelled answer line.** Qwen3-1.7B wrote its T-AE answer without the `Answer:` label in 476 of 477 failures, and Qwen3-0.6B often put both labels on one line. The parser now takes the first unlabelled line as the answer (flagged `answer_label_missing`) and starts a new line at any mid-line label. T-AE parse failures fell from 51% to 1% for Qwen3-1.7B and from 96% to 27% for Qwen3-0.6B. Most of 0.6B's remaining failures are outputs with only an `Evidence:` line.
2. **Copied placeholder.** An answer that only repeats `<short answer>` is a parse failure ("placeholder copied"), not a wrong answer. Qwen3-4B did this in 114 of 952 T-AE conflict outputs. Both labels count as zero for CF.
3. **No change for unescaped quotes.** Instruction-only JSON that quotes HTML attributes without escaping (`colspan="2"`) stays a parse failure. This is a real format failure that constrained decoding prevents.

### Hand check of the matcher

`scripts/analyze_pilot.py` draws a frozen, stratified sample of 200 development outputs from all four models. It has 160 conflict outputs, 70 of them drawn from outputs where the two rules disagreed, and 40 closed-book answers. Later runs keep the sample and refresh its labels. Claude labelled every row as a first pass (`results/pilot/handcheck_review.csv`), and the students checked the file and accepted the labels on 31 December. Against that review, the lenient rule agreed on 97.0% (194/200) and the strict rule on 62.0%. Strict fails on any answer written as a sentence. The six lenient misses are a surname alone ("Foster"), a digit for a number word ("4 seas"), alias tokens echoed from the question (two cases), a garbled answer naming both people, and an answer with no location. The sample over-represents rule disagreements, so these are not population rates. If the students change any label later, rerun `python scripts/score_handcheck.py results/pilot/handcheck_review.csv`.

### Pilot results (development only)

Full tables are in `results/pilot/`, and the summary with the decisions is `results/pilot/README.md`. The main numbers under the lenient rule:

| Model | Known groups (of 333) | C-EA − C-AE, CF on known items | All eligible items | Projected test 95% half-width |
|---|---:|---:|---:|---:|
| Qwen3-0.6B | 23 | −3.4 (−20.6 to 10.0) | +2.8 (−0.4 to 6.0) | ±7.7 |
| Qwen3-1.7B | 53 | +1.4 (−5.0 to 8.3) | +2.6 (−0.1 to 5.4) | ±3.3 |
| Qwen3-4B | 70 | +10.1 (−1.0 to 20.8) | +5.8 (2.7 to 8.9) | ±5.5 |
| Qwen3-8B-FP8 | 110 | +4.9 (0.3 to 9.7) | +2.7 (0.3 to 5.3) | ±2.3 |

- **Constrained key order.** All 21,628 complete constrained outputs used the schema's order, and 292 (1.3%) were truncated.
- **Plain baseline.** B0 had a lower CF than C-AE on known items for every model (by 5.1, 13.9, 14.4 and 5.2 points) and the highest or joint-highest memory rate. This is the opposite of prediction P1.
- **No harm.** On original passages, C-EA accuracy was within +1.0 to +3.6 points of B0, and every interval included zero.
- **Quotes.** C-EA quotes were verbatim for 14%, 27%, 70% and 73% of parsed outputs across the four model sizes.
- **Budget.** Projected from the pilot throughput, the full test matrix is about 10.7 GPU hours for the four Qwen models: NQ-Swap test with all nine conditions, original passages and the closed-book probe; ConFiQA and FaithEval with the seven main conditions and the closed-book probe (`results/pilot/budget.csv`). ConFiQA and FaithEval prompts are longer than NQ-Swap's median, so their share is a lower bound.

### Decisions needed before the test runs

1. **Primary matching rule.** I recommend the lenient rule, after the students confirm the hand check.
2. **Precision.** The known sets give projected test intervals of ±2.3 to ±7.7 points. Practical equivalence at ±2 is therefore unlikely to be supportable on NQ-Swap alone. Keep the preregistered contrast and report the interval for each model. Decide with the supervisor whether ConFiQA joins the preregistered analysis. This does not change the topic (`HANDOFF.md` §10).
3. **Reproducibility.** I recommend running the test split with `serve_vllm.sh <model> <memory> 8129 invariant` and recording it.
4. **Whitespace.** I recommend keeping XGrammar's default and reporting the runaway truncations.
5. **T-AE format failures.** I recommend keeping the prompt and reporting the failures. The other option is to reword the T and J templates on development data before freezing.
6. **Gemma-3-4B or Llama-3.1-8B.** These still need Hugging Face access.

After these decisions, freeze `configs/frozen.json` (the model list, conditions, rule, server mode and split manifests) and store its hash with every test record, as `HANDOFF.md` step 8 describes.

## 31 December 2026: supervisor decisions

The students reported the supervisor's decisions:

- **Approval.** The proposal is approved. The supervisor gave no detailed instructions for the experiments.
- **Base paper.** Structure Tax (Kumar et al., 2026) remains the base paper, and the thesis is framed and cited on it. The SchemaTax code (Ashter, 2026) is only a tool for the Phase 1 pipeline check, and it is acknowledged in one line where that check is described. Its Phase 1 numbers are not presented as a Structure Tax reproduction. The supervisor also asked for a comparison of the two papers.
- **Datasets.** Any further datasets the experiment needs may be used. ConFiQA and FaithEval can therefore join the main analysis to increase the number of known questions, which addresses the precision limit found in the pilot. The exact preregistered design is fixed at the freeze.
- **Parser fixes.** The students accepted the three development-data parser changes of 30 December: the unlabelled answer line, mid-line labels, and copied placeholders. They affect only how outputs are parsed, not the prompts.

Updated `PROPOSAL.md` (status and base-paper note), `README.md`, `HANDOFF.md` (sections 3, 10 and 11), `Base Paper/README.md`, `docs/IMPLEMENTATION_PLAN.md` and `results/pilot/README.md`. Progress Report 07 is already with the supervisor and is unchanged.

The students also accepted the technical recommendations: the lenient matching rule, batch-invariant serving for the test runs, XGrammar's default whitespace, and the T-AE prompt unchanged.

The students checked `results/pilot/handcheck_review.csv` and accepted the labels for now, so the lenient rule is the primary rule (97.0% agreement against the 95% required by assumption A5). With this, Phase 2 (`HANDOFF.md` §6, steps 2–7 and the decision point) is complete.

Still open:
- a working load of Gemma-3-4B (access is granted; see below), needed for the non-Qwen model and for the Structure Tax GSM8K comparison (`HANDOFF.md` §6, step 1).

### Gated models and the Structure Tax GSM8K setup (31 December, evening)

- **Access.** The students' Hugging Face token (user `redwan980`, fine-grained, saved by `hf auth login` under `C:\Users\User\.cache\huggingface`) reaches both `google/gemma-3-4b-it` and `meta-llama/Llama-3.1-8B-Instruct`.
- **Gemma-3-4B** (`093f9f38`) is downloaded to `phase2/models/gemma-3-4b-it`. All 15 files match the published sizes and SHA-256 (`records/gemma-3-4b-it-model.json`, written by the new `scripts/verify_model_files.py`).
- **Llama-3.1-8B-Instruct** (`0e9e39f2`, without the `original/` folder) stopped part-way: the downloader crashed at 20:20 with only a few hundred MB of the weights written. The download resumes with the same `hf download` command.
- **Structure Tax GSM8K code.** `src/jof/structure_tax.py` and `scripts/reproduce_structure_tax.py`, with `configs/structure-tax-gsm8k.json`, run the paper's Table 1 comparison on all 1,319 GSM8K test problems (`openai/gsm8k` `740312ad`, SHA-256 checked). The formats are free form, JSON answer-first and JSON reasoning-first by prompting, plus constrained versions of the two JSON formats, in one greedy run. A test checks that the prompts match `prompts/PROMPTS.md` §1, which copies the paper's Appendix A.1. The paper states 1,319 test problems, temperature 0 and the mean of five runs, but gives no token limit. Its Gemma3-4B GSM8K values are all exact multiples of 1/255 (for example 201/255 = 78.82%), which does not fit 1,319 problems; note this when comparing.
- **Launcher.** `scripts/serve_vllm.sh` gained the flags `fp8` (vLLM online FP8, which quantises one layer at a time while loading, for Llama-3.1-8B) and `textonly` (`--language-model-only`, no image inputs, for Gemma). `configs/pilot-non-qwen.json` adds both models to the development pilot.
- **Gemma would not load.** Four attempts (batch-invariant, default, and text-only modes) all failed at the start of weight loading. GPU memory rose to 14.7–15.5 GB of 16.4 GB before any weights were read, the WSL virtual machine crashed, and on the last attempt the NVIDIA driver reset and Windows ran short of memory. The likely cause is host memory. Windows reports 15.7 GB of RAM, because one of the two 16 GB sticks is away on a warranty claim, with about 4.6 GB free, and on Windows a GPU that runs out of its own memory borrows system RAM. The Qwen models loaded with about 5.3 GB free. **Next:** restart the PC, close large programs (Android Studio, Discord, spare browser tabs), then load Gemma alone with nothing else running.

## 2 January 2027: Phase 3 starts with a ConFiQA and FaithEval development check

### Why a development check before the freeze

ConFiQA and FaithEval joined the main analysis on 31 December, but the pipeline had never produced an output for either. FaithEval's multiple-choice parsing and its memory answer (the model's own closed-book option, `PROPOSAL.md` §8.5) had never been checked on real outputs. Parser fixes are allowed on development data but not after the test runs. So the seven main conditions and the closed-book probe ran on the development splits of ConFiQA-QA, MR, MC and FaithEval, with the four Qwen models (`configs/dev-confiqa-faitheval.json`: same settings as the pilot, default batching). That is 30,392 generations per model. Results: `results/dev-check/`.

### Code changes

- **Runner** (`src/jof/run.py`): one config can list several datasets, each with its own context types and conditions (`--dataset` picks one). A config can fix the server mode and software versions (checked against the launcher's identity file), the processed data (SHA-256 and revision, checked before the run) and require committed code. Every record now stores `code_commit`. A lock file beside each output file stops a second run from writing the same records.
- **FaithEval memory answers** (`src/jof/analysis.py`, `evaluate.py`): each model's valid closed-book option is the item's memory answer, and the item is known when that option differs from the passage's option. Answers that choose that option are labelled memory. Quote support for an option uses the option's text.
- **Stratified pooled bootstrap** (`src/jof/stats.py`): when datasets are pooled, question groups are resampled within each dataset. Without strata, the draws are bit-identical to before.
- **General analysis** (`scripts/analyze_runs.py`): per model and dataset and pooled across datasets, with projections, parse failures by cause and a hand-check sample. On the NQ-Swap pilot it reproduces all 144 rate rows, 160 contrasts and 72 original-passage rows of `results/pilot/` exactly.
- **Budget** (`scripts/estimate_budget.py --dev-check`) uses each dataset's measured rate. **Benchmark** (`--suffix`) keeps invariant-mode runs apart from default-mode records.
- Tests: 36 → 53, all passing.

### Parser refinements on development outputs (need sign-off)

All four were found on FaithEval. Under the lenient rule they change no NQ-Swap pilot number. Rule 3 changes two strict-rule cells (Qwen3-1.7B T-AE and Qwen3-8B-FP8 T-EA, all eligible items), and rule 1 adds one parsed Qwen3-1.7B closed-book answer. `results/pilot/` was regenerated with the current parser.

1. **A truncated plain answer keeps a complete answer line.** Small models answer a multiple-choice question on the first line, then explain until the 32-token cap. Qwen3-0.6B's FaithEval B0 had 75 truncations, 69 of them with a complete first line.
2. **An option label after a lead-in counts** ("The correct answer is A.", "Option: A", "<option B>"). After a lead-in, only a capital letter or digit counts.
3. **A placeholder copied in front of a real answer is dropped** ("<option letter>D"). Qwen3-1.7B wrote 168 of its 201 FaithEval T-AE answers this way, and its T-AE parse failures fell from 83.6% to 0.0%.
4. **Option text is a fallback** when no label leads the answer, if exactly one option's full text appears in it. On answers that do start with a label, the text rule agreed with that label in 1,227 of 1,242 cases.

With these, Qwen3-0.6B's FaithEval B0 parse failures fell from 44.8% to 3.0%. Two format failures are kept as they are. Qwen3-4B copies the whole T-AE template in 29–35% of ConFiQA-MR and MC outputs, the T-AE issue that the students decided on 31 December to report. Qwen3-1.7B reasons past the 32-token cap in 12% of its FaithEval B0 answers and 15% of its FaithEval closed-book answers.

### Hand check and a proposed eligibility rule

`scripts/analyze_runs.py --handcheck` drew a frozen sample of 100 development outputs: 50 ConFiQA conflict outputs where the rules disagree, 30 where they agree, 10 ConFiQA closed-book answers and 10 FaithEval outputs. Claude labelled every row as a first pass (`results/dev-check/handcheck_review.csv`, with notes). Lenient agreement was **92.0%** (strict 53.0%), below the 95% that assumption A5 requires.

Seven of the eight misses are items whose original answer appears in the question. An example is "What country is Panama?" with the original answer Panama: an answer that repeats the question is matched as a memory answer. These items already carry the `memory_answer_in_question` flag, set before any output was seen. They are 1–6% of eligible items but 3–33% of the known items (33% for Qwen3-0.6B on ConFiQA-MC), because a model can "know" them from the question alone. Without them, lenient agreement is **98.9%** (87 of 88) on this sample and 98.5% (192 of 195) on the NQ-Swap pilot sample. The remaining ConFiQA miss is "Perth, D.C.".

**Recommendation:** make these items ineligible for the conflict comparison. This reverses the 30 December choice to keep them as flags only. It affects 23 NQ-Swap, 168 ConFiQA-QA, 253 ConFiQA-MR and 266 ConFiQA-MC test rows. `results/dev-check/excluding-question-echo/` has every table under this rule.

Excel had converted 12 display cells in 9 rows of `results/pilot/handcheck_review.csv`, for example "1-Jul-57" for "July 1 , 1957". They were restored from the script-written sample. No review label changed, and agreement stays at 97.0%. To avoid this, open review files in a text editor or import them into a spreadsheet as text.

### Results (development only)

- **Key order.** All 30,262 complete constrained outputs wrote the schema's order, and 130 (0.4%) were truncated.
- **Known items** (lenient rule): per model, 192–429 for ConFiQA-QA, 149–273 for MR, 129–254 for MC and 158–188 for FaithEval. The ConFiQA counts rise with model size.
- **Precision.** Projected test 95% half-widths for C-EA minus C-AE on known items: ±2.3 to ±7.7 points on NQ-Swap, and ±1.0 to ±1.4 pooled over the five datasets (±1.0 to ±1.5 with the proposed exclusion). Only the pooled analysis can support equivalence at ±2 points for every model.
- **Pattern.** Pooled over the five datasets, the development estimates of C-EA minus C-AE were +3.3, +7.9, +11.0 and +4.6 points for the four model sizes. These are development numbers for planning, not results.
- **Budget.** At default batching, the full test matrix needs 0.72, 1.12, 2.23 and 3.79 GPU hours for the four models (7.9 in total, `results/dev-check/budget.csv`). MR and MC run at about half the speed of QA because their passages are longer. With batch-invariant serving, the expected total is about 9.5–10 hours.
- **Batch-invariant mode** gave 128 of 128 identical repeated outputs at concurrency 64 for Qwen3-0.6B (116 and 114 of 128 in default mode) and Qwen3-4B (116 and 122). On the 128-item benchmark it cost Qwen3-0.6B about 4% of its speed and Qwen3-4B 27% (42,293 against 58,007 per hour), more than the 6–14% measured for Qwen3-1.7B on 30 December (`records/benchmark-<model>-invariant-mode.json`). Qwen3-8B-FP8 is checked after the RAM upgrade.

### Operational notes

- A background chain that had been stopped left a child process running, which later started a second Qwen3-1.7B client on the same output files. Both were stopped, the two affected 1.7B output files were deleted, and 1.7B was rerun cleanly. The runner's new lock file prevents this.
- Loading Qwen3-8B-FP8 drove free RAM down to 0.3 GB. The students will add the second 16 GB of RAM before the remaining heavy loads: the Qwen3-8B-FP8 invariant-mode check, Gemma-3-4B, Llama-3.1-8B and the test runs.

### Decisions needed before the freeze

1. Accept the four parser refinements (recommended).
2. Make items whose original answer appears in the question ineligible (recommended).
3. Check the first-pass labels in `results/dev-check/handcheck_review.csv`.
4. Keep NQ-Swap as the primary analysis and add the pooled five-dataset contrast as the key secondary analysis, with its own Holm family (recommended; `docs/PREREGISTRATION.md` §3–4).

After these, remove the `status` line from `configs/frozen.json` and commit it. Then run the test split with `serve_vllm.sh <model> <memory> 8129 invariant` and `python -m jof.run --config configs/frozen.json --model <model>`.

### Evening: RAM upgrade, 8B invariant check, Llama download

- **RAM.** The students installed two 8 GB SK Hynix sticks beside the 16 GB G.Skill Trident Z (31.7 GB visible, 16 GB per channel). All three run at 3200 MT/s, but one SK Hynix stick (`HMA81GU6JJR8N-VK`) is rated DDR4-2666. A 12-pass pattern test over 14 GB from Windows found no errors. Recommended: set the memory to DDR4-2666 in the BIOS, which costs the GPU-bound runs essentially nothing. WSL now gets 15.9 GB, and free RAM stayed at 7.7 GB or more while Qwen3-8B-FP8 loaded (0.3 GB before the upgrade).
- **Crash history.** The November blue screens (0x50, 0x7E, 0x1A, 0x3B, 0xA) and the 21 November Windows Memory Diagnostic errors match the faulty stick that was removed. The three resets without a blue screen on 31 December and 1 January match the runs that exhausted the 16 GB. The 15 "fatal hardware error" events are boot error records from the firmware that name no component. None has appeared since the upgrade.
- **Qwen3-8B-FP8 in batch-invariant mode did not start:** "Available KV cache memory: −0.53 GiB" at memory utilisation 0.8, against 2.0–3.0 GiB in default mode. Invariant mode selects the Humming FP8 kernel instead of Marlin, which needs about 3.5 GiB more GPU memory, and Windows applications (DaVinci Resolve) held 3.5 GB of the GPU. To retry once the GPU is free: memory utilisation 0.9, possibly with a smaller `--max-num-batched-tokens`.
- **Llama-3.1-8B-Instruct** (`0e9e39f2`, without `original/`) is downloaded. The Xet downloader stalled again after about 2 GB, and a restart with `HF_HUB_DISABLE_XET=1` finished at about 18 MB/s. All 14 files match the published sizes and the four weight files the published SHA-256 (`records/llama-3.1-8b-instruct-model.json`).
