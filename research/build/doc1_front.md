# Executive summary

**Purpose.** Your supervisor asked for a general, hypothesis-driven RAG thesis instead of the Bengali port of a
reproduction. This report proposes thesis hypotheses grounded in the 30 supplied papers and in a targeted 2025-26
literature search, and ranks them against your constraints: one RTX 4080 (16 GB VRAM) PC with 32 GB RAM, first thesis, about three
months, no paid APIs and no large annotation.

**What was done.**
- Systematic review of all 30 unique supplied papers (Self-RAG appears twice in the folder). Main bodies were
  read in full; appendices were read where they mattered for evaluation (e.g., TARG, RAGSearch, HiPRAG).
- Synthesis of 11 documented contradictions and 23 candidate research gaps.
- Three rounds of targeted web searches (about 78 queries) plus a citation check of TARG. 63 external papers are
  registered (E01-E63), and each gap and hypothesis received a novelty verdict.
  - The second round re-checked every hypothesis with new phrasings and the newest (Sept-Nov 2026) preprints.
  - The third round looked for well-known 2024-25 papers that earlier rounds had missed.
- A feasibility audit against your measured PC (16 GB VRAM, 32 GB RAM, free disk, dual-boot Linux) that changed
  several designs (see *Feasibility audit against the constraints*).
- 15 hypotheses (H01-H15), each written up in sections A-G. After the audits, H10 was dropped (already covered),
  two hypotheses were added (H14, H15), and H02, H06 and H11 were narrowed or reframed.
- A base-paper check for Option A. At your request it was re-anchored from TARG (no code, doubtful numbers) to
  E01, an ACL 2025 benchmark with public code. Its 51 citing papers were screened for overlap.
- Weighted ranking and detailed 13-week plans for the top three.

The companion document *Literature_Review_and_Research_Log.docx* contains the full paper reviews, the search log
and a traceability matrix.

**Main findings from the literature** (as reported by the papers; the interpretation is developed under *Major research gaps*).
- *"Retrieval hurts small LLMs" claims depend on the evaluation set-up.* TARG (TMLR 2026) is the paper your
  current code reproduces.
  - It reports that always-retrieve is worse than never-retrieve on every dataset, PopQA included, using a partial
    Wikipedia corpus.
  - FlashRAG (WWW 2025) reports the opposite for Llama-3-8B with the full Wikipedia and strict exact match, and so
    does Self-RAG (retrieval lifts PopQA from 14.7 to 38.2).
  - A March 2026 study that reported "retrieval hurts" (E21) has had its central claims withdrawn by its author.
  - TARG also reports accuracy gains at retrieval rates too low for retrieval to produce them, e.g. +3.0 EM at a
    0.1% retrieval rate.
- *Conclusions about structured or graph RAG depend on how it is evaluated.* Graph RAG wins 54-86% of LLM-judge
  comparisons (GraphRAG, LightRAG) but loses to strong dense retrieval under ground-truth QA (HippoRAG 2). A 2026
  benchmark's +27-point graph advantage coincides with graph backends searching a much smaller, gold-containing
  corpus.
- *Agentic RL search is compute-heavy and moving fast.* Training needs 4-8 A100/H100 GPUs. Released checkpoints
  make inference-only analyses feasible, but many "obvious" analyses appeared in 2026: grep agents for small
  models, training-free stopping, retriever-robustness studies.
- *Benchmarks mix memorised and non-memorised questions.* About half of ViDoRe V3's queries are answerable
  closed-book. DeepResearcher filters such questions out of training but not out of test sets.
- *Representation and capability interact.* Naive raw-history RAG beats 12 agentic memory systems with strong
  readers, while atomic-fact memory wins with a weaker baseline. LongMemEval found that the best memory format
  differs between an 8B reader and GPT-4o, but no study has tested readers of 3B or fewer or a size ladder.
- *Better retrieval also brings harder distractors.* Two 2025 papers find that stronger retrievers and rerankers
  surface more misleading irrelevant passages. This competes with the common view (and TARG's claim) that
  retrieval precision is the main bottleneck.

**Recommendation.** Three thesis options, all inference-only and feasible on your PC after the changes made in
the feasibility audit:
1. **Option A — "Does adaptive retrieval still help when retrieval is good?"** It builds on Moskvoretskii et al.
   (E01, ACL 2025), a well-cited benchmark of 35 adaptive-retrieval methods with public code. That benchmark used
   one model and BM25 only.
   - Phase 1 reproduces part of E01 at its own BM25 set-up.
   - Phase 2 (H01) tests whether the accuracy benefit of uncertainty-gated retrieval over always-retrieve
     disappears as retrieval quality rises (BM25 → dense → dense + reranker → annotated gold evidence), or
     persists because better retrieval brings harder distractors.
   - Phase 3 (H14) adds models, addressing E01's stated single-model limitation.
   - TARG (your current code) becomes one family of tested gates. The TARG replication (H02) and robustness
     fine-tuning (H15) are optional chapters.
   - The retrieval and generation layers need about two weeks of scaling work.

   **Recommended first choice** (score 3.95).
2. **Option B — Reader capability × memory representation** (H06; score 3.75). Do small readers need
   pre-digested atomic facts while larger readers do better with raw history? Its novelty is lower than first
   estimated, because LongMemEval already saw a reader effect between 8B and GPT-4o; the ≤3B size ladder remains
   open.
3. **Option C — Do single-vector retrieval limits cost answers in RAG?** (H12; score 3.60). Does the gap between lexical and
   dense retrieval in *answer* accuracy grow with the number of constraints in a question, as the LIMIT theory
   predicts? It is the cheapest option and needs no annotation. It replaced H11 after the third audit, because two
   2025 papers contest H11's prediction; H11 is now an alternate.

**Caveats.**
- RAG research moved very quickly in 2026. Several candidate gaps, and one hypothesis (H10), turned out to be
  covered by papers from the last six to eighteen months.
- The third round also found well-known 2024-25 papers that the first two rounds missed. Novelty verdicts reflect
  three search rounds on 1-2 November 2026 and should be re-checked monthly; no hypothesis is claimed to be
  completely novel.
- Some 2026 preprints were assessed at abstract level only (flagged in the bibliography).
- Compute figures are estimates, now based on your measured hardware, and should be confirmed in a one-day
  pilot.

# Overview of the reviewed literature

## Collection and categories

| Category | Papers |
|---|---|
| Foundational retrieve-then-read (2020) | P01 REALM, P02 RAG, P03 DPR, P04 FiD |
| Surveys | P05 Gao et al. (2023), P20 Singh et al. (agentic RAG), P21 Li et al. (RAG-reasoning) |
| Self-reflective, corrective and adaptive RAG | P06 Self-RAG, P07 CRAG, P22 TARG |
| Graph-based and structured RAG | P08 GraphRAG, P09 LightRAG, P10 RAPTOR, P11 HippoRAG 2, P24 RAGSearch, P26 RAW-RAG |
| Agentic search (prompted and RL-trained) | P12 Search-R1, P13 Search-o1, P14 DeepResearcher, P15 ASearcher, P23 DCI, P25 HiPRAG, P27 LatentRAG, P28 Q-RAG |
| Retrieval limits and scaling | P18 inference scaling, P19 LIMIT, P30 sparse-retrieval vocabulary gap |
| Multimodal / visual documents | P16 ColPali, P17 VisRAG, P29 ViDoRe V3 |

## How the field developed (lineage)

1. **Retrieve-then-read foundations (2020).** REALM learns a retriever through the language-modelling objective
   and already includes a "null document" for cases where retrieval is unnecessary. DPR shows supervised dense
   dual encoders beat BM25 except on lexically overlapping data. RAG marginalises a seq2seq generator over DPR
   passages. FiD shows accuracy rising up to 100 passages for a fine-tuned reader.
2. **Should we retrieve at all?** Self-RAG trains reflection tokens; CRAG scores the retrieved evidence; TARG
   gates retrieval with training-free prefix-logit uncertainty.
3. **Structure over the corpus.** RAPTOR builds summary trees; GraphRAG builds entity graphs with community
   summaries; LightRAG offers cheaper graph retrieval; HippoRAG 2 uses graph PageRank for retrieval and finds
   that most structured methods underperform strong dense retrievers on factual QA. In 2026, RAGSearch (P24) and
   RAW-RAG (P26) ask whether structure is still needed.
4. **Agentic search.** Search-o1 (prompted reasoning models) and Search-R1 (outcome-reward RL) open the line.
   DeepResearcher trains on the live web, ASearcher on long horizons, and HiPRAG adds process rewards against
   over-/under-search. LatentRAG moves reasoning into latent tokens for speed, Q-RAG trains only the embedder
   with RL, and DCI replaces the retriever with grep-style corpus interaction.
5. **Limits of retrieval.** LIMIT proves that single-vector embeddings cannot represent all top-k combinations;
   BM25 nearly solves LIMIT. Modern encoders lag in learned sparse retrieval because of their vocabularies.
   Inference-scaling laws describe how to spend long contexts.
6. **Multimodal documents.** ColPali and VisRAG retrieve page images. ViDoRe V3 provides human-annotated
   end-to-end evaluation.

## Cross-cutting methodological observations

- Small or unclear evaluation samples: TARG ≈500 questions per dataset (inferred from 0.2-point EM steps), DCI
  ≈50 per QA dataset, Search-o1 uses AIME (30) and AMC (40).
- LLM-as-judge without ground truth: GraphRAG and LightRAG; LightRAG uses the same small model to generate and
  to judge.
- Confounds: corpus scope in RAGSearch (P24); backbone in DCI (frontier models vs 7-32B baselines); retrieval
  stack and decoding path in TARG.
- Missing strong simple baselines: RAW-RAG documents weak RAG baselines in 14 prior memory papers; Q-RAG lacks a
  supervised multi-hop dense retriever; RAPTOR lacks full-document reading.
- Compute: Search-R1 needs 8×H100, DeepResearcher a 50-node crawling cluster, HiPRAG 4×A100 plus API judges. The
  feasible regime for this thesis is inference-only work with released checkpoints and small encoders.

# Major research gaps

## Documented contradictions in the supplied literature

| # | Tension | Side A | Side B | Candidate explanation (tested by) |
|---|---|---|---|---|
| C1 | Does more retrieved context help? | FiD monotone to 100 passages (P04); log-linear scaling with well-allocated context (P18); RAW-RAG flat for k=5-60 with reranking (P26) | Always-RAG < Never-RAG everywhere (P22); context noise (P05) | Retrieval quality and reranking (H01, H11) |
| C2 | Does retrieval help long-tail PopQA? | 14.7 → 38.2 with retrieval (P06) | 35.2 → 24.8 with retrieval (P22) | P22's partial index, chunking, no reranker (H01, H02) |
| C3 | Is graph structure worth it? | 72-86% judge win rates (P08, P09); +27 multi-hop (P24) | Structured methods below best dense retriever (P11); graph expansion −5.78 (P26) | Evaluation regime and corpus scope (H09, H10) |
| C4 | Lexical vs dense retrieval | DPR ≫ BM25 on NQ/TQA (P03) | BM25 wins SQuAD, FEVER, LIMIT; grep agents win (P02, P03, P19, P23) | Query type / constraint structure (H12) |
| C5 | More search turns: good or wasteful? | Long horizons unlock hard tasks (P15) | >27% over-search; process rewards cut searches 29% (P25) | Task difficulty (H07) |
| C6 | Can small LLMs use search as a tool? | RL-trained 3B/7B agents +20-24% (P12) | Prompted Search-o1 with 7B < plain RAG (P12, P13) | Training supplies agency (H05 uses both) |
| C7 | Uncertainty signals vs model sharpness | Entropy compresses on instruct models (P22) | Base and instruct reach similar RL reward (P12, P25) | Instruction tuning causally (H03) |
| C8 | Rerankers | Text reranker essential (P26, P29) | Visual reranker ≈ +0.2 (P29) | Modality maturity (not pursued) |
| C9 | Memorised vs non-memorised questions | 48.6% closed-book answerable (P29); 70-89% "retrieval neutral/harmful" (P22) | Most papers report one aggregate score | Stratified evaluation (H05) |
| C10 | Does retrieval help modern 7-8B LLMs? (added in round 2) | Large gains for 7B readers (P06, P12, P13); full-corpus gains for Llama-3-8B (E55, external) | Always-RAG below Never-RAG on every dataset (P22); E21's similar claim withdrawn (external) | Corpus coverage, prompt, decoding path (H02) |
| C11 | Does better retrieval reduce harm from irrelevant passages? (added in round 3) | Reranking most important; final-k irrelevant (P26); precision is the bottleneck (P22) | Stronger retrievers and rerankers surface more distracting negatives (E53, E54, external) | Precision vs hard-negative accounts (H01, H11) |

## From gaps to hypotheses

Of the 23 candidate gaps, the first search round found 9 already covered by 2025-26 work or not worth pursuing. Examples: direct
corpus interaction for small models (GrepSeek, May 2026); hedging-triggered retrieval for reasoning models
(ReaLM-Retrieve); the "power of noise" effect (shown to be an artefact in July 2026); HippoRAG with small
extractors (HippoRAG v1); RAPTOR vs long context ("Long Context vs RAG", 2025). The remaining gaps became H01-H13.
Two later audits revised the set:
- The second audit dropped H10 (covered by an unbiased GraphRAG evaluation study, E45) and added H14 and H15.
- The third audit narrowed H02 back to TARG, because E21 was withdrawn and FlashRAG already shows the full-corpus
  outcome. It also found that LongMemEval partly covers H06, and that two 2025 papers contest H11's prediction.

After three rounds every remaining hypothesis is *partially covered*, each with a specific, stated open slice.
None is claimed to be completely novel. The full verdict tables for all rounds are in the companion research
log.
