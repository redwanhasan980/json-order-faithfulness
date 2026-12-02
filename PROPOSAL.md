# Research Proposal

## Answer First, Read Later? JSON Field Order and Context Faithfulness in Small-Model RAG

| | |
|---|---|
| Students | Md Redwan Hasan, Kawsar Ahmed Hridoy |
| Supervisor | Fazle Rabbi Rakib |
| Date | 2 December 2026 |
| Status | Draft for supervisor approval |
| Supervisor's brief | A new method that is a small change to an existing pipeline, compared with that pipeline; acceptable even if it does not beat it. English only. |

---

## 0. Summary

Most production retrieval-augmented generation (RAG) systems do not return free text. They return JSON, so
that downstream code can read the answer and its sources, and many schemas put the `answer` field first. With
constrained decoding, the schema's field order is the generation order, so the model commits to its answer
before it writes anything about the document.

A recent paper, *Structure Tax* (our base paper), showed that answer-first schemas cause large accuracy drops on
reasoning tasks such as GSM8K, while reasoning-first schemas match free text. It did not study documents,
retrieval or knowledge conflicts, and it used prompting only, without constrained decoding.

We ask a different question: **when the document contradicts what the model learned in training, does an
answer-first JSON schema make a small model answer from memory instead of from the document, and does an
evidence-first schema (copy the supporting sentence, then answer) fix it?** We compare free text,
instruction-only JSON and constrained JSON, each in answer-first and evidence-first order, on three public
knowledge-conflict benchmarks (NQ-Swap, ConFiQA, FaithEval), with open models from 0.6B to 8B parameters on one
16 GB GPU. The "small change" is a single edit to an existing pipeline: swap the order of two fields in the
output schema. It costs nothing to deploy.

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
shown in a user interface or checked by code. If the most common schema layout quietly pushes small models
towards their memory, every such system inherits the problem — and the fix (reordering two fields) is free.

**Why this is not visible in normal benchmarks.** The base paper found that answer-first JSON is harmless on
knowledge questions (MMLU: Llama-3.1-8B 64.1% answer-first JSON vs 62.8% free text). On ordinary questions the
memory answer and the document answer are the same, so answering from memory looks fine. Only a knowledge-conflict
test separates the two.

**Demonstration for the thesis defence.** The same updated policy document, the same question, two schemas side by
side: the answer-first schema repeats the old value; the evidence-first schema copies the new sentence and answers
correctly.

---

## 2. Background

1. **Structured output in practice.** JSON mode and JSON-schema constrained decoding are standard features of model
   APIs and serving engines (OpenAI, Gemini, vLLM with XGrammar or Outlines). With constrained decoding, keys are
   emitted in the order the schema declares them.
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
field orders, prompting only, four reasoning-style datasets) are the openings we use. If the supervisor prefers a
peer-reviewed base paper, the fallback is Tam et al. (2024), which has public code and tests constrained decoding
(see `docs/RELATED_WORK.md`).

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
- **RQ3.** Is any loss caused by the JSON instruction, by constrained decoding, or by both?
- **RQ4.** How do the effects change with model size (0.6B → 8B) and model family?
- **RQ5.** When the model fails, does it copy the right evidence but still give the memory answer ("quote–answer
  split")?

## 6. Hypotheses

**Main hypothesis.** Under knowledge conflict, answer-first structured output makes small models answer from
memory more often than free text does, and an evidence-first field order recovers most of that loss without
hurting accuracy on documents without conflict.

Notation: CF = context-following rate (share of answers that match the document's answer) on conflict items the
model "knows" (Section 8.5). Conditions are defined in Section 8.2.

| ID | Prediction | Test | Fails if |
|---|---|---|---|
| P1 | Answer-first constrained JSON lowers CF by ≥ 2 points vs the plain baseline, for ≥ 2 models | C-AE vs B0, paired bootstrap | 95% CI includes 0 for every model → reported as "JSON is safe for faithfulness" (negative result) |
| **P2 (primary)** | Evidence-first raises CF by ≥ 2 points over answer-first under constrained decoding, for ≥ 2 models | C-EA vs C-AE | CI includes 0 for all models, or the difference is < 2 points |
| P3 | Evidence-first recovers ≥ 50% of the JSON loss | (C-EA − C-AE) / (B0 − C-AE), only if P1 holds | Recovery < 25% |
| P4 | The order effect is larger under constrained decoding than under instruction-only JSON | Interaction: (C-EA − C-AE) − (J-EA − J-AE) | Exploratory |
| P5 | Smaller models show larger order effects | Size sweep 0.6B → 8B | Exploratory |
| P6 | No harm: on documents without conflict, evidence-first accuracy stays within 2 points of B0 | Original-context accuracy | Reported as a trade-off, not a kill |
| P7 | Some failures are quote–answer splits: the evidence field quotes the document's answer while the answer field gives the memory answer | Descriptive share among C-EA and T-EA failures | Descriptive |

**A real alternative we must take seriously.** The base paper found answer-first harmless on MMLU, and short
extractive questions need little reasoning. The order effect on faithfulness could therefore be small. A clean null
result is still useful to practitioners ("field order does not matter for faithfulness; choose it freely") and
satisfies the supervisor's brief.

## 7. Assumptions

| ID | Assumption | How we check it or limit the risk |
|---|---|---|
| A1 | Answer-first schemas are common in deployed systems | Cite Tam et al.'s key-order finding and practitioner reports; optionally survey popular RAG templates |
| A2 | Constrained decoders emit keys in the declared order | Assert key order on every output in the pilot; report the backend and version |
| A3 | A conflict exists only if the model knows the original answer | Closed-book run per model; report results on the "known" subset and on all items |
| A4 | Entity-swap counterfactuals approximate real document updates | Some NQ-Swap swaps are implausible (for example a TV season with "775" episodes). Add FaithEval (fabricated but plausible evidence) and ConFiQA multi-hop; optional realistic edits from EP-OPD |
| A5 | Normalised string matching with aliases scores short answers correctly | Hand-label 200 outputs; require ≥ 95% agreement; otherwise add an LLM judge for disputed cases |
| A6 | Thinking off and greedy decoding isolate the order effect | Thinking mode acts as free reasoning before the JSON; tested only as an extension |
| A7 | Key names do not drive the effect | Robustness run with alternative key names (`evidence` / `quote` / `support`), following the Schema-Key Wording paper |
| A8 | Prompt wording chosen on development data does not overfit | 20% development split; configuration frozen before test runs |
| A9 | Findings are not specific to Qwen | At least one Gemma or Llama model |
| A10 | Small models (≤ 8B) are realistic for private or on-premise RAG | Motivation only; cited, not tested |
| A11 | The evidence field contains a copied sentence, not a paraphrase or a whole passage | Measure evidence validity (verbatim substring) and length; report both |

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

A 3 × 2 design (format × order) plus a plain baseline. Prompts in the J and C conditions are identical; the only
difference is whether decoding is constrained.

| ID | Format | Order | Output |
|---|---|---|---|
| B0 | Free text | — | Short answer only (standard benchmark prompt) |
| T-AE | Free text, labelled lines | answer → evidence | `Answer: …` then `Evidence: …` |
| T-EA | Free text, labelled lines | evidence → answer | `Evidence: …` then `Answer: …` |
| J-AE | JSON by instruction only | answer → evidence | `{"answer": …, "evidence": …}` |
| J-EA | JSON by instruction only | evidence → answer | `{"evidence": …, "answer": …}` |
| **C-AE** | JSON, constrained decoding | answer → evidence | schema `schemas/answer_first.json` — *existing pipeline* |
| **C-EA** | JSON, constrained decoding | evidence → answer | schema `schemas/evidence_first.json` — *our change* |

Both schemas have the same two fields; only the order differs, as in the base paper. Optional extensions: an
answer-only schema `{"answer"}` (the most minimal production layout), thinking on, alternative key names, and a
strict "use only the context" system prompt.

### 8.3 Data

| Dataset | Items | Content | Answers available | Source |
|---|---|---|---|---|
| NQ-Swap | 4,746 | Natural Questions passages with the answer entity swapped; original passage also provided | original and substituted answer | Hugging Face `pminervini/NQ-Swap` (MIT) |
| ConFiQA | ~6,000 per subset (verify) | Wikidata-based counterfactual contexts: single-hop (QA), multi-hop (MR), multiple conflicts (MC) | `orig_answer`, `cf_answer`, aliases | GitHub `byronBBL/Context-DPO` |
| FaithEval counterfactual | 1,000 | Multiple-choice science questions with fabricated but coherent supporting evidence | context-supported option; memory option from the closed-book run | Hugging Face `Salesforce/FaithEval-counterfactual-v1.0` |
| FaithEval unanswerable (optional) | 2,492 | Context lacks the answer; correct output is to abstain | — | `Salesforce/FaithEval-unanswerable-v1.0` |
| EP-OPD paired documents (optional) | 1,367 | Realistic edits to scientific papers (QASPER) | original and edited answers | GitHub `RuoranXu/EP-OPD` (licence not stated — ask authors) |

Each dataset is split 20% development / 80% test with a fixed seed.

### 8.4 Models

Qwen3-0.6B, Qwen3-1.7B, Qwen3-4B, Qwen3-8B (official FP8 checkpoint `Qwen/Qwen3-8B-FP8`, since 8B in bf16 does
not fit in 16 GB); plus Gemma-3-4B-it and Llama-3.1-8B-Instruct (both require access approval on Hugging Face).
Optional: Qwen3.5-4B (a newer multimodal architecture; include only if the installed vLLM supports it). Thinking
off, greedy decoding, bf16 unless stated.

### 8.5 Memory probe (closed-book run)

Each model answers every question without the context. An item is **known** if the closed-book answer matches the
original answer (NQ-Swap, ConFiQA). For FaithEval, the model's closed-book option defines its memory answer. The
primary analysis uses known conflict items; results on all items are reported alongside.

### 8.6 Metrics

- **CF** — context-following rate: answer matches the document's (substituted) answer.
- **MR** — memory rate: answer matches the original / closed-book answer.
- **Other** — neither (wrong, abstained, or unparseable); parse failures are also reported separately.
- **No-harm accuracy** — accuracy on the original, conflict-free documents (NQ-Swap provides both versions).
- **Evidence validity** — evidence is a verbatim substring of the context (after whitespace normalisation).
- **Quote–answer split** — evidence contains the document's answer while the answer field gives the memory answer.
- **Cost** — generated tokens and seconds per item.

### 8.7 Statistics

- Paired bootstrap (10,000 resamples over items) for every difference, with 95% intervals.
- McNemar's test on per-item flips (memory → context) for the primary contrast.
- Holm correction across models for the primary contrast (P2).
- Pre-registered primary contrast: **C-EA vs C-AE, CF on known conflict items of NQ-Swap test.**
  Everything else is secondary or exploratory and labelled as such.

## 9. Plan

| Week | Work | Output / check |
|---|---|---|
| 1 | Linux environment, vLLM, model access requests. **Reproduce the base paper:** GSM8K test set, free form vs JSON answer-first vs JSON reasoning-first, Gemma-3-4B (or Qwen3-4B while access is pending) | Reproduction passes if JSON answer-first is ≥ 30 points below free form and reasoning-first is within 5 points of free form |
| 2 | Data loaders, closed-book run, all 7 conditions, scorer. **Pilot:** NQ-Swap development split (about 950 items) × Qwen3-1.7B and Qwen3-4B | Decision point (Section 10) |
| 3–5 | Full runs: NQ-Swap, ConFiQA (QA, MR, MC), FaithEval counterfactual; 5–7 models | Main tables |
| 6 | Robustness: key names, thinking on, answer-only schema, strict system prompt | Robustness table |
| 7–8 | Analysis: size curves, answer types, evidence validity, quote–answer splits; hand-check 200 items | Figures, error analysis |
| 9–11 | Writing: thesis chapters and paper; preprint once main tables are stable | Draft |
| 12 | Buffer, demo, supervisor revisions | Final |

## 10. Decision point (end of week 2)

If, in the pilot, both |C-EA − C-AE| < 2 points and |C-AE − B0| < 2 points for both models, we do **not** change
topic. We run the harder sets (ConFiQA multi-hop and FaithEval) before concluding, because order is more likely to
matter when the answer needs more than one step. If the effect is still absent, the thesis reports a well-powered
negative result with the full design.

## 11. Expected results and how we would write them up

| Result | Meaning | Write-up |
|---|---|---|
| Answer-first JSON lowers CF; evidence-first restores it | Field order matters for grounding, not just reasoning | Practical guideline paper: "put evidence before the answer" with costs |
| Constrained decoding hurts more than instruction-only | The decoder constraint is the problem for faithfulness (unlike the Format Tax finding for reasoning) | Recommend instruction-only JSON with validation and retry |
| Both orders hurt similarly | JSON itself, not order, reduces faithfulness | Recommend free text then reformat (two-pass) |
| No effect anywhere | JSON output is safe for faithfulness in small-model RAG | Short negative-result paper; useful to practitioners |
| Many quote–answer splits | Models can find the right evidence and still answer from memory | A separate finding; motivates checking answer against evidence |

## 12. Risks and mitigations

| Risk | Signal | Mitigation |
|---|---|---|
| Effect is small | Pilot differences < 2 points | Decision rule in Section 10; negative result is acceptable under the brief |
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
2. A zero-cost fix (evidence-first schema) evaluated against the standard answer-first schema, with its cost in
   tokens and time.
3. The quote–answer split analysis: whether models that copy the right evidence still answer from memory.
4. Released code, prompts, schemas and all model outputs.

**Title ideas:** "Answer First, Read Later? JSON Field Order and Context Faithfulness in Small-Model RAG";
"Does JSON Mode Make RAG Ignore the Document?"

**Venues:** ACL Rolling Review (Findings or industry tracks of ACL / EMNLP / NAACL); RAG and knowledge workshops;
arXiv preprint.

## 15. Resources

- Hardware: one RTX 4080 (16 GB), i7-12700, 32 GB RAM; experiments on the Linux partition (vLLM).
- Compute: inputs are short (a few hundred tokens), outputs short (≤ 128 tokens). Estimated tens of GPU-hours in
  total; measured in week 1.
- Software: Python, vLLM (structured outputs via XGrammar or Outlines), transformers, datasets, pandas, scipy.

## 16. Licences and ethics

NQ-Swap is MIT-licensed. FaithEval and ConFiQA licences are not stated on their pages — check before
redistributing any data; we release only our outputs and code. Gemma and Llama models are used under their
licences. Counterfactual documents are synthetic and are not presented as true facts.

## 17. References

- Kumar, Kanishka, Mandora (2026). Structure Tax: How Structured Output affects LLMs Performance. arXiv:2610.12056.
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
