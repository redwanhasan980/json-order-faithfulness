# Progress Log

Update this after every completed step. A resumed session should read this file and
`IMPLEMENTATION_PLAN.md` first, then continue from the first unchecked item.

## Phase 0 — Setup
- [x] Inventory of `papers/` (31 files, 30 unique; Self-RAG duplicated in Base/ and SOTA/)
- [x] Text extraction to `paper_text/P01..P30.txt` (pdftotext; all succeeded)
- [x] Plan written

## Phase 1 — Paper reviews (`notes/Pxx.md`)
- [x] P01 REALM
- [x] P02 RAG (Lewis)
- [x] P03 DPR
- [x] P04 FiD
- [x] P05 Gao survey
- [x] P06 Self-RAG
- [x] P07 CRAG
- [x] P22 TARG
- [x] P08 GraphRAG
- [x] P09 LightRAG
- [x] P10 RAPTOR
- [x] P11 HippoRAG 2
- [x] P24 Do We Still Need GraphRAG
- [x] P26 Is Complex Agentic Memory Needed
- [x] P12 Search-R1
- [x] P13 Search-o1
- [x] P14 DeepResearcher
- [x] P15 ASearcher (Beyond Ten Turns)
- [x] P23 Direct Corpus Interaction
- [x] P25 HiPRAG
- [x] P27 LatentRAG
- [x] P28 Q-RAG
- [x] P19 LIMIT
- [x] P30 Sparse retrieval vocab gaps
- [x] P18 Inference scaling long-context RAG
- [x] P16 ColPali
- [x] P17 VisRAG
- [x] P29 ViDoRe V3
- [x] P20 Agentic RAG survey
- [x] P21 RAG-Reasoning survey
- [x] `_synthesis.md` (relationships, contradictions, gap list) — 23 candidate gaps G01-G23

## Phase 2 — External search
- [x] search_log.md with novelty verdict per gap (E01-E43; 13 hypotheses H01-H13 carried forward)

## Phase 3 — Hypotheses
- [x] hypotheses.md (H01-H13, sections A-G)

## Phase 4 — Ranking
- [x] ranking.md (top-3: Unit A = H01+H02(+H03,H04); Unit B = H06; Unit C = H05)

## Phase 5 — Top-3 plans
- [x] plans_top3.md

## Phase 6 — Word documents
- [x] RAG_Thesis_Hypotheses.docx (built by build/make_docs.py; TOC updated in Word)
- [x] Literature_Review_and_Research_Log.docx
- [x] Verification pass (rendered to PDF via Word; pages inspected; citation cross-check)

## Notes for resuming
- Phase 1 complete 2026-11-01: 30 notes in `notes/`, synthesis with contradictions C1-C9 and gaps G01-G23.
- Phase 2 next: for each gap, search arXiv / ACL Anthology / Semantic Scholar / OpenReview; log in `search_log.md`
  with E-ids for external papers and a verdict OPEN / PARTIALLY COVERED / COVERED.
- Phase 2 complete 2026-11-01. Next: Phase 3 hypotheses.md (H01-H13, sections A-G each).
- Phases 3-5 complete 2026-11-02. Next: Phase 6 — build both .docx with python-docx (build/make_docs.py).
- Phase 6 complete 2026-11-02: both .docx files generated, updated in Word, rendered and checked.

## Phase 7 — Second novelty audit + additional hypotheses (requested 2026-11-02)
- [x] Round-2 searches for H01-H13 (new phrasings, Sep-Nov 2026 window, fetch closest papers)
- [x] Candidate new hypotheses (N-list) generated from notes and vetted by search
- [x] search_log.md: "Round 2" section + new E-ids
- [x] hypotheses.md: updated novelty sections/verdicts; new hypotheses H14+
- [x] ranking.md / plans / doc1 + doc2 parts updated if verdicts change
- [x] Rebuild both .docx, Word update, render check, citation cross-check
- Phase 7 complete 2026-11-02: second audit done (E44-E52), H10 dropped, H02 broadened, H14/H15 added, top-3 now A (H02→H01), B (H06), C (H11); docs rebuilt (42 + 58 pages).

## Phase 8 — Third audit: novelty + feasibility against constraints (requested 2026-11-02)
- [x] Hardware facts checked on the user's PC (32 GB RAM, i7-12700, RTX 4080 16 GB, ~104-138 GB free per Windows drive; user reports dual-boot Linux -> experiments planned there)
- [x] Feasibility audit per hypothesis (RAM, disk, VRAM, GPU-hours vs design, OS tooling, repo reuse claims) -> `feasibility.md`
- [x] Round-3 novelty searches (22 queries; P22 citation check via Semantic Scholar); E53-E63 registered; E21 withdrawal recorded
- [x] Update hypotheses / ranking / plans / doc parts (H02 narrowed to TARG; H06, H11, H14 down-graded; H12 = new Plan C; H11 alternate)
- [x] Rebuild both .docx, render check, citation cross-check
- Phase 8 complete 2026-11-02: top-3 now A (H02 -> H01), B (H06), C (H12); see search_log "Round 3" and feasibility.md.

## Phase 9 — Re-anchor Option A on E01 (requested 2026-11-02)
- [x] E01 set-up and AdaRAGUE code checked; 51 citing papers screened (Semantic Scholar); E64-E65 registered
- [x] H01 rewritten as an extension of E01 (reproduction -> retrieval-quality ladder); H02 now optional; H14 tied to E01's single-model limitation
- [x] Plan A rewritten; ranking recomputed (H01 A 4->5; Unit A 3.75 -> 3.95; top-3 order unchanged: A, B (H06), C (H12))
- [x] Report sources updated; both .docx rebuilt and verified

## Phase 9 — Fresh literature sweep and new hypotheses (2026-11-22)
- [x] Web sweep of 2026 trends and top-lab work (agentic search interfaces, ingest-time compilation, REFRAG-style and optical compression, hybrid linear-attention models, LoRA-in-RL, multilingual/Bengali RAG)
- [x] Novelty checks for ~20 candidate ideas; rejected ones listed with the papers that cover them
- [x] Verdict for every old hypothesis H01-H15
- [x] New option set A-D in `hypotheses_v2_2026-11.md`; banners added to `hypotheses.md` and `ranking.md`
- [x] Second verification pass (2026-11-22): fixed five criteria; A confirmed primary, B backup (generalised beyond Bengali), C third, D dropped; section 0 added to `hypotheses_v2_2026-11.md`; Docs copy updated
- [x] Third pass (2026-11-22): Option E (honest citations) added; literature review and cross-check for A, E, B; section 0 rewritten; Docs copy updated
