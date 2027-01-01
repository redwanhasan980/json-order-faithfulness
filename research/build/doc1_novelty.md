# Novelty comparison with existing research

Each hypothesis was checked in three search rounds (1-2 November 2026; details and queries in the companion
research log). Option A's new base paper (E01) then had its full citation list screened ("R4" below). The third round looked specifically for well-known 2024-25 papers whose titles do not use the
hypotheses' vocabulary, and checked the citation list of TARG. The table gives, for each hypothesis, the closest
known work after all three rounds, how the proposed study differs, and the residual overlap risk.

| ID | Closest existing work (after round 3) | How the proposed study differs | Overlap risk | Change in rounds 2-3 |
|---|---|---|---|---|
| H01 | **E01 (base paper: 35 methods, BM25 only, one model)**; E64 (E01's set-up, query rewording; BM25 vs Contriever check, no gating comparison); E02 (≤2B models); E44; E53, E54 (stronger retrieval → harder distractors, no gating); P22 App. A.4 | Extends E01 along the retrieval-quality axis: BM25 → dense → reranked → annotated oracle levels for 7-8B models on full Wikipedia; self-knowledge vs retrieval-benefit prediction; weak-retrieval vs hard-distractor accounts | Medium | R3: hard-distractor account; annotated oracles only. R4: re-anchored on E01 (51 citing papers screened, none extends it) |
| H02 | E55 (FlashRAG: Always > Never for Llama-3-8B with full corpus and strict EM); E56 (corpus coverage drives RAG gains); E36, E37 (replication precedents) | First replication of P22. Attributes its reversal to corpus, prompt and metric; π·(b−h) bound for its near-zero-π gains | Low-medium | R2: broadened. R3: **narrowed back to P22** (E21 withdrawn; full-corpus outcome known from E55) |
| H03 | E04 (instruction tuning lowers entropy/calibration generally) | Within-family base vs instruct test of retrieval-decision AUROC | Medium-low | — |
| H04 | E03 (benefit prediction, CIKM 2026); E02; E23 | Reranker score vs logit margin at 7-8B, coupled to the retrieval-quality ladder | Medium-high | — |
| H05 | E61 (leakage-free benchmarks change graph-RAG method comparisons); E21 (model-specific known/unknown split); E23, E24 | Model-specific stratification of existing benchmarks for adaptive and RL-agent methods with open 7B models | High | R2: E21. R3: E61 |
| H06 | **E57 (LongMemEval: best memory value differs between Llama-3.1-8B and GPT-4o)**; E58 (granularity effect consistent across two readers); P26; E10 | Within-family size ladder (1.5B → 14B) × representation, with a tuned raw baseline, fixed embedder and coverage/utilisation decomposition | Medium | R3: **no longer open** (E57) |
| H07 | E31 TASR, E32 (trained stopper on Search-R1), E17, P25 | Training-free per-call pre-search gating in released RL agents; counterfactual over-search labels | Medium-high | — |
| H08 | E19, E20, E14, P27 | Training-free thought caps on RL checkpoints; hop-type interaction | Medium | — |
| H09 | E08, P11 | Quantifies the corpus-scope confound in a specific 2026 benchmark (P24) | Medium | — |
| H10 | **E45 (unbiased GraphRAG evaluation)** | — | Covered | R2: **dropped** |
| H11 | **E53 (retriever strength × number of passages, open readers)**; E54 (reranker increases distraction); P18; E62 | Cross-encoder × budget curves for open 7-8B readers with a fixed candidate pool; adjudicates precision vs hard-negative accounts | Medium-high | R3: **prediction contested; reframed** |
| H12 | P19 (retrieval only), E42 QUEST, E43 BoolQuestions; set-based dense retrieval on QUEST (retrieval-level) | End-to-end RAG answer accuracy vs controlled constraint count; reader and reranker absorption | Medium-high | R3: annotation step removed |
| H13 | P28 App. B, E30 Stop-RAG, E31 TASR | Calibration of Q-RAG's own Q-values as a stopping signal with a frozen 7B reader | Medium | R3: checkpoints verified |
| H14 | E59 (KBM: boundary models transfer poorly across LLMs); E60 (VLLM boundaries transfer well); E65 (confidence gating, three models); E03; E05; E48 | Per-question agreement of retrieval benefit across five models (κ, ICC), router transfer and stability of E01's estimator ranking across models (E01's stated limitation) | Medium-high | R2: new. R3: E59, E60. R4: E65; tied to E01 |
| H15 | E49 RetRobust (NLI gate and fine-tuning compared side by side, never combined); E50; E54; E47; E51; P06 | A gate applied *on top of* a robustness-fine-tuned reader: substitutes or complements? | Medium | R2: new. R3: E49 description corrected |

Candidate hypotheses examined in round 2 but **not added** because they were already covered: uncertainty gates
failing on time-sensitive questions (E46 EverGreenQA) and popularity + uncertainty complementarity (E05).

**What the third round changed, in one sentence each.**
- **H02:** the author of E21 withdrew the claims H02 partly targeted, and FlashRAG (E55) had already shown the
  favourable outcome. H02 is now a replication of TARG alone.
- **H06:** LongMemEval (E57) had already compared memory formats across readers of different strength, so H06
  became an extension to small readers.
- **H11:** two 2025 papers (E53, E54) predict the opposite of H11's original claim, so H11 became a test between
  the two accounts.
- **H14:** transfer of retrieval decisions across models has been tried (E59, E60), with conflicting results.
