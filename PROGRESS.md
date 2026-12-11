# SchemaTax reproduction progress

The RTX 4080 reproduced the full Qwen3-1.7B and Qwen3-4B matrices with **8,400 fresh benchmark requests** across GSM8K, AG News, and CoNLL-2003, plus 360 smoke requests. All benchmark cells matched the authors’ 300 item IDs, and their scores differed from the archives by at most 1.7 percentage points. Neither model had a key-order mismatch among complete constrained GSM8K responses. Fresh Qwen3-8B BF16 inference is pending a GPU with more VRAM.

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
