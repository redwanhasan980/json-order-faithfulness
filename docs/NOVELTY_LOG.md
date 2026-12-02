# Novelty Log

Purpose: record what has already been searched, so nobody repeats the topic search. **The topic is decided.**
Only one more check is planned: right before writing the paper.

## Rule used (fixed before searching)

The project is "already done" only if a paper tests JSON / structured-output **field order** or **constrained
decoding** on **context faithfulness under knowledge conflict** (counterfactual or updated documents).
Papers about JSON on reasoning tasks, or about conflict-fixing decoding with free-text output, do not count —
they are related work.

## Searches on 2 December 2026

| Query theme | Closest results | Verdict |
|---|---|---|
| JSON schema field order, reasoning before answer | Structure Tax (2610.12056); Your Prompt Is Not the Only Prompt (2608.08254); Capacity, Not Format (2606.09410) | Reasoning / classification tasks only — related work |
| Structured output + citations / faithfulness in RAG | FullCite (2606.07130); Guided Decoding in RAG (2509.06631); citation-verification papers | No field-order comparison; no knowledge conflict |
| Evidence-first schema, quote before answer | Practitioner blog posts; FRONT (2408.04568); Attribute First, then Generate (ACL 2024) | Evidence-first in free text or as advice; not measured under conflict with JSON |
| Format restrictions + constrained decoding | Let Me Speak Freely? (2408.02442); The Format Tax (2604.03616); The Constraint Tax (2605.26128); Constrained Decoding semantic gap (2609.23742); Schema-Key Wording (2604.14862) | No documents or conflicts |
| Structured output + knowledge conflict / context faithfulness | FaithEval; Faithfulness-QA (2604.25313); context-aware decoding variants; Structured Output Benchmark (2604.25359) | Conflict work uses free text; structured-output benchmarks test extraction, not conflict |
| Answer-first vs evidence-first in pipelines | ArchEHR-QA 2026 system (2608.27467) | Pipeline order (answer first, then classify evidence) helped evidence identification; not JSON field order — discuss as a counterpoint |

**Result:** rule not met by any paper found. Topic stands.

**Limits of this check:** focused web and arXiv searches, not a systematic review of Google Scholar or the ACL
Anthology. Very recent preprints may be missed. Re-run the same queries before submission.

## History of earlier candidates (for context only — do not reopen)

| Candidate | Outcome |
|---|---|
| Original H2: JSON mode vs citation quality (ALCE) | Core claim "evidence before answer improves outputs" already shown for reasoning by Structure Tax; would need an 11B NLI scorer. Replaced by this project. |
| H1: training-free fixes for evidence bypass in distilled models (EP-OPD) | Viable (data released, nothing found that does it), but the students preferred this project. |
| Earlier hypotheses H01–H15 and options A–E | Documented in the previous repository `C:\selective-rag\research\`. |
