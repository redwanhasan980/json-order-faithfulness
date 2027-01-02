# JSON Field Order and Context Faithfulness

Thesis project (Md Redwan Hasan, Kawsar Ahmed Hridoy; supervisor Fazle Rabbi Rakib).

**Question.** Most RAG systems return JSON with the `answer` field first. When the retrieved document contradicts
what a small model learned in training, does an answer-first schema make the model answer from memory instead of
from the document — and does an evidence-first schema (`{"evidence", "answer"}`) fix it?

**Base paper.** Kumar et al. (2026), *Structure Tax: How Structured Output affects LLMs Performance*
(arXiv:2610.12056) — field order changes accuracy on reasoning tasks. We extend it to knowledge conflicts,
faithfulness metrics and constrained decoding.

**Status (2 January 2027).** The supervisor approved the proposal and confirmed Structure Tax as the base paper. Phase 1 checked the inference pipeline on Qwen3-1.7B and Qwen3-4B against published field-order results, using released code from a later study because Structure Tax has none. Phase 2 prepared the datasets, froze the development/test splits and ran the NQ-Swap development pilot on Qwen3-0.6B, 1.7B, 4B and 8B-FP8. Phase 3 began with a development check of ConFiQA and FaithEval. The frozen test configuration and the preregistered analysis are drafted (`configs/frozen.json`, `docs/PREREGISTRATION.md`) and wait on the decisions listed in `results/dev-check/README.md`.

| File | Contents |
|---|---|
| `PROPOSAL.md` | Full research proposal: motivation, gap, hypotheses, assumptions, method, plan, risks |
| `HANDOFF.md` | Instructions and verified facts for the next person or AI agent working on this |
| `docs/IMPLEMENTATION_PLAN.md` | Phase 1 pipeline-check checklist and target results |
| `PROGRESS.md` | Decisions, dataset revisions, commands and run results for both phases |
| `results/pilot/` | NQ-Swap development pilot: decision-point summary, tables and the matcher hand check |
| `results/dev-check/` | ConFiQA and FaithEval development check: parser refinements, second hand check, precision and budget |
| `docs/PREREGISTRATION.md` | Draft of the preregistered test analysis that the freeze makes binding |
| `src/jof/`, `tests/` | Experiment code (loaders, prompts, parser, scorer, runner, statistics) and unit tests |
| `scripts/` | Dataset preparation, vLLM launcher, throughput benchmark, pilot analysis, budget, Phase 1 runner and audit |
| `configs/` | Run configurations for the pilot and the development checks |
| `data/splits/` | Frozen split membership for NQ-Swap, ConFiQA and FaithEval (IDs only) |
| `prompts/PROMPTS.md` | Exact prompt texts (base-paper reproduction and our conditions) |
| `schemas/` | JSON schemas for the constrained-decoding conditions |
| `docs/RELATED_WORK.md` | Base paper, five closest papers, datasets and background |
| `docs/NOVELTY_LOG.md` | What was searched for novelty, when, and the result |
