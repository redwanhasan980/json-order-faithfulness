> **Superseded on 2026-11-22** by `hypotheses_v2_2026-11.md`. Verdicts: H03, H04, H05, H06, H07, H08, H09, H11, H13 dropped; H01 demoted; H02 kept as a warm-up reproduction; H12 and H15 parked; H14 folded into the new options. This file is kept unchanged below for the record.

# Phase 4 — Comparison and Ranking of Hypotheses

*Updated after the third audit (search log Round 3 and the feasibility audit) and after re-anchoring Option A on
E01.*
- *Novelty scores fell for H02 (E55; E21 withdrawn), H06 (E57), H11 (E53, E54), H14 (E59, E60) and H05 (E61).*
- *Feasibility was re-checked against the measured machine: 16 GB VRAM, 32 GB RAM, dual-boot Linux. Designs that
  did not fit were changed rather than down-scored.*
- *H01's accessibility rose from 4 to 5 once its base paper became E01, whose code and question subsets are
  public. This also makes it consistent with H02, which needs the same index work and was already scored 5.*
- *Unit A therefore moves from a tie with B (3.75) to a clear first place (3.95). The order of the top three is
  unchanged: A (E01 extension), B (H06), C (H12). H11 stays among the alternates.*

## 1. Scoring rubric

| Criterion | Weight | 5 = | 1 = |
|---|---:|---|---|
| Feasibility on a single RTX 4080 (16 GB) | 25% | Inference-only, ≤20 GPU-hours, no index/RAM obstacles | Needs multi-GPU training or paid APIs |
| Research novelty | 25% | No close prior work after three search rounds, low overlap risk | Covered / high overlap risk |
| Technical accessibility | 20% | Standard pipelines; user's repo reusable | Custom agent loops, RL, heavy indexing |
| Scientific & publication potential | 15% | Resolves a documented contradiction or claim with broad interest | Narrow, expected or incremental result |
| Completion within ~3 months | 15% | ≤6 weeks of core work with slack | Needs most of the 13 weeks with little slack |

**Evidence labels.** Each score is marked **[E]** when it follows directly from documented evidence. That
includes compute figures from model and dataset sizes (`feasibility.md`), novelty verdicts and the existence of
released code or checkpoints. It is marked **[S]** when it is a subjective judgement (e.g., how interesting
reviewers will find a result).

## 2. Comparison matrix (individual hypotheses)

| ID | Feasibility (25%) | Novelty (25%) | Accessibility (20%) | Publication (15%) | 3-month (15%) | **Weighted** | Change since round 2 |
|---|---|---|---|---|---|---|---|
| H01 Adaptive retrieval × retrieval quality (extends E01) | 4 [E] | 3 [E] | 5 [E] | 4 [S] | 4 [S] | **3.95** | A 4→5 (base code public) |
| H02 TARG replication (P22) | 4 [E] | 3 [E] | 5 [E] | 3 [S] | 4 [S] | **3.80** | N 4→3, P 4→3 |
| H03 Instruction tuning × entropy/margin | 5 [E] | 3 [E] | 5 [E] | 2 [S] | 5 [E] | **4.05** | — |
| H04 Pre- vs post-retrieval predictors | 5 [E] | 2 [E] | 5 [E] | 2 [S] | 5 [E] | **3.80** | — |
| H05 Rankings on non-memorised subsets | 4 [E] | 2 [E] | 4 [E] | 3 [S] | 4 [S] | **3.35** | P 4→3 |
| H06 Reader size × memory representation | 4 [E] | 3 [E] | 4 [E] | 4 [S] | 4 [S] | **3.75** | N 4→3 |
| H07 Training-free gating in RL agents | 3 [E] | 3 [E] | 3 [E] | 3 [S] | 3 [S] | **3.00** | — |
| H08 Thought budgets in RL agents | 4 [E] | 2 [E] | 4 [E] | 2 [S] | 4 [S] | **3.20** | — |
| H09 GraphRAG corpus-scope confound | 3 [E] | 2 [E] | 3 [E] | 3 [S] | 3 [S] | **2.75** | — |
| H10 Judge vs ground truth (graph RAG) | — | covered (E45) | — | — | — | **dropped** | — |
| H11 Reranker × context scaling | 4 [E] | 2 [E] | 4 [E] | 3 [S] | 4 [S] | **3.35** | N 3→2 |
| H12 Constraint count × dense deficit | 5 [E] | 2 [E] | 4 [E] | 3 [S] | 4 [S] | **3.60** | — |
| H13 Q-RAG Q-values as stopping signal | 5 [E] | 2 [E] | 4 [E] | 2 [S] | 5 [E] | **3.60** | — |
| H14 Cross-model agreement on retrieval benefit | 5 [E] | 2 [E] | 5 [E] | 3 [S] | 5 [E] | **3.95** | N 3→2 |
| H15 Reader robustness fine-tuning × gating | 4 [E] | 3 [E] | 3 [E] | 4 [S] | 3 [S] | **3.40** | — |

Weighted = 0.25·F + 0.25·N + 0.20·A + 0.15·P + 0.15·C.

### Justifications (abridged; full reasoning in hypotheses.md §C and §E)

- **H01.** F4: inference only, 18-30 GPU-h; the 21M-passage index must be IVF-PQ because 32 GB RAM rules out a
  flat index [E]. N3: none of E01's 51 citing papers extends it along the retrieval-quality axis. E02 covers ≤2B
  models; E44, E53, E54 and E64 vary other factors without comparing gating with always-retrieve [E]. A5 (was 4):
  the base paper's estimators, systems, BM25 retriever and question subsets are public (AdaRAGUE, MIT), and the
  user's repository supplies the gates and metrics. The remaining index and vLLM work is the same as H02's [E].
  P4: extends a well-cited ACL 2025 benchmark along an axis it did not vary, and adjudicates two accounts [S].
  C4: about 4 weeks after set-up [S].
- **H02.** F4: 6-12 GPU-h, inference only [E]. N3 (was 4): E55 already reports the full-corpus gain for a
  sibling 8B model, and E21's supporting claims were withdrawn. No replication of P22 exists (three rounds plus
  its citation list) [E]. A5 [E]. P3 (was 4): a reproducibility result for one paper [S]. C4: 3-4 weeks [S].
- **H03.** F5/A5/C5: 4-8 GPU-h; same NF4 quantisation for base and instruct [E]. N3: generic effect known (E04) [E]. P2 [S].
- **H04.** N2: E03 (CIKM 2026) largely covers it [E]; free if run with H01 [E].
- **H05.** N2: E21's split, E23, E24 and now E61 (leakage changes method comparisons) [E]. P3 (was 4) [S].
  F4: agents must run on the IVF-PQ index because Search-R1's flat index needs about 64 GB RAM [E].
- **H06.** F4: 15-25 GPU-h including LongMemEval-S extraction, which was missing before [E]. N3 (was 4): E57
  already found a reader-dependent best memory value (one 8B reader against two large ones); the ≤3B
  within-family ladder with a tuned raw baseline is open [E]. A4: P26's code is public [E]. P4: tests whether
  E57's contrast generalises and resolves E10 vs P26 [S].
- **H07.** F3: agent-loop interception, Wikipedia index, several checkpoints [E]. N3: TASR (E31) and E32 adjacent [E].
- **H08.** N2: E19/E20/E14 cover adjacent knobs [E]. P2 [S].
- **H09.** F3: OpenIE over 10k-100k passages with a local 7B ≈ 10-40 GPU-h [E]. N2: same-corpus comparisons exist (E08, P11) [E].
- **H10.** Dropped: E45 [E].
- **H11.** F4: 20-35 GPU-h after trimming the grid; the original design needed ≈60-100 [E]. N2 (was 3): E53
  studies retriever strength × number of passages for open readers, and E54 shows rerankers increase
  distraction. The original prediction is contested; the cross-encoder × budget adjudication remains [E]. P3 [S].
- **H12.** F5: small corpora, 5-10 GPU-h, no manual annotation after the change [E]. N2: retrieval-level analyses
  (P19, E42, E43); no end-to-end study found [E]. A4 [E]. P3: links a theory result to RAG accuracy [S].
- **H13.** F5: checkpoints verified on Hugging Face [E]. N2: Stop-RAG (E30), TASR (E31) [E]. P2: narrow [S].
- **H14.** F5/A5/C5: three extra models on H01's indexes, 6-10 GPU-h [E]. N2 (was 3): E59 and E60 tested
  transfer of retrieval decisions across models (with conflicting results); per-question agreement is still
  unmeasured [E]. P3 [S].
- **H15.** F4: two small QLoRA runs on 16 GB [E]. N3: E49 compared a gate and fine-tuning only side by side [E].
  A3: a training pipeline (QLoRA) adds engineering beyond inference [E]. P4 [S]. C3 [S].

### Raw ranking (individual)

| Rank | Hypothesis | Score |
|---|---|---|
| 1 | H03 | 4.05 |
| 2 (tie) | H01, H14 | 3.95 |
| 4 (tie) | H02, H04 | 3.80 |
| 6 | H06 | 3.75 |
| 7 (tie) | H12, H13 | 3.60 |
| 9 | H15 | 3.40 |
| 10 (tie) | H05, H11 | 3.35 |
| 12 | H08 | 3.20 |
| 13 | H07 | 3.00 |
| 14 | H09 | 2.75 |
| — | H10 | dropped |

**Interpretation.** 60% of the weight rewards feasibility-type criteria, so cheap, narrow studies (H03, H14,
H04) score highest individually, next to H01. They share every component of H01 (same models, retrievals, gates
and question sets), so in practice they are *chapters* of one thesis rather than separate theses. The top-five
comparison below therefore uses thesis-sized units.

## 3. Top five thesis units — in-depth comparison

| Unit | Contents | Bundle score (see note) | Core contribution |
|---|---|---|---|
| **A. "Does adaptive retrieval still help when retrieval is good?" (extends E01)** | Reproduction of E01 at BM25 (phase 1) + H01 retrieval-quality ladder (core) + H14 extra models; H03, H04 as analyses; H02 (TARG check) and H15 optional | F4 · N3 · A5 · P4 · C4 = **3.95** | Extends a well-cited ACL 2025 benchmark along the two axes it did not vary — retrieval quality and model — and tests whether adaptive retrieval is an accuracy or an efficiency method (weak-retrieval vs hard-distractor accounts) |
| **B. Reader capability × memory representation** | H06 | **3.75** | Within-family size ladder (1.5B → 14B) × memory representation with a tuned raw baseline; tests whether E57's reader dependence generalises |
| **C. Constraint count × dense deficit in RAG** | H12 | **3.60** | Links LIMIT's single-vector theory to end-to-end RAG accuracy; no annotation, smallest compute |
| **D. Q-RAG Q-values as a stopping signal** | H13 | **3.60** | Calibration of an RL retriever's own value function as an "enough evidence" signal |
| **E. Reranker × context scaling** | H11 | **3.35** | Cross-encoder × budget curves for open 7-8B readers; adjudicates precision vs hard-negative accounts |

**Note on bundle scoring and tie-breaks.**
- Unit A was scored as a unit, with novelty 3. E01 is the base paper and each component is partially covered,
  but no prior work extends E01 along the retrieval-quality or model axes [E: E01 citation screen and Rounds
  1-3]. The other criteria follow H01.
- Before the re-anchoring, A and B tied at 3.75. A now leads on accessibility, because its base paper's code and
  data are public.
- C and D tie at 3.60. C is placed first on publication potential (3 vs 2): D is narrow enough that it would need
  an extension to fill a thesis.
- H05 (3.35) is not listed as a unit because it reuses Unit A's runs and is best added there as a chapter.

### Advantages, limitations, feasibility risks, expected contributions

**A. Extending E01: adaptive retrieval × retrieval quality × model (H01, H14, H03, H04; H02 and H15 optional)**
- *Advantages.*
  - The base paper is a well-cited ACL 2025 benchmark with public code and data. Phase 1 is a reproduction of
    that paper, a standard and safe first thesis deliverable.
  - It reuses the user's analysis code (signals, ECDF gate calibration, bootstrap, EM/F1, figures).
  - It asks two falsifiable questions that follow from E01's limitations: does the advantage of adaptive retrieval
    depend on retrieval quality (H01), and do its conclusions hold across models (H14)?
  - TARG's gates and its retriever-agnostic claim are tested along the way.
- *Limitations.*
  - Adjacent 2025-26 papers (E02, E44, E53, E54, E64) mean the write-up must state precisely that the new factor
    is retrieval quality and the new decision is retrieve-or-not.
  - Some of E01's 35 methods are multi-round pipelines, so only the cheap estimators and one system (DRAGIN) are
    reproduced.
- *Feasibility risks.*
  - The dense retrieval and generation layers must be built for 21M passages: IVF-PQ and vLLM in the Linux boot
    (weeks 1-2).
  - E01's question ids must be mapped to annotated evidence; five of its six datasets have it.
  - E01's exact numbers may not reproduce exactly (BM25 implementation, quantisation).
- *Expected contribution.* A reproduction and two-axis extension of a well-cited benchmark. It shows whether
  adaptive retrieval is an accuracy method or only an efficiency method, and whether retrieval need and method
  rankings are model-specific.

**B. Reader capability × memory (H06)**
- *Advantages.* Small benchmarks (LoCoMo, ~1.5k questions); no training; a strong motivating conflict (E10 vs P26)
  plus a partial prior result (E57) that makes the prediction concrete; topical (agent memory, on-device
  assistants).
- *Limitations.* E57 already observed a reader dependence, so the contribution is a systematic extension to small
  readers. It requires a local judge (validated on 200 items) and a fixed fact extractor whose quality affects
  results.
- *Feasibility risks.* Judge reliability; LongMemEval-S extraction cost (mitigated by deduplication and by
  running it only for the replication contrast); possible errors in gold answers.
- *Expected contribution.* A design rule for memory representation by reader size, or a robust negative result.

**C. Constraint count × dense deficit (H12)**
- *Advantages.* Cheapest option (5-10 GPU-h); theory-grounded (P19); constraint counts known by construction
  (QUEST templates, a synthetic LIMIT-style set), so no annotation is needed; all indexes fit in RAM.
- *Limitations.* Retrieval-level analyses already exist (E42, E43, P19); the direction may be predictable, so the
  contribution depends on measuring the size of the end-to-end effect and whether the reader or a reranker
  absorbs it.
- *Feasibility risks.* Set-valued answers need careful set-F1 scoring; QUEST answer sets can be large.

**D. Q-RAG stopping signal (H13)**
- *Advantages.* Very cheap; released checkpoints; clean calibration question.
- *Limitations.* Narrow (P2); about 3-4 weeks of core work, so a thesis would need an extension, e.g. retraining
  a small Q-RAG.

**E. Reranker × context scaling (H11)**
- *Advantages.* Answers an open question from an ICLR 2025 paper; the design separates two published accounts;
  shares Unit A's index.
- *Limitations.* E53 is close; needs vLLM and the most GPU time (20-35 GPU-h) of the inference-only options.

## 4. Recommendation (top three for this student)

1. **Unit A — "Does adaptive retrieval still help when retrieval is good?" (extends E01).** A reproduction of
   E01 comes first, then the H01 ladder and the H14 cross-model chapter; H03 and H04 are analyses, and H02 and
   H15 are optional. It is the best fit:
   - it builds on a well-cited base paper with public code and on the user's own code;
   - it extends that paper along two axes it did not vary;
   - it needs moderate compute;
   - its first phase (the reproduction) is a usable result even if later phases slip.
2. **Unit B — Reader capability × memory representation (H06).** Choose it if the student prefers the
   agent-memory topic and is willing to validate a local judge.
3. **Unit C — Constraint count × dense deficit in RAG (H12).** The cheapest and most self-contained option, and
   theory-driven. Choose it if a short, clean empirical study with no LLM judge and no large index is preferred.

Alternates:
- H11 (Unit E), if the student wants a scaling study and accepts the higher overlap with E53.
- H05 and H15, as extension chapters of Unit A.
- H13, if paired with an extension.
- H07, only if the student is comfortable with agent-loop engineering and higher overlap risk.
