# Phase 1 Synthesis — Relationships, Contradictions, Candidate Gaps

Source: the 30 per-paper notes `notes/P01.md … P30.md`. Every claim below cites the P-ids it rests on.
Status labels on gaps are Phase-1 only; novelty is decided in Phase 2 (`search_log.md`).

## 1. How the collection fits together (lineage)

1. **Retrieve-then-read foundations (2020).** REALM (P01) learns a retriever through the LM objective and
   already contains a "null document" (retrieval may be unnecessary). DPR (P03) shows supervised dual
   encoders beat BM25 except on lexical-overlap data (SQuAD). RAG (P02) marginalises over DPR passages with a
   seq2seq generator; BM25 wins on entity-centric FEVER. FiD (P04) shows accuracy rising monotonically up to
   100 passages for a *fine-tuned encoder-decoder* reader.
2. **Should we retrieve at all? (2023-2026).** Self-RAG (P06) trains reflection tokens; CRAG (P07) scores
   retrieved evidence with a T5 evaluator and falls back to web search; TARG (P22) gates retrieval with
   training-free prefix-logit uncertainty. Survey P05 frames these as "adaptive" and "corrective" modular RAG.
3. **Structure over the corpus.** RAPTOR (P10) summary trees; GraphRAG (P08) entity graph + community
   summaries for global questions; LightRAG (P09) cheaper dual-level graph retrieval; HippoRAG 2 (P11) uses
   the graph for PPR *retrieval* and re-evaluates all of the above with ground truth. P24 and P26 (2026) ask
   whether structure is still needed.
4. **Agentic search.** Search-o1 (P13, prompted, reasoning models), Search-R1 (P12, outcome-reward RL),
   DeepResearcher (P14, RL on the live web), ASearcher (P15, async long-horizon RL), HiPRAG (P25, process
   rewards against over/under-search), LatentRAG (P27, latent thoughts and queries for speed), Q-RAG (P28,
   RL on the embedder only), DCI (P23, grep-style corpus interaction instead of a retriever). Surveys P20, P21.
5. **Limits of the retriever.** LIMIT (P19) proves single-vector embeddings cannot represent all top-k
   combinations; BM25 nearly solves LIMIT. P30 shows modern encoders lag in learned sparse retrieval because
   of vocabulary design. Inference-scaling study P18 shows *how* to spend more context.
6. **Multimodal documents.** ColPali (P16), VisRAG (P17), ViDoRe V3 (P29, human-annotated end-to-end).

## 2. Documented contradictions / tensions (with candidate explanations)

| # | Tension | Side A | Side B | Candidate explanation to test |
|---|---|---|---|---|
| C1 | Does more retrieved context help? | FiD gains to 100 passages (P04); RAG performance scales ~log-linearly with context when well-allocated (P18); RAW-RAG flat for final-k 5-60 with reranking (P26) | Always-RAG < Never-RAG on every dataset incl. PopQA (P22); excess context = noise (P05) | Retrieval quality/recall of the stack and presence of a reranker, plus reader training (P04 fine-tuned vs P22 zero-shot) |
| C2 | Does retrieval help long-tail PopQA? | Llama2-7B 14.7 → 38.2 with retrieval (P06); dense retrievers strong on PopQA (P11) | Qwen-7B 20.0 → 14.6 and Llama-8B 35.2 → 24.8 with retrieval (P22) | P22 indexes only "a large subset" of Wikipedia in 1,000-char chunks, top-5, no reranker |
| C3 | Is graph structure worth it? | 72-86% LLM-judge win rates (P08, P09); +27 Contain-EM on multi-hop (P24) | Structure-augmented methods underperform best dense retriever on average; LightRAG 6.6 F1 (P11); graph expansion −5.78 (P26) | (i) evaluation regime: LLM preference on global questions vs ground-truth QA; (ii) **corpus confound in P24** — graph backends index each question's own context while dense RAG searches all of Wikipedia |
| C4 | Lexical vs dense retrieval | DPR ≫ BM25 on NQ/TQA/WQ (P03); dense used by nearly every 2024-26 RAG paper | BM25 wins SQuAD (P03), FEVER (P02), nearly solves LIMIT (P19); grep-based agents beat dense-retriever agents (P23); synonyms flip it back (P19) | Query type: exact-constraint / entity-conjunction queries favour lexical, paraphrase favours dense |
| C5 | More search turns: good or wasteful? | Long horizons (>100 calls) unlock hard tasks (P15); more tool calls for harder questions (P14) | Over-search >27% in RL agents; process rewards cut searches 29% *and* raise accuracy (P25) | Task difficulty; on NQ/HotpotQA-style QA most extra searches are redundant |
| C6 | Can (small) LLMs use search as a tool? | RL-trained 3B/7B agents beat RAG by +20-24% (P12) | Prompted Search-o1 with Qwen2.5-7B < plain RAG (P12: 0.206 vs 0.304 EM); non-reasoning 32B agentic RAG hurts math/code (P13); 7B cannot learn browsing (P15) | Prompted agency needs model capacity; RL or SFT supplies it |
| C7 | Uncertainty signal quality vs model sharpness | Entropy compresses on instruction-tuned models; margin robust (P22) | Base and instruct models reach similar final RL rewards (P12, P25) — sharpness may not matter after RL | Untested causally: compare base vs instruct of the *same* model |
| C8 | Rerankers | Text reranker essential (P26 −3.92 without; P29 +13.2) | Visual reranker +0.2 and hurts 4 datasets (P29) | Maturity of multimodal rerankers |
| C9 | Is half of each benchmark solvable without retrieval? | 48.6% of ViDoRe V3 queries answerable closed-book (P29); DeepResearcher filters pass@10-answerable training questions (P14); quadrant (d) 70-89% "retrieval neutral/harmful" (P22) | Most RAG papers report one aggregate score (P06, P07, P12, P24, P25 …) | Aggregate scores mix memorised and non-memorised questions; rankings may change on the non-memorised subset |
| C10 | Does retrieval help modern 7-8B LLMs? (added in round 2; revised in round 3) | Large gains for 7B readers (P06, P12, P13); full-corpus gains for Llama-3-8B under strict EM (E55, external) | Always-RAG below Never-RAG on every dataset (P22); E21's similar claim was withdrawn by its author in Aug 2026 (external) | Partial corpus and chunking (corpus coverage), prompt, decoding path (H02) |
| C11 | Does better retrieval reduce harm from irrelevant passages? (added in round 3) | Reranking is the most important RAG component and makes final-k irrelevant (P26); "the bottleneck is retrieval precision" (P22 App. A.4) | Stronger retrievers return harder negatives and accuracy falls with more passages (E53); a cross-encoder reranker increases the distracting effect of the remaining irrelevant passages (E54) (both external) | Precision vs hard-negative accounts (H01, H11) |

## 3. Recurring methodological weaknesses (substantiated)

- **Small or unclear evaluation samples:** P22 ≈500 per dataset (EM steps of 0.2), P23 ≈50 per QA dataset
  (steps of 2), P13 AIME 30 / AMC 40, P10 layer ablation on one story, P08/P09 125 generated questions.
- **LLM-as-judge without ground truth:** P08, P09 (generator = judge model family), P14, P15, P26 (some
  benchmarks), P29 (answers).
- **Confounds:** P24 corpus scope; P23 backbone (frontier vs 7-32B); P22 retrieval stack + effects at
  near-zero retrieval rates that retrieval cannot explain; P13 back-off to direct answers.
- **Missing strong simple baselines:** P26 documents weak RAG baselines in 14 prior memory papers; P28 lacks a
  supervised multi-hop dense retriever (e.g., MDR); P10 lacks full-document long-context reading.
- **Compute beyond a single GPU:** P12 (8×H100), P14 (live web + cluster), P15 (async RL 32B), P25 (4×A100 +
  API judges), P27 (2×H100), P01 (64 TPUs). Feasible regime for the user: inference-only studies with released
  checkpoints, small embedders (P28: one A100, ≤12 h; ≤330M encoders), 3-8B models in 4-bit.

## 4. Candidate research gaps (Phase-1 list; input to Phase 2)

Notation: *Motivated by* = P-ids that supply the evidence. *Feasibility* = rough first look for 1×RTX 4080 16 GB.

| ID | Candidate gap (one line) | Motivated by | Feasibility (first look) |
|---|---|---|---|
| G01 | The accuracy benefit of adaptive retrieval gating over Always-RAG depends on retrieval quality; with a strong retriever (+reranker, full corpus) gating only saves cost | P22, P06, P07, P20 (lesson iii), C1, C2 | High — inference only; user's repo already implements TARG gates |
| G02 | Causal test of "entropy compresses with instruction tuning": base vs instruct of the same model, AUROC of entropy/margin for predicting retrieval benefit Δ(q) | P22, C7 | High — inference only, 7-8B 4-bit |
| G03 | Pre-retrieval (model-uncertainty) vs post-retrieval (evidence-quality / reranker score) gating, and their combination, as predictors of Δ(q) | P22, P07, P06, P26 | High |
| G04 | Parametric-knowledge stratification: method rankings (never/always/adaptive/agentic RAG) change on the subset the same model cannot answer closed-book | P29, P14, P22, C9 | High — needs closed-book sampling + existing outputs |
| G05 | Corpus-matched re-evaluation of GraphRAG vs dense for multi-hop QA (per-question corpus vs pooled vs full Wikipedia) | P24, P11, P26, C3 | Medium-High — graph construction with a small LLM is the slow part |
| G06 | Reader capability × memory representation: do structured/condensed memories help *small* readers where raw-history RAG helps strong readers? | P26 (author-flagged), P09, P10, P11 | Medium-High — LoCoMo is small |
| G07 | Same outputs scored under LLM-judge preference vs ground-truth QA: does the "graph RAG wins" conclusion flip? | P08, P09, P11, P05 | Medium |
| G08 | Direct corpus interaction (grep/read tools) vs dense-retriever tool for *small open* agents, matched backbone | P23, P19, P30, C4 | Medium-High |
| G09 | Dense-vs-lexical/hybrid gap in end-to-end RAG accuracy grows with the number of query constraints (LIMIT-style conjunctions) | P19, P30, P03, P02, C4 | High |
| G10 | Learned sparse retrievers (SPLADE-v3 / VT) as RAG retrievers for entity-centric long-tail QA | P30, P19, P02 | High |
| G11 | Training-free step-level uncertainty gating on released RL search agents (Search-R1 / HiPRAG checkpoints) | P25, P22, P12, P21 | High — inference only |
| G12 | Knowledge-based vs counterfactual definitions of over-search: agreement and effect on reported efficiency | P25, P15 | High — inference only |
| G13 | Are explicit thoughts needed in RL search agents? Thought-budget ablation (EM vs latency) | P27, P12, P21 | High — inference only |
| G14 | Metric sensitivity of agentic-search conclusions (EM vs cover-EM vs F1 vs LLM judge) | P12, P13, P14, P24, P25 | High — re-scoring |
| G15 | Retriever transfer of learned search policies (E5-trained agent with BM25/BGE/reranked retrieval) | P12, P27, P15 | High — inference only |
| G16 | Reranking × inference-scaling interaction; do RAG scaling curves hold for 7-8B models with ≤32k context? | P18 (author-flagged), P26, P04, P29 | High |
| G17 | Summary tree (RAPTOR) vs full-document reading as a function of document length relative to the reader's effective context | P10, P18, P05, P26 | Medium-High |
| G18 | Q-value as an adaptive stopping signal in multi-step retrieval; RL vs supervised multi-step embedder at matched compute | P28, P22 | Medium (RL training of ≤330M embedder on 16 GB) |
| G19 | Verbal hedging in reasoning traces as a retrieval trigger vs logit-margin, for small reasoning models | P13, P22, P15 | Medium |
| G20 | Replication of "irrelevant documents can help" with modern instruct LLMs | P05, P04, P22 | High feasibility, likely low novelty |
| G21 | Abstention-aware (risk-coverage) evaluation of search agents | P14, P07, P05 | High |
| G22 | Text-pipeline vs vision-pipeline gap as a function of page content type | P16, P17, P29 | Low-Medium (multimodal engineering) |
| G23 | HippoRAG 2's advantage with small (≤8B) OpenIE extractors | P11, P24 | Medium |

Gaps likely to be merged after Phase 2: G01+G03 (gating conditions), G09+G10 (lexical vs dense for RAG),
G11+G12 (efficiency of agents), G14+G04 (evaluation validity).
