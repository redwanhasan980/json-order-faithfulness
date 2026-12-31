# Feasibility audit against the thesis constraints (round 3, 2 November 2026)

The brief's constraints are: one RTX 4080 PC, about three months, a first thesis, no paid or expensive proprietary
APIs, and no large data collection or annotation. Earlier rounds assumed the GPU but listed system RAM as
unknown. Round 3 measured the machine and re-checked every design against it. Where a design did not fit, it was
changed in `hypotheses.md` and `plans_top3.md`.

## Measured hardware

| Component | Measured value | Consequence for the designs |
|---|---|---|
| GPU | NVIDIA GeForce RTX 4080, 16,376 MiB VRAM (driver 610.88) | 7-9B models at 4-bit with KV cache. A 14B model at 4-bit (≈9-10 GB) only with short contexts. No 16-bit 7B (≈15 GB of weights) |
| System RAM | 31.7 GB | A flat float32 index of 21M × 768 vectors (≈64 GB) or float16 (≈32 GB) is impossible. IVF-SQ8 (≈16 GB) leaves no headroom. **IVF-PQ (≈2-3 GB) is the default** |
| CPU | Intel Core i7-12700 (12 cores, 20 threads) | FAISS training and search and Lucene BM25 run comfortably on the CPU |
| Free disk | C: 138 GB, E: 114 GB, F: 104 GB, H: 123 GB, D: 34 GB | Put corpora, embeddings and model caches on E:, F: or H:, not on the system drive |
| Operating systems | Windows 11 Pro; **the user reports a dual-boot Linux installation**. Under Windows, WSL 2 is enabled with only the `docker-desktop` distribution | **Run all experiments in the Linux boot.** vLLM, Pyserini (Java), FAISS, bitsandbytes and Unsloth are natively supported there, and all 32 GB of RAM is available. Check the free space of the Linux partition in week 1. If it is small, mount an NTFS data drive (kernel `ntfs3` driver) for the corpus and model cache, or better, create an ext4 data partition. WSL 2 or Docker under Windows is only a fallback (WSL 2 gets 50% of RAM by default) |

## Storage and memory budget for the shared Wikipedia set-up

Used by Plan A and by the H05, H07 and H11 alternates.

| Item | Approximate size | How it is held |
|---|---|---|
| DPR Wikipedia passages (`psgs_w100.tsv`, 21M × 100 words) | ≈13 GB of text (check after download) | On disk, looked up by id through SQLite or Pyserini's stored documents. Never as a Python list (>30 GB RAM) |
| E5-base-v2 passage embeddings | 21M × 768 × 2 bytes ≈ 32 GB | Memory-mapped float16 file. Can be deleted after indexing if exact re-scoring is not used |
| FAISS IVF-PQ index (e.g., IVF16384-65536 with PQ64-96) | ≈2-3 GB | In RAM. Optionally re-score the top 100 with exact inner products from the memory-mapped embeddings. Verify recall@5/20 against exact search on a 1M-passage sample |
| BM25 | Prebuilt Pyserini Lucene index for DPR Wikipedia (`wikipedia-dpr-100w`, several GB) | Memory-mapped by Lucene; needs a recent JDK (run in the Linux boot). Do **not** use `rank-bm25` (the repo's current dependency), which keeps the tokenised corpus in RAM |
| Partial corpora for H02 (500K random subset; P22-like ~1,000-character chunks of a partial dump) | ≈1-5 GB including flat indexes | In RAM (small) |
| Model weights (4-bit) | ≈5-6 GB per 7-9B model, ≈9-10 GB for 14B, 1-2 GB for 1.5-3B, ≤2.3 GB per reranker or embedder | Hugging Face cache on a data drive; Plan A needs about 8-9 models (≈50 GB) |
| Run records (`records.jsonl`), figures | <5 GB | Repository `runs/` (git-ignored) |

Total for Plan A is about 85-120 GB, depending on whether the float16 embeddings are kept. It fits on one or two
data drives (Windows drives E:, F: and H: each have ≥104 GB free; the Linux partition's free space has not been
measured). No external storage is needed. Downloading prebuilt flat E5 indexes (≈64 GB, as used by the
Search-R1 and FlashRAG servers) is unnecessary: local encoding takes about 2-3 GPU-hours and avoids the RAM
problem.

## Throughput assumptions behind the GPU-hour estimates

These are order-of-magnitude figures to be measured in the week-1 pilot:
- **vLLM, 7-8B at 4-bit:** prompt processing ≈5-8k tokens/s; batched generation ≈1-3k tokens/s in aggregate.
- **Repository's HF-transformers backend** (per-question generation, bitsandbytes 4-bit): several times slower than vLLM. That is acceptable for short-answer QA (H01-H04, H14) but not for H11's long contexts.
- **E5-base encoding:** ≈2-4k passages/s, so the 21M passages take ≈2-3 hours.
- **bge-reranker-v2-m3:** ≈300-600 query-passage pairs/s, so 500k pairs take ≈15-30 minutes.
- **KV cache per token:**
  - Llama-3.1-8B: 2 × 32 layers × 8 KV heads × 128 dims × 2 bytes = 128 KiB, so ≈2 GiB at 16k tokens and ≈4 GiB at 32k.
  - Qwen2.5-7B: 56 KiB, so ≈1.8 GiB at 32k.

## What the existing repository can and cannot do

| Component | Current state (checked in `src/`) | What the plans need |
|---|---|---|
| `src/signals/uncertainty.py`, `src/gate/score.py`, `src/eval/*` | TARG signals, ECDF thresholds, bootstrap, EM/F1/normalisation | Reusable as is |
| AdaRAGUE (E01's code, MIT; external) | E01's uncertainty estimators, end-to-end systems, Elasticsearch BM25 retriever and 500-question subsets | Reused for Plan A's reproduction phase; its retriever is swapped for the ladder levels (its README allows custom retrievers) |
| `src/generate/backends.py` (`HFLM`) | Per-question HF generation with `output_scores` | Keep it for the no-context draft: full-vocabulary entropy and margin need full logits, and vLLM returns only the top-k log-probabilities. Add a batched vLLM backend for answers, using the same quantised checkpoint so that the gate and the answers come from the same model |
| `src/retrieval/dense.py` | FAISS `IndexFlatIP` built from an in-memory passage list | Fine for the 500K subset. For 21M passages, replace it with IVF-PQ plus a disk-backed passage store |
| `requirements.txt` | `rank-bm25`, `faiss-cpu`, `transformers`, `bitsandbytes` | Add Pyserini (or `bm25s`), vLLM (in the Linux boot), `statsmodels`; for H15 also PEFT or Unsloth |

The plans therefore reuse the repository's *analysis* code. The retrieval and generation layers need about
one to two weeks of new engineering, which is now scheduled explicitly in Plan A (weeks 1-2).

## Per-hypothesis feasibility after the audit

| ID | Peak VRAM | Peak RAM | GPU-h (revised) | Problem found → change made | Verdict |
|---|---|---|---|---|---|
| H01 | ≤12 GB | ≤8 GB (+8 GB if Elasticsearch is used for BM25) | 18-30 | Re-anchored on E01: AdaRAGUE code and question subsets reused. Oracle must be annotated evidence (the E21 withdrawal shows why) → oracle levels on the five E01 datasets that have it (SQuAD, NQ, HotpotQA, 2Wiki, MuSiQue). Full-vocabulary signals from the HF draft. 21M index as IVF-PQ. DRAGIN restricted to 500-question subsets | Feasible |
| H02 | ≤12 GB | ≤8 GB | 6-12 | P22's "large subset" and ~1,000-character chunks must be reconstructed (assumptions documented); the 500K subset is trivial | Feasible |
| H03 | ≤8 GB | low | 4-8 | Base models lack official 4-bit checkpoints → bitsandbytes NF4 for both base and instruct (same quantisation); fixed few-shot prompts | Feasible |
| H04 | — | — | ≈0 | Reuses H01 records | Feasible |
| H05 | ≤10 GB | ≤10 GB | 15-25 | Search-R1's retrieval server loads a ≈64 GB flat index → serve the agents from the IVF-PQ (or BM25) index and re-check Search-R1's reported EM on two datasets | Feasible after change |
| H06 | ≤12 GB | low | 15-25 | LongMemEval-S fact extraction (500 histories of ≈115k tokens) was missing from the estimate → extract only for the replication contrast, deduplicate repeated sessions (≈3-6 GPU-h). LoCoMo gold answers may contain errors → the judge-validation sample also checks the gold answer | Feasible after change |
| H07 | ≤10 GB | ≤10 GB | 20-30 | Same Search-R1 index issue; HiPRAG checkpoint availability to be verified | Feasible after change |
| H08 | ≤10 GB | ≤10 GB | 10-15 | — | Feasible |
| H09 | ≤12 GB | ≤16 GB | 10-40 | Local OpenIE for HippoRAG 2 is the bottleneck; pooled corpora only | Feasible, slow |
| H11 | ≤14 GB | ≤8 GB | 20-35 | The original grid (3 rerankers × 2 strategies × budgets up to 32k tokens × 4 datasets) needs ≈60-100 GPU-h → trimmed: 2 rerankers, ≤100 passages, 3 datasets; MiniLM, DRAG and a ≈28k-token point on a 300-question subset. Requires vLLM (native in the Linux boot) | Feasible after change |
| H12 | ≤8 GB | low | 5-10 | Manual constraint-count annotation of HotpotQA removed → counts come from QUEST's set-operation templates and from the synthetic set | Feasible after change |
| H13 | ≤8 GB | low | 3-5 | Q-RAG checkpoints verified on Hugging Face | Feasible |
| H14 | ≤8 GB | low | 6-10 | Llama-3.1 and Gemma-2 require accepting free licences on Hugging Face | Feasible |
| H15 | 10-14 GB | ≤16 GB | 6-12 | Two QLoRA runs (robust plus format-only control) in the Linux boot. RetRobust needed only 1,000 examples → start with 2-5k | Feasible after change |

## Other constraints

- **No paid APIs.** Every generator, judge and fact extractor is a local open model. No plan calls an API; P26's
  GPT-4o-mini readers are not reused.
- **No large data collection or annotation.** Only small human validation samples remain: 300 items for the
  Plan A judge check and 200 for Plan B, each a few hours of work. The manual annotation step in H12 was removed.
- **About three months, first thesis.** Every plan reaches a minimum viable experiment by week 3-4 and its minimum
  thesis results by week 8-9. That leaves weeks 10-13 for statistics and writing.
- **Licences.** All datasets are public. Llama 3.1 and Gemma 2 are gated on Hugging Face but free.
