<!-- PART: method -->
# Purpose and method of the investigation

This log records how the recommendations in *RAG_Thesis_Hypotheses.docx* were produced, so that every claim
can be traced to a paper and a search. It contains evidence-based rationale, observations, intermediate
findings and decision summaries. It does not contain private chain-of-thought.

## Work sequence

| Phase | Activity | Output files (in `research/`) |
|---|---|---|
| 0 | Inventory of `papers/` (31 files, 30 unique — Self-RAG appears twice); text extraction with `pdftotext`; stable IDs P01-P30 | `paper_manifest.json`, `paper_text/`, `IMPLEMENTATION_PLAN.md` |
| 1 | Structured review of each paper (11 fields), written to disk immediately after reading | `notes/P01.md … P30.md` |
| 1 | Cross-paper synthesis: lineage, contradictions C1-C9 (C10 added in round 2, C11 in round 3), methodological weaknesses, candidate gaps G01-G23 | `notes/_synthesis.md` |
| 2 | Targeted web searches per gap; external register E01-E43 (extended to E63 in later rounds); novelty verdict per gap; venue verification | `search_log.md` |
| 3 | Hypotheses H01-H13 with sections A-G | `hypotheses.md` |
| 4 | Weighted ranking; top-5 comparison; top-3 recommendation | `ranking.md` |
| 5 | Detailed 13-week plans for the top three | `plans_top3.md` |
| 6 | Word reports generated with `python-docx`; verified by rendering | `build/make_docs.py`, the two `.docx` files |
| 7 | Second novelty audit at the user's request: new searches for every hypothesis, E44-E52 registered, H10 dropped, H02 broadened, H14-H15 added, ranking and plans revised, reports rebuilt | `search_log.md` (Round 2), `hypotheses.md`, `ranking.md`, `plans_top3.md` |
| 8 | Third audit at the user's request (novelty *and* feasibility): hardware measured on the user's PC; 22 further queries plus a TARG citation check; E53-E63 registered; E21 found withdrawn; H02 narrowed, H06 and H11 down-graded; designs changed to fit 32 GB RAM; H12 replaced H11 in the top three; reports rebuilt | `search_log.md` (Round 3), `feasibility.md`, `hypotheses.md`, `ranking.md`, `plans_top3.md` |
| 9 | Base-paper change at the user's request: Option A re-anchored from TARG (P22) to E01 (ACL 2025, code public); E01's 51 citing papers screened; E64-E65 registered; H01, H02 and H14 rewritten; ranking recomputed (Unit A 3.75 → 3.95); Plan A rewritten | `search_log.md` (Base-paper check), `hypotheses.md`, `ranking.md`, `plans_top3.md` |

A live checklist (`PROGRESS.md`) was updated after every step so the work could resume after an interruption.

## Reading protocol

- Main bodies (abstract to conclusion, including limitations) of all 30 papers were read from the extracted text.
- Appendices were read where they bore on evaluation validity: TARG A.4-A.14, RAGSearch A-D, HiPRAG F, Q-RAG B/F,
  LatentRAG A/B, DeepResearcher data filtering, RAW-RAG section titles.
- Bibliographies were skipped.
- Where PDF extraction garbled tables (Search-R1, Search-o1, DeepResearcher, ASearcher, LatentRAG, Q-RAG, VisRAG,
  ViDoRe V3), numbers were quoted only from legible text or reconstructed averages; the review notes flag this.
- Surveys (P05, P20, P21): framing sections, lessons learned and open problems were read in full; taxonomy
  chapters were skimmed by heading.

<!-- PART: choices -->
# Methodological choices and rationale

- **Stable identifiers.** P-ids (supplied) and E-ids (external) are used consistently across all files and both
  documents, so each hypothesis can be traced to its evidence.
- **Reported vs proposed.** Paper findings are labelled "reported" in the reviews. Interpretations, limitations
  "(mine)" and hypotheses are labelled as the author's. Inferred quantities are marked as inferred; for example,
  TARG's n≈500 is inferred from 0.2-point EM steps.
- **Verdict scale.** OPEN / PARTIALLY COVERED / COVERED. A gap was dropped when its core question had been
  answered (e.g., GrepSeek for small-model corpus interaction). It was kept as PARTIALLY COVERED only when a
  specific slice could be stated (e.g., E02 covers ≤2B models but not 7-8B, full-corpus, reranked retrieval).
- **Why some attractive ideas were dropped.** Training-heavy directions (RL agents, latent reasoning, visual
  rerankers) do not fit one 16 GB GPU in three months. Several inference-only ideas had been published in
  May-Sept 2026 (E13, E06, E31, E36).
- **Scoring rubric.** The brief's weights were used unchanged. Each score is labelled [E] (follows from compute
  arithmetic, released resources or Phase-2 verdicts) or [S] (subjective judgement). Narrow studies sharing all
  infrastructure with a larger study were bundled into thesis-sized units for the top-five comparison. The raw
  individual ranking is also reported so that the bundling decision is transparent.
- **Compute estimates.** Derived from model size (4-bit 7-8B ≈ 5-6 GB weights), dataset sizes and typical vLLM
  throughput on a single consumer GPU. Treat them as order-of-magnitude figures to be confirmed in a pilot.
- **Feasibility bias.** Preference was given to designs that reuse the user's existing two-stage pipeline (GPU
  stage writes records; CPU stage replays analyses). This pipeline makes many ablations nearly free.
- **Feasibility audit (round 3).** Hardware was measured rather than assumed (GPU, RAM, CPU, free disk, WSL
  distributions). Each design was then checked for peak VRAM, peak RAM, disk, GPU-hours and Windows tooling, and
  for whether the repository code can do what the plan claims. Designs that did not fit were changed rather than
  down-scored. Examples: IVF-PQ instead of a flat index; annotated oracles only; H11's grid trimmed; H12's manual
  annotation removed.
- **Choice of base paper.** A base paper should be peer-reviewed, reproducible (code and data released) and
  established enough that examiners recognise it. Its results should also not be in doubt. TARG fails the last
  three criteria (no code, four citations, anomalous numbers). E01 meets all four, and its limitations (one
  model, BM25 only) map directly onto H14 and H01. TARG was therefore kept as a tested method, not as the anchor.
- **Withdrawn work.** When a cited paper's claims were withdrawn by its author (E21), it stayed in the register
  with the withdrawal noted. It is used only as a cautionary case, never as evidence for a hypothesis.
- **Missed-paper check.** The third round deliberately searched for well-known 2024-25 papers that use different
  vocabulary from the hypotheses (e.g., "hard negatives" rather than "reranking × context scaling"; "memory value
  granularity" rather than "representation × reader size"). This search found E53, E54, E55 and E57, which
  changed four verdicts. Earlier rounds had been biased towards very recent preprints.

<!-- PART: limits -->
# Assumptions, limitations, unresolved questions and confidence levels

## Assumptions

- Hardware as measured on 2 November 2026 (from Windows): RTX 4080 with 16 GB VRAM; 31.7 GB RAM; Intel
  i7-12700; 104-138 GB free on each of four Windows drives; WSL 2 with only the Docker distribution installed.
  The user reported that the PC also dual-boots Linux, so experiments are planned for the Linux boot. Its
  partition size was not measured. All plans were checked against this machine (`feasibility.md`). Earlier
  rounds treated RAM as unknown.
- No paid APIs: all judges and extractors are local open models.
- About 13 weeks of mostly full-time work; Python proficiency; basic statistics.

## Limitations of this investigation

- Web search, not a full database query (no Scopus/IEEE Xplore subscription access). Recall of 2026 preprints
  is good but not exhaustive. Several external papers were assessed at abstract or HTML-summary level (marked
  "abstract-level" in the register).
- Venue information for some 2026 preprints may change after this report.
- Extracted PDF text garbled some tables; affected numbers were not quoted.
- Compute and time estimates are derived from the measured hardware and published throughput figures, but have
  not yet been run on the user's machine (week-1 pilot).
- Several key papers found in round 3 were read at HTML-summary level for their set-ups and main findings (E53,
  E54, E57, E58, E59, E61). Their full texts should be read before the corresponding plan starts.

## Confidence in key claims

| Claim | Confidence | Basis |
|---|---|---|
| TARG reports gains at near-zero retrieval rates that retrieval cannot explain | High | Arithmetic from P22 Tables 1-2/S1-S2 (π = 0.001 with +3.0 EM) |
| TARG test sets have ≈500 questions per dataset | Medium | Inferred from 0.2-point EM granularity; not stated in the paper |
| RAGSearch's graph backends search per-question contexts while dense RAG searches all of Wikipedia | High | P24 Appendix B quoted; §5.1.2 |
| DCI multi-hop QA comparison is backbone-confounded | High | P23 §4.1 model list vs Table 2 baselines |
| H06 is partially covered by E57 (reader-dependent memory value); the ≤3B ladder is open | Medium | E57 memory-design section read via HTML; no study with ≤3B readers or a size ladder found in three rounds |
| H01's open slice is not covered by E02, E44, E53 or E54 | Medium | Set-ups of all four checked; none tests whether-to-retrieve gates across retrieval quality |
| E21's central (oracle-based) claims are withdrawn | High | Author's correction notice in the paper's GitHub repository (August 2026), consistent with alphaXiv's summary |
| No paper extends E01 along the retrieval-quality axis | Medium | All 51 citing papers screened by title; the closest (E64, E65 and two others) read at abstract or HTML level |
| No replication of P22 exists | Medium-high | Three search rounds and P22's Semantic Scholar citation list (four citing papers, none a replication) |
| E55 shows Always > Never for Llama-3-8B with full corpus and strict EM | High | FlashRAG benchmark table read (NQ 22.6 → 35.1; PopQA 21.7 → 36.7) |
| H11's original prediction is contested by E53/E54 | Medium-high | Set-ups and main findings of both read via HTML |
| Plans fit 16 GB VRAM / 32 GB RAM after the round-3 changes | Medium | Arithmetic from model sizes, KV-cache formula and index sizes; not yet piloted |
| H10 is covered by E45 | Medium-high | E45 abstract and summary: debiased judging removes or shrinks GraphRAG gains |
| H14 and H15 interactions are untested | Medium | Closest papers (E03 full text; E47, E49, E50 abstracts) checked; robustness-training literature is large, so residual risk remains |
| Compute estimates | Medium-low | Throughput assumptions not yet piloted |
| Publication potential scores | Low-medium | Subjective [S] judgements |

## Unresolved questions

- Does TARG's released implementation (none found) differ from the paper's description? Contacting the authors
  through OpenReview would settle the artefact question faster.
- Does DPR's distribution include gold-passage files for NQ-Open test as well as dev? This determines which NQ
  questions can have an annotated oracle level in H01.
- How large is the recall loss of IVF-PQ against exact search on the 21M corpus, and is exact re-scoring needed?
- Will the supervisor accept a replication component as part of the thesis contribution?
- Did the authors of P22 release code or exact prompts? Reconstructing P22's partial corpus and decoding path is
  the main risk for H02's "P22-like" cell being a faithful replication.
- When E21's corrected version appears, do its non-oracle results change?

<!-- PART: trace -->
# Traceability matrix

| Hypothesis | Gap(s) | Contradiction(s) | Supplied evidence (P-ids) | External evidence (E-ids) | Key supporting observation |
|---|---|---|---|---|---|
| H01 Adaptive retrieval × retrieval quality (extends E01) | G01, G03 | C1, C2, C10, C11 | P22, P06, P07, P20, P26, P03, P05 | E01, E02, E03, E07, E21, E41, E44, E53, E54, E64, E65 | E01 benchmarks 35 methods with BM25 and one model only; P22 claims its gate is retriever-agnostic; E02 best router changes with retrieval quality (≤2B); E53/E54 hard-distractor account |
| H02 TARG replication | (P22 anomaly) + rounds 2-3 | C2, C10 | P22, P06, P12, P13, P05 | E01, E21, E36, E37, E55, E56 | +3.0 EM at π=0.001 (P22 Table 2); full-corpus gains for Llama-3-8B under strict EM (E55); corpus coverage drives RAG gains (E56) |
| H03 Instruction tuning × signals | G02 | C7 | P22, P12, P25, P06 | E04, E31, E01 | Entropy over-triggers on Llama (P22); E04 generic effect |
| H04 Pre vs post signals | G03 | C1 | P07, P22, P06, P26 | E03, E02, E23, E37 | P22 quadrant (b) 10-20%; CRAG evaluator transfer failure (E37) |
| H05 Memorisation stratification | G04, G14 | C6, C9 | P29, P14, P22, P12, P13, P25, P05 | E21, E23, E24, E61 | 48.6% closed-book answerable (P29); pass@10 filter (P14); per-model known/unknown split (E21); leakage changes method comparisons (E61) |
| H06 Reader × memory representation | G06 | — | P26, P09, P10, P11, P05 | E10, E11, E12, E38, E39, E57, E58, E63 | Atomic facts −19.62 (P26) vs +16 F1 (E10); P26 future-work statement; rounds help GPT-4o but not Llama-3.1-8B (E57) |
| H07 Training-free gating in RL agents | G11, G12 | C5 | P25, P12, P22, P15, P21 | E31, E32, E33, E17 | Over-search >27% (P25); TASR margin stopping (E31) |
| H08 Thought budgets | G13 | — | P27, P12, P25, P21 | E14, E19, E20 | ~90% of agent latency in thought/sub-query generation (P27) |
| H09 GraphRAG corpus scope | G05 | C3 | P24, P11, P26, P08, P10, P13 | E08, E09, E29 | P24 App. B per-question corpus; P11 same-corpus gaps ≤9.5 F1 |
| H10 Judge vs ground truth (dropped in round 2) | G07 | C3 | P08, P09, P11, P05, P26 | E08, E45 | Covered: debiased judging removes GraphRAG gains (E45) |
| H11 Reranker × context scaling | G16 | C1, C11 | P18, P26, P22, P04, P29 | E25, E26, E27, E53, E54, E62 | P18 states reranking interaction "remains unknown"; inverted-U with strong retrievers (E53); reranker raises distraction (E54) |
| H12 Constraint count × dense deficit | G09 | C4 | P19, P30, P23, P02, P03, P16 | E13, E14, E16, E22, E42, E43 | BM25 near-perfect on LIMIT (P19); QUEST templates give constraint counts (E42) |
| H13 Q-RAG stopping | G18 | — | P28, P22, P06 | E30, E31 | Q-value early-stopping analysed only post hoc (P28 App. B) |
| H14 Cross-model agreement on retrieval benefit | round 2 | C7 | P22, P06, P20 | E01, E03, E05, E48, E59, E60, E65 | Quadrant mass differs by model (P22); boundary transfer fails for text LLMs (E59) but works for VLLMs (E60) |
| H15 Reader robustness × gating | round 2 | C1, C10 | P04, P06, P07, P22, P12 | E21, E47, E49, E50, E51, E54 | RetRobust compared a gate and fine-tuning side by side, never combined (E49) |
