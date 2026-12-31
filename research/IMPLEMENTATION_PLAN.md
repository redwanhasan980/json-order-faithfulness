# Implementation Plan — Literature-Grounded RAG Thesis Hypotheses

Started: 2026-11-01. Owner: Md Redwan Hasan (undergraduate thesis). Hardware: 1x RTX 4080, 16 GB VRAM.

The task (see the original brief) is too large for one context window: 30 unique papers
(~400k words of extracted text) + external literature search + ~15-20 hypotheses + two Word
reports. It is therefore executed phase by phase, with every intermediate result written to
disk under `research/` so the work can resume after a context reset without redoing anything.

## Directory layout

```
research/
  IMPLEMENTATION_PLAN.md   this file (the plan; stable)
  PROGRESS.md              live checklist: what is done, what is next (update after every step)
  paper_manifest.json      P-id -> file, page count, word count
  paper_text/Pxx.txt       pdftotext extraction of each paper (source of all claims)
  notes/Pxx.md             one structured review per paper (11 fields from the brief)
  notes/_synthesis.md      cross-paper relationships, contradictions, gap list (Phase 1 output)
  search_log.md            every external query, source, finding, novelty verdict (Phase 2)
  hypotheses.md            full hypothesis write-ups A-G (Phase 3)
  ranking.md               weighted matrix + top-5 comparison + top-3 choice (Phase 4)
  plans_top3.md            week-by-week plans for the top 3 (Phase 5)
  build/                   python-docx scripts that render the two Word reports
  RAG_Thesis_Hypotheses.docx
  Literature_Review_and_Research_Log.docx
```

## Stable paper identifiers (used in every deliverable)

| ID | Category | Paper |
|---|---|---|
| P01 | Foundational | REALM (Guu et al., 2020) |
| P02 | Foundational | RAG for Knowledge-Intensive NLP (Lewis et al., 2020) |
| P03 | Foundational | Dense Passage Retrieval (Karpukhin et al., 2020) |
| P04 | Foundational | Fusion-in-Decoder (Izacard & Grave, 2020/21) |
| P05 | Foundational / survey | RAG for LLMs: A Survey (Gao et al., 2023) |
| P06 | Foundational / self-reflective | Self-RAG (Asai et al., 2023) — duplicated in Base/ and SOTA/ |
| P07 | Self-reflective & corrective | CRAG (Yan et al., 2024) |
| P08 | Graph / structured | GraphRAG, From Local to Global (Edge et al., 2024) |
| P09 | Graph / structured | LightRAG (Guo et al., 2024) |
| P10 | Graph / structured | RAPTOR (Sarthi et al., 2024) |
| P11 | Graph / structured | HippoRAG 2, From RAG to Memory (Gutiérrez et al., 2025) |
| P12 | Agentic RL search | Search-R1 (Jin et al., 2025) |
| P13 | Agentic search | Search-o1 (Li et al., 2025) |
| P14 | Agentic RL search | DeepResearcher (Zheng et al., 2025) |
| P15 | Agentic RL search | Beyond Ten Turns / ASearcher (Gao et al., 2025) |
| P16 | Multimodal | ColPali (Faysse et al., 2024) |
| P17 | Multimodal | VisRAG (Yu et al., 2024) |
| P18 | Scaling & limits | Inference Scaling for Long-Context RAG (Yue et al., 2024) |
| P19 | Scaling & limits | Theoretical Limitations of Embedding Retrieval / LIMIT (Weller et al., 2025) |
| P20 | Survey | Agentic RAG survey (Singh et al., 2025) |
| P21 | Survey | RAG-Reasoning survey (Li et al., 2025) |
| P22 | Adaptive retrieval | Retrieval as a Decision / TARG (Wang, Wei & Ling, 2025) |
| P23 | 2025-26 | Beyond Semantic Similarity: Direct Corpus Interaction (Li et al., 2026) |
| P24 | 2025-26 | Do We Still Need GraphRAG? (Fan et al., 2026) |
| P25 | 2025-26 | HiPRAG (Wu et al., 2025) |
| P26 | 2025-26 | Is Complex Agentic Memory Always Needed? (Bao et al., 2026) |
| P27 | 2025-26 | LatentRAG (Zheng & Worring, 2026) |
| P28 | 2025-26 | Q-RAG (Sorokin et al., 2025) |
| P29 | 2025-26 | ViDoRe V3 (Loison et al., 2026) |
| P30 | 2025-26 | Why Advanced Encoders Lag on Sparse Retrieval (Geng & Yang, 2026) |

External papers found in Phase 2 get IDs `E01, E02, ...` in `search_log.md`.

## Phases

### Phase 1 — Paper review (supplied literature)
1. Inventory: title, authors, year, venue (verified from the PDF's first page / header and, where
   the PDF is an arXiv preprint, the arXiv/venue record), filename, category.
2. For each paper read the full main body (abstract → conclusion, limitations, and the parts of
   the appendix that describe setup or extra results). Bibliographies are skipped. Write
   `notes/Pxx.md` with the 11 required fields immediately after reading, so nothing depends on
   context memory. Any paper that cannot be read fully is flagged in its note.
3. Reading order (grouped so related papers are compared while fresh):
   a. Foundations P01-P06  b. Corrective/adaptive P07, P22  c. Graph/structured P08-P11, P24, P26
   d. Agentic search P12-P15, P23, P25, P27, P28  e. Retrieval limits P19, P30, P18
   f. Multimodal P16, P17, P29  g. Surveys P05 (done in a), P20, P21
4. `notes/_synthesis.md`: cross-paper relationships, contradictions, unexplored variables, and a
   numbered candidate-gap list (G01, G02, ...), each linked to the P-ids that motivate it.

### Phase 2 — External literature search
For each candidate gap: search arXiv / ACL Anthology / Semantic Scholar / Google Scholar /
OpenReview for the closest prior work, record query + source + finding in `search_log.md`,
and give a novelty verdict: OPEN / PARTIALLY COVERED / COVERED. Peer-reviewed vs preprint is
labelled. Covered gaps are dropped or re-scoped, with the reason recorded.

### Phase 3 — Hypotheses
Write every surviving gap as a hypothesis with sections A-G from the brief into
`hypotheses.md` (target 15-20, but only as many as the evidence supports).

### Phase 4 — Ranking
Score 1-5 on the five weighted criteria (25/25/20/15/15), with justifications that separate
evidence-backed from subjective scores. Top-5 deep comparison, top-3 recommendation.

### Phase 5 — Detailed plans
For the top 3: MVE, tools, data/models, baseline, intervention, stats, ablations, minimum
publishable result, failure modes, 12-13 week schedule.

### Phase 6 — Word documents
Render both reports from the markdown sources with python-docx (`build/`). Verify by
re-opening the .docx, checking heading structure, tables, and that every P-/E-id cited in
the hypotheses appears in the bibliography. (No LibreOffice/pandoc on this machine, so
visual verification uses Word COM -> PDF if Word is installed, otherwise structural checks.)

## Rules carried through every phase
- No fabricated papers, authors, DOIs, numbers, or novelty claims. Every number quoted from a
  paper is copied from `paper_text/Pxx.txt` or a fetched page.
- Reported findings (from papers) are kept separate from proposed hypotheses (mine).
- Preprints are labelled as preprints.
- Feasibility is judged against 16 GB VRAM (RTX 4080), ~3 months, first thesis, no paid APIs.
