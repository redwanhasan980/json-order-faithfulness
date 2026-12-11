# JSON Field Order and Context Faithfulness

Thesis project (Md Redwan Hasan, Kawsar Ahmed Hridoy; supervisor Fazle Rabbi Rakib).

**Question.** Most RAG systems return JSON with the `answer` field first. When the retrieved document contradicts
what a small model learned in training, does an answer-first schema make the model answer from memory instead of
from the document — and does an evidence-first schema (`{"evidence", "answer"}`) fix it?

**Base paper.** Kumar et al. (2026), *Structure Tax: How Structured Output affects LLMs Performance*
(arXiv:2610.12056) — field order changes accuracy on reasoning tasks. We extend it to knowledge conflicts,
faithfulness metrics and constrained decoding.

**Status (3 December 2026).** Phase 1 reproduced all three SchemaTax tasks on Qwen3-1.7B and Qwen3-4B using the published implementation. The fresh Qwen3-8B BF16 run requires more GPU memory.

| File | Contents |
|---|---|
| `PROPOSAL.md` | Full research proposal: motivation, gap, hypotheses, assumptions, method, plan, risks |
| `HANDOFF.md` | Instructions and verified facts for the next person or AI agent working on this |
| `docs/IMPLEMENTATION_PLAN.md` | Phase 1 SchemaTax reproduction checklist and target results |
| `PROGRESS.md` | Reproduction decisions, dataset revisions, commands, and run results |
| `prompts/PROMPTS.md` | Exact prompt texts (base-paper reproduction and our conditions) |
| `schemas/` | JSON schemas for the constrained-decoding conditions |
| `docs/RELATED_WORK.md` | Base paper, five closest papers, datasets and background |
| `docs/NOVELTY_LOG.md` | What was searched for novelty, when, and the result |
