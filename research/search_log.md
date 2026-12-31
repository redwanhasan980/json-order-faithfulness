# Phase 2 — External Literature Search Log

Date of searches: 2026-11-01 (round 1), 2026-11-02 (rounds 2 and 3) (web search over arXiv / ACL Anthology / OpenReview / proceedings pages; papers
fetched where details mattered). External papers get E-ids. "Peer-reviewed" is stated only when the venue was
confirmed on a source page; otherwise "preprint". Several 2026 preprints were checked at abstract/HTML level only
— marked "(abstract-level)".

Verdict scale per gap: **OPEN** (no close prior work found) · **PARTIALLY COVERED** (related work exists; a
specific, defensible slice remains) · **COVERED** (core question answered; dropped or re-scoped).

---

## External paper register (E-ids used in all deliverables)

| E-id | Paper | Venue / status | Link |
|---|---|---|---|
| E01 | Moskvoretskii et al., *Adaptive Retrieval Without Self-Knowledge? Bringing Uncertainty Back Home* | ACL 2025 (long), peer-reviewed; code github.com/s-nlp/AdaRAGUE (MIT); 51 citing papers on Semantic Scholar (Nov 2026); **base paper of Option A** | https://aclanthology.org/2025.acl-long.319/ |
| E02 | Qian et al., *When Should Active RAG Retrieve? A Budget-Aware Evaluation of Utility, Calibration, and Cost* | arXiv:2607.24010, Jul 2026, preprint | https://arxiv.org/abs/2607.24010 |
| E03 | Dado, Carmel, Kurland, *Predicting the Benefit of Retrieval Augmentation in Open-Domain Question Answering* | CIKM 2026 (per arXiv record), peer-reviewed | https://arxiv.org/abs/2604.07985 |
| E04 | *Are You Sure You're Sure? On the Impact of Instruction Tuning on Confidence and Lexical Diversity* | arXiv:2608.13430, 2026, preprint (abstract-level) | https://arxiv.org/abs/2608.13430 |
| E05 | *LLM-Independent Adaptive RAG: Let the Question Speak for Itself* | arXiv:2505.04253, 2025, preprint (abstract-level) | https://arxiv.org/abs/2505.04253 |
| E06 | Guo et al., *When to Retrieve During Reasoning: Adaptive Retrieval for Large Reasoning Models* (ReaLM-Retrieve) | arXiv:2604.26649, 2026, preprint | https://arxiv.org/abs/2604.26649 |
| E07 | Dong et al., *Know Before You Fetch: Calibrated Retrieval-Budget Allocation for RAG* | arXiv:2606.29959, Jun 2026, preprint (abstract-level) | https://arxiv.org/abs/2606.29959 |
| E08 | Han et al., *RAG vs. GraphRAG: A Systematic Evaluation and Key Insights* | arXiv:2502.11371, 2025, preprint | https://arxiv.org/abs/2502.11371 |
| E09 | *GraphRAG-Bench: Challenging Domain-Specific Reasoning for Evaluating Graph RAG* | arXiv:2506.02404, 2025, preprint (abstract-level) | https://arxiv.org/abs/2506.02404 |
| E10 | Yao et al., *AtomMem: Building Simple and Effective Memory System for LLM Agents via Atomic Facts* | arXiv:2606.19847, Jun 2026, preprint | https://arxiv.org/abs/2606.19847 |
| E11 | Chen et al., *Dense X Retrieval: What Retrieval Granularity Should We Use?* | EMNLP 2024, peer-reviewed | https://aclanthology.org/2024.emnlp-main.845/ |
| E12 | *Passage, Sentence, or Proposition? An Empirical Comparison of Retrieval Granularity Effects on LLM Answer Accuracy in RAG* | 2026, venue unverified (ResearchGate record) | https://www.researchgate.net/publication/404729110 |
| E13 | Salemi et al., *GrepSeek: Training Search Agents for Direct Corpus Interaction* | arXiv:2605.29307, May 2026, preprint | https://arxiv.org/abs/2605.29307 |
| E14 | Shaikh, *Dissecting Agentic RAG: A Component Ablation for Multi-Hop QA with a Local 7B Model* | arXiv:2606.21553, Jun 2026, preprint | https://arxiv.org/abs/2606.21553 |
| E15 | *Towards Retrieving Interaction Spaces for Agentic Search* | arXiv:2606.06880, 2026, preprint (abstract-level) | https://arxiv.org/abs/2606.06880 |
| E16 | Wang et al., *BM25 Wins at Scale: A Scaling Study of Retrieval-Augmented Generation Paradigms* | arXiv:2607.26497, Jul 2026, preprint | https://arxiv.org/abs/2607.26497 |
| E17 | Wu et al., *Search Wisely: Mitigating Sub-optimal Agentic Searches By Reducing Uncertainty* (β-GRPO) | 2025, preprint (venue unverified) | https://github.com/mianzhang/Search-R1 |
| E18 | *RAVine: Reality-Aligned Evaluation for Agentic Search* | arXiv:2507.16725, 2025, preprint (abstract-level) | https://arxiv.org/abs/2507.16725 |
| E19 | *TeaRAG: A Token-Efficient Agentic Retrieval-Augmented Generation Framework* | arXiv:2511.05385, 2025, preprint (abstract-level) | https://arxiv.org/abs/2511.05385 |
| E20 | *Quantifying the Accuracy and Cost Impact of Design Decisions in Budget-Constrained Agentic LLM Search* (BCAS) | arXiv:2603.08877, 2026, preprint (abstract-level) | https://arxiv.org/abs/2603.08877 |
| E21 | Pandey et al., *Can Small Language Models Use What They Retrieve? An Empirical Study of Retrieval Utilization Across Model Scale* | arXiv:2603.11513, Mar 2026, preprint (setup and headline results read, round 2). **Central oracle-based claims withdrawn by the author in Aug 2026** (correction notice in github.com/sanchitpandey/rag-utilization-study; corrected version not yet posted; the notice does not address the BM25/E5 results) | https://arxiv.org/abs/2603.11513 |
| E22 | Soudani et al., *Fine Tuning vs. Retrieval Augmented Generation for Less Popular Knowledge* | SIGIR-AP 2024 (arXiv:2403.01432), peer-reviewed | https://arxiv.org/abs/2403.01432 |
| E23 | *Rethinking LLM Parametric Knowledge as Post-retrieval Confidence for Dynamic Retrieval and Reranking* | arXiv:2509.06472, 2025, preprint (abstract-level) | https://arxiv.org/abs/2509.06472 |
| E24 | *Why RAGs Hallucinate: Penalty-Aware Evaluation of RAG Systems with Knowledge-Gap Canaries* | arXiv:2608.26385, 2026, preprint (abstract-level) | https://arxiv.org/abs/2608.26385 |
| E25 | *Drowning in Documents: Consequences of Scaling Reranker Inference* | arXiv:2411.11767, 2024, preprint (abstract-level) | https://arxiv.org/abs/2411.11767 |
| E26 | *How Good are LLM-based Rerankers? An Empirical Analysis* | Findings of EMNLP 2025, peer-reviewed (abstract-level) | https://aclanthology.org/2025.findings-emnlp.305/ |
| E27 | Li et al., *Long Context vs. RAG for LLMs: An Evaluation and Revisits* | arXiv:2501.01880, 2025, preprint | https://arxiv.org/abs/2501.01880 |
| E28 | *Interpretable Uncertainty for Adaptive Retrieval and Reasoning in Question Answering* | arXiv:2607.07380, 2026, preprint (abstract-level) | https://arxiv.org/abs/2607.07380 |
| E29 | Gutiérrez et al., *HippoRAG: Neurobiologically Inspired Long-Term Memory for LLMs* | NeurIPS 2024, peer-reviewed | https://arxiv.org/abs/2405.14831 |
| E30 | Park et al., *Stop-RAG: Value-Based Retrieval Control for Iterative RAG* | arXiv:2510.14337 (OpenReview fN4PJNYgs3), preprint | https://arxiv.org/abs/2510.14337 |
| E31 | Kieback et al., *TASR: Training-Free Adaptive Stopping for Iterative Retrieval* | arXiv:2606.13814, Jun 2026, preprint | https://arxiv.org/abs/2606.13814 |
| E32 | Luo, *When Should Multi-Round RAG Stop? Structured Stopping Judgments and Retrieval Reduction in Search-R1* | arXiv:2608.13237, Aug 2026, preprint | https://arxiv.org/abs/2608.13237 |
| E33 | *Beyond Confidence: Test-Time Scaling for Multi-Turn Search Agents via Retrieval-Grounded Voting* | arXiv:2608.24024, 2026, preprint (abstract-level) | https://arxiv.org/abs/2608.24024 |
| E34 | *To Answer or to Abstain: Mitigating Search-Agent Hallucinations via Abstention-Aware RL* (AWA-RL) | arXiv:2607.10738, 2026, preprint (abstract-level) | https://arxiv.org/abs/2607.10738 |
| E35 | Cuconasu et al., *The Power of Noise: Redefining Retrieval for RAG Systems* | SIGIR 2024, peer-reviewed | https://arxiv.org/abs/2401.14887 |
| E36 | *The Powerless Noise: How Experimental Settings Shape the Reported Power of Noise* | arXiv:2607.03615, Jul 2026, preprint | https://arxiv.org/abs/2607.03615 |
| E37 | Yalavarthi, *Open-Source Reproduction and Explainability Analysis of Corrective RAG* | arXiv:2603.16169, Mar 2026, preprint | https://arxiv.org/abs/2603.16169 |
| E38 | Hu & Ramachandran, *The Memory Trust Gap: Capability-Dependent Failures in Persistent-Memory Agents* | arXiv:2609.01852, Sep 2026, preprint | https://arxiv.org/abs/2609.01852 |
| E39 | Yu et al., *LazyMem: Retrieve Broadly, Construct Selectively for Efficient Long-Term Agent Memory* | arXiv:2607.22690, Jul 2026, preprint (abstract-level) | https://arxiv.org/abs/2607.22690 |
| E40 | *One Model Is Enough: Native Retrieval Embeddings from LLM Agent Hidden States* | arXiv:2603.08429, 2026, preprint (abstract-level) | https://arxiv.org/abs/2603.08429 |
| E41 | Mallen et al., *When Not to Trust Language Models: Investigating Effectiveness of Parametric and Non-Parametric Memories* (PopQA) | ACL 2023, peer-reviewed (cited by P06, P22; not re-searched) | https://aclanthology.org/2023.acl-long.546/ |
| E42 | Malaviya et al., *QUEST: A Retrieval Dataset of Entity-Seeking Queries with Implicit Set Operations* | ACL 2023, peer-reviewed | https://aclanthology.org/2023.acl-long.784/ |
| E43 | *BoolQuestions: Does Dense Retrieval Understand Boolean Logic in Language?* | arXiv:2411.12235, 2024 (venue unverified) | https://arxiv.org/abs/2411.12235 |
| E44 | Feng et al., *Rethinking the Necessity of Adaptive Retrieval-Augmented Generation through the Lens of Adaptive Listwise Ranking* (AdaRankLLM) | arXiv:2604.15621, Apr 2026, preprint | https://arxiv.org/abs/2604.15621 |
| E45 | *How Significant Are the Real Performance Gains? An Unbiased Evaluation Framework for GraphRAG* | arXiv:2506.06331, 2025, preprint (abstract-level) | https://arxiv.org/abs/2506.06331 |
| E46 | Pletenev et al., *Will It Still Be True Tomorrow? Multilingual Evergreen Question Classification to Improve Trustworthy QA* | arXiv:2505.21115, 2025, preprint (abstract-level) | https://arxiv.org/abs/2505.21115 |
| E47 | *On the Diminishing Returns of Complex Robust RAG Training in the Era of Powerful LLMs* | SIGIR-AP 2025 (DOI 10.1145/3767695.3769518), peer-reviewed (abstract-level) | https://arxiv.org/abs/2502.11400 |
| E48 | Zhang et al., *RAGRouter: Learning to Route Queries to Multiple Retrieval-Augmented Language Models* | arXiv:2505.23052, 2025, preprint (abstract-level) | https://arxiv.org/abs/2505.23052 |
| E49 | Yoran et al., *Making Retrieval-Augmented Language Models Robust to Irrelevant Context* (RetRobust) | ICLR 2024, peer-reviewed (cited, not re-read) | https://arxiv.org/abs/2310.01558 |
| E50 | *Assessing "Implicit" Retrieval Robustness of Large Language Models* | EMNLP 2024, peer-reviewed (abstract-level) | https://aclanthology.org/2024.emnlp-main.507/ |
| E51 | *RetrievalQA: Assessing Adaptive Retrieval-Augmented Generation for Short-form Open-Domain Question Answering* | arXiv:2402.16457, 2024, preprint (venue unverified; abstract-level) | https://arxiv.org/abs/2402.16457 |
| E52 | *Rerank Before You Reason: Analyzing Reranking Tradeoffs through Effective Token Cost in Deep Search Agents* | arXiv:2601.14224, Jan 2026 (rev. Jun 2026), preprint (abstract-level, round 3: deep-search agents on BrowseComp-Plus) | https://arxiv.org/abs/2601.14224 |
| E53 | Jin, Yoon, Han, Arik, *Long-Context LLMs Meet RAG: Overcoming Challenges for Long Inputs in RAG* | ICLR 2025, peer-reviewed (HTML read for models, retrievers and main finding) | https://arxiv.org/abs/2410.05983 |
| E54 | Amiraz, Cuconasu, Filice, Karnin, *The Distracting Effect: Understanding Irrelevant Passages in RAG* | ACL 2025 (long), peer-reviewed (HTML read for set-up and reranker finding) | https://aclanthology.org/2025.acl-long.892/ |
| E55 | Jin et al., *FlashRAG: A Modular Toolkit for Efficient Retrieval-Augmented Generation Research* | WWW 2025 Resource Track (per arXiv record), peer-reviewed (benchmark table read) | https://arxiv.org/abs/2405.13576 |
| E56 | Ning, Kong, Long, Callan, *Less LLM, More Documents: Searching for Improved RAG* | ECIR 2026 (per arXiv record), peer-reviewed (abstract-level) | https://arxiv.org/abs/2510.02657 |
| E57 | Wu et al., *LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory* | ICLR 2025, peer-reviewed (memory-design section read via HTML) | https://arxiv.org/abs/2410.10813 |
| E58 | *SeCom: On Memory Construction and Retrieval for Personalized Conversational Agents* | ICLR 2025, peer-reviewed (HTML summary) | https://arxiv.org/abs/2502.05589 |
| E59 | Zhang et al., *KBM: Delineating Knowledge Boundary for Adaptive Retrieval in Large Language Models* | Findings of EMNLP 2025, peer-reviewed (HTML summary) | https://aclanthology.org/2025.findings-emnlp.1188/ |
| E60 | Chen et al., *Detecting Knowledge Boundary of Vision Large Language Models by Sampling-Based Inference* | EMNLP 2025 (main), peer-reviewed (PDF §4.1 read) | https://aclanthology.org/2025.emnlp-main.1458/ |
| E61 | Liu, Zhang, Jin, Neville, *Generating Leakage-Free Benchmarks for Robust RAG Evaluation* (SeedRG) | arXiv:2605.08838, May 2026, preprint (HTML summary) | https://arxiv.org/abs/2605.08838 |
| E62 | Repantis et al., *Separating Semantic Competition from Context Length in RAG Reading* | arXiv:2605.27294, May 2026, preprint (abstract-level) | https://arxiv.org/abs/2605.27294 |
| E63 | Wang, *MemDelta: Controlled Baselines and Hidden Confounds in Agent Memory Evaluation* | arXiv:2606.29914, Jun 2026, preprint (abstract-level) | https://arxiv.org/abs/2606.29914 |
| E64 | Jang, Sundriyal, Jung, Cha, *How You Ask Matters! Adaptive RAG Robustness to Query Variations* | arXiv:2604.10745, Apr 2026, preprint (HTML summary) | https://arxiv.org/abs/2604.10745 |
| E65 | Chhikara, *Evaluating Confidence-Gated Retrieval with Matched Trajectory Replay* | arXiv:2608.26846, Aug 2026, preprint (abstract-level) | https://arxiv.org/abs/2608.26846 |

---

## G01 / G02 / G03 — conditions under which adaptive retrieval gating helps

**Queries run**
1. `adaptive retrieval without self-knowledge bringing uncertainty back home Moskvoretskii 2025`
2. `when to retrieve uncertainty estimation adaptive RAG benchmark comparison retriever quality effect 2025`
3. `adaptive retrieval gains depend on retriever quality "always retrieve" strong retriever reranker analysis`
4. `instruction tuning effect on uncertainty signals entropy calibration base vs instruct model retrieval decision "self-knowledge"`
5. `"Retrieval as a Decision" TARG training-free adaptive gating logit margin follow-up OR reproduction`

**Findings**
- **E01 (ACL 2025)** — 35 adaptive-retrieval methods (8 published systems + 27 uncertainty estimators) on 6 QA
  datasets with **one model (Llama-3.1-8B-Instruct) and one retriever (BM25 over DPR Wikipedia)**, 500
  questions per dataset, bootstrap SDs (verified in the PDF). Simple uncertainty estimators match complex
  pipelines in accuracy at lower cost and with better self-knowledge. Own limitation: single model.
  → Does not vary retrieval quality; does not compare base vs instruct.
- **E02 (Jul 2026)** — active retrieval as *budgeted utility estimation*; Qwen2.5-1.5B (+SmolLM2-1.7B,
  Granite-2B), HotpotQA/2Wiki/MuSiQue, 2,000 examples each; **varies retrieval quality** (per-example BM25 →
  global BM25 → E5-small): always-retrieve accuracy 43.6% → 34.6%, harm 3.4% → 5.8%, and the best router
  changes. Calibrated thresholds miss budget targets in 29-66% of settings. Stated limitations: ≤2B models,
  distractor candidates rather than full Wikipedia, no reranking; authors call for full-corpus, reranking and
  7B experiments.
- **E03 (CIKM 2026)** — predicts per-question retrieval benefit from retrieval signals, answer characteristics
  and semantic consistency; internal-state probing narrows the pre-/post-generation gap; selective RAG beats
  always-RAG.
- **E04** — instruction tuning reduces entropy and worsens likelihood calibration (general, not RAG-specific).
- **E07** — calibrated probability interface for graded retrieval; gating increases latency ~27% on Qwen3-8B
  but saves ~8% on Qwen3-32B; does not vary retriever quality.
- No reproduction or independent test of TARG (P22) was found.

**Verdicts**
- **G01: PARTIALLY COVERED.** Open slice: 7-8B instruct models, full-Wikipedia retrieval, a controlled
  retrieval-quality ladder (BM25 → dense → dense+cross-encoder → oracle), long-tail single-hop (PopQA, where P06
  and P22 disagree), and the prediction that gating's *accuracy* advantage vanishes under strong retrieval.
  Overlap risk: medium (E02).
- **G02: PARTIALLY COVERED.** General instruction-tuning effect known (E04); consequence for retrieval-decision
  AUROC untested. Narrow.
- **G03: PARTIALLY COVERED** (E03, E02). Small remaining slice: reranker-score gating at 7-8B on full Wikipedia.
- **New gap from P22 itself (TARG effect sizes larger than retrieval can explain): OPEN** — no replication found.

## G05 / G07 — graph-structured RAG vs dense RAG; evaluation regime

**Queries run**
1. `GraphRAG vs vanilla RAG fair comparison same corpus multi-hop benchmark 2025 "GraphRAG-Bench" OR "RAG vs GraphRAG"`
2. `"Do We Still Need GraphRAG" RAGSearch benchmark corpus`

**Findings**
- **E08** compares RAG with four GraphRAG families under a unified protocol: RAG better on single-hop (NQ F1 64.8
  vs 63.0), graph slightly better on multi-hop (MultiHop-RAG 70.3 vs 67.0); with a matched token budget RAG
  ties GraphRAG (69.33 vs 69.01 — secondary reporting), graph advantages surviving on temporal/comparison
  questions.
- **E09** and a revised GraphRAG-Bench report that basic RAG matches GraphRAG on simple fact retrieval.
- No paper re-examines P24's +27-point multi-hop gap or its corpus-scope difference.

**Verdicts** — **G05: PARTIALLY COVERED (largely).** Corpus-scope re-evaluation of P24 is a valid replication
note with limited novelty. **G07: PARTIALLY COVERED**, incremental.

## G06 — reader capability × memory representation

**Queries run**
1. `LoCoMo small language model reader memory representation atomic facts vs raw dialogue retrieval 7B comparison`
2. `"Is Complex Agentic Memory Always Needed" naive RAG RAW-RAG`
3. `proposition vs passage retrieval granularity effect depends on reader model size small LLM "dense x retrieval"`
4. `"Passage, Sentence, or Proposition" retrieval granularity LLM answer accuracy RAG empirical comparison`
5. `long-term conversational memory benchmark reader model size effect structured memory helps weaker models raw retrieval stronger models LongMemEval LoCoMo scaling`

**Findings**
- **E10 AtomMem (Jun 2026):** atomic facts strongly beat the LoCoMo baseline (multi-hop F1 20.97 → 37.03) — but
  the baseline is full raw history, not tuned raw-chunk retrieval with reranking; reader fixed (GPT-4o-mini).
- **P26 RAW-RAG (Oct 2026)** finds the opposite with tuned raw retrieval and strong readers (atomic facts −19.62
  on MemoryAgentBench) and lists "whether explicit state maintenance benefits weaker readers" as future work.
- **E38** studies capability-dependent *trust in stale memory* (Qwen3 0.6-8B), not representation format.
  **E39** uses a 4B construction model; no reader-size × representation design found.
- **E11/E12** study granularity in open-domain QA; neither crosses granularity with reader size in
  conversational memory.

**Verdict — G06: OPEN** (author-flagged; the E10-vs-P26 conflict is evidence for an untested reader-capability
interaction). Overlap risk: low-medium.

## G08 — direct corpus interaction for small open models

**Queries:** `grep tool vs dense retriever search agent small open-source model 7B multi-hop QA lexical tool interface`;
`"Direct Corpus Interaction" DCI agentic search grep small models follow-up`

**Findings** — **E13 GrepSeek** trains Qwen3.5-9B for DCI over 21M-passage Wikipedia against same-backbone
dense baselines (avg F1 0.569 vs 0.544; PopQA degrades). **E16**: grep/file-system agents win only below ~10M
tokens; BM25 leads by ~20 points at 600M tokens. Other follow-ups appeared within weeks (E15, R3Con).

**Verdict — G08: COVERED.** Dropped.

## G09 / G10 — lexical vs dense retrieval for RAG

**Queries:** `LIMIT dataset embedding limitations follow-up hybrid BM25 dense RAG end-to-end answer accuracy multi-constraint queries 2026`;
`SPLADE learned sparse retrieval for retrieval-augmented generation PopQA entity long-tail compare dense E5 RAG accuracy`

**Findings** — hybrid sparse+dense for RAG is extensively studied (E14: fixed RRF hybrid beats a heuristic
router with a local 7B model); dense weakness on entities is established (EntityQuestions; E22). No study
measures the answer-accuracy gap as a function of the number of conjunctive constraints.

**Verdicts — G10: COVERED. G09: PARTIALLY COVERED**, narrow and fairly predictable. Follow-up check (query: `QUEST retrieval dataset entity-seeking queries implicit set operations Malaviya 2023 results by number of constraints conjunction negation dual encoder`): QUEST (E42) and BoolQuestions (E43) already study dense retrieval of set/boolean queries at the retrieval level; only the end-to-end RAG answer-accuracy slice remains → novelty lowered.

## G11-G15 — analysing RL-trained search agents (inference-only)

**Queries:** `training-free uncertainty gating search calls RL-trained search agent Search-R1 reduce redundant searches inference-time confidence`;
`Search-R1 agent evaluation metric sensitivity exact match vs LLM judge agentic search rankings change`;
`search agent robustness to retriever swap trained with E5 evaluated with BM25 different retriever generalization Search-R1`;
`thinking budget ablation search agent reasoning tokens necessary agentic RAG "no think" Search-R1 efficiency latency`;
`training-free step-level retrieval decision multi-turn search agent skip search when confident inference-time without RL 2026 over-search`;
`Stop-RAG value-based retrieval control iterative RAG stopping when to stop retrieving`

**Findings**
- **E17 β-GRPO** and **P25 HiPRAG** shape search behaviour during RL training.
- **E31 TASR** — training-free stopping for iterative retrieval using answer repetition + isotonically calibrated
  logit margin; 94.8% of fixed-k=5 F1 at 62.6% of calls; margin separates classes far better than verbalised
  confidence on RLHF models.
- **E32** — trains a 2B stopping judge for Search-R1: −3.7% retrieval calls, −0.625 EM.
- **E33** — token confidence is inflated by text copied from retrieved documents in multi-turn agents.
- **E18 RAVine** — agents are not robust to dense vs BM25 index changes (→ G15 covered).
- **E19 TeaRAG**, **E20 BCAS**, **E14** — token-efficient agents and design-decision ablations under budgets.

**Verdicts** — **G11+G12: PARTIALLY COVERED** (open slice: per-call *pre-search* gating inside released
RL agents, plus knowledge-based vs counterfactual over-search labels; overlap risk medium-high).
**G13: PARTIALLY COVERED.** **G14: PARTIALLY COVERED** (use as robustness analysis). **G15: COVERED.**

## G04 / G14 — parametric-knowledge stratification and metric sensitivity

**Query:** `RAG evaluation stratify questions by parametric knowledge closed-book answerable subset method ranking changes retrieval benefit "knowledge boundary"`

**Findings** — knowledge-boundary quadrants are an established lens (E23 and related work); E24 shows parametric
knowledge confounds public-fact RAG benchmarks; P29 and P14 stratify/filter by closed-book answerability. No
study re-ranks published adaptive/agentic RAG methods on the *model-specific* non-memorised subset.

**Verdict — G04: PARTIALLY COVERED** (method known; ranking-change test open).

## G16 / G17 — inference budget, reranking, long context

**Queries:** `inference scaling laws RAG small open models reranking effect number of documents long context 7B 8B replication Yue 2024`;
`"number of retrieved passages" reranker RAG accuracy curve small LLM 7B context budget plateau "with reranking" vs "without reranking" study`;
`RAPTOR vs long-context LLM full document QuALITY QASPER comparison "long context" vs hierarchical summary retrieval when does retrieval help document length`

**Findings** — P18 leaves reranking × scaling explicitly open; E25 (reranking more documents eventually lowers
recall) and E26 (reranker curves) do not fit RAG accuracy-vs-context curves with/without reranking for 7-8B
readers. **E27** compares long-context reading vs RAPTOR and chunk RAG directly.

**Verdicts — G16: PARTIALLY COVERED** (author-flagged slice open). **G17: COVERED** (E27).

## G18-G23 — remaining candidates

**Queries:** `Q-RAG value-based embedder multi-step retrieval early stopping … MDR comparison RL vs supervised`;
`"When to Retrieve During Reasoning" adaptive retrieval large reasoning models hedging uncertainty trigger`;
`search agent abstention "I don't know" selective prediction risk-coverage evaluation agentic RAG honesty metric 2026`;
`"power of noise" irrelevant documents improve RAG accuracy replication instruction-tuned LLMs 2025 2026 revisited`;
`HippoRAG small open-source LLM OpenIE extractor Llama 8B vs 70B triple extraction quality effect on retrieval`;
`embedding anisotropy retriever effect on aligning LLM hidden states to retriever space latent query retrieval isotropy downstream`

| Gap | Verdict | Evidence |
|---|---|---|
| G18 Q-RAG stopping / RL vs SFT | PARTIALLY COVERED | E30 Stop-RAG (value-based stopping), E31 TASR; Q-value calibration of Q-RAG itself untested |
| G19 hedging as retrieval trigger | COVERED | E06 ReaLM-Retrieve (verbalised uncertainty strongest signal), E28 |
| G20 "irrelevant docs help" | COVERED | E36 shows the effect is a prompt/decoding/evaluation artefact in modern instruct LLMs |
| G21 abstention-aware agent evaluation | COVERED | E34 AWA-RL with RA-F1 metric |
| G22 vision vs text pipelines | not pursued | heavy multimodal compute; crowded (P16, P17, P29) |
| G23 HippoRAG with small extractors | COVERED | E29 HippoRAG v1 compared Llama-3-8B/70B and GPT-3.5 extractors |
| LatentRAG anisotropy idea | not pursued | E40 already links hidden-state anisotropy to retrieval and trains projection heads |

**Methodological precedent found:** E36 (critical replication showing a famous RAG effect is an artefact of
settings) and E37 (open-source reproduction of CRAG revealing that its evaluator relies on named-entity
alignment and fails to transfer to science questions) show that careful replication studies of RAG claims are
an accepted and publishable contribution type — relevant to the TARG anomalies documented in P22.

## Venue verification for supplied preprints

| P-id | Verified status | Evidence |
|---|---|---|
| P07 CRAG | arXiv preprint (no venue found); independent reproduction E37 | Semantic Scholar / arXiv; E37 |
| P09 LightRAG | **Findings of EMNLP 2025** | https://aclanthology.org/2025.findings-emnlp.568/ |
| P13 Search-o1 | **EMNLP 2025 (main)** | https://aclanthology.org/2025.emnlp-main.276/ |
| P14 DeepResearcher | **EMNLP 2025 (main)** | https://aclanthology.org/2025.emnlp-main.22/ |
| P18 Inference scaling (Yue et al.) | **ICLR 2025 (oral)** | https://iclr.cc/virtual/2025/oral/31886 |
| P21 RAG-Reasoning survey | **Findings of EMNLP 2025**, DOI 10.18653/v1/2025.findings-emnlp.648 | https://aclanthology.org/2025.findings-emnlp.648/ |
| P28 Q-RAG | ICLR 2026 (oral, per the authors' repository) | https://github.com/griver/Q-RAG |
| P05, P08, P15, P20, P23, P24, P26, P29 | arXiv preprints per PDF headers (not individually re-searched) | PDF headers |

## Summary of Phase-2 verdicts → hypotheses

| Gap | Verdict | Carried forward as |
|---|---|---|
| G01 retrieval quality × gating benefit | PARTIALLY COVERED | H01 |
| (P22 anomaly) TARG effect sizes | OPEN | H02 |
| G02 instruction tuning × uncertainty for gating | PARTIALLY COVERED | H03 |
| G03 pre- vs post-retrieval signals | PARTIALLY COVERED | H04 |
| G04+G14 parametric stratification / metrics | PARTIALLY COVERED | H05 |
| G06 reader capability × memory representation | OPEN | H06 |
| G11+G12 training-free gating in RL agents | PARTIALLY COVERED | H07 |
| G13 thought budgets in RL agents | PARTIALLY COVERED | H08 |
| G05 GraphRAG corpus confound | PARTIALLY COVERED | H09 |
| G07 judge vs ground truth for graph RAG | PARTIALLY COVERED, then COVERED in round 2 (E45) | H10 (dropped) |
| G16 reranking × inference scaling (small models) | PARTIALLY COVERED | H11 |
| G09 constraint count × lexical/dense gap | PARTIALLY COVERED | H12 |
| G18 Q-RAG Q-value as stopping signal | PARTIALLY COVERED | H13 |
| G08, G10, G15, G17, G19, G20, G21, G22, G23 | COVERED / not pursued | dropped (reasons above) |

---

## Round 2 — second novelty audit (2 November 2026)

**Why a second round.** The user asked for every hypothesis to be re-checked for novelty and for additional
hypotheses where justified. Round 2 used new phrasings (outcome-oriented rather than method-name queries),
targeted the newest preprints (Sept-Nov 2026), fetched the closest papers' setup sections, and vetted new
candidate hypotheses before adding them.

### Queries run (round 2)
1. `adaptive retrieval selective RAG benefit vanishes with stronger retriever reranker oracle passages 7B 8B "always retrieve" 2026`
2. `"retrieval quality" moderates "adaptive retrieval" OR "selective retrieval" OR "retrieval gating" study retriever strength interaction LLM uncertainty`
3. `TARG "training-free adaptive retrieval gating" reproduction OR replication OR reproducibility logit margin entropy gate`
4. `base model versus instruction-tuned model uncertainty "when to retrieve" OR "retrieval necessity" entropy logit margin comparison same family`
5. `RAG benchmark "parametric knowledge" split known unknown questions re-evaluate adaptive retrieval agentic search methods ranking 2026`
6. `"How Significant Are the Real Performance Gains" unbiased evaluation framework GraphRAG LLM judge bias`
7. `small language model reader long-term conversational memory raw history versus fact extraction summaries comparison model size crossover 2026`
8. `"over-search" OR "redundant search" agentic RAG inference-time training-free intervention released Search-R1 checkpoint skip retrieval confident sub-query`
9. `reranker inference scaling RAG context length curve open-source 7B model reranking reduces optimal number of documents scaling law study`
10. `Q-RAG value-based embedder follow-up OR critique OR analysis "Q-value" stopping multi-step retrieval calibration 2026`
11. `do different LLMs agree which questions need retrieval cross-model agreement retrieval necessity question-level transfer adaptive retrieval router model-agnostic`
12. `adaptive retrieval temporal questions outdated knowledge confidently wrong uncertainty gate fails time-sensitive FreshQA "when to retrieve"`
13. `noise-robust RAG fine-tuning RAFT RetRobust makes adaptive retrieval unnecessary always retrieve after robustness training gating comparison`
14. `"Diminishing Returns of Complex Robust RAG Training" powerful LLMs findings adaptive retrieval`
15. `retrieval benefit per question agreement across LLMs "retrieval helps" same questions different models Spearman kappa analysis RAG gain heterogeneity`
16. `"adaptive retrieval" versus "noise-robust" reader fine-tuning comparison: is selective retrieval still needed after training LLM to ignore irrelevant context`

Pages fetched in round 2: E44 (HTML), E21 (HTML), E05, E46, E03 v2 (HTML), E48.

### New evidence and its consequences

- **E44 AdaRankLLM (Apr 2026)** — adaptive *passage selection* (how many passages, via listwise ranking with
  passage dropout) across 8 generators (Alpaca-7B to GPT-4o, Qwen3-8B) on ASQA/QAMPARI/ELI5 with fixed BM25/GTR
  top-20. Finding: adaptivity is a noise filter for weak models and an efficiency optimiser for strong ones. It
  varies *model strength*, not retrieval quality, and does not test whether-to-retrieve gates. → **H01 remains
  distinct but must cite E44**; H01's moderator (retrieval quality) is orthogonal to E44's (model strength).
- **E21 (Mar 2026)** — *(superseded in round 3: the author has since withdrawn the oracle-based claims summarised here; see "Round 3" below)* 360M-8B models (SmolLM2, Qwen2.5, Llama-3.1), NQ and HotpotQA (500 each; PopQA abandoned
  at a 0% retrieval hit rate), a **500K-passage corpus**, BM25 / E5-large-v2 / oracle (passage containing the
  gold string at rank 1, 75.6% coverage), **strict EM**, three prompt variants on the 3B model, model-specific
  known/unknown split. Reports: Qwen2.5-7B answers only 14.6% of unknown questions even with oracle context;
  retrieval destroys 41.6-51.2 pp of known answers; for Llama-3.1-8B every retrieval method is worse than no
  retrieval. No gating experiments. Consequences:
  1. **H01 now has a competing prediction.** E21's "utilisation failure" account predicts that gating keeps an
     accuracy advantage *even with oracle retrieval*; H01's "weak retrieval" account predicts that it vanishes.
     The H01 design adjudicates between them; the novelty of H01 is unchanged and its framing is sharper.
  2. **H02 is broadened.** P22 and E21 independently report "retrieval hurts modern 7-8B LLMs" under similar
     conditions (partial corpora, strict EM), contradicting P06, P12 and P13 where 7B models gain substantially
     from retrieval. No replication of either was found, so H02 becomes a controlled test of whether these
     findings are artefacts of corpus coverage, metric and prompt (analogous to E36 for the "power of noise").
  3. **H05 overlap rises slightly.** E21 already uses a model-specific known/unknown split, but diagnostically
     for plain RAG; it does not compare the rankings of RAG methods across the split.
- **E45** — GraphRAG's reported gains shrink or vanish after removing LLM-judge position, length and trial
  biases with an unbiased evaluation framework. → **H10 COVERED; dropped.**
- **E46 EverGreenQA** — tests whether 12 LLMs encode question temporality (verbally or via uncertainty) and uses
  evergreen labels to improve self-knowledge estimation and to explain retrieval behaviour. → the candidate
  "uncertainty gates fail on time-sensitive questions" is **covered and was not added**.
- **E05** (re-read) — 27 LLM-independent features in 7 groups plus hybrids for adaptive retrieval. → the
  candidate "popularity + uncertainty complementarity" is **covered and was not added**.
- **E03** (re-read) — uses two LLMs (Falcon-3-10B, Llama-3.1-8B); its ">0.67 correlation" is between gain
  estimates computed with three *quality metrics*, not between LLMs; cross-LLM agreement of per-question retrieval
  benefit is not analysed. **E48 RAGRouter** routes queries among RAG-augmented LLMs (implying heterogeneity) but
  does not quantify agreement of retrieval need. → **new H14 (cross-model agreement on retrieval benefit):
  PARTIALLY COVERED (adjacent work only); the specific question is untested.**
- **E47** (robust RAG training has diminishing returns as model capacity grows), **E49 RetRobust**, **E50**
  (implicit retrieval robustness via fine-tuning on gold+distractor mixes) and **E51 RetrievalQA** (benchmark for
  adaptive retrieval) — none tests whether a robustness-fine-tuned reader still benefits from adaptive gating.
  → **new H15 (reader robustness × gating): PARTIALLY COVERED; the interaction is untested.**
- H03, H06, H07, H08, H09, H11, H12, H13: no closer work found in round 2 (E52 is adjacent to H11 at title level
  only). Verdicts unchanged; H06 remains **OPEN**.

### Round-2 verdict changes

| ID | Round-1 verdict | Round-2 verdict | Change |
|---|---|---|---|
| H01 | Partially covered | Partially covered | Cite E21, E44; reframed as a test between "weak retrieval" and "utilisation failure" accounts |
| H02 | Open (TARG only) | **Open (broadened)** | Now tests the "retrieval hurts 7-8B LLMs" claims of P22 and E21 |
| H03 | Partially covered | Partially covered | — |
| H04 | Partially covered | Partially covered | — |
| H05 | Partially covered | Partially covered (overlap higher) | Cite E21 |
| H06 | Open | **Open** | — |
| H07-H09, H11-H13 | Partially covered | Partially covered | — |
| H10 | Partially covered | **Covered → dropped** | E45 |
| H14 (new) | — | Partially covered (adjacent) | Cross-model agreement on retrieval benefit |
| H15 (new) | — | Partially covered | Reader robustness fine-tuning × gating |
| Candidates not added | — | Covered | Temporal-question gating (E46); popularity + uncertainty (E05) |

---

## Round 3 — third audit: novelty and feasibility against the constraints (2 November 2026)

**Why a third round.** The user asked for the hypotheses to be checked once more for novelty *and* for feasibility
under the brief's constraints. Round 3 therefore (i) searched for well-known 2024-25 papers that earlier rounds
might have missed because their titles do not use the hypotheses' vocabulary, (ii) checked who cites the papers
the hypotheses build on (Semantic Scholar citation list for P22), (iii) re-read the closest papers' set-ups, and
(iv) audited every design against the user's measured hardware (see `feasibility.md`).

### Queries and checks run (round 3)
1. FlashRAG benchmark table (E55): does always-retrieve beat no-retrieval for an 8B instruct model with the full DPR Wikipedia?
2. `"Long-Context LLMs Meet RAG" Jin Yoon Han Arik ICLR 2025` (E53; models, retrievers, curve shape)
3. `"The Distracting Effect" irrelevant passages RAG rerankers stronger retrievers distracting` (E54)
4. `SeCom memory construction retrieval personalized conversational agents ICLR 2025 granularity turn session segment LOCOMO` (E58)
5. `LongMemEval Benchmarking Chat Assistants on Long-Term Interactive Memory ICLR 2025 Wu` (E57; memory-design section fetched)
6. Semantic Scholar citations of P22 (arXiv:2511.09803): four citing papers, none a replication or critique
7. `"Retrieval as a Decision" TARG adaptive gating training-free reproduction OR critique OR revisited`
8. `does retrieval hurt small language models 7B 8B corpus coverage exact match evaluation artifact RAG 2026` (found the E21 correction and E56)
9. `"Can Small Language Models Use What They Retrieve" github correction oracle supporting facts` (author's notice read)
10. `adaptive retrieval gating effect of retriever quality reranker strong retrieval "when to retrieve" 2026 arXiv`
11. `retrieval need differs across LLMs same question model-specific knowledge boundary agreement across models retrieval benefit` (E59, E60)
12. `KBM "Delineating Knowledge Boundary for Adaptive Retrieval" venue` (venue check)
13. `base vs instruct model uncertainty adaptive retrieval decision entropy calibration "when to retrieve" instruction tuning effect 2025 2026`
14. `reranker number of retrieved passages accuracy curve RAG open 7B 8B readers long context reranking decline hard negatives 2025 2026` (E62)
15. `small language models long-term conversational memory LoCoMo 1.5B 3B reader extracted facts vs raw dialogue retrieval comparison 2026`
16. `Q-RAG github checkpoint release value-based embedder multi-step retrieval HotpotQA MuSiQue huggingface`
17. `Q-RAG Q-values stopping criterion calibration multi-step retrieval value-based early stopping 2026`
18. `LIMIT "theoretical limitations of embedding-based retrieval" follow-up RAG downstream answer accuracy multi-vector sparse 2026`
19. `QUEST set operations queries retrieval-augmented generation LLM reader BM25 dense number of constraints answer set F1 2025 2026`
20. `training-free reduce over-search Search-R1 agent skip unnecessary search calls confidence inference-time 2026`
21. `RAG evaluation questions model already knows parametric knowledge stratified method ranking changes adaptive retrieval agentic benchmark 2026` (E61)
22. `"Do We Still Need GraphRAG" RAGSearch benchmark corpus dense vs graph agentic search critique per-question context`

Pages fetched in round 3: E55 (benchmark table), E53, E54, E57, E58, E49, E59 and E61 (HTML), E60 (PDF), the
E21 arXiv, Zenodo and GitHub records, and the abstracts of E52, E62, E63, E07 and the P22-citing paper
*Per-Query Gating of LLM Rerankers for Multi-Hop Retrieval* (arXiv:2609.22880; it gates reranker calls, not
retrieval).

### New evidence and its consequences

- **E21's central claims are withdrawn by its author.** The GitHub correction notice (August 2026) states that
  the v1 oracle "selected passages by gold-answer string containment, which did not establish that they supported
  the question". It withdraws three claims: that models fail under oracle retrieval 85-100% of the time, that
  context presence causes the distraction effect, and the error taxonomy. It also reports that replacing the
  answer-string passage with annotated supporting facts raises HotpotQA EM by 39.2/44.3/50.0 points for
  Qwen2.5-1.5B/3B/7B. A corrected arXiv version has not been posted, and the notice does not address the BM25/E5
  results. Consequences:
  1. **H01** loses E21's "utilisation failure" account as its competing prediction; the hard-distractor account
     (E53, E54, below) replaces it. The episode is also a design lesson: an *oracle* must be annotated supporting
     evidence, not a passage that merely contains the answer string. H01's oracle levels are now restricted to
     NQ (gold passages from the original annotations) and HotpotQA (supporting paragraphs).
  2. **H02** can no longer be framed as testing "a claim shared by two 2026 papers". It is narrowed back to a
     critical replication of TARG (P22, TMLR 2026), and E21's non-oracle 500K-passage corpus is kept only as one
     corpus level.
- **E55 FlashRAG (WWW 2025)** already reports the following for Llama-3-8B-Instruct with E5-base-v2, the full DPR
  Wikipedia (Dec 2018), top-5 passages and strict EM:
  - Standard RAG beats no retrieval on NQ (22.6 → 35.1), TriviaQA (55.7 → 58.8), PopQA (21.7 → 36.7) and HotpotQA
    (28.4 → 35.3, F1).
  - It does not on 2WikiMultiHopQA (33.9 → 21.0) or WebQuestions (18.8 → 15.7).

  **E56 (ECIR 2026)** reports that enlarging the corpus consistently strengthens RAG, mainly by increasing the
  coverage of answer-bearing passages. Consequences for **H02**:
  - (a) The "favourable cell" outcome is already known for a closely related model and set-up, so it is a sanity
    check, not a finding.
  - (b) Strict EM alone does not reverse the sign (E55 uses strict EM), so the pre-registered expectation becomes
    corpus coverage > prompt > metric.
  - (c) The open contribution is attributing P22's specific numbers and testing the π·(b−h) bound.

  Verdict: **OPEN → PARTIALLY COVERED.**
- **E53 (ICLR 2025)** studies Gemma-7B, Gemma-2-9B, Mistral-Nemo-12B and Gemini with BM25, e5, Contriever and
  BGE, up to about 40 passages (8k tokens), and uses no cross-encoder reranker.
  - With strong retrievers, accuracy first rises and then falls as passages are added; with BM25 it keeps
    improving or falls slightly.
  - "Hard negatives" from stronger retrievers are more harmful.

  **E54 (ACL 2025)** measures the distracting effect of passages for 3-70B Llama, Qwen and Falcon readers with E5
  and the bge-reranker-v2-m3 cross-encoder. It reports that adding a reranker *increases* the average distracting
  effect of the irrelevant passages that remain, and it runs no gating experiments. Consequences:
  1. **H11's prediction is contested by direct evidence.** H11 predicted that reranking removes the long-context
     decline; E53 and E54 predict the opposite (harder negatives in the tail). H11 is reframed as a test between
     a *precision* account (P18, P26) and a *hard-negative* account (E53, E54), and its overlap risk is raised to
     medium-high. Fixing the candidate pool makes the two accounts separable: at k = pool size the reranked and
     unreranked contexts contain the same passages, so only order differs.
  2. **H01 gains a sharper competing account.** If stronger retrieval brings harder distractors, retrieval harm on
     questions the model already knows need not shrink as recall rises, and gating could keep its accuracy
     advantage at the reranked level. H01 adds a gold-only level to separate missing evidence from distraction.
- **E57 LongMemEval (ICLR 2025)** compares memory "values" (sessions, rounds, summaries, extracted facts) with
  GPT-4o, Llama-3.1-70B and Llama-3.1-8B readers:
  - Decomposing sessions into rounds helps GPT-4o, but with Llama-3.1-8B it performs about the same as whole
    sessions.
  - Fact-augmented keys help across readers.
  - Llama-3.1-8B degrades beyond about 3k retrieved tokens, while GPT-4o keeps improving past 20k.

  **E58 SeCom (ICLR 2025)** finds segment-level memory best for both GPT-3.5-Turbo and Mistral-7B. **E63
  (Jun 2026)** shows that embedding choice alone shifts memory-QA accuracy by about 6 points. Consequences for
  **H06**: a reader-dependence of the best representation has already been observed (E57, one 8B reader vs two
  large readers; E58 found none for granularity), so the claim "first factorial study" was wrong. The open slice
  is a within-family size ladder that includes readers of 3B or fewer, with P26's tuned raw baseline and a fixed
  embedder. Verdict: **OPEN → PARTIALLY COVERED (medium).**
- **E59 KBM (Findings of EMNLP 2025)** reports that a knowledge-boundary model trained on one LLM yields divergent
  gains when plugged into other LLMs ("each LLM has a unique knowledge boundary"). **E60 (EMNLP 2025)** reports
  the opposite for vision-language models: a boundary model trained on Qwen-VL-7B works as a surrogate for other
  VLLMs. Neither measures per-question agreement. Consequence for **H14**: transfer has been probed with
  conflicting results, which raises overlap to medium-high. The direct agreement measurement (κ, intraclass
  correlation) remains untested, and it now has a clear motivation: it can explain the conflict.
- **E49 RetRobust** (re-read) *does* compare an NLI back-off gate (use the retrieval answer only if the evidence
  entails it) with robustness fine-tuning: Llama-2-13B, QLoRA, 1,000 single-hop / 500 multi-hop examples, "a few
  hours". But the gate is applied only to prompted models, never on top of the fine-tuned reader. E54 adds
  fine-tuning on hard distracting passages (+7.5%). Consequence for **H15**: the interaction is still untested
  (verdict unchanged), but the closest-work description is corrected and the training budget can be much smaller
  than planned.
- **E61 SeedRG (May 2026)** removes knowledge leakage by synthetic entity replacement. This widens the spread
  between graph-RAG methods from about 3% to 10-18% and changes which differences are visible (proprietary
  readers). Consequence for **H05**: overlap rises again, and its remaining slice is *model-specific*
  stratification of existing benchmarks for adaptive and RL-agent methods with open 7B models.
- **E62 (May 2026)**, a four-page study, separates semantic competition from context length for Phi-2 and
  Qwen2.5-1.5B readers on SQuAD. It is adjacent to H11 and H01 and supports the hard-negative mechanism.
- **No replication or critique of TARG (P22)** was found. Semantic Scholar lists four citing papers: a
  reranker-call gate (arXiv:2609.22880), E07, and two unrelated papers.
- **H13**: Q-RAG's checkpoints are released on Hugging Face (organisation `Q-RAG`, e.g. `qrag-ft-e5-on-hotpotqa`,
  `qrag-ft-e5-on-musique`). Feasibility is confirmed and the verdict is unchanged.
- H03, H04, H07, H08, H09 and H12: no closer work found.
  - H07: the over-search work found (E17; SAAS, arXiv:2605.29796) is training-based.
  - H12: set-based retrieval work on QUEST (e.g., LogiCoL, arXiv:2505.19588) stays at the retrieval level.

### Round-3 verdict changes

| ID | Round-2 verdict | Round-3 verdict | Change |
|---|---|---|---|
| H01 | Partially covered | Partially covered | E21 account withdrawn → hard-distractor account (E53, E54); annotated oracles only; gold-only level added |
| H02 | Open (broadened) | **Partially covered (narrowed to TARG)** | E21 withdrawn; E55 already shows Always > Never at 8B with full corpus and strict EM; E56 on corpus coverage |
| H03 | Partially covered | Partially covered | — |
| H04 | Partially covered | Partially covered | — |
| H05 | Partially covered (higher) | Partially covered (high overlap) | E61 |
| H06 | Open | **Partially covered** | E57 (reader-dependent memory value), E58, E63 |
| H07-H09, H12 | Partially covered | Partially covered | — |
| H11 | Partially covered | Partially covered (**overlap medium-high; prediction contested**) | E53, E54; reframed as precision vs hard-negative accounts |
| H13 | Partially covered | Partially covered | Checkpoints verified |
| H14 | Partially covered | Partially covered (overlap medium-high) | E59, E60 |
| H15 | Partially covered | Partially covered | E49 description corrected; E54 added |

No hypothesis became fully covered in round 3, but three verdicts (H02, H06, H11) weakened and the ranking was
recomputed (see `ranking.md`).

---

## Base-paper check for Option A: E01 replaces TARG as the anchor (2 November 2026)

**Why.** The user asked whether TARG (P22) is a good base paper. Assessment:
- P22's own results are doubtful: gains at near-zero retrieval rates, Always < Never contradicting E55 and P06,
  an unspecified partial corpus, and about 500 questions per dataset.
- It released no code, and four papers cite it.

Option A was therefore re-anchored on E01, and P22 remains one of the tested methods. This section records the
checks made before the switch.

**Checks run.**
1. E01 full text (arXiv HTML), for the set-up:
   - six datasets (SQuAD v1.1, NQ, TriviaQA, MuSiQue, HotpotQA, 2WikiMultiHopQA) with 500 test questions each;
   - Llama-3.1-8B-Instruct;
   - BM25 via Elasticsearch 7.17.9 over the DPR Wikipedia corpus;
   - 8 end-to-end systems (IRCoT, Adaptive-RAG, FLARE, DRAGIN, three Rowen variants, SeaKR) and 27 uncertainty
     estimators (logit-based, consistency-based, internal-state, hybrid);
   - metrics: In-Accuracy, EM, F1, LM and retriever calls, and five self-knowledge metrics.
   - Stated limitations: one model; six general-domain datasets.
   - Dense retrieval and rerankers are not mentioned.
2. Code: github.com/s-nlp/AdaRAGUE (MIT licence). It contains the six 500-question subsets, an Elasticsearch
   retriever with build scripts, and implementations of all systems and uncertainty methods. The README states
   that custom retrievers can be substituted.
3. Semantic Scholar citation list of E01 (arXiv:2501.12835): **51 citing papers**. All titles were screened.
   Those plausibly close to H01, H02 or H14 were read at abstract or HTML level:
   - E64 *How You Ask Matters!* (Apr 2026). It uses E01's six datasets, Llama-3.1-8B and E01's metrics to study
     robustness of DRAGIN and Search-o1 to *query rewording*. A secondary analysis swaps BM25 for Contriever and
     finds the robustness gap persists. It does not compare gating with always-retrieve across retrieval quality.
   - E65 *Evaluating Confidence-Gated Retrieval with Matched Trajectory Replay* (Aug 2026). Raw vs calibrated
     confidence as a retrieve-or-not trigger for three model families. It finds that calibration makes agents
     more selective but "does not estimate the expected benefit of another retrieval". No retrieval-quality factor.
   - *Do Retrieval Augmented Language Models Know When They Don't Know?* (AAAI 2026; arXiv:2509.01476): refusal
     and calibration of RAG models, not gating × retrieval quality.
   - *Query-Level Uncertainty in Large Language Models* (ICLR 2026; arXiv:2506.09669): pre-generation
     uncertainty for adaptive inference, no retrieval-quality factor.
   - Others are methods (e.g., UA-RAG, D²-RAG, BELIEFRAG), surveys, or unrelated tasks.
   - Already registered citing papers: E05 (same group, LLM-independent features) and E46.

**Verdict.** No paper extends E01 along the retrieval-quality axis, or tests whether its method conclusions hold
with dense retrieval, a reranker, or annotated oracles. H01's open slice is unchanged, and its framing is now
"extend a well-cited ACL 2025 benchmark along an axis it did not vary". Overlap risk stays **medium**. H14
gains direct motivation from E01's stated single-model limitation; E65 is adjacent (three models, no
per-question agreement), so overlap stays **medium-high**.
