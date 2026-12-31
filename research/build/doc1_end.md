# Final recommendations

## Decision guide

| If you most value… | Choose | Why |
|---|---|---|
| A well-known base paper with public code, lowest risk, reuse of existing code | **Option A** (extends E01: reproduction → H01 ladder → H14 models; H03, H04 analyses; H02, H15 optional) | E01 (ACL 2025) releases its methods, retriever and question subsets; `bn-selective-rag` already implements TARG-style gates, ECDF calibration, bootstrap and EM/F1; the reproduction is a usable first result |
| A currently active topic (agent memory) | **Option B** (H06) | Extends LongMemEval's reader effect to ≤3B readers; small benchmarks; conflicting published evidence (E10 vs P26) |
| Smallest compute, no annotation, theory-driven | **Option C** (H12) | Links LIMIT's single-vector theory (P19) to end-to-end RAG accuracy; 5-10 GPU-hours; all indexes fit in RAM |

**Recommended choice: Option A.** It fits the supervisor's request for a falsifiable, general RAG hypothesis,
and it now has a solid base paper: E01, an ACL 2025 benchmark with 51 citing papers and public code.
- It extends E01 along the two axes E01 did not vary: retrieval quality (H01) and the model (H14, E01's stated
  limitation).
- It adjudicates between two published accounts of what stronger retrieval does to retrieval harm.
- TARG's retriever-agnostic claim is tested along the way.
- It runs on one GPU, in your Linux boot, once the retrieval and generation layers are scaled (weeks 1-2).
- Its first milestone, a reproduction of E01 at BM25, is reached by week 4.

## Why the base paper changed from TARG to E01

TARG (P22) remains in the thesis as one family of gates, but it is a weak foundation:
- its own numbers are doubtful (gains at near-zero retrieval rates; "retrieval hurts" contradicted by FlashRAG and
  Self-RAG; partial corpus; about 500 questions per dataset);
- it released no code;
- four papers cite it.

E01 asks the same family of questions with 35 methods, has public code and data, and is widely cited (51
citing papers). None of those papers extends it along the retrieval-quality axis (see the research log,
"Base-paper check"). The change raised Option A's accessibility score from 4 to 5 and its weighted score from
3.75 to 3.95. It no longer ties with Option B.

## What changed after the second novelty audit

- **H10 dropped** — already covered by an unbiased GraphRAG evaluation study (E45).
- **Two hypotheses added** — H14 (cross-model agreement on retrieval benefit) and H15 (reader robustness
  fine-tuning × gating), both checked against the closest work.
- **Two candidates rejected** — time-sensitive gating failure (E46) and popularity + uncertainty (E05) were
  already covered.
- H02 was broadened and H05's overlap raised on the basis of E21. The third audit superseded both changes; see
  below.

## What changed after the third audit (novelty and feasibility)

- **E21's central claims were withdrawn by its author** (August 2026; answer-string "oracle" passages did not
  support the questions). H02 is narrowed back to a replication of TARG, and H01 replaces E21's account with the
  hard-distractor account. H01's oracle levels now use annotated evidence only.
- **H02's favourable outcome is already known.** FlashRAG (E55) reports retrieval gains for Llama-3-8B with the
  full Wikipedia and strict EM. H02's contribution is the attribution of TARG's reversal and the bound check, so
  its novelty and publication scores fell.
- **H06 is no longer "open".** LongMemEval (E57, ICLR 2025) already found that the best memory format differs
  between an 8B reader and GPT-4o. H06 is now framed as the extension to ≤3B readers with a size ladder.
- **H11's prediction is contested.** E53 (ICLR 2025) and E54 (ACL 2025) find that stronger retrievers and
  rerankers bring harder distractors. H11 was reframed as a test between the two accounts, its grid was trimmed
  to fit the GPU budget, and it moved to the alternates. **H12 became Option C.**
- **H14's overlap rose** (E59, E60 tested transfer of retrieval decisions), and **H15's closest-work description
  was corrected** (RetRobust compared a gate and fine-tuning side by side, never combined).
- **Feasibility fixes against the measured PC** (`feasibility.md`):
  - 32 GB RAM means IVF-PQ rather than a flat index, and passages on disk.
  - Experiments run in the PC's Linux boot, so vLLM and Pyserini are native.
  - Full-vocabulary signals need the HF draft backend.
  - H11's grid was cut from ≈60-100 to 20-35 GPU-hours.
  - H06's estimate now includes LongMemEval-S extraction.
  - H12's manual annotation step was removed.
  - H15 uses 2-5k training examples.
  - H05/H07 agents must use the shared index.

## Suggested next steps (this week)

1. Share this report with the supervisor and agree on one option and on the pre-registered primary contrast.
2. Read the closest prior work in full before writing code:
   - Option A: E01 (including its appendix and the AdaRAGUE code), E02, E53, E54 and P22.
   - Option B: P26, E10, E57 and E58.
   - Option C: P19 (with appendix), E42 and E43.
3. Set up the environment in your Linux boot:
   - Check the NVIDIA driver with `nvidia-smi`.
   - Create a Python environment with vLLM, FAISS and Pyserini (needs a JDK).
   - Check the free space of the Linux partition. If it is under about 150 GB, mount one of the NTFS data drives
     or create an ext4 data partition for the corpus, embeddings and model cache.
   - Accept the Llama 3.1 and Gemma 2 licences on Hugging Face.
4. Run the one-day pilot (100 questions end-to-end) to confirm throughput, VRAM and index memory.
5. Set weekly arXiv alerts for the key titles and terms in the research log, and citation alerts for E01, P19,
   P26 and E57. The field moves fast; a concurrent paper should change the framing, not the plan.
6. Update the repository README: the name `bn-selective-rag` and its "What changes for Bengali" section no longer
   describe the thesis direction.

## What would make each option publishable

- **Option A:**
  - A significant policy × retrieval-level interaction (H01), or a clean demonstration that the gate's advantage
    persists because of hard distractors, framed as an extension of E01.
  - Strengthened by the cross-model results (H14) and by estimator rankings that change, or do not change, with
    retrieval quality.
  - Realistic targets: an ACL/EMNLP workshop or Findings, or a SIGIR/ECIR short paper. The reproduction chapter
    and the optional TARG check could also become a short reproducibility report.
- **Option B:**
  - A significant reader × representation interaction across the ≤3B-to-14B ladder on LoCoMo, replicated on
    LongMemEval-S, with a validated judge.
  - Realistic targets: a workshop or Findings paper on memory for LLM agents.
- **Option C:**
  - A significant retriever × constraint interaction in answer accuracy on the synthetic set and QUEST, plus the
    recall-vs-reader decomposition. A clean null, where the reader or a reranker absorbs the limit, also counts.
  - Realistic targets: a workshop or short paper on retrieval for RAG (e.g., SIGIR short, ECIR).
