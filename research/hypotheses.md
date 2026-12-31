> **Superseded on 2026-11-22** by `hypotheses_v2_2026-11.md`. Verdicts: H03, H04, H05, H06, H07, H08, H09, H11, H13 dropped; H01 demoted; H02 kept as a warm-up reproduction; H12 and H15 parked; H14 folded into the new options. This file is kept unchanged below for the record.

# Phase 3 — Research Hypotheses (H01-H15; H10 dropped after the second audit; all revised after the third audit)

Conventions. P-ids = supplied papers (reviews in `notes/`); E-ids = external papers (`search_log.md`).
"Reported" = what a paper states; "Proposed" = this report's hypothesis. Hardware (measured in the third audit):
one RTX 4080 (16 GB VRAM), 32 GB system RAM, Intel i7-12700, ≥100 GB free on each of three data drives, dual-boot
Linux (reported by the user); no paid APIs; about 3 months. VRAM figures are estimates for 4-bit (AWQ/GPTQ/NF4)
weights served with vLLM (natively in the Linux boot) or Hugging Face transformers; they should be confirmed with
a 1-hour pilot. The storage, RAM and
throughput assumptions behind every estimate are in `feasibility.md`.

Shared statistical protocol (referenced as **SP** below): paired designs on the same questions; paired bootstrap
(10,000 resamples) for accuracy differences; McNemar's test for paired binary outcomes; AUROC with bootstrap CIs
(or DeLong) for predictors; logistic mixed-effects regression with question random effects when testing
interactions; Holm correction across the primary family of tests; pre-registered primary outcome per hypothesis.
Sample-size rule of thumb: detecting a 2-point paired accuracy difference with ~10% discordant pairs at α=0.05,
power 0.8 needs ≈2,000 questions per condition (McNemar approximation: (1.96+0.84)²·0.10/0.02² ≈ 1,960).

---

## H01 — Adaptive retrieval's accuracy advantage depends on retrieval quality (extending E01 beyond BM25)

*Re-anchored in the fourth revision. The base paper is now E01 (Moskvoretskii et al., ACL 2025), a well-cited
benchmark with released code. TARG (P22) remains one of the tested methods, and its claims remain a target.*

### A. Hypothesis and research question
- **Base paper.** E01 compares 35 adaptive-retrieval methods: 8 published systems (IRCoT, Adaptive-RAG, FLARE,
  DRAGIN, three Rowen variants, SeaKR) and 27 uncertainty estimators (logit-based, consistency-based,
  internal-state). The set-up is:
  - six QA datasets (SQuAD, NQ, TriviaQA, MuSiQue, HotpotQA, 2WikiMultiHopQA; 500 test questions each);
  - one model (Llama-3.1-8B-Instruct) and one retriever (BM25 over DPR Wikipedia via Elasticsearch).

  Its main finding is that simple uncertainty estimators match complex pipelines in QA performance while being
  cheaper and showing better self-knowledge. Its stated limitation is the single model. It does not vary the
  retriever.
- **Research question.** Do E01's conclusions — and the accuracy benefit of adaptive retrieval over
  always-retrieve in general — hold when retrieval is strong?
- **Hypothesis (H1).** For 7-8B instruction-tuned LLMs, the accuracy advantage of uncertainty-gated retrieval over
  Always-RAG *decreases monotonically* as retrieval quality rises along a controlled ladder, and becomes ≤ 0 at
  the top of the ladder. The ladder runs BM25 (E01's set-up) → dense E5 → dense + cross-encoder reranking →
  annotated gold evidence + 4 retrieved distractors → gold evidence only. At the top, adaptive retrieval's
  remaining benefit is efficiency (fewer retrievals), not accuracy.
- **Secondary hypothesis (H1b).** Two prediction targets diverge as retrieval improves:
  - Self-knowledge (E01's metric: does the model answer correctly without retrieval?) does not depend on the
    retriever.
  - Retrieval benefit, Δ(q) = correct_RAG − correct_noRAG, does depend on it.

  Hence the AUROC of the same uncertainty estimator for predicting Δ(q) > 0 changes across levels while its
  self-knowledge AUROC stays fixed, and the ranking of estimators by gating accuracy changes between the BM25 and
  reranked levels (Kendall τ < 0.6).
- **Null (H1₀).** The gate − Always accuracy difference does not vary with retrieval quality (no interaction
  between retrieval level and policy in a logistic mixed model), and estimator rankings are stable across
  levels.

### B. Motivation
- *Problem.* Adaptive-retrieval papers present gating as improving *accuracy* because always-retrieve sometimes
  hurts. E01, the most comprehensive benchmark of these methods, measured that with BM25 only. Whether the
  advantage survives strong retrieval decides whether adaptive retrieval is an accuracy method or only a cost
  method. It also decides whether E01's method comparison transfers to the dense-plus-reranker stacks that most
  2025-26 RAG systems use.
- *Evidence that retrieval quality matters.*
  - E02 (2026) changes the BM25 scope for ≤2B models: always-retrieve accuracy falls from 43.6% to 34.6% and the
    best router changes. Its authors call for 7B, full-corpus and reranking experiments.
  - P26 shows reranking is the single most important RAG component (−3.92 points without it).
  - P20 (survey) states that "agentic reasoning cannot compensate for consistently poor retrieval".
  - TARG (P22) reports Always-RAG < Never-RAG on every dataset with a weak, partial stack, while Self-RAG (P06)
    reports large retrieval gains (contradiction C2).
- *Explicit claim under test.* P22 asserts that its gate "is orthogonal to retriever quality and can sit atop
  stronger encoders, rerankers". Its only evidence is a swap between two dense bi-encoders over one partial
  corpus (App. A.4).
- *Competing account.* Stronger retrieval also brings harder distractors. E53 (ICLR 2025) finds inverted-U
  accuracy curves with strong retrievers because of hard negatives. E54 (ACL 2025) finds that a cross-encoder
  reranker increases the distracting effect of the remaining irrelevant passages.
  - Under this *hard-distractor* account, harm on questions the model already knows does not shrink, so gating
    keeps its accuracy advantage at the reranked level.
  - Under the *weak-retrieval* account, the advantage vanishes.
  - The gold-only vs gold + distractors contrast separates the two accounts.
  - (E21's "utilisation failure" account was withdrawn by its author in August 2026; see the search log,
    Round 3.)

### C. Novelty analysis
- *New contribution.*
  - First test of whether E01's adaptive-retrieval conclusions, and the gate-vs-always advantage in general,
    hold across a controlled retrieval-quality ladder for 7-8B models on full-Wikipedia QA.
  - The ladder includes a cross-encoder reranker and annotated-oracle levels.
  - It also contrasts self-knowledge with retrieval-benefit prediction.
- *Closest work.*
  - E01 (base; BM25 only, one model).
  - E64 (Apr 2026; uses E01's datasets, model and metrics to study robustness to *query rewording*; a secondary
    check swaps BM25 for Contriever, but gating vs always-retrieve is not compared across retrieval quality).
  - E02 (≤2B models, BM25 scope and E5-small, multi-hop only).
  - E44 (adaptive passage count moderated by model strength).
  - E53, E54 (retriever strength and reranking vs distraction, no gating).
  - E65 (calibration of confidence-gated retrieval, no retrieval-quality factor).
  - P22 App. A.4.
- *Evidence for novelty.*
  - The 51 papers citing E01 (Semantic Scholar, November 2026) were screened by title, and the closest were read
    (E64, E65 and others; search log, "Base-paper check"). None extends E01 along the retrieval-quality axis.
  - Three earlier search rounds found no study crossing retrieval quality with whether-to-retrieve gating.
- *Overlap risk.* **Medium.** Adjacent work (E02, E44, E53, E54, E64) means the write-up must state precisely
  that the new factor is retrieval quality and the new decision is retrieve-or-not.

### D. Experimental methodology
- *Design.* 5 retrieval levels (3 on TriviaQA, which has no annotated evidence) × policies × 2 LLMs × E01's six
  datasets, all on identical questions, prompts and decoding. Gates choose between already-computed Never and
  Always answers (two-stage design), so every policy is evaluated on identical generations.
- *Independent variables.*
  - Retrieval level ∈ {BM25 (E01's retriever), E5-base-v2, E5 + bge-reranker-v2-m3 (top-50 → top-5),
    gold + 4 reranked distractors, gold only}.
  - Policy ∈ {Never, Always, 6-8 of E01's cheapest uncertainty estimators covering its families (e.g., mean and
    max entropy, mean and min probability, perplexity, lexical similarity, EigValLaplacian), TARG's margin and
    variance gates (repo), random gating at a matched rate}. One end-to-end system (DRAGIN) runs at the first
    three levels on E01's 500-question subsets.
  - LLM ∈ {Llama-3.1-8B-Instruct (E01's model), Qwen2.5-7B-Instruct}.
- *Oracle evidence (annotated only).* SQuAD gold paragraphs; NQ gold passages from the original long-answer
  annotations (distributed with DPR; verify in week 1); supporting paragraphs for HotpotQA, 2WikiMultiHopQA and
  MuSiQue. A passage that merely contains the answer string is not an oracle; that shortcut invalidated E21.
- *Dependent variables.*
  - E01's metrics: In-Accuracy, EM, F1, retriever calls, LM calls, and self-knowledge ROC-AUC.
  - Δ(q) distribution; harm rate (Δ<0) and benefit rate (Δ>0), separately for questions answered correctly
    closed-book.
  - AUROC of each estimator for Δ>0 per level.
  - Retrieval recall@5 per level.
- *Datasets.*
  - E01's 500-question test subsets (shipped in the AdaRAGUE repository) for the reproduction.
  - Each dataset extended to 2,000 questions from the same source split for the ladder (power).
  - Disjoint 500-question dev sets for thresholds.
  - Optional seventh dataset: PopQA (long-tail; the site of the P06-vs-P22 contradiction). It runs at the three
    non-oracle levels, with Mallen et al.'s popularity gate (E41) as an external-signal control.
- *Thresholds.* Two regimes: E01-style tuned thresholds, and fixed retrieval budgets (10/30/50%) fit on dev and
  frozen.
- *Ablations.* top-k ∈ {3, 5, 10}; reranker strength (MiniLM vs bge); BM25 implementation (Elasticsearch as in
  E01 vs Pyserini).
- *Analysis.* SP, plus:
  - primary test: policy × retrieval-level interaction in a logistic mixed model;
  - secondary: per-level paired bootstrap of (gate − Always) at matched budget; Kendall τ of estimator rankings
    between levels; self-knowledge AUROC vs benefit AUROC per level.
- *Support / reject.* Support if the gate − Always difference declines across levels with a significant
  interaction (Holm-adjusted p < 0.05) and is ≤ 0 at the reranked or oracle level. Reject if the advantage is
  constant or grows. If it grows only at the gold + distractors level, the hard-distractor account is supported.

### E. Feasibility
- *Difficulty.* Moderate — pipeline engineering, no training. The base paper's code (github.com/s-nlp/AdaRAGUE,
  MIT licence) implements the uncertainty estimators, the end-to-end systems, the BM25 retriever and the exact
  question subsets.
- *Knowledge needed.* Python, vLLM/Transformers inference, Elasticsearch or Pyserini, FAISS, basic statistics.
- *GPU/VRAM.* 7-8B at 4-bit ≈ 5-6 GB + KV cache; reranker < 2 GB; E5 encoding of 21M passages ≈ 2-3 GPU-hours.
  - Ladder: 2 LLMs × 6 datasets × 2,500 q × (1 no-context draft + ≤5 levels) ≈ 150k short generations, plus 10
    samples per question for the consistency estimators ≈ 10-15 GPU-hours.
  - DRAGIN at three levels on 3,000 questions ≈ 6-12 GPU-hours (optional if time is short).
- *RAM/disk.* 32 GB RAM → IVF-PQ dense index (≈2-3 GB) and passages on disk. Elasticsearch BM25 with an 8 GB
  heap, or Pyserini's prebuilt index. About 85-120 GB of disk (`feasibility.md`). Run in the Linux boot.
- *Data/annotation.* Public datasets only; a 300-item check of the answer-matching metric.
- *Effort.* About 4 weeks for the reproduction plus the ladder, after 2 weeks of set-up.
- *Obstacles / alternatives.*
  - E01's question ids must be mapped to the source datasets to attach oracle evidence; verify in week 1.
  - Reproduction may differ from E01's numbers (BM25 implementation, quantisation); report the difference and
    use the reproduced BM25 level as the reference.
  - Full-vocabulary signals come from the HF draft backend; answers come from vLLM, using the same quantised
    checkpoint.

### F. Expected scientific contribution
- *If supported:* adaptive retrieval should be reported as an *efficiency* technique whose accuracy gains depend
  on weak retrieval. Benchmarks like E01 should report retrieval quality as a factor, and method rankings
  obtained with BM25 do not transfer to modern stacks.
- *If rejected:* adaptive retrieval has genuine accuracy value even with strong retrieval. This is consistent with
  the hard-distractor account (E53, E54) and supports P22's retriever-agnostic claim.
- *Either way:* the thesis directly extends a well-cited ACL 2025 benchmark along an axis it did not vary. With
  the optional PopQA set, it also resolves the P06/P22 contradiction.

### G. References
- Supplied: P22 (TARG), P06 (Self-RAG), P07 (CRAG), P20 (agentic RAG survey), P26 (RAW-RAG, reranking), P03 (DPR
  corpus), P05.
- External: E01 (base paper), E02, E03, E07, E21 (withdrawn claims; cautionary case), E41, E44, E53, E54, E64,
  E65.

---

## H02 — TARG's "retrieval hurts" result and its near-zero-retrieval gains do not survive a controlled replication (critical replication of P22)

*Narrowed in the third audit: E21's supporting claims were withdrawn by its author, and E55 already reports
retrieval gains for an 8B model under a standard full-corpus set-up (see the search log, Round 3). Since Option A
was re-anchored on E01, H02 is an optional 1-2-week chapter of Option A rather than its first phase.*

### A. Hypothesis and research question
- **RQ.** TARG (P22, TMLR 2026) reports that, for Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct, Always-RAG is
  below Never-RAG on every dataset (PopQA included), and that its gates gain accuracy at retrieval rates too low
  for retrieval to explain. Are these properties of the models, or of P22's evaluation set-up?
- **Hypothesis (H2).** Three parts:
  - (i) In a standard full-corpus set-up — DPR 21M-passage Wikipedia, E5-base-v2 top-5, short-answer prompt; the
    set-up in which E55 reports gains for Llama-3-8B — Always-RAG beats Never-RAG for both of P22's models on
    NQ-Open and PopQA, and does not lose on TriviaQA.
  - (ii) The reversal reported by P22 is attributable mainly to *corpus coverage*. A factorial over corpus (P22-like
    partial corpus of ~1,000-character chunks; a 500K-passage random subset; full 21M), prompt ("answer from the
    context" vs short-answer instruction) and metric (strict EM vs answer containment) has the pre-registered
    expected order of effect sizes corpus > prompt > metric. Strict EM alone is not expected to reverse the sign,
    because E55 finds gains under strict EM.
  - (iii) Once gated and Never runs share one decoding path, TARG's gated-vs-Never differences are bounded by
    π·(b−h) (retrieval rate × [benefit rate − harm rate]), so P22's gains at near-zero π (e.g., +3.0 EM at
    π = 0.001) are not reproduced.
- **Null (H2₀).** Always-RAG < Never-RAG persists in the full-corpus, short-answer cell for both models (retrieval
  genuinely hurts these models), or the near-zero-π gains reproduce under a shared decoding path.

### B. Motivation
- *Problem.* P22's claim contradicts P06, P12 and P13, where 7B models gain substantially from retrieval
  (Self-RAG's Llama2-7B PopQA 14.7 → 38.2). It also contradicts E55 (FlashRAG): with Llama-3-8B-Instruct,
  E5-base-v2, full DPR Wikipedia, top-5 and strict EM, standard RAG beats no retrieval on NQ (22.6 → 35.1),
  TriviaQA (55.7 → 58.8) and PopQA (21.7 → 36.7). E56 shows that RAG gains grow with corpus coverage of
  answer-bearing passages, and P22 indexes only "a large subset" of Wikipedia in ~1,000-character chunks. P22 also
  reports gains retrieval cannot explain: Llama TriviaQA 80.8 → 83.8 EM at π = 0.001 (≈0.5 retrieved questions),
  and NQ +3.8 at π = 0.008. This points to a decoding-path difference between its gated and Never runs.
- *Importance.* P22 is peer-reviewed and is the paper the user's repository reproduces. Its "retrieval hurts"
  result is used to motivate gating as an *accuracy* method. E21 reported a similar pattern for Llama-3.1-8B with
  a 500K-passage corpus, but its oracle-based claims have since been withdrawn by its author. That withdrawal is
  itself an example of how evaluation shortcuts create "retrieval does not help" findings. Careful replications
  of RAG claims are publishable: E36 ("The Powerless Noise") showed that the "power of noise" effect (E35)
  depends on experimental settings, and E37 reproduced CRAG.

### C. Novelty analysis
- *Contribution.* First independent replication of P22. It quantifies how much of P22's Always < Never gap each
  set-up factor explains, and adds the π·(b−h) bound check as a reporting tool for adaptive-retrieval papers.
- *Closest work.* E55 (shows the favourable cell for a similar model, but does not address P22 or attribute
  anything); E56 (corpus scaling in general); E36 (same style of critique for a different effect); E37 (CRAG
  reproduction); E21 (withdrawn); E01 (many gates, BM25, no artefact analysis).
- *Novelty evidence.* No replication or critique of P22 was found in three search rounds (search_log G01, Round 2
  queries 3 and 15, Round 3 queries 6-8). The Semantic Scholar citation list of P22 contains four papers, none a
  replication.
- *Overlap risk.* **Low-medium.** The full-corpus outcome is already expected from E55, so it is a sanity check
  rather than the contribution. The novelty lies in the factor attribution for P22 and in the bound check.

### D. Experimental methodology
- *Design.* Three crossed factors for Never- and Always-RAG, plus the TARG protocol variants V1 (P22-like
  draft-then-continue decoding) vs V2 (shared decoding path):
  - corpus (3 levels): P22-like ~1,000-character chunks, 100-character overlap, of a documented partial dump;
    a 500K-passage random subset of DPR; full DPR 21M passages;
  - prompt (2 levels): "answer based on the context" vs a chat template with an explicit short-answer instruction
    and max 32 new tokens;
  - metric (2 levels, re-scoring only): strict EM vs answer containment, with a 300-item human-checked
    local-judge validation.
- *IVs.* Corpus, prompt, metric; TARG protocol variant; gate type and threshold.
- *DVs.* The following:
  - Always − Never accuracy per cell.
  - Harm rate on questions answered correctly closed-book.
  - Answer recall@5 per corpus.
  - For TARG: observed gain vs the bound π·(b−h), and the number of answer changes on non-retrieved questions
    (must be 0 under V2).
- *Datasets / models.* NQ-Open, TriviaQA and PopQA (2,000 test questions each), as in P22. Qwen2.5-7B-Instruct and
  Llama-3.1-8B-Instruct (P22's models). E5-base-v2 (P22's retriever); BM25 as a secondary check.
- *Baselines.* P22's published numbers (Tables 1-2, S1-S2); E55's published Llama-3-8B numbers as an external
  reference for the full-corpus cell.
- *Analysis.* SP, plus:
  - logistic mixed model `correct ~ RAG × corpus × prompt × metric + (1|question)`;
  - decomposition of the Always−Never gap by factor;
  - exact test that non-retrieved answers do not change (TARG V2);
  - TOST equivalence of gated vs Never at π < 1%.
- *Support / reject.* Support if all three hold:
  - in the full-corpus, short-answer cell, Always > Never with CIs excluding 0 on NQ and PopQA for both models;
  - the corpus factor explains the largest share of the gap;
  - the near-zero-π gains disappear under V2.

  Reject if Always < Never in the full-corpus, short-answer cell for both models.

### E. Feasibility
- *Difficulty.* Low-moderate: the repo already implements TARG and EM/F1; the main work is careful pipeline
  control.
- *GPU/VRAM.* 7-8B 4-bit. 2 models × 3 datasets × 2,000 q × (2 Never + 6 Always variants + TARG V1 drafts)
  ≈ 100k short generations ≈ 6-12 GPU-hours. Indexing is shared with H01; the partial corpora are small.
- *Effort.* 3-4 weeks as a stand-alone study. As an optional chapter of Option A it takes 1-2 weeks, because it
  reuses the indexes, models and two-stage records of H01; only the P22-like partial corpus and the V1/V2
  decoding variants are new.
- *Obstacles.* P22 released no code, so its partial corpus and decoding path must be reconstructed from the paper.
  Document every assumption and contact the authors via OpenReview (L8gYtUZfVU).

### F. Expected scientific contribution
- *If supported:* corrects a peer-reviewed 2026 claim and identifies which set-up choice creates it. It also
  gives a reporting checklist: corpus coverage, prompt, metric, shared decoding path, π·(b−h) bound.
- *If rejected:* independent confirmation that retrieval hurts these models even under a standard set-up. That
  would contradict E55's numbers for a sibling model and strengthen the case for gating and robustness training
  (H15).
- Publishable either way as a reproducibility or analysis paper.

### G. References
- Supplied: P22; P06; P12; P13; P05 (evaluation immaturity).
- External: E01, E21 (withdrawn; cautionary case), E35, E36, E37, E55, E56.

---

## H03 — Instruction tuning, not model sharpness per se, degrades entropy-based retrieval gating

### A. Hypothesis and research question
- **RQ.** Is P22's finding that "entropy compresses on instruction-tuned models while the logit margin stays
  discriminative" caused by instruction tuning?
- **Hypothesis (H3).** For matched base/instruct pairs of the same model, the AUROC of prefix *entropy* for
  predicting retrieval benefit (Δ(q) > 0) drops significantly from base to instruct, while the AUROC of the
  *logit margin* changes significantly less (AUROC-drop difference > 0.03).
- **Null (H3₀).** Entropy and margin AUROC change equally (or not at all) between base and instruct versions.

### B. Motivation
- P22's central empirical claim rests on two different models (Qwen2.5-7B vs Llama-3.1-8B), confounding model
  family with "sharpness". E04 shows instruction tuning lowers entropy and worsens calibration generally; E31
  (TASR) finds logit margin separates classes ~40× better than verbalised confidence on RLHF-tuned models.
  Search-R1 (P12) and HiPRAG (P25) show base and instruct reach similar *final* behaviour after RL — so whether
  the signal difference is about tuning is unclear.

### C. Novelty analysis
- *Contribution.* A causal (within-family) test of a published claim with direct consequences for which gate
  to deploy.
- *Closest work.* E04 (generic calibration effect), E01 (many estimators, instruct model only), P22.
- *Overlap risk.* **Medium-low**; narrow scope — best as a chapter or ablation inside H01, or a short paper.

### D. Experimental methodology
- *IVs.* Model variant (base vs instruct) for 3 families (Qwen2.5-7B, Llama-3.1-8B, Mistral-7B-v0.3); signal
  (entropy, margin, small-N variance, minimum token probability); prefix length k ∈ {10, 20, 30}.
- *DVs.* AUROC/AUPRC for Δ(q) > 0 and for closed-book correctness; ECE after isotonic calibration; distribution
  statistics (mean/IQR of each signal).
- *Data.* NQ-Open, PopQA, TriviaQA; 2,000 each. Base models need few-shot prompts (5 fixed exemplars) to answer;
  the same exemplars are given to instruct models (control).
- *Controls.* Identical retrieval (E5 top-5) and decoding; prompt-format ablation (chat template vs plain).
- *Analysis.* Bootstrap CIs for AUROC differences; mixed model with family as random effect.
- *Support/reject.* Support if entropy AUROC drop exceeds margin AUROC drop by >0.03 with CI excluding 0 in ≥2
  of 3 families.

### E. Feasibility
- Low difficulty; inference only; 7B models at 4-bit (base and instruct) ≈ 5-6 GB each, run sequentially.
  ≈1-3 GPU-hours per family (4-8 in total). Effort 2-3 weeks. Risk: base models answer verbosely → use strict
  few-shot format and lenient answer matching.
- Feasibility notes (third audit): entropy must be computed over the full vocabulary, so signals come from the
  Hugging Face backend (`output_scores`), not from vLLM's top-k log-probabilities. Official 4-bit checkpoints
  exist for the instruct models but not for all base models, so both variants are loaded with the same
  bitsandbytes NF4 quantisation. Otherwise the quantisation method would be confounded with instruction tuning.

### F. Expected scientific contribution
- Clarifies *why* gate choice matters and gives a model-selection rule for training-free gates. If null: the
  entropy/margin difference is family-specific, not a general effect of instruction tuning — still informative.

### G. References
- Supplied: P22, P12, P25, P06. External: E04, E31, E01.

---

## H04 — Post-retrieval evidence scores predict retrieval benefit better than pre-retrieval uncertainty

### A. Hypothesis and research question
- **RQ.** Which signal better predicts whether retrieval will help a given question: the model's uncertainty
  before retrieval or the quality of the retrieved evidence?
- **Hypothesis (H4).** A cross-encoder reranker's top-1 relevance score (post-retrieval, model-agnostic) predicts
  Δ(q) > 0 with higher AUROC than prefix logit-margin uncertainty (pre-retrieval), and a two-feature combination
  outperforms both (ΔAUROC ≥ 0.02).
- **Null (H4₀).** No difference in AUROC between the two signal families; no complementarity.

### B. Motivation
- CRAG (P07) gates on evidence quality *after* retrieving; TARG (P22) gates on model uncertainty *before*
  retrieving; Self-RAG (P06) learns both. P22's quadrant (b) ("uncertain but retrieval harmful": 10-20%) is
  exactly where evidence quality, not uncertainty, matters. E37 shows CRAG's T5 evaluator relies on entity
  alignment and fails to transfer — a generic reranker may be the better, model-agnostic evidence signal.

### C. Novelty analysis
- *Closest.* E03 (CIKM 2026) compares retrieval-signal, answer-based and consistency predictors and adds
  internal-state probing; E02 includes BM25-score routers; E23 uses parametric knowledge as post-retrieval
  confidence.
- *Difference.* Cross-encoder scores vs logit-margin gates at 7-8B on full-Wikipedia retrieval, measured *as a
  function of retrieval quality* (couples to H01).
- *Overlap risk.* **Medium-high** — E03 covers much of this. Recommended only as a secondary analysis inside
  H01 (it needs the same runs), not as a standalone thesis.

### D. Experimental methodology
- Same runs as H01 (no extra generation): features = margin, entropy, variance (pre); reranker top-1 score,
  top-1−top-2 gap, BM25 top score (post). DV = Δ(q). Logistic regression with cross-validation; AUROC with
  bootstrap CIs; budget-matched accuracy when each signal is used as a gate. Cost accounting includes the
  retrieval needed to compute post-retrieval signals (E02's cost decomposition).

### E. Feasibility
- Very low marginal cost if run with H01 (reranker scores computed anyway): 1-2 weeks of analysis.

### F. Expected scientific contribution
- Practical guidance on when to pay for a probe retrieval vs a no-context draft. Negative result (uncertainty ≥
  evidence score) would support training-free pre-retrieval gating.

### G. References
- Supplied: P07, P22, P06, P26. External: E03, E02, E23, E37.

---

## H05 — Method rankings change on questions the model cannot answer from memory

### A. Hypothesis and research question
- **RQ.** Do conclusions about RAG methods depend on questions the LLM already knows?
- **Hypothesis (H5).** When RAG methods (Never, Always, adaptive gating, a prompted agent, and an RL-trained search
  agent) are evaluated separately on the subset of questions the *same* model answers correctly closed-book
  (pass@10 ≥ 1, "memorised") and the complementary "non-memorised" subset, (a) the ranking of methods differs
  between the two subsets (Kendall τ < 0.6) and (b) the advantage of adaptive gating over Always-RAG reported on
  the full set disappears or reverses on the non-memorised subset.
- **Null (H5₀).** Rankings are stable across subsets (τ ≥ 0.8) and gaps are the same size.

### B. Motivation
- ViDoRe V3 (P29) finds 48.6% of queries answerable closed-book; DeepResearcher (P14) filters pass@10-answerable
  training questions to force genuine search; P22's quadrant (d) holds 70-89% of queries. Aggregate scores mix
  two populations with opposite needs: retrieval can only *harm* the memorised subset and only *help* the
  other. E24 shows parametric knowledge confounds RAG evaluation on public facts. Metric choice also flips
  conclusions (P12: CoT < direct under EM; P25 uses cover-EM; P14 uses LLM judge).

### C. Novelty analysis
- *Contribution.* A re-evaluation showing whether published claims (adaptive > always; agentic > RAG) survive
  model-specific memorisation stratification, plus metric-sensitivity analysis (EM / cover-EM / F1 / LLM judge).
- *Closest.* E24 (canaries), E23 (knowledge-boundary quadrants), P29 (easy/hard split with 6 LLMs, not
  model-specific), P14 (training-set filtering only).
- *Round-2 note.* E21 (Mar 2026) already splits questions per model into known/unknown by closed-book EM, but
  uses the split diagnostically for plain RAG with small models; it does not compare RAG *methods* or test
  ranking changes. H05 must cite E21 and present its split as the same instrument applied to a different question.
- *Round-3 note.* E61 (SeedRG, May 2026) shows that removing knowledge leakage widens the accuracy spread between
  graph-RAG methods (≈3% → 10-18%) and changes which differences are visible, using synthetic entity-replaced
  questions and proprietary readers. H05's remaining slice is *model-specific* stratification of existing
  benchmarks for adaptive and RL-agent methods with open 7B models. (E21's closed-book split is unaffected by its
  oracle correction.)
- *Overlap risk.* **High.** The stratification idea is known (E21, E23, E24) and E61 already shows that leakage
  changes method comparisons; the model-specific ranking-change test for adaptive and agentic methods is not
  found.

### D. Experimental methodology
- *IVs.* Subset (memorised / non-memorised, defined per model by 10 samples at T=0.7, plus a stricter
  pass@1-greedy definition as sensitivity); method; metric.
- *DVs.* Accuracy per subset; Kendall τ between subset rankings; gate-vs-Always difference per subset.
- *Methods.* Never, Always (E5 top-5), TARG-margin (repo), a prompted IRCoT-style agent, and released
  Search-R1-3B/7B checkpoints (P12) — all with Qwen2.5-7B-family models to keep the parametric knowledge
  comparable; Search-R1 is itself Qwen2.5-based.
- *Data.* NQ, TriviaQA, PopQA, HotpotQA, 2Wiki (2,000 each).
- *Analysis.* Per-subset bootstrap CIs; permutation test for ranking change; report how much of each method's
  headline gain comes from each subset.
- *Support/reject.* Support if τ < 0.6 on ≥2 datasets or the gate advantage changes sign with CI excluding 0.

### E. Feasibility
- Moderate. 10 closed-book samples per question are cheap (short outputs). Search-R1 3B fits in fp16 (~7 GB);
  7B in 4-bit. ≈15-25 GPU-hours total. 5-6 weeks.
- Obstacle: Search-R1's retrieval server loads a flat E5 index of Wikipedia-18 (about 64 GB), which does not fit
  in 32 GB RAM. Serve the agents from the shared IVF-PQ index (or BM25) and re-check Search-R1's reported EM on two
  datasets before stratifying.

### F. Expected scientific contribution
- An evaluation methodology contribution: RAG papers should report non-memorised-subset results. If rankings
  are stable, that is reassuring evidence that aggregate benchmarks are adequate.

### G. References
- Supplied: P29, P14, P22, P12, P13, P25, P05. External: E21, E23, E24, E61.

---

## H06 — Structured memory helps weak readers; raw-history retrieval helps strong readers

### A. Hypothesis and research question
- **RQ.** Does the best memory representation for long-conversation QA depend on the reader model's capability?
- **Hypothesis (H6).** There is a crossover interaction between reader size and memory representation: for small
  readers (≤3B), retrieval over LLM-extracted atomic facts (or facts + raw) yields higher accuracy than
  retrieval over raw dialogue windows (RAW-RAG), whereas for 7-8B (and stronger) readers raw windows are equal
  or better — i.e., the sign of (facts − raw) flips as reader size grows.
- **Null (H6₀).** The facts−raw difference is constant across reader sizes (no interaction).

### B. Motivation
- RAW-RAG (P26) beats 12 agentic-memory systems with GPT-4o-mini / GPT-4.1-mini / DeepSeek-V4-Flash /
  Qwen3.5-35B readers and finds atomic facts cost −19.62 points — but explicitly flags that explicit state
  maintenance might help *weaker* readers. AtomMem (E10) reports the opposite (atomic facts ≫ raw) with a
  full-history baseline. The two results disagree on representation and differ in reader and baseline — a
  reader-capability interaction is the most parsimonious explanation. P09's "-Origin" ablation (graph
  summaries without source text did not hurt under an LLM judge) and P10's summaries point the same way.
- *Prior evidence on reader dependence (third audit).* E57 (LongMemEval, ICLR 2025) compared memory values
  (sessions, rounds, summaries, extracted facts) with GPT-4o, Llama-3.1-70B and Llama-3.1-8B readers. Splitting
  sessions into rounds helped GPT-4o but not Llama-3.1-8B, fact-augmented keys helped across readers, and
  Llama-3.1-8B degraded beyond about 3k retrieved tokens. E58 (SeCom, ICLR 2025) found segment-level memory best
  for both GPT-3.5-Turbo and Mistral-7B. So a reader dependence has been seen once, with one small reader against
  two large ones, and not seen once for granularity. Neither paper covers readers of 3B or fewer, a size ladder
  within one family, or a tuned raw baseline.

### C. Novelty analysis
- *Contribution.* First within-family reader-size ladder (Qwen2.5 1.5B → 3B → 7B → 14B, plus Llama-3.1-8B) crossed
  with memory representation. It uses a tuned raw-retrieval baseline (dense + reranker, P26's recipe) and a fixed
  embedder, and decomposes accuracy into evidence coverage vs utilisation (P26's metrics).
- *Closest.* E57 (reader-dependent memory value, three readers, no ≤3B readers); E58 (granularity consistent
  across two readers); P26 (one strong-reader regime); E10 (fixed reader, weak raw baseline); E38
  (capability-dependent trust in stale memory, not representation); E63 (hidden confounds such as embedder
  choice); E11/E12 (granularity in open-domain QA).
- *Overlap risk.* **Medium.** E57 already reports a partial reader × representation interaction, so the claim of a
  "first factorial study" made in rounds 1-2 is withdrawn. The thesis must present H06 as a systematic extension
  to small readers, and as a test of whether E57's single-reader contrast generalises.

### D. Experimental methodology
- *IVs.* Reader: Qwen2.5-1.5B, 3B, 7B-Instruct, Llama-3.1-8B-Instruct (optionally Qwen2.5-14B in 4-bit as an
  upper point). Representation: raw 256-token windows (RAW-RAG recipe: retrieve 128 → rerank → top-15); atomic
  facts extracted once by a fixed 7B extractor; raw + facts; session summaries.
- *DVs.* LLM-judged accuracy following each benchmark's protocol *and* a ground-truth-overlap metric (F1) as
  robustness; coverage (gold evidence present) and utilisation (accuracy | covered).
- *Data.* LoCoMo (1,540 non-adversarial Qs over 10 conversations); LongMemEval-S (500 Qs) as replication.
- *Controls.* Same embedder (e.g., bge-base / e5-base) and reranker for all representations (E63: embedder
  choice alone moves accuracy by about 6 points); fixed token budget for the retrieved context (2k and 4k tokens,
  below the ~3k-token point where E57 saw Llama-3.1-8B degrade, and just above it); extraction model fixed across
  readers (so only the reader varies).
- *Judge.* A local judge (Qwen2.5-14B-Instruct 4-bit or Llama-3.1-8B) validated against 200 human-checked items
  (Cohen's κ reported); avoids paid APIs.
- *Analysis.* Logistic mixed model accuracy ~ reader × representation + (1|question); test the interaction;
  coverage/utilisation decomposition per cell.
- *Support/reject.* Support if the interaction is significant and facts−raw is >0 for the smallest reader and
  ≤0 for the largest (CIs). Reject if one representation dominates at all sizes.

### E. Feasibility
- Moderate.
  - *Extraction:* LoCoMo ≈ 10 conversations × ~600 turns → a few thousand LLM calls with a 7B model (≈1-2
    GPU-hours). LongMemEval-S (500 histories of ~115k tokens) was missing from the earlier estimate. Extract facts
    only for the replication contrast, deduplicate sessions that recur across histories, and budget ≈3-6
    GPU-hours.
  - *Reading:* 5 readers × 4 representations × 2 budgets × 1,540 LoCoMo questions, plus the LongMemEval-S
    contrast ≈ 63k generations with 2-4k-token prompts ≈ 8-12 GPU-hours.
  - *Judging:* ≈63k short calls with a 14B 4-bit judge ≈ 3-5 GPU-hours.
  - *Totals:* 15-25 GPU-hours; VRAM ≤ 12 GB at 4-bit; 6-8 weeks.
- Obstacles: judge reliability → human validation subset. LoCoMo's gold answers may themselves contain errors → the 200-item
  validation also checks the gold answer, and questions with wrong gold answers are reported and excluded in a
  sensitivity analysis. P26's code is public (github.com/Litmeb/RAW-RAG) and can be adapted.

### F. Expected scientific contribution
- Explains a live contradiction (E10 vs P26) and tests whether E57's single-reader contrast is a general
  size effect. Yields a design rule: choose memory representation by reader capability. If null, RAW-RAG's
  simplicity holds even for small readers — a strong, practically useful negative result for edge/on-device
  assistants.

### G. References
- Supplied: P26, P09, P10, P11, P05. External: E10, E11, E12, E38, E39, E57, E58, E63.

---
## H07 — Training-free per-call gating can remove over-search from RL-trained search agents

### A. Hypothesis and research question
- **RQ.** Can a training-free, inference-time uncertainty check before each <search> call reduce redundant searches
  of an RL-trained agent without the RL process-reward training that HiPRAG requires?
- **Hypothesis (H7).** Applying a pre-search check — draft the sub-query's answer without retrieval and skip the
  search when the logit margin exceeds a threshold calibrated on dev — to released Search-R1 checkpoints reduces
  search calls by ≥25% with ≤1 point cover-EM loss, while giving <10% reduction for HiPRAG checkpoints (already
  trained to avoid over-search).
- **Null (H7₀).** Per-call gating reduces searches only at a cost of >1 point accuracy, or affects both agents
  equally.

### B. Motivation
- HiPRAG (P25) reports >27% over-search in prior RL agents and fixes it with RL process rewards judged by
  GPT-4.1-mini / GPT-5-mini (4×A100). Search-R1 (P12) rewards only the outcome. TARG (P22) and TASR (E31) show
  that logit margins are a usable training-free signal for single-shot gating and iterative stopping. E33
  warns that confidence in multi-turn agents is inflated by text copied from retrieved documents — so whether
  margins remain reliable *inside* RL agents is an open, testable question. P25 also shows under-search (USR
  29-50%) remains the bigger error.

### C. Novelty analysis
- *Contribution.* Inference-only alternative to process-reward RL; plus a measurement contribution: agreement
  between HiPRAG's knowledge-based over-search label and a counterfactual label (remove the search, re-run,
  check whether the final answer changes).
- *Closest.* E31 TASR (training-free stopping, not per-call pre-search gating, not RL agents); E32 (trained 2B
  stopping judge on Search-R1: −3.7% calls, −0.6 EM); E17 β-GRPO and P25 (training-time).
- *Overlap risk.* **Medium-high** — closely adjacent 2026 work; differentiation = pre-search gating on RL
  checkpoints + counterfactual labelling.

### D. Experimental methodology
- *IVs.* Agent (Search-R1-3B/7B base/instruct; HiPRAG-3B/7B); gate signal (margin, entropy, variance on the
  sub-query draft); threshold/budget.
- *DVs.* Cover-EM and EM; searches per question; over-search rate under (i) HiPRAG-style knowledge-based label
  and (ii) counterfactual label; latency.
- *Data.* The 7 Search-R1 benchmarks (NQ, TQA, PopQA, HotpotQA, 2Wiki, MuSiQue, Bamboogle), 1,000 sampled
  questions each (all 125 of Bamboogle).
- *Tools.* Released checkpoints (HF), Search-R1 retrieval server (E5 + Wikipedia-18) or FlashRAG; local judge
  only if needed for labels (prefer rule-based counterfactual).
- *Baselines.* Ungated agent; random skipping at matched rate; E31-style stopping rule; max-turn caps.
- *Analysis.* SP; cost–accuracy frontiers; Cohen's κ between over-search label types.
- *Support/reject.* As stated in H7.

### E. Feasibility
- Moderate (needs care with the agent loop: intercept each <search>, run the draft, decide). 3B fp16 ≈ 7 GB;
  7B 4-bit ≈ 5 GB; E5 index RAM as in H01 (IVF-PQ). ≈20-30 GPU-hours. 7-8 weeks.
- Obstacle: index memory (Search-R1's flat index needs about 64 GB RAM; use the shared IVF-PQ index); agent prompt formats differ between Search-R1 versions and HiPRAG (use each repo's
  inference script).

### F. Expected scientific contribution
- If supported: cheap efficiency gains for deployed RL agents and evidence that RL agents' uncertainty is still
  usable. If rejected: shows RL-trained agents' token confidence is unreliable (supports E33) — motivating
  training-time solutions like P25.

### G. References
- Supplied: P25, P12, P22, P15, P21. External: E31, E32, E33, E17.

---

## H08 — Most explicit reasoning text in RL search agents is unnecessary on single-hop QA

### A. Hypothesis and research question
- **RQ.** How much of an RL-trained search agent's accuracy depends on its explicit <think> text?
- **Hypothesis (H8).** Capping the thought budget of Search-R1/HiPRAG agents to 0-16 tokens per step (keeping
  <search> and <answer> unconstrained) reduces generated tokens by ≥60% with ≤1 point EM loss on single-hop QA,
  but costs ≥3 points on multi-hop QA (MuSiQue, 2Wiki).
- **Null (H8₀).** Thought caps hurt single- and multi-hop equally (or not at all).

### B. Motivation
- LatentRAG (P27) attributes ~90% of agentic latency to thought and sub-query generation and replaces them with
  latent tokens via SFT on 2×H100. A training-free test of whether the thoughts matter is missing. P21 lists
  reasoning-depth control as a key efficiency direction. E14 shows 2 retrieval iterations recover 95% of gains
  for a local 7B pipeline.

### C. Novelty analysis
- *Closest.* E19 TeaRAG (trained), E20 BCAS (design decisions under budgets), E14 (pipeline ablations), P27.
- *Overlap risk.* **Medium**; narrow and quick, best as one chapter alongside H07 (shared infrastructure).

### D. Experimental methodology
- Thought cap via logits processor (force "</think>" after N tokens) N ∈ {0, 16, 64, unlimited}; agents and
  datasets as H07; DVs: EM, tokens, latency (vLLM), number of searches, query quality (recall@3 of retrieved
  supporting passages on HotpotQA/2Wiki). Interaction test hop-type × cap.

### E. Feasibility
- Low-moderate; inference only; ≈10-15 GPU-hours; 3-4 weeks (shares H07's harness).

### F. Expected scientific contribution
- Shows whether latent-reasoning training (P27) is necessary or whether simple decoding constraints capture most
  of the efficiency, and where reasoning text matters.

### G. References
- Supplied: P27, P12, P25, P21. External: E14, E19, E20.

---

## H09 — The GraphRAG advantage in agentic-search benchmarks is largely a corpus-scope effect

### A. Hypothesis and research question
- **RQ.** How much of the reported dense-vs-graph gap on multi-hop QA is due to graph structure rather than to
  graph backends searching a smaller, gold-containing corpus?
- **Hypothesis (H9).** When dense retrieval is given the same corpus scope as the graph backend (per-question
  context or pooled dataset corpus), the single-shot multi-hop advantage of HippoRAG 2 over dense RAG shrinks from
  the ~27 Contain-EM points reported in P24 to ≤8 points.
- **Null (H9₀).** The advantage remains ≥20 points under matched corpora.

### B. Motivation
- P24 states (Appendix B) that GraphRAG backends use "the context of each question as the document", while dense
  RAG retrieves from the 21M-passage Wikipedia dump. HippoRAG 2 (P11) — same corpus for all — finds
  −0.2 to +9.5 F1 differences; E08 finds 70.3 vs 67.0 on MultiHop-RAG. Contradiction C3.

### C. Novelty analysis
- *Contribution.* A corrective replication quantifying the confound in a 2026 benchmark.
- *Closest.* E08 (same-corpus comparisons), P11.
- *Overlap risk.* **Medium**; novelty limited to the critique (the general "small graph advantage under matched
  corpora" is already known).

### D. Experimental methodology
- Corpus scope ∈ {per-question context, pooled dev corpus (~10k-100k passages), full Wikipedia} × backend
  ∈ {dense E5, BM25, HippoRAG 2 with a local 7-8B OpenIE extractor} × agent ∈ {single-shot, Search-o1-style
  prompted}; HotpotQA, 2Wiki, MuSiQue (1,000 each); Qwen2.5-7B reader; Contain-EM and F1. HippoRAG 2 cannot index
  full Wikipedia on 16 GB — use pooled corpora only for the graph backend, all three scopes for dense.

### E. Feasibility
- Moderate-high effort: OpenIE over 10k-100k passages with a 7B model ≈ 10-40 GPU-hours. 7-9 weeks.

### F. Expected scientific contribution
- Benchmark-methodology correction; guidance that graph-vs-dense comparisons must fix corpus scope.

### G. References
- Supplied: P24, P11, P26, P08, P10, P13. External: E08, E09, E29.

---

## H10 — Graph-RAG "wins" under LLM-judge preference do not survive ground-truth scoring

> **Status after the second novelty audit: COVERED — dropped from the recommendation.** E45 (*How Significant Are
> the Real Performance Gains? An Unbiased Evaluation Framework for GraphRAG*, 2025) already shows that GraphRAG gains
> reported under LLM judges shrink or vanish once position, length and trial biases are removed. The write-up below
> is kept for traceability only.

### A. Hypothesis and research question
- **Hypothesis (H10).** For the same answers produced by LightRAG and naive RAG on questions that have reference
  answers, LLM-judge pairwise preference (comprehensiveness/diversity/overall) favours LightRAG, while
  ground-truth metrics (answer F1, claim-level support against gold evidence) do not; the preference gap
  correlates with answer length (r > 0.3).
- **Null.** Judge preference and ground-truth agree (rank correlation ≥ 0.7) and length explains no variance.

### B. Motivation
- P08/P09 report 54-86% judge win rates without ground truth (GPT-4o-mini both generates and judges in P09);
  P11 finds LightRAG at 6.6 avg F1 under ground truth. P09's -Origin ablation suggests the judge does not reward
  faithfulness.

### C. Novelty analysis
- *Closest.* E08 (both QA and summarisation regimes), general LLM-judge bias literature.
- *Overlap risk.* **Medium**; incremental unless the length/faithfulness mechanism is shown cleanly.

### D. Experimental methodology
- Build LightRAG and naive RAG over a small corpus with a local 7B LLM (e.g., MultiHop-RAG news corpus or a
  QASPER subset with gold answers); generate 300-500 answers per system; score with (i) a local judge in
  P09's protocol (position-swapped), (ii) F1/EM vs gold, (iii) NLI-based claim support (e.g., a DeBERTa-v3 NLI
  model); length-controlled re-judging (truncate to equal length).

### E. Feasibility
- Moderate; graph indexing with a 7B model over ~2k-5k chunks ≈ 5-10 GPU-hours. 5-6 weeks.

### F. Expected scientific contribution
- Evidence on evaluation validity for structured RAG; if judge and ground truth agree, it supports
  judge-based evaluation for global questions.

### G. References
- Supplied: P08, P09, P11, P05, P26. External: E08, E45 (covers this hypothesis).

---

## H11 — Does a reranker flatten or steepen the context-scaling curve of small-model RAG? (precision vs hard-negative accounts)

*Reframed in the third audit: two peer-reviewed 2025 papers (E53, E54) predict the opposite of the original
H11 prediction.*

### A. Hypothesis and research question
- **RQ.** How does a cross-encoder reranker change the accuracy-vs-retrieved-context curve of a 7-8B reader?
- **Two competing predictions** (pre-registered; the study is designed to separate them):
  - *Precision account (H11-P; P18, P26).* Reranking moves the relevant passages to the front. With reranking,
    the curve reaches its plateau at ≥4× fewer passages and at a higher maximum, and the decline at large budgets
    is smaller.
  - *Hard-negative account (H11-H; E53, E54).* Reranking also promotes the most convincing non-relevant passages.
    Beyond the first few passages, the reranked curve therefore declines *faster* than the unreranked one.
- **Null (H11₀).** Curves have the same shape, plateau location and decline with and without reranking.

### B. Motivation
- P18 (ICLR 2025) derives RAG inference-scaling laws for Gemini 1.5 Flash only. It explicitly states that how
  scaling changes "in the presence of such a refining component [re-ranking] remains unknown".
- P26 finds that final-k from 5 to 60 makes little difference *with* reranking; FiD (P04) saw monotone gains for
  fine-tuned readers.
- E53 (ICLR 2025; Gemma-2-9B, Mistral-Nemo-12B and others, up to ~40 passages) finds an inverted-U curve with
  strong retrievers and near-monotone curves with BM25, attributed to hard negatives.
- E54 (ACL 2025) finds that adding the bge-reranker-v2-m3 cross-encoder increases the distracting effect of the
  remaining irrelevant passages, and E62 isolates semantic competition from context length for small readers.
- E25 shows that reranking more documents can lower recall.
- So the published evidence points in both directions, and no study has crossed a cross-encoder reranker with
  context budget for open 7-8B readers.

### C. Novelty analysis
- *Closest.* E53 (retriever strength × number of passages, open readers, no cross-encoder, ≤8k tokens); E54
  (reranker increases distraction, no budget curves); P18 (no reranker, one proprietary model); E62 (≤2.7B
  readers, SQuAD); E25/E26 (reranker behaviour, not RAG curves); E27 (long context vs RAG).
- *Difference.* A cross-encoder reranker vs the same candidate pool unreranked. Budgets up to 100 passages
  (~14k tokens) for 7-8B readers with ≥32k context. P18's curve fit. A design in which, at the largest budget,
  both conditions contain *exactly the same passages*, so selection and ordering effects separate.
- *Overlap risk.* **Medium-high.** E53 answers a closely related question with a different "quality"
  manipulation. The open slice is the cross-encoder × budget interaction and the adjudication between the two
  accounts.

### D. Experimental methodology
- *IVs.*
  - Budget: k ∈ {1, 2, 5, 10, 20, 50, 100} 100-word passages (≈0.15k-14k tokens).
  - Reranker: none vs bge-reranker-v2-m3, reranking a fixed pool of the top-100 E5 candidates. At k = 100 the two
    conditions contain identical passages, so only order differs.
  - Reader: Qwen2.5-7B-Instruct, Llama-3.1-8B-Instruct.
  - Passage order: P18's reversed order (best nearest the question) as primary; original order as an ablation.
- *DVs.* EM/F1/containment; recall and NDCG of the context; fitted curve parameters (P18's sigmoid-in-log-tokens
  form): plateau location (tokens to 95% of the maximum), peak, and slope after the peak; the share of
  hard-negative passages per budget (E54's distracting-effect measure on a 300-question subset).
- *Data.* NQ-Open, HotpotQA and MuSiQue (1,000 each), retrieval over DPR Wikipedia-18.
- *Ablations, run on a 300-question subset of two datasets:*
  - MiniLM reranker;
  - DRAG with 1-4 demonstrations (P18);
  - a ≈28k-token point (200 passages from a 200-candidate pool).
- *Analysis.* Fit P18's functional form per condition. Bootstrap CIs on plateau, peak and post-peak slope. Mixed
  model `correct ~ reranker × log(tokens) + (1|question)`. Holm across datasets.
- *Support / reject.* Support H11-P if, with reranking, the plateau comes ≥4× earlier and the post-peak slope is
  shallower (CIs exclude 0). Support H11-H if the reranked post-peak slope is steeper. A null on both is
  reportable.

### E. Feasibility
- Moderate. The KV cache of Llama-3.1-8B is 128 KiB per token, so ≈2 GiB at 14k tokens. With ≈5.5 GB of 4-bit
  weights this fits at batch 2-8.
- Main grid: 3 datasets × 1,000 q × 2 rerankers × 2 readers, with a ≈26k-token prompt sum per question across
  budgets ≈ 310M prompt tokens ≈ 15-25 GPU-hours with vLLM. Ablations add ≈5-10 GPU-hours, giving 20-35 in total.
- The original grid (3 rerankers × 2 strategies × 4 datasets × a 32k point) would need ≈60-100 GPU-hours and was
  trimmed in the third audit.
- Requires vLLM (native in the Linux boot); the HF backend is too slow for long prompts. 6-8 weeks.

### F. Expected scientific contribution
- Decides between two published accounts of how retrieval quality interacts with context size. It extends RAG
  scaling laws to open 7-8B models with a reranker (the open question in P18). It also gives a practical rule
  for allocating limited context in on-device RAG.

### G. References
- Supplied: P18, P26, P22, P04, P29. External: E25, E26, E27, E53, E54, E62.

---

## H12 — The dense-retrieval deficit in RAG grows with the number of conjunctive constraints

### A. Hypothesis and research question
- **RQ.** Do the theoretical limits of single-vector retrieval (LIMIT, P19) show up as *answer-accuracy* failures
  in end-to-end RAG, and do they grow with the number of constraints a question combines?
- **Hypothesis (H12).** In end-to-end RAG with a 7-8B reader, the answer-accuracy gap between BM25 or hybrid
  retrieval and single-vector dense retrieval increases with the number of explicit constraints in the question.
  The gap grows as constraints go from 1 to 2 to 3 conjunctions or negations, as the single-vector capacity limit
  predicts. It shrinks or reverses for paraphrased questions, where lexical matching loses its advantage. A
  multi-vector retriever (ColBERT-style) or a cross-encoder reranker closes most of the gap.
- **Null (H12₀).** The dense-vs-lexical accuracy gap is independent of constraint count (no retriever × constraint
  interaction).

### B. Motivation
- LIMIT (P19, ICLR 2026) proves that single-vector embeddings cannot realise all top-k combinations. On its
  dataset, BM25 is near-perfect, single-vector models stay below 20% recall@100, and multi-vector ColBERT is much
  better. With synonyms, BM25 drops sharply.
- P30 shows that modern encoders under-serve lexical matching. P23 and E13 show lexical interfaces winning for
  agents. P02 and P03 found BM25 better on entity-centric FEVER and lexical SQuAD.
- QUEST (E42) and BoolQuestions (E43) show dense retrievers struggling with conjunction and negation, but only at
  the *retrieval* level.
- Whether the combination mechanism costs *answers* once an LLM reader is added is untested. The reader could
  compensate, for example by filtering passages that only partly match. P19's authors list the RAG consequence as
  open (no QA-accuracy link is given).

### C. Novelty analysis
- *Contribution.* First end-to-end RAG study that varies the number of constraints in a controlled way and
  measures the retriever × constraint interaction in answer accuracy. It also tests whether the reader or a
  reranker absorbs the retrieval deficit.
- *Closest.* P19 (retrieval only); QUEST (E42) and BoolQuestions (E43) (retrieval-level set/boolean queries);
  set-based dense retrieval on QUEST, e.g. LogiCoL (arXiv:2505.19588, retrieval-level); E13/E16 (lexical agents);
  E14 (hybrid vs routing); E22.
- *Evidence for novelty.* Three rounds of searches, including round-3 queries 18-19 on LIMIT follow-ups and
  QUEST-based RAG, found only retrieval-level or theoretical follow-ups.
- *Overlap risk.* **Medium-high.** Retrieval-level analyses exist and the direction may be predictable. The
  contribution is the size of the end-to-end effect and whether the reader or a reranker absorbs it.

### D. Experimental methodology
- *Question sets with known constraint counts, no manual annotation:*
  - (a) QUEST (E42). Its 3,357 queries are composed automatically from Wikipedia category names with implicit
    intersection, union and difference. The set-operation template of each query fixes its number of
    constraints, so no annotation is needed; verify the metadata field in week 1.
  - (b) A synthetic LIMIT-style RAG set built with a script: about 50k short "person likes X" documents (P19's
    format), with questions that require all people satisfying k = 1, 2 or 3 attributes, and a synonym-paraphrase
    variant (as in P19).
- *Retrievers.* BM25; E5-base-v2; BGE-M3 (dense); hybrid BM25 + E5 with reciprocal-rank fusion; ColBERT-style
  multi-vector (GTE-ModernColBERT or ColBERTv2); E5 + bge-reranker-v2-m3.
- *Reader.* Qwen2.5-7B-Instruct (Llama-3.1-8B-Instruct as replication), asked to list all qualifying entities
  from the top-20 retrieved documents (truncated to 512 tokens each).
- *DVs.* Retrieval recall@20 and answer set-F1, precision and recall per constraint count; exact match for the
  synthetic set.
- *Analysis.* Mixed model `setF1 ~ retriever × constraints + (1|question)`; per-cell paired bootstrap; the slope of
  the dense-minus-BM25 gap across constraint counts, with CIs; mediation-style decomposition of the gap into
  retrieval recall vs reader errors.
- *Support / reject.* Support if the BM25 (or hybrid) − dense gap in answer set-F1 increases with constraint count
  (significant interaction, Holm-adjusted) on both question sets and narrows under paraphrase. Reject if the
  interaction is absent or the reader removes the retrieval gap.

### E. Feasibility
- *Difficulty.* Low-moderate. Corpora are small (QUEST's document collection; a 50k synthetic corpus), so all
  indexes fit in RAM.
- *GPU/VRAM.* Encoders ≤600M parameters; a ColBERT index of a few hundred thousand documents fits in 32 GB RAM;
  7-8B reader at 4-bit with ~10k-token prompts. About 6 retrievers × ~4k questions ≈ 24k reader calls ≈ 5-10
  GPU-hours.
- *Data/annotation.* Public data and a generated synthetic set; no manual annotation.
- *Effort.* 5-6 weeks; the synthetic generator and the set-answer evaluation are the main engineering.
- *Obstacles.* QUEST answer sets can be large, so cap or stratify by answer-set size and report it. Lexical models
  fail on synonyms, so the paraphrase variant is part of the design, not a threat.

### F. Expected scientific contribution
- Connects a theoretical retrieval limit to downstream RAG accuracy and gives an actionable rule for when to add
  sparse, hybrid or multi-vector retrieval. If null, the reader or a reranker absorbs the limit in practice — a
  useful negative result for RAG practitioners.

### G. References
- Supplied: P19, P30, P23, P02, P03, P16. External: E13, E14, E16, E22, E42, E43.

---

## H13 — Q-RAG's learned Q-values are a calibrated "enough evidence" signal

### A. Hypothesis and research question
- **Hypothesis (H13).** The Q-value of the next best chunk in a released Q-RAG checkpoint predicts whether all
  supporting facts have already been collected (AUROC ≥ 0.80), and threshold-based early stopping reduces the
  number of retrieved chunks by ≥30% at ≤1 point answer-F1 loss with a frozen 7B reader on HotpotQA/MuSiQue.
- **Null.** AUROC ≤ 0.65 and stopping costs >2 F1 points at the same reduction.

### B. Motivation
- Q-RAG (P28, ICLR 2026) trains only the embedder with value-based RL on one A100 (≤12 h) and analyses Q-value
  early stopping only post hoc against gold supports (App. B). Stop-RAG (E30) trains a separate value-based
  stopper; TASR (E31) stops training-free. Whether Q-RAG's own value function is calibrated is untested and
  directly links RL retrieval with adaptive-retrieval budgeting (P22).

### C. Novelty analysis
- *Closest.* P28 App. B (early/late stopping rates), E30, E31.
- *Overlap risk.* **Medium**; narrow.

### D. Experimental methodology
- Released Q-RAG checkpoints (gte-multilingual-base / e5-large) on HotpotQA and MuSiQue dev (1,000 each);
  log Q-values per step; labels from gold supporting facts; isotonic calibration on half the data; reader
  Qwen2.5-7B-Instruct for answers; compare with fixed budgets 2-5 and with TASR-style stopping.

### E. Feasibility
- Low: embedders ≤560M parameters; inference only; ≈3-5 GPU-hours; 3-4 weeks. Checkpoints verified in the third
  audit: the Hugging Face organisation `Q-RAG` hosts `qrag-ft-e5-on-hotpotqa`, `qrag-ft-e5-on-musique` and
  `qrag-ft-gte-on-hotpotqa_musique`; code at github.com/griver/Q-RAG. Optional: retrain Q-RAG with a 110M
  contriever on 16 GB to test RL vs a supervised multi-step retriever (adds risk).

### F. Expected scientific contribution
- Shows whether RL-trained retrievers provide a free stopping signal, unifying multi-step retrieval and
  adaptive-retrieval budgeting.

### G. References
- Supplied: P28, P22, P06. External: E30, E31.

---

## H14 — Retrieval need is model-specific: LLMs disagree on which questions benefit from retrieval

*Added after the second novelty audit.*

### A. Hypothesis and research question
- **RQ.** Is "this question needs retrieval" a property of the question, or of the question–model pair?
- **Hypothesis (H14).** For the same questions and the same retrieved passages, the per-question retrieval benefit
  Δ(q) = correct_RAG − correct_noRAG agrees only weakly across LLM families (Cohen's κ < 0.4 on Δ > 0), clearly
  below their agreement on closed-book correctness. Consequently (a) a retrieval gate or router calibrated on one
  model's Δ labels loses ≥ 0.10 AUROC when applied to another family, and (b) question-only (LLM-independent)
  routers are bounded by cross-model agreement and underperform a model-specific logit-margin gate on the model
  they were not built for.
- **Null (H14₀).** κ ≥ 0.6 for Δ > 0 across families and cross-model transfer loses < 0.03 AUROC — retrieval need is
  essentially a question property, and one router can serve all models.

### B. Motivation
- E05 (2025) argues that 27 LLM-independent question features match LLM-based adaptive retrieval; if retrieval need
  is model-specific, that claim cannot hold across models. E48 (RAGRouter) learns model-specific "RAG capability"
  embeddings, implying heterogeneity, but does not measure it. P22's quadrant analysis already differs by model
  (retrieval-relevant mass 6-17% for Qwen vs up to 29.8% for Llama on PopQA). Transfer has been probed with
  conflicting results:
  - E59 (KBM, Findings of EMNLP 2025) reports that a knowledge-boundary model trained on Qwen2-7B gives divergent
    gains on other LLMs ("each LLM has a unique knowledge boundary").
  - E60 (EMNLP 2025) reports that a boundary model trained on one vision-language model works as a surrogate for
    others.

  Neither measures how far the models agree question by question, which is what would explain the conflict.
  Deployment matters too: a shared router for several LLMs is attractive only if retrieval need transfers.
- E01, the base paper of Option A, names its single model (Llama-3.1-8B) as its main limitation: "extending the
  analysis to additional models would help validate the consistency of our findings". H14 does this on E01's
  datasets and also tests whether E01's ranking of uncertainty estimators holds across models.

### C. Novelty analysis
- *Contribution.* First direct measurement of cross-model agreement on per-question retrieval benefit and of the
  transferability of retrieval gates/routers across model families.
- *Closest.* E59 (boundary-model transfer across LLMs, application-level gains only); E60 (surrogate boundaries
  across vision-language models); E03 (two LLMs; consistent *predictor rankings*, but gain estimates correlated
  across quality metrics, not across LLMs); E05 (LLM-independent features); E48 (routing among RAG-augmented LLMs);
  E65 (calibrated confidence gating with three models, no per-question agreement); E01 (one model).
- *Evidence for novelty.* Round-2 query 15, the E03 full-text check and round-3 query 11 found no cross-LLM Δ(q)
  agreement analysis.
- *Overlap risk.* **Medium-high.** Transfer of retrieval decisions has been tested (E59, E60), so the novelty
  rests on the per-question agreement measurement and on explaining why transfer succeeds in one setting and
  fails in another.

### D. Experimental methodology
- *Design.* 5 instruction-tuned models from ≥3 families — Qwen2.5-7B, Llama-3.1-8B, Mistral-7B-v0.3, Gemma-2-9B
  (4-bit) and Qwen2.5-3B (size contrast) — answer the same questions with and without the same top-5 passages
  (E5 + reranker, plus BM25 as a robustness level).
- *IVs.* Model pair; retrieval level; router type (model-specific margin gate; question-only router trained on
  another model's Δ labels; E05-style feature router).
- *DVs.* Cohen's κ / Jaccard overlap of {Δ > 0} and {Δ < 0} sets; κ of closed-book correctness (reference);
  AUROC and budget-matched accuracy of transferred routers; Kendall τ of E01's uncertainty-estimator ranking
  between models.
- *Data.* E01's six datasets, the same questions as H01 (2,000 test + 1,000 training questions each for router
  training).
- *Analysis.* Bootstrap CIs on κ; paired comparison of AUROC (same-model vs transferred); mixed model of Δ with
  question and model random effects to estimate the share of variance attributable to the question (intraclass
  correlation).
- *Support / reject.* Support if κ(Δ>0) < 0.4 with upper CI < 0.5 for most cross-family pairs and transfer loss
  ≥ 0.10 AUROC; reject if κ ≥ 0.6.

### E. Feasibility
- *Difficulty.* Low — inference only; reuses H01's indexes, prompts and two of its models.
- *GPU/VRAM.* ≤ 9B at 4-bit (≤ 7 GB); 3 extra models × 6 datasets × 3,000 questions × 3 conditions (no context,
  BM25, reranked) ≈ 160k short generations ≈ 8-14 GPU-hours. Llama-3.1 and Gemma-2 are gated on Hugging Face (free licence acceptance).
- *Effort.* 2-3 weeks as a chapter of Option A; 5-6 weeks standalone.

### F. Expected scientific contribution
- Determines whether adaptive retrieval can be shared across models (question property) or must be model-specific.
  If retrieval need transfers (null), that validates LLM-independent routing (E05) with a stronger test; if not, it
  explains why question-only routers fail on new models.

### G. References
- Supplied: P22, P06, P20. External: E01, E03, E05, E48, E59, E60, E65.

---

## H15 — Robustness fine-tuning of the reader removes the accuracy benefit of adaptive gating

*Added after the second novelty audit.*

### A. Hypothesis and research question
- **RQ.** If the reader is trained to ignore irrelevant passages, is adaptive retrieval still needed for accuracy?
- **Hypothesis (H15).** After QLoRA fine-tuning a 7B instruction model on mixtures of gold and distractor passages
  (RetRobust/RAFT-style), the retrieval harm rate (share of questions with Δ < 0) falls by ≥ 50%, and Always-RAG
  matches or exceeds the best uncertainty gate in accuracy at every retrieval level; for the base (non-fine-tuned)
  model, the gate outperforms Always-RAG at weak retrieval levels. Gating's remaining value for the robust reader
  is efficiency only.
- **Null (H15₀).** The gate's accuracy advantage over Always-RAG is unchanged after robustness fine-tuning.

### B. Motivation
- Two families of remedies target the same failure (retrieval harm): *deciding not to retrieve* (P06 Self-RAG,
  P07 CRAG, P22 TARG) and *making the reader robust to bad passages* (E49 RetRobust, E50, RAFT). E47 shows robust
  training yields diminishing returns as model capacity grows, and FiD (P04) — a reader fine-tuned with retrieval —
  improved monotonically with more passages. P22 reports harm for modern 7-8B LLMs (E21's similar claim has been
  withdrawn), and E54 shows that hard distracting passages can be used to train more robust readers (+7.5%).
  RetRobust (E49) compared an NLI back-off gate with robustness fine-tuning, but only side by side: the gate was
  applied to prompted models, never on top of the fine-tuned reader. Whether the two remedies are substitutes or
  complements therefore remains untested; the answer decides whether a practitioner should invest in gating or in
  reader training.

### C. Novelty analysis
- *Closest.* E49 (RetRobust, ICLR 2024): NLI back-off gate *and* robustness fine-tuning on Llama-2-13B, compared
  separately, never combined; E50 (EMNLP 2024) and E54 (ACL 2025): robustness or distractor fine-tuning, no gating;
  E47: robust training vs model capacity, no gating; E51 RetrievalQA: adaptive-retrieval benchmark, no robust
  readers; P06 Self-RAG trains both behaviours jointly, so their separate contributions are not identified.
- *Evidence for novelty.* Round-2 queries 13, 14 and 16 and the round-3 re-read of E49 found no study applying a
  retrieval gate on top of a robustness-fine-tuned reader.
- *Overlap risk.* **Medium.**

### D. Experimental methodology
- *Training.* QLoRA (r = 16, 4-bit base) on Qwen2.5-7B-Instruct with 2-5k training questions from NQ, TriviaQA
  and HotpotQA (RetRobust needed only 1,000 single-hop examples); each example has top-5 retrieved passages, in
  50% of examples with the gold passage removed (RetRobust recipe); target = gold short answer. One epoch;
  sequence length ≤ 1,024; a 20k-example run only if the small run shows no robustness gain.
- *Evaluation.* {base, robust} reader × retrieval level {BM25, E5 + reranker} × policy {Never, Always, margin gate
  recalibrated on dev for each reader} on PopQA, NQ, TriviaQA, HotpotQA test (2,000 each).
- *DVs.* Harm and benefit rates; gate − Always accuracy at matched budgets; closed-book accuracy (to detect
  forgetting caused by fine-tuning).
- *Controls.* A "format-only" LoRA trained on gold-only contexts, to separate robustness from answer-format
  learning (a likely confound given P12's EM sensitivity).
- *Analysis.* Mixed model `correct ~ policy × reader × level + (1|question)`; test the policy × reader interaction.
- *Support / reject.* Support if the gate's advantage at the weak level is significant for the base reader and
  ≤ 0 (CI) for the robust reader.

### E. Feasibility
- *Difficulty.* Moderate — adds one QLoRA training run to Option A.
- *GPU/VRAM.* QLoRA 7B at 1,024 tokens with gradient checkpointing ≈ 10-14 GB; two runs (robust + format-only
  control) of 2-5k examples ≈ 1-3 GPU-hours each, plus evaluation ≈ 4-6 GPU-hours (Unsloth or PEFT +
  bitsandbytes in the Linux boot). Evaluation reuses H01 indexes.
- *Effort.* 3-4 weeks as an extension of Option A.
- *Obstacles.* Catastrophic forgetting of closed-book knowledge → monitor closed-book accuracy; run training in
  the Linux boot (bitsandbytes and Unsloth are best supported there).

### F. Expected scientific contribution
- Decides whether gating and robust readers are substitutes or complements. Either outcome gives practitioners a
  clear rule; a null result would show gating remains useful for accuracy even with robust readers.

### G. References
- Supplied: P04, P06, P07, P22, P12. External: E21, E47, E49, E50, E51, E54.

---

## Summary table

Verdicts after three search rounds; compute after the third-audit feasibility check (`feasibility.md`). "Fits"
refers to the measured machine: 16 GB VRAM and 32 GB RAM.

| ID | Short title | Type | Novelty verdict (after round 3) | Main compute | Fits the machine? |
|---|---|---|---|---|---|
| H01 | Adaptive retrieval × retrieval quality (extends E01) | Controlled empirical | Partially covered (base E01; E02, E44, E53, E54, E64 adjacent) | Inference, 18-30 GPU-h | Yes (IVF-PQ index) |
| H02 | TARG's "retrieval hurts" result does not replicate (P22) | Critical replication | Partially covered (E55 shows the full-corpus outcome; no P22 replication) | Inference, 6-12 GPU-h | Yes |
| H03 | Instruction tuning × entropy vs margin | Causal ablation | Partially covered (E04) | Inference, 4-8 GPU-h | Yes |
| H04 | Post- vs pre-retrieval benefit predictors | Analysis | Partially covered (E03) | Reuses H01 | Yes |
| H05 | Rankings on non-memorised subsets | Evaluation methodology | Partially covered, high overlap (E21, E23, E24, E61) | Inference, 15-25 GPU-h | Yes (agents on IVF-PQ) |
| H06 | Reader size × memory representation | Factorial empirical | Partially covered (E57, E58) | Inference, 15-25 GPU-h | Yes |
| H07 | Training-free per-call gating in RL agents | Method + measurement | Partially covered (E31, E32) | Inference, 20-30 GPU-h | Yes (agents on IVF-PQ) |
| H08 | Thought budgets in RL agents | Ablation | Partially covered | Inference, 10-15 GPU-h | Yes |
| H09 | GraphRAG corpus-scope confound | Replication | Partially covered (E08) | OpenIE indexing, 10-40 GPU-h | Yes (pooled corpora only) |
| H10 | Judge vs ground truth for graph RAG | Evaluation validity | **Covered (E45) — dropped** | — | — |
| H11 | Reranker × context scaling: precision vs hard negatives | Scaling study | Partially covered, overlap medium-high (E53, E54) | Long-context inference, 20-35 GPU-h | Yes (≤14k-token main grid) |
| H12 | Constraint count × dense deficit | Controlled empirical | Partially covered (E42, E43, P19 retrieval-level) | Small, 5-10 GPU-h | Yes |
| H13 | Q-RAG Q-values as stopping signal | Analysis | Partially covered (E30, E31) | Small, 3-5 GPU-h | Yes |
| H14 | Cross-model agreement on retrieval benefit | Measurement + transfer | Partially covered, overlap medium-high (E59, E60, E65, E03) | Inference, 8-14 GPU-h | Yes |
| H15 | Reader robustness fine-tuning × gating | Training + controlled empirical | Partially covered (E49, E50, E54) | QLoRA 2-6 GPU-h + inference | Yes (QLoRA) |
