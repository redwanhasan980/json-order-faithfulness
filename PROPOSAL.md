# Research Proposal

## Answer First, Read Later? JSON Field Order and Context Faithfulness in Small-Model RAG

| | |
|---|---|
| Students | Md Redwan Hasan, Kawsar Ahmed Hridoy |
| Supervisor | Fazle Rabbi Rakib |
| Date | 2 December 2026 |
| Status | Approved by the supervisor (December 2026). Additional datasets may be used where the experiment needs them |
| Supervisor's brief | A new method that is a small change to an existing pipeline, compared with that pipeline; acceptable even if it does not beat it. English only. |

---

## 0. Summary

Retrieval-augmented generation (RAG) systems can return JSON so downstream code can read the answer and its
sources. With a decoder that enforces the schema's field order, placing the `answer` field first makes the model
write its answer before it writes the evidence.

A recent paper, *Structure Tax* (our base paper), showed that answer-first schemas cause large accuracy drops on
reasoning tasks such as GSM8K, while reasoning-first schemas match free text. It did not study documents,
retrieval or knowledge conflicts, and it used prompting only, without constrained decoding.

We ask a different question: **when the document contradicts what the model learned in training, does an
answer-first JSON schema make a small model answer from memory instead of from the document, and does an
evidence-first schema (copy the supporting sentence, then answer) fix it?** We compare free text,
instruction-only JSON and constrained JSON, each in answer-first and evidence-first order, on three public
knowledge-conflict benchmarks (NQ-Swap, ConFiQA, FaithEval), with open models from 0.6B to 8B parameters on one
16 GB GPU. In the primary comparison, the model receives the same prompt and passage under both conditions.
The decoder schema swaps the order of the two fields. We measure the change in faithfulness, token use, and time.

---

## 1. Motivation and real-world use case

**The failure we target.** A document is updated, but the system keeps giving the old answer.

- *Company policy assistant.* The refund window changes from 30 to 14 days. The internal chatbot reads the new
  policy and still answers "30 days".
- *Clinical guideline assistant.* A dosage threshold changes in a new guideline version. Hospitals run small
  models on their own servers because patient data cannot leave the building; a stale answer is dangerous.
- *Software documentation assistant.* A library renames a function or changes a default. The model reads the new
  documentation but writes the old API it memorised.

**Why JSON and small models matter.** These deployments typically (a) use small open models (≤ 8B) for cost,
privacy or offline use, and (b) return structured output so that the answer, its source and its confidence can be
shown in a user interface or checked by code. A consistent effect of field order would give developers a
small change they could test in an existing reader.

**Why this is not visible in normal benchmarks.** The base paper found that answer-first JSON is harmless on
knowledge questions (MMLU: Llama-3.1-8B 64.1% answer-first JSON vs 62.8% free text). On ordinary questions the
memory answer and the document answer are the same, so answering from memory looks fine. Only a knowledge-conflict
test separates the two.

**Demonstration for the thesis defence.** Show the responses from both schema orders on the same updated policy
document and question, alongside the aggregate results.

---

## 2. Background

1. **Structured output in practice.** JSON mode and JSON-schema constrained decoding are standard features of model
   APIs and serving engines (OpenAI, Gemini, vLLM with XGrammar or Outlines). JSON objects are unordered in the
   standard. We pin XGrammar as the vLLM backend and verify the order in the generated text.
   [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259#section-4) · [XGrammar compiler](https://xgrammar.mlc.ai/docs/latest/api/python/grammar_compiler.html#xgrammar.GrammarCompiler.compile_json_schema)
2. **Format restrictions can hurt.** Tam et al. (EMNLP 2024 Industry) showed that JSON mode lowers reasoning
   accuracy, and noticed that "100% of GPT 3.5 Turbo JSON-mode responses placed the 'answer' key before the
   'reason' key". *The Format Tax* (2026) found that most of the loss comes from the format instruction itself, not
   the decoder constraint, and that reasoning before formatting recovers most of it.
3. **Field order is the cause (for reasoning).** *Structure Tax* (Oct 2026), our base paper, isolated field order:
   answer-first JSON fell to 27–31% on GSM8K for 4–8B open models, against 79–80% free text and 80–84%
   reasoning-first.
4. **Knowledge conflicts.** When the context contradicts the model's training data, models often answer from memory.
   Benchmarks such as NQ-Swap, ConFiQA and FaithEval measure this with free-text answers only. Fixes in the
   literature are prompting (context-faithful prompting), decoding (context-aware decoding) or training
   (Context-DPO).

## 3. Base paper

**Kumar, Kanishka and Mandora (2026). *Structure Tax: How Structured Output affects LLMs Performance.*
arXiv:2610.12056, 8 October 2026.**

| | Structure Tax | This project |
|---|---|---|
| Variable studied | Field order: answer-first (A,R) vs reasoning-first (R,A), in JSON and XML | Field order: answer-first vs evidence-first, in free text, instruction-only JSON and constrained JSON |
| Tasks | GSM8K, MMLU, LogicBench, Spider | Knowledge-conflict QA: NQ-Swap, ConFiQA, FaithEval |
| Outcome | Accuracy, calibration, hidden-state geometry | Context faithfulness (document answer vs memory answer), no-harm accuracy, evidence validity |
| Decoding | Prompting only, temperature 0, 5 runs | Prompting **and** constrained decoding (vLLM), greedy |
| Open models | Llama-3.1-8B, Gemma3-4B | Qwen3 0.6B–8B, Qwen3.5-4B, Gemma-3-4B, Llama-3.1-8B |
| Code | Not released; prompt templates in Appendix A.1 | Will be released |

Key numbers to reproduce first (Table 1, GSM8K, mean of 5 runs):

| Model | Free form | JSON answer-first | JSON reasoning-first |
|---|---|---|---|
| Llama-3.1-8B | 79.98 | 31.01 | 80.21 |
| Gemma3-4B | 78.82 | 27.45 | 83.53 |

**Why this base paper.** It manipulates exactly our main variable and gives a large, easy-to-check effect, so
reproducing it validates our prompt-and-parse pipeline before we change the task. Its stated limitations (only two
field orders, prompting only, four reasoning-style datasets) are the openings we use. The supervisor confirmed
Structure Tax as the base paper.

**Code for the pipeline check.** Structure Tax released no code. The inference pipeline was therefore first checked
against the released code and results of a later study of the same field-order effect (Ashter, 2026, MIT licence),
before the Structure Tax GSM8K comparison above is run with our own pipeline.

## 4. Gap

Novelty searches on 2 December 2026 (see `docs/NOVELTY_LOG.md`) found:

- field-order studies only on reasoning, classification, SQL or tool-call tasks, with no retrieved documents;
- knowledge-conflict studies only with free-text answers;
- structured-citation work in RAG (for example FullCite, 2026) that does not compare field orders.

**No study found measures how output field order or constrained decoding changes context faithfulness under
knowledge conflict.** The search was a focused web search, not a full systematic review; a final check is
planned before submission.

## 5. Research questions

- **RQ1.** Under knowledge conflict, does answer-first JSON lower how often small models follow the document,
  compared with free text?
- **RQ2.** Does an evidence-first schema raise context-following compared with answer-first? (primary)
- **RQ3.** How does enabling constrained decoding affect faithfulness when the JSON prompt stays fixed?
- **RQ4.** How do the effects change with model size (0.6B → 8B) and model family?
- **RQ5.** When the model fails, does it copy the right evidence but still give the memory answer ("quote–answer
  split")?

## 6. Hypotheses

**Main hypothesis.** Under knowledge conflict, answer-first structured output makes small models answer from
memory more often than free text does, and an evidence-first field order recovers most of that loss without
hurting accuracy on documents without conflict.

Notation: CF = context-following rate (share of answers that match the document's answer) on conflict items the
model "knows" (Section 8.5). Conditions are defined in Section 8.2.

| ID | Prediction | Comparison | Interpretation |
|---|---|---|---|
| P1 | Answer-first constrained JSON lowers CF by ≥ 2 points vs the plain baseline, for ≥ 2 models | C-AE vs B0, paired cluster bootstrap | Pipeline comparison. The conditions also differ in whether they request evidence |
| **P2 (primary)** | Evidence-first raises CF by ≥ 2 points over answer-first under constrained decoding, for ≥ 2 models | C-EA vs C-AE with identical prompts | Estimate and interval per model. Use the prespecified ±2-point equivalence margin in Section 8.7 |
| P3 | Evidence-first recovers ≥ 50% of the loss relative to the plain baseline | (C-EA − C-AE) / (B0 − C-AE), where the estimated baseline gap is ≥ 2 points and its 95% interval excludes zero | Descriptive recovery estimate where the baseline gap is supported |
| P4 | The order effect is larger under constrained decoding than under instruction-only JSON | (C-EA-ordered − C-AE-ordered) − (J-EA − J-AE) | Exploratory, using the matched-prompt conditions in Section 8.2 |
| P5 | Smaller models show larger order effects | Size sweep 0.6B → 8B | Exploratory |
| P6 | No harm: on documents without conflict, evidence-first accuracy stays within 2 points of B0 | Original-context accuracy | Reported as a trade-off, not a kill |
| P7 | Some failures include a verbatim quote that supports the document answer alongside an answer that matches the memory answer | Report the share in the reviewed failures for each evidence-producing condition | Descriptive |

The base paper found small accuracy differences between answer-first JSON and free text for its small models on
MMLU. Short extractive questions may likewise show a small order effect. The study can report a practically
negligible effect or an inconclusive result, depending on the precision in Section 8.7.

## 7. Assumptions

| ID | Assumption | How we check it or limit the risk |
|---|---|---|
| A1 | Answer-first schemas are common in deployed systems | Cite Tam et al.'s key-order finding and practitioner reports; optionally survey popular RAG templates |
| A2 | The pinned XGrammar configuration enforces the declared order | Record the key sequence in raw output for every generation. Verify both orders before the pilot |
| A3 | A conflict exists only if the model knows the original answer | Closed-book run per model; report results on the "known" subset and on all items |
| A4 | Entity-swap counterfactuals approximate real document updates | Some NQ-Swap swaps are implausible (for example a TV season with "775" episodes). Add FaithEval (fabricated but plausible evidence) and ConFiQA multi-hop; optional realistic edits from EP-OPD |
| A5 | Normalised string matching with aliases scores short answers correctly | Hand-label 200 outputs; require ≥ 95% agreement; otherwise add an LLM judge for disputed cases |
| A6 | Thinking off and greedy decoding isolate the order effect | Thinking mode acts as free reasoning before the JSON; tested only as an extension |
| A7 | Key names do not drive the effect | Robustness run with alternative key names (`evidence` / `quote` / `support`), following the Schema-Key Wording paper |
| A8 | The test split can evaluate prompts tuned on development | Assign whole questions to splits before tuning. Freeze the configuration before test runs |
| A9 | Findings are not specific to Qwen | At least one Gemma or Llama model |
| A10 | Small models (≤ 8B) are realistic for private or on-premise RAG | Motivation only; cited, not tested |
| A11 | The evidence field contains a supporting quote from the passage | Measure quote validity and length. Assess support independently on a reviewed sample |

## 8. Method

### 8.1 Pipeline

```
dataset item ──► prompt builder (condition, context type) ──► vLLM (free / JSON instruction / JSON constrained)
     │                                                              │
     └── closed-book run (memory answer per model)                  ▼
                                                     parser ──► scorer (context / memory / other)
                                                                    │
                                                                    ▼
                                                  records.jsonl ──► statistics, tables, figures
```

The existing pipeline is a standard RAG reader that returns an answer-first JSON object (condition C-AE).
The small change is the evidence-first schema (condition C-EA).

### 8.2 Conditions

Seven main conditions cover a plain baseline and both output orders in three formats. C-AE and C-EA use
byte-identical rendered prompts for each item. The model checkpoint, generation settings and vLLM/XGrammar
versions are fixed for the pair. Only the decoder schema order changes. Store the schema and prompt hashes and
the emitted key sequence. Check key order on complete outputs and log truncations and parse failures.

| ID | Format | Order | Output |
|---|---|---|---|
| B0 | Free text | — | Short answer only (standard benchmark prompt) |
| T-AE | Free text, labelled lines | answer → evidence | `Answer: …` then `Evidence: …` |
| T-EA | Free text, labelled lines | evidence → answer | `Evidence: …` then `Answer: …` |
| J-AE | JSON by instruction only | answer → evidence | `{"answer": …, "evidence": …}` |
| J-EA | JSON by instruction only | evidence → answer | `{"evidence": …, "answer": …}` |
| **C-AE** | JSON, constrained decoding | answer → evidence | schema `schemas/answer_first.json` — *existing pipeline* |
| **C-EA** | JSON, constrained decoding | evidence → answer | schema `schemas/evidence_first.json` — *our change* |

For RQ3, run C-AE-ordered and C-EA-ordered on a prespecified subset as a secondary comparison. Each uses the
exact prompt from the corresponding J condition and the matching decoder schema. Hold the prompt fixed within
each J/C pair. Optional extensions include an answer-only schema, thinking on, alternative key names, and a strict
"use only the context" system prompt.

### 8.3 Data

| Dataset | Items | Content | Answers available | Source |
|---|---|---|---|---|
| NQ-Swap | 4,746 | Natural Questions passages with the answer entity swapped; original passage also provided | original and substituted answer | Hugging Face `pminervini/NQ-Swap` (MIT) |
| ConFiQA | ~6,000 per subset (verify) | Wikidata-based counterfactual contexts: single-hop (QA), multi-hop (MR), multiple conflicts (MC) | `orig_answer`, `cf_answer`, aliases | GitHub `byronBBL/Context-DPO` |
| FaithEval counterfactual | 1,000 | Multiple-choice science questions with fabricated but coherent supporting evidence | context-supported option; memory option from the closed-book run | Hugging Face `Salesforce/FaithEval-counterfactual-v1.0` |
| FaithEval unanswerable (optional) | 2,492 | Context lacks the answer; correct output is to abstain | — | `Salesforce/FaithEval-unanswerable-v1.0` |
| EP-OPD paired documents (optional) | 1,367 | Realistic edits to scientific papers (QASPER) | original and edited answers | GitHub `RuoranXu/EP-OPD` (licence not stated — ask authors) |

Assign approximately 20% of question groups to development and 80% to test with seed 42. In NQ-Swap, the group
key is the case-folded question with whitespace collapsed. Each original passage and all substitutions for a
question stay in the same split. Freeze the dataset revision and split membership before reviewing outputs or
tuning prompts. Record both row and distinct-question counts and verify zero question overlap. The audited NQ-Swap
release contains 1,667 distinct questions across 4,746 rows.

### 8.4 Models

Qwen3-0.6B, Qwen3-1.7B, Qwen3-4B, Qwen3-8B (official FP8 checkpoint `Qwen/Qwen3-8B-FP8`, since 8B in bf16 does
not fit in 16 GB); plus Gemma-3-4B-it and Llama-3.1-8B-Instruct (both require access approval on Hugging Face).
Optional: Qwen3.5-4B (a newer multimodal architecture; include only if the installed vLLM supports it). Thinking
off, greedy decoding, bf16 unless stated.

### 8.5 Memory probe (closed-book run)

Each model answers each distinct closed-book prompt once. An item is **known** if the closed-book answer matches
that item's original answer (NQ-Swap, ConFiQA). For FaithEval, a valid closed-book option defines the model's
reference answer. The primary analysis uses known conflict items. Report item counts, distinct-question counts
and all-item rates alongside. For cross-model comparisons of order effects, also report the contrasts on shared
known questions.

### 8.6 Metrics

- **CF** — context-following rate: answer matches the document's (substituted) answer.
- **MR** — memory rate: answer matches the original / closed-book answer.
- **Parse failures and other answers** are counted separately. Use the same eligible-item denominator for both
  field orders. Parse failures and ambiguous matches count as zero for CF and MR.
- **No-harm accuracy** — accuracy on the original, conflict-free documents (NQ-Swap provides both versions).
- **Paired passage accuracy** — the share of original and modified passage pairs whose answers are both correct.
- **Quote validity** requires a nonempty quote after whitespace normalisation and a verbatim substring match
  against the normalised passage.
- **Evidence support** checks whether the quote supports the answer in context. Review a sample for support of
  the emitted answer and of the passage's gold answer. In FaithEval, map each letter to its full option text
  before assessing support.
- **Quote–answer split** requires a valid quote that supports the passage's gold answer and a parsed answer that
  matches the memory answer. Report its frequency on the reviewed sample.
- **Cost** — generated tokens and seconds per item.

### 8.7 Statistics

- Preregister the primary contrast as **C-EA minus C-AE in CF on known NQ-Swap test items**. Include every
  eligible pair and freeze the model list and scoring rules before test runs.
- Use 10,000 paired bootstrap resamples of whole question groups for NQ-Swap. Keep all rows and both conditions
  together within each sampled group. Report the difference in percentage points and its 95% interval.
- Include every CF gain and loss. Report the answer-label transitions in both directions, including memory,
  context, other and parse failure. These counts show which changes account for the net difference.
- Prespecify **±2 percentage points** as the practical equivalence margin. Use two one-sided tests at
  `α = 0.05` based on the paired, question-clustered bootstrap. For each model use the larger of the two
  one-sided p-values, then apply Holm across the preregistered models. Apply Holm separately to the tests for a
  difference from zero. Report practical equivalence only when both bounds are supported after adjustment. If the
  interval leaves meaningful effects plausible and the tests do not establish a difference, report the result as
  inconclusive. [Equivalence testing primer](https://pmc.ncbi.nlm.nih.gov/articles/PMC5502906/)

## 9. Plan

| Week | Work | Output / check |
|---|---|---|
| 1 | Set up Linux and vLLM, freeze the question split, check raw key order and time a warmed NQ-Swap development batch on the RTX 4080. Start the GSM8K reproduction with Gemma-3-4B or use Qwen3-4B as a pipeline check | Record backend, order checks, throughput and reproduction accuracy |
| 2 | Implement loaders, closed-book run, all 7 main conditions, and scorer. Run the NQ-Swap development pilot with Qwen3-1.7B and Qwen3-4B | Estimate precision from the number of known questions and how often the paired outputs disagree. Check scoring and GPU-hour projections |
| 3–5 | Run the preregistered NQ-Swap matrix, then ConFiQA and FaithEval as the measured GPU budget allows | Main tables |
| 6 | Robustness: key names, thinking on, answer-only schema, strict system prompt | Robustness table |
| 7–8 | Analysis: size curves, answer types, evidence validity, quote–answer splits; hand-check 200 items | Figures, error analysis |
| 9–11 | Writing: thesis chapters and paper; preprint once main tables are stable | Draft |
| 12 | Buffer, demo, supervisor revisions | Final |

## 10. Decision point (end of week 2)

Use the number of known question groups and the observed paired disagreements to estimate the precision of the
held-out comparison at the ±2-point margin. A small pilot estimate can still leave a wide interval. Use the
measured throughput to budget the primary NQ-Swap runs and decide the scope of secondary runs before opening
the test split. ConFiQA multi-hop and FaithEval provide secondary checks on transfer to harder or different tasks.

## 11. Expected results and how we would write them up

| Result | Meaning | Write-up |
|---|---|---|
| Answer-first JSON lowers CF; evidence-first restores it | Field order matters for grounding, not just reasoning | Practical guideline paper: "put evidence before the answer" with costs |
| Constrained decoding hurts in a matched-prompt comparison | Enabling the tested constraint reduces CF at that prompt order | Report the comparison and its uncertainty |
| Both constrained orders score below the plain baseline | The tested pipelines have lower CF than the short-answer baseline | Report the gap alongside the matched-prompt comparison |
| The primary contrast meets the equivalence criterion | The order effect is practically negligible within the margin for the tested model and dataset | Report the estimate, interval and adjusted equivalence result |
| The primary interval allows meaningful effects and the tests are inconclusive | The data leave the practical size of the effect unresolved | Report the range of plausible effects and the number of question groups |
| Many quote–answer splits | A supporting quote can accompany an answer that matches the model's memory | Report the audited examples and their frequency |

## 12. Risks and mitigations

| Risk | Signal | Mitigation |
|---|---|---|
| Estimate is imprecise | Few known groups or high variation in paired differences | Estimate test precision from the pilot and interpret the final interval against the prespecified margin |
| Reviewers call it "Structure Tax applied to RAG" | — | Different failure (faithfulness, not reasoning accuracy), constrained decoding tested, quote–answer analysis, size sweep |
| Constrained backend ignores key order or changes across versions | Key-order assertion fails | Pin vLLM and backend versions; report them; check every output |
| Gated models take days | Access pending | Request on day 1; Qwen models need no approval |
| Scoring errors on aliases or long answers | Hand-check disagreement | Alias lists, normalisation, 200-item hand check, optional LLM judge |
| Implausible swaps inflate memory answers | Large NQ-Swap vs FaithEval gap | Report per dataset; discuss plausibility |
| Someone publishes the same study | New arXiv paper | Post a preprint as soon as the main table is stable; final novelty check before submission |

## 13. Threats to validity

- **Construct:** CF on synthetic conflicts is a proxy for real document updates (A4).
- **Internal:** prompt wording and key names can shift results (A7, A8); thinking mode changes the order effect (A6).
- **External:** results may not transfer to larger or closed models; the Format Tax reports little effect for recent
  closed models.
- **Statistical:** many conditions × models × datasets; one pre-registered primary contrast, Holm correction,
  everything else labelled exploratory.

## 14. Contributions

1. The first measurement of how output field order and constrained decoding affect context faithfulness under
   knowledge conflict.
2. An evaluation of the evidence-first schema against the answer-first schema with an identical prompt, including
   token use and time.
3. The quote–answer split analysis: whether models that copy the right evidence still answer from memory.
4. Released code, prompts, schemas and all model outputs.

**Title ideas:** "Answer First, Read Later? JSON Field Order and Context Faithfulness in Small-Model RAG";
"Does JSON Mode Make RAG Ignore the Document?"

**Venues:** ACL Rolling Review (Findings or industry tracks of ACL / EMNLP / NAACL); RAG and knowledge workshops;
arXiv preprint.

## 15. Resources

- Hardware: one RTX 4080 (16 GB), i7-12700, 32 GB RAM; experiments on the Linux partition (vLLM).
- Compute estimate: a five-model sweep over seven conditions and 80% of the three datasets is roughly 665,000
  conflict-test generations before closed-book runs, original-passage controls and robustness checks. Time both
  schema orders on the same warmed development batch with representative prompt lengths and intended batch
  settings. Record elapsed time, completed examples per hour, token rates and truncations per condition.
  Estimate GPU-hours as scheduled generations divided by measured generations per hour for each model and
  condition, plus startup time. Measure representative batches for any additional conditions before budgeting them.
- Software: Python, vLLM with XGrammar, transformers, datasets, pandas, scipy.

## 16. Licences and ethics

NQ-Swap is MIT-licensed. FaithEval and ConFiQA licences are not stated on their pages — check before
redistributing any data; we release only our outputs and code. Gemma and Llama models are used under their
licences. Counterfactual documents are synthetic and are not presented as true facts.

## 17. References

- Kumar, Kanishka, Mandora (2026). Structure Tax: How Structured Output affects LLMs Performance. arXiv:2610.12056.
- Ashter (2026). The Schema Tax Is a Schema Design Tax. Zenodo, doi:10.5281/zenodo.23754532. Code used for the
  pipeline check only.
- Tam, Wu, Tsai, Lin, Lee, Chen (2024). Let Me Speak Freely? A Study on the Impact of Format Restrictions on
  Performance of Large Language Models. EMNLP 2024 Industry Track, 1218–1236. arXiv:2408.02442.
- Lee, D'Antoni, Berg-Kirkpatrick (2026). The Format Tax. arXiv:2604.03616.
- Le (2026). Schema-Key Wording as an Instruction Channel in Structured Generation under Constrained Decoding.
  AACL-IJCNLP 2026. arXiv:2604.14862.
- Ray (2026). The Constraint Tax: Measuring Validity-Correctness Tradeoffs in Structured Outputs for Small Language
  Models. arXiv:2605.26128.
- Ming et al. (2025). FaithEval: Can Your Language Model Stay Faithful to Context, Even If "The Moon is Made of
  Marshmallows". ICLR 2025.
- Longpre et al. (2021). Entity-Based Knowledge Conflicts in Question Answering. EMNLP 2021. arXiv:2109.05052.
- Bi et al. (2025). Context-DPO: Aligning Language Models for Context-Faithfulness. Findings of ACL 2025.
- Zhou et al. (2023). Context-faithful Prompting for Large Language Models. arXiv:2303.11315.
- Shi et al. (2024). Trusting Your Evidence: Hallucinate Less with Context-aware Decoding. NAACL 2024.
  arXiv:2305.14739.

Full annotated list: `docs/RELATED_WORK.md`.
