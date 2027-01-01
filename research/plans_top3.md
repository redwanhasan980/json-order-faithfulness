# Phase 5 — Detailed Research Plans for the Top Three

*Updated after the third audit and the base-paper change.*
- *Plan A* is re-anchored on E01 (Moskvoretskii et al., ACL 2025; code released). It now starts by reproducing
  part of E01 and then extends it along the retrieval-quality axis (H01). TARG (P22) becomes one family of tested
  gates, and the TARG replication (H02) becomes an optional chapter.
- *Plan B* now builds on LongMemEval's partial result (E57).
- *Plan C* is new (H12) and replaces H11, which moves to the alternates with a trimmed design.
- All plans were checked against the measured machine (`feasibility.md`).

All three plans assume:
- One RTX 4080 (16 GB VRAM), 32 GB RAM, ≥100 GB free on each of three data drives.
- Experiments run in the PC's Linux boot (dual boot, reported by the user); Windows is used for writing.
- 13 calendar weeks, no paid APIs, Python.
- Models loaded in 4-bit (AWQ/GPTQ/NF4) unless stated.
- Hugging Face identifiers are given where the exact repository is well known; otherwise the plan names the
  official GitHub repository that links to the artefact.
- "GPU-h" = GPU-hours on the RTX 4080; these are estimates to confirm in the week-1 pilot.

---

## Plan A — "Does adaptive retrieval still help when retrieval is good?" Extending E01 (H01 core; H14, H03, H04 as analyses; H02 and H15 optional)

**Base paper.** Moskvoretskii et al., *Adaptive Retrieval Without Self-Knowledge? Bringing Uncertainty Back Home*
(E01, ACL 2025; code github.com/s-nlp/AdaRAGUE, MIT licence).
- *Set-up:* 35 adaptive-retrieval methods (8 systems and 27 uncertainty estimators) on six QA datasets of 500 test
  questions each, with Llama-3.1-8B-Instruct and BM25 over DPR Wikipedia.
- *Finding:* simple uncertainty estimators match complex pipelines while being cheaper.
- *Limitations:* the authors name the single model; the paper never varies the retriever.

TARG (P22), which the user's repository implements, enters as one family of tested gates. Its claim to be
"retriever-agnostic" is one of the claims tested.

**Thesis statement (draft).** *E01's conclusions about adaptive retrieval were obtained with one model and BM25.
With stronger retrieval (dense, reranked, gold evidence), the accuracy advantage of uncertainty-gated retrieval
over always-retrieve shrinks and disappears, so adaptive retrieval becomes an efficiency technique — unless
better retrieval also brings harder distractors. Which questions benefit from retrieval, and which estimators
work best, also depend on the model.*

The plan is sequential:
- Phase 1 reproduces part of E01 at its own BM25 set-up. A reproduction of the base paper is a standard first
  thesis deliverable and validates the pipeline.
- Phase 2 adds the retrieval-quality ladder (H01).
- Phase 3 adds models (H14).
- H03 and H04 are analyses of the same records.
- H02 (TARG check) and H15 (robust reader) are optional chapters.

### A1. Minimum viable experiment (MVE, weeks 3-4)
- *Set-up:*
  - E01's 500-question subsets of NQ and HotpotQA, with Llama-3.1-8B-Instruct.
  - Policies: Never, Always, and four uncertainty estimators (mean entropy, max entropy, perplexity, lexical
    similarity), plus TARG's margin gate.
  - Two retrieval levels: BM25 (E01's set-up) and E5 + bge-reranker-v2-m3.
- *Reading the result:*
  - The pipeline is validated if Never and Always In-Accuracy at the BM25 level fall within about 3 points of
    E01's reported values.
  - H01 has initial support if gate − Always at a matched retrieval rate is smaller at the reranked level than
    at BM25.

### A2. Tools and frameworks to learn
- **Base code:** AdaRAGUE (E01's uncertainty estimators, DRAGIN and the other systems, its Elasticsearch BM25
  retriever and its data subsets).
- **Retrieval:** Elasticsearch 7.17 (E01's BM25) or Pyserini (prebuilt Lucene index; needs a JDK); FAISS IVF-PQ
  with E5-base-v2; `FlagEmbedding` rerankers; SQLite for passage lookup.
- **Generation:** vLLM for batched answers, installed natively in the Linux boot. Hugging Face transformers (the
  repo's `HFLM`) for no-context drafts, because full-vocabulary signals need full logits.
- **Analysis:** the repository's own `src/signals`, `src/gate` and `src/eval` modules; `statsmodels` (mixed and
  logistic models); `scikit-learn` (AUROC, isotonic calibration, Cohen's κ); `scipy.stats.kendalltau`.
- **Optional (H15 only):** PEFT + bitsandbytes or Unsloth.

### A3. Datasets and pretrained models
- **Data.**
  - E01's six datasets — SQuAD v1.1, NQ, TriviaQA, MuSiQue, HotpotQA, 2WikiMultiHopQA — using E01's exact
    500-question test subsets for the reproduction.
  - Each dataset extended to 2,000 test questions from the same source split for the ladder (documented seed),
    plus 500 dev questions for thresholds.
  - Optional: PopQA (`akariasai/PopQA`) for the P06-vs-P22 contradiction.
- **Annotated evidence for the oracle levels.**
  - SQuAD: gold paragraphs.
  - NQ: gold passages from the original annotations (distributed with DPR; verify in week 1).
  - HotpotQA, 2WikiMultiHopQA and MuSiQue: supporting paragraphs.
  - TriviaQA (and PopQA): no oracle level.
  - Answer-string containment is never used as an oracle.
- **Corpus.** DPR Wikipedia 2018, 21M 100-word passages (`psgs_w100.tsv`), as in E01.
- **LLMs.**
  - Primary: `meta-llama/Llama-3.1-8B-Instruct` (E01's model); second model: `Qwen/Qwen2.5-7B-Instruct`. Both
    4-bit, with the same checkpoint in vLLM and HF.
  - For H14: `mistralai/Mistral-7B-Instruct-v0.3`, `google/gemma-2-9b-it`, `Qwen/Qwen2.5-3B-Instruct`.
  - For H03: the base counterparts in bitsandbytes NF4.
  - Llama and Gemma require accepting their free licences.
- **Retrieval.** BM25; `intfloat/e5-base-v2`; `BAAI/bge-reranker-v2-m3`; `cross-encoder/ms-marco-MiniLM-L-6-v2`.

### A4. Reproducible baseline and engineering
- **Baseline.** Reproduce E01 at BM25 on all six datasets for a subset of methods:
  - Never and Always;
  - six to eight uncertainty estimators covering E01's logit-based and consistency-based families;
  - one end-to-end system (DRAGIN).

  Report the difference from E01's numbers per method.
- **Engineering.**
  - Extend the two-stage design: the GPU stage writes one JSONL record per question with the no-context draft,
    the uncertainty scores, the sampled answers needed by the consistency estimators, the retrieved passage ids
    per level, and the Never and Always answers at every level. The CPU stage replays all gates and thresholds
    offline, so every policy is evaluated on identical generations.
  - New for 21M passages: an IVF-PQ index from memory-mapped float16 embeddings, an on-disk passage store, a
    BM25 index (Elasticsearch per AdaRAGUE's scripts or Pyserini), and a batched vLLM answer backend.
  - Bump `SCHEMA_VERSION` for level, model and estimator fields.

### A5. Experimental intervention
- **Phase 1 — E01 reproduction (BM25).** The methods above on E01's 500-question subsets.
- **Phase 2 — H01.**
  - Ladder: BM25 → E5 → E5 + reranker → gold + 4 reranked distractors → gold only (the oracle levels on the five
    datasets with annotated evidence).
  - Crossed with Never, Always and the gates, at E01-style tuned thresholds and at fixed budgets (10/30/50%).
  - DRAGIN at the first three levels on the 500-question subsets.
  - Secondary (H1b): self-knowledge AUROC vs retrieval-benefit AUROC per estimator and level, and the stability
    of the estimator ranking across levels.
- **Phase 3 — H14.** Three extra models at the BM25 and reranked levels; κ of {Δ > 0} across models; transfer of
  gates and thresholds across models; stability of E01's estimator ranking across models (E01's stated
  limitation).
- **H03 (analysis).** Base vs instruct pairs; AUROC of entropy, margin and probability estimators for Δ > 0.
- **H04 (analysis).** Reranker top-1 score and gap vs pre-retrieval estimators as predictors of Δ > 0; no extra
  generation.
- **Optional chapters.**
  - H02: TARG check — the P22-like partial corpus vs the full corpus, and the V1/V2 decoding paths with the
    π·(b−h) bound. About 1-2 weeks.
  - H15: QLoRA robustness fine-tuning (2-5k examples) plus a format-only control at two levels.

### A6. Evaluation and statistical analysis
- **Primary outcome.** Gate − Always In-Accuracy per retrieval level at matched retrieval rate (H01).
- **Metrics.**
  - E01's metrics: In-Accuracy, EM, F1, retriever calls, LM calls, and self-knowledge ROC-AUC.
  - Δ(q) harm and benefit rates, overall and on closed-book-correct questions.
  - Retrieval recall@5 per level.
  - A 300-item human check of In-Accuracy matching (κ reported).
- **Tests.**
  - Paired bootstrap CIs (`src/eval/bootstrap.py`) and McNemar.
  - Logistic mixed model `correct ~ policy × level + (1|question)`, per model, plus a pooled model with a model
    term.
  - Kendall τ of estimator rankings across levels (H1b) and across models (H14), with permutation tests.
  - Holm correction over the pre-registered primary contrasts.
  - ECE after isotonic calibration, fit on dev only.
- **Reporting.** Realised vs target retrieval rates.

### A7. Essential ablations
- top-k ∈ {3, 5, 10}.
- Reranker strength (MiniLM vs bge).
- BM25 implementation (Elasticsearch vs Pyserini) at the reproduction level.
- Threshold regime (E01-tuned vs fixed budgets).
- Prefix length for TARG's gates.
- Prompt template (E01's vs a short-answer instruction).

### A8. Minimum results for a meaningful thesis
- (i) The E01 reproduction at BM25 on at least four datasets: Never, Always and at least four estimators, with
  the difference from E01 reported.
- (ii) The H01 ladder × policies for Llama-3.1-8B on at least four datasets, including at least two with oracle
  levels.
- (iii) Either H14's κ matrix and estimator-ranking stability for at least three models, or a full second-model
  replication of (ii).

Any outcome is reportable:
- reproduction succeeds or not;
- advantage vanishes (efficiency account) or persists (hard-distractor account);
- rankings stable or not.

### A9. Failure scenarios and alternatives
- *E01 numbers not reproduced* (BM25 implementation, quantisation, prompt) → report the gap, run E01's own
  Elasticsearch scripts, and use the reproduced BM25 level as the reference. The ladder comparison is internal,
  so it remains valid.
- *Elasticsearch too heavy* → Pyserini's prebuilt index, with the BM25 implementation as an ablation.
- *IVF-PQ recall too low* → exact re-scoring of the top 100 from memory-mapped embeddings, or a documented
  5M-passage subset containing the gold passages.
- *E01 question ids cannot be mapped to oracle evidence* → draw the 2,000-question extension directly from the
  source datasets (which carry the evidence) and keep E01's subsets for the reproduction only.
- *Consistency estimators too slow* (10 samples per question) → restrict them to E01's 500-question subsets.
- *No H01 interaction* → "adaptive retrieval keeps its accuracy value regardless of retrieval quality". This
  supports P22's claim and the hard-distractor account, and is still a direct extension of E01.

### A10. Week-by-week plan (13 weeks)
| Week | Work | Deliverable |
|---|---|---|
| 1 | Linux environment (CUDA check, vLLM, JDK + Pyserini or Elasticsearch, AdaRAGUE install); check free space on the Linux partition; model licences. Read E01 in full (incl. appendix), E02, E53, E54 and P22. Pilot 100 NQ questions end-to-end | Pilot report; compute budget |
| 2 | BM25 index; E5 encoding of 21M passages (overnight) and IVF-PQ with recall check; passage store; reranker; vLLM backend; extend question sets to 2,000; map oracle evidence; schema v2 | Indexes and data ready |
| 3 | MVE: E01 reproduction on NQ and HotpotQA at BM25, plus the reranked level | MVE table |
| 4 | E01 reproduction on all six datasets (estimators + DRAGIN) | Reproduction chapter draft |
| 5 | H01 ladder for Llama-3.1-8B on three datasets | Main results v1 |
| 6 | H01 on the remaining datasets; oracle analyses (gold-only vs gold + distractors); Qwen2.5-7B on two datasets | Main results v2 |
| 7 | H14: three extra models at two levels; κ matrix; gate transfer; estimator-ranking stability | Cross-model chapter |
| 8 | H1b analysis (self-knowledge vs benefit AUROC); H04 predictor analysis; H03 if time allows | Analysis chapter |
| 9 | Ablations, or an optional chapter (H02 TARG check or H15) | Ablation tables / optional chapter |
| 10 | Statistics: mixed models, Holm, τ permutation tests, figures | Final figures |
| 11 | Write introduction, related work (from notes) and method | Chapters 1-3 |
| 12 | Write results, discussion and threats to validity | Full draft |
| 13 | Supervisor feedback and revisions; package code and `records.jsonl` | Submission |

---

## Plan B — Reader capability × memory representation in long-conversation QA (H06)

**Thesis statement (draft).** *The best memory representation for retrieval-augmented conversational memory
depends on reader capability. Small readers benefit from pre-digested atomic facts, while larger readers do
better with raw-history retrieval. This extends to ≤3B readers the reader dependence that LongMemEval (E57)
observed between an 8B model and GPT-4o.*

### B1. MVE (weeks 2-4)
- *Set-up:* LoCoMo only; readers Qwen2.5-1.5B-Instruct and Qwen2.5-7B-Instruct; raw windows (RAW-RAG recipe) vs
  atomic facts; a fixed 2k-token evidence budget; a local judge.
- *Reading the result:* if (facts − raw) differs in sign or size between the two readers, the interaction has
  initial support.

### B2. Tools to learn
- Generation: vLLM, or the HF backend (adequate here because the prompts are short).
- Retrieval: `sentence-transformers` (bge-base or e5-base embedder, fixed for all conditions) + FAISS;
  `FlagEmbedding` reranker; P26's RAW-RAG code (github.com/Litmeb/RAW-RAG) for chunking and rerank settings.
- Analysis: `statsmodels` mixed logistic models.
- Annotation: a judge-validation sample in a simple spreadsheet.

### B3. Datasets and models
- **Data.**
  - LoCoMo (github.com/snap-research/locomo; 10 conversations, 1,540 non-adversarial questions).
  - LongMemEval-S (500 questions; github.com/xiaowu0162/LongMemEval) as replication.
- **Readers.** `Qwen/Qwen2.5-1.5B-Instruct`, `Qwen/Qwen2.5-3B-Instruct`, `Qwen/Qwen2.5-7B-Instruct`,
  `Qwen/Qwen2.5-14B-Instruct` (4-bit, ~9-10 GB) and `meta-llama/Llama-3.1-8B-Instruct`.
- **Extractor (fixed).** Qwen2.5-7B-Instruct with the atomic-fact prompt from P26 (Appendix G.2), so every reader
  sees the same facts.
- **Judge.** Qwen2.5-14B-Instruct 4-bit (or Llama-3.1-8B) with the benchmark's judging prompt.

### B4. Reproducible baseline
- Re-implement RAW-RAG (P26): 256-token windows with 32 overlap, timestamps kept, dense retrieve 128 →
  cross-encoder rerank → top-15, plus a fixed-token-budget variant.
- Check that with the 7B reader the LoCoMo accuracy is plausible relative to P26's numbers for stronger readers
  (expected lower; report it).
- Check the round-vs-session contrast against E57 for Llama-3.1-8B on LongMemEval-S.

### B5. Intervention
- Representation ∈ {raw windows, atomic facts, raw + facts (union, deduplicated), session summaries}.
- All representations are indexed with the same embedder and reranker and packed to the same token budgets (2k
  and 4k, bracketing the ~3k-token point where E57 saw Llama-3.1-8B degrade).
- Crossed with reader size.

### B6. Evaluation and statistics
- **Accuracy.** LLM judge, validated against 200 human-labelled items (target κ ≥ 0.7; the same items also check
  the gold answers). Token F1 as a judge-free check.
- **Coverage and utilisation**, following P26 §5.1:
  - coverage: the gold evidence session or turn is present in the retrieved context (LoCoMo provides evidence
    ids);
  - utilisation: accuracy given coverage.
- **Tests.**
  - Mixed logistic model `correct ~ reader * representation + (1|question) + (1|conversation)`; test the
    interaction.
  - Per-reader paired bootstrap of facts − raw.
  - Holm across the four representation contrasts.

### B7. Ablations
- Token budget (2k/4k/8k).
- Reranker on/off.
- Extractor size (3B vs 7B) at a fixed reader.
- Embedder (bge vs e5; E63 shows this alone can move accuracy).
- Question category (single-hop, multi-hop, temporal, open-domain). Temporal questions are expected to be where
  raw history matters (P26: path coverage).

### B8. Minimum results
- The full reader × representation grid on LoCoMo, with CIs and the coverage/utilisation decomposition.
- Judge validation.
- Replication of the key contrast (raw vs facts) on LongMemEval-S for two readers.

### B9. Failures and alternatives
- *Judge unreliable* (κ < 0.6) → use F1/containment as primary and the judge as secondary, or a larger judge for a
  subset.
- *Extraction too slow or noisy* → use a 3B extractor or extract per session rather than per turn. For
  LongMemEval-S, extract only for the replication readers and deduplicate recurring sessions.
- *No interaction* → strong negative result: raw-history RAG suffices even for 1.5B readers (practical value for
  on-device assistants); pivot the discussion to coverage vs utilisation.
- *Concurrent publication appears* → shift the emphasis to the coverage/utilisation mechanism and the LongMemEval
  replication.

### B10. Week-by-week plan
| Week | Work | Deliverable |
|---|---|---|
| 1 | Read P26, E10, E57 (memory-design section) and E58 in full; set up LoCoMo; pilot 50 questions with 2 readers | Pilot and budget |
| 2 | RAW-RAG baseline re-implementation; evidence-id coverage metric | Baseline numbers |
| 3 | Atomic-fact extraction (7B) over LoCoMo; index facts | Fact store |
| 4 | MVE: 2 readers × raw/facts; local judge prompt | MVE table |
| 5 | Judge validation: label 200 items (student + optional peer); compute κ; flag wrong gold answers | Judge report |
| 6 | Full grid on LoCoMo: 5 readers × 4 representations × 2 budgets | Main results v1 |
| 7 | Coverage/utilisation decomposition; per-category analysis | Mechanism analysis |
| 8 | LongMemEval-S set-up, deduplicated extraction and replication (2 readers × raw/facts) | Replication |
| 9 | Ablations: reranker, budget, extractor size, embedder | Ablation tables |
| 10 | Statistics and figures | Final figures |
| 11 | Write introduction, related work and method | Chapters 1-3 |
| 12 | Write results, discussion and limitations | Full draft |
| 13 | Revisions; release code, extracted facts and judge labels | Submission |

---

## Plan C — Do single-vector retrieval limits cost answers in RAG? Constraint count × dense deficit (H12)

**Thesis statement (draft).** *The theoretical limits of single-vector embeddings (LIMIT, P19) are not only a
retrieval curiosity. In end-to-end RAG with a 7-8B reader, the answer-accuracy gap between lexical/hybrid and
dense retrieval grows with the number of constraints a question combines. A multi-vector retriever or a
cross-encoder reranker closes most of the gap, and the reader alone does not.*

### C1. Minimum viable experiment (weeks 2-4)
- *Set-up:* the synthetic LIMIT-style RAG set with k = 1 and k = 3 attributes (≈1,000 questions each over 50k
  documents); retrievers BM25 and E5-base-v2; reader Qwen2.5-7B-Instruct listing all qualifying people from the
  top-20 documents.
- *Reading the result:* if the BM25 − E5 gap in answer set-F1 is larger at k = 3 than at k = 1, H12 has initial
  support.

### C2. Tools to learn
- Retrieval: Pyserini or `bm25s` (BM25); `sentence-transformers` (E5, BGE-M3); a ColBERT-style multi-vector
  retriever (PyLate with GTE-ModernColBERT, or RAGatouille with ColBERTv2); reciprocal-rank fusion; FAISS (flat
  indexes are fine at this scale); `FlagEmbedding` reranker.
- Generation: vLLM or the HF backend.
- Evaluation and statistics: set-based evaluation (precision, recall, F1 over normalised entity names);
  `statsmodels` mixed models.

### C3. Datasets and models
- **QUEST** (E42; github.com/google-research/language, QUEST release): 3,357 queries with implicit set operations
  over Wikipedia entity documents, with crowd-validated relevance. The set-operation template of each query fixes
  its number of constraints (verify the metadata field in week 1).
- **Synthetic LIMIT-style set**, generated by a script in P19's "person likes X" format:
  - 50k documents;
  - questions requiring k = 1, 2 or 3 attributes, conjunction and negation;
  - a synonym-paraphrase variant;
  - the original LIMIT data as a sanity check.
- **Retrievers:** BM25; `intfloat/e5-base-v2`; `BAAI/bge-m3` (dense mode); hybrid BM25 + E5 (RRF); a ColBERT-style
  model; E5 + `BAAI/bge-reranker-v2-m3`.
- **Readers:** `Qwen/Qwen2.5-7B-Instruct` (primary) and `meta-llama/Llama-3.1-8B-Instruct` (replication).

### C4. Reproducible baseline
- Reproduce P19's retrieval-level finding on the original LIMIT-small data: BM25 near-perfect, single-vector
  recall low.
- Reproduce QUEST's retrieval-level ordering for BM25 vs a dense retriever.
- Only then add the reader.

### C5. Intervention
Retriever (6 levels) × number of constraints (1, 2, 3) × wording (original vs paraphrased) × reader (2), on both
question sets.

### C6. Evaluation and statistics
- **DVs.** Retrieval recall@20; answer set-precision, set-recall and set-F1; exact set match on the synthetic set.
- **Tests.**
  - Mixed model `setF1 ~ retriever × constraints × wording + (1|question)`.
  - Primary contrast: the slope of the (BM25 or hybrid) − E5 gap across constraint counts, with bootstrap CIs.
  - Decomposition of the gap into retrieval misses vs reader errors (accuracy conditional on full recall).
  - Holm across the two question sets.

### C7. Ablations
- Number of retrieved documents (10/20/50).
- Embedding dimension (MRL truncation of a model that supports it, mirroring P19).
- Reranker depth.
- Answer-set size strata (QUEST).

### C8. Minimum results
- The retriever × constraint grid on the synthetic set and on QUEST for one reader, with CIs and the
  recall-vs-reader decomposition.
- Replication of the primary contrast with the second reader.

### C9. Failures and alternatives
- *No interaction on QUEST* (natural questions are noisier) → rely on the synthetic set for the causal claim and
  report QUEST as an external-validity check.
- *Reader cannot list long answer sets* → cap answer-set size, or score recall@answers.
- *Result judged "predictable"* → emphasise the size of the end-to-end effect and whether the reader or a
  reranker absorbs it (the open part).

### C10. Week-by-week plan
| Week | Work | Deliverable |
|---|---|---|
| 1 | Read P19 (incl. appendix), E42, E43, P30; set up QUEST; write the synthetic generator | Data ready |
| 2 | Retrieval-level baselines (LIMIT-small, QUEST); all six retrievers indexed | Baseline table |
| 3 | MVE on the synthetic set (k = 1 vs 3; BM25 vs E5; Qwen) | MVE table |
| 4 | Full synthetic grid (6 retrievers × k = 1-3 × wording) | Synthetic results |
| 5-6 | QUEST grid; answer-set evaluation; size strata | QUEST results |
| 7 | Second reader (Llama-3.1-8B) on both sets | Replication |
| 8 | Ablations: number of documents, embedding dimension, reranker depth | Ablation tables |
| 9 | Recall-vs-reader decomposition; mixed models; figures | Final statistics |
| 10 | Buffer, or an extension: does a cheap hybrid router (E14) recover the dense deficit? | Extension or slack |
| 11-12 | Writing | Full draft |
| 13 | Revisions; release generator, outputs and scripts | Submission |

---

## Alternate plan 1 — Reranker × context scaling for small models (H11)

*Former Plan C. It moved to the alternates after the third audit because E53 and E54 raised its overlap and
contest its original prediction. It shares Plan A's Wikipedia index.*

- **Thesis statement (draft).** *For open 7-8B readers, a cross-encoder reranker changes the shape of the RAG
  accuracy-versus-context curve. Whether it flattens the curve (precision account) or steepens its decline
  (hard-negative account) is decided by a design that fixes the candidate pool.*
- **MVE (weeks 2-4).** Qwen2.5-7B-Instruct, HotpotQA (1,000 questions), budgets of 1, 5, 20 and 100 passages from
  a fixed top-100 E5 pool, with and without bge-reranker-v2-m3. At k = 100 both conditions contain the same
  passages.
- **Main grid.** NQ, HotpotQA and MuSiQue (1,000 each) × k ∈ {1, 2, 5, 10, 20, 50, 100} × reranker {none, bge}
  × reader {Qwen2.5-7B, Llama-3.1-8B}. ≈15-25 GPU-h with vLLM.
- **Ablations** (300-question subset): MiniLM reranker, DRAG with 1-4 demonstrations, a ≈28k-token point, passage
  order. ≈5-10 GPU-h.
- **Analysis.** P18's curve fit; bootstrap CIs on plateau, peak and post-peak slope; E54's distracting-effect
  measure per budget; mixed model `correct ~ reranker × log(tokens) + (1|question)`.
- **Timeline.**

  | Weeks | Work |
  |---|---|
  | 1-2 | Index (shared with Plan A) and candidate caching |
  | 3 | MVE |
  | 4-6 | Main grid |
  | 7 | Ablations |
  | 8-9 | Fitting and statistics |
  | 10-13 | Figures and writing |
- **Main risk.** Long prompts need vLLM, and the HF backend is too slow for them.

## Alternate plan 2 — Do RAG method rankings survive memorisation stratification? (H05)

*Kept as an extension chapter of Plan A; it reuses Plan A's runs. Its overlap rose again in round 3 (E61).*

- **Thesis statement (draft).** *Aggregate RAG benchmark scores mix questions the model already knows with
  questions it cannot answer. On the model-specific non-memorised subset, the ranking of adaptive and agentic RAG
  methods changes.*
- **MVE.** Qwen2.5-7B-Instruct on NQ and PopQA (2,000 each). Ten closed-book samples per question give the
  memorised / non-memorised split. Methods: Never, Always (E5 top-5), TARG-margin. Compute per-subset accuracy and
  the gate − Always difference.
- **Agents.** Released Search-R1 Qwen2.5-3B/7B checkpoints, served from Plan A's IVF-PQ index rather than
  Search-R1's ≈64 GB flat index. Re-check Search-R1's reported EM on two datasets (±2 points) before
  stratifying.
- **Analysis.** Per-subset paired bootstrap; Kendall τ between subset rankings with a permutation test; metric
  variants EM / cover-EM / F1 / local judge.
- **Timeline.**

  | Weeks | Work |
  |---|---|
  | 1-3 | Pilot and labels |
  | 4-5 | Agent reproduction |
  | 6-7 | Full runs |
  | 8-9 | Metric sensitivity and ablations |
  | 10-13 | Statistics and writing |

---

## Shared risk register

| Risk | Plans | Mitigation |
|---|---|---|
| Dense Wikipedia index exceeds RAM (flat ≈64 GB vs 32 GB installed) | A, alternates | IVF-PQ (≈2-3 GB) with a recall check and optional exact re-scoring; passages in SQLite; documented gold-containing subset as fallback |
| vLLM needs Linux | A, B, C, alternates | Run in the existing Linux boot; fallbacks: Ubuntu under WSL 2 or the vLLM Docker image; HF backend for short-answer QA |
| Signals computed from truncated log-probabilities | A | Full-vocabulary signals from the HF draft backend with the same quantised checkpoint (AdaRAGUE's estimators also need full logits or samples) |
| Disk space | A, alternates | ≈85-120 GB for Plan A; check the Linux partition in week 1; otherwise mount an NTFS data drive (E:, F: or H:, ≥104 GB free each) or create an ext4 data partition |
| Invalid "oracle" passages | A | Annotated evidence only (NQ gold passages, HotpotQA supporting paragraphs); never answer-string containment (lesson from E21) |
| Concurrent publication | all | Weekly arXiv alerts (titles in `search_log.md`); citation alerts on E01, P19, P26 and E57; emphasise the specific slice |
| Base-paper results not reproduced | A | E01's code and data subsets are public; report differences; the ladder comparison is internal and stays valid |
| LLM-judge validity | A (secondary), B | Local judge + 200-300-item human validation with κ |
| Over-claiming from small samples | all | n ≥ 1,000-2,000 where possible; pre-registered primary contrast; CIs everywhere |
