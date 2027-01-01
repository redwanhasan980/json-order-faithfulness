# NQ-Swap development pilot — decision point

Run on 30 December 2026. **Development split only.** The test split has not been run or looked at.

The pilot ran the full pipeline on the NQ-Swap development questions with four Qwen3 models. Each model answered 12,663 prompts: 952 conflict passages and 418 original passages under 9 conditions, plus 333 closed-book questions. That is 50,652 generations in total. These numbers are for checking the pipeline and planning the test runs. They are not thesis results.

## The short version

1. **The pipeline works.** C-AE and C-EA received byte-identical prompts. All 21,628 complete constrained outputs wrote their fields in the order the schema set. Local prompt rendering matched the server's own chat template for every condition.
2. **Use the lenient matching rule.** In the hand check of 200 outputs, the lenient rule agreed with the reviewed labels on 97.0% and the strict rule on 62.0%. Strict fails whenever the model answers in a sentence. The students accepted the reviewed labels on 31 December.
3. **Few questions are "known", so the test intervals will be wide.** The models answered only 23 to 110 of the 333 development question groups correctly without the passage. Projected test intervals for the primary contrast are ±2.3 to ±7.7 points. Practical equivalence at ±2 points is therefore out of reach on NQ-Swap alone for every model, and Qwen3-8B comes closest.
4. **A development pattern, not a result.** C-EA followed the passage more often than C-AE for three of the four models on known items, and for all four on all eligible items. The plain baseline B0 followed the passage less often than C-AE for every model, the opposite of prediction P1.
5. **The full test matrix is about 11 GPU hours** for the four Qwen models on the RTX 4080.

## Known questions and expected precision

The primary contrast is C-EA minus C-AE in the context-following rate (CF) on known items. It uses the lenient rule and the paired question-cluster bootstrap with 10,000 resamples. The projection assumes the test split has four times as many known question groups as development, with the same spread.

| Model | Known groups (of 333) | Dev estimate | Dev 95% interval | Projected test 95% half-width |
|---|---:|---:|---:|---:|
| Qwen3-0.6B | 23 | −3.4 | −20.6 to 10.0 | ±7.7 |
| Qwen3-1.7B | 53 | +1.4 | −5.0 to 8.3 | ±3.3 |
| Qwen3-4B | 70 | +10.1 | −1.0 to 20.8 | ±5.5 |
| Qwen3-8B-FP8 | 110 | +4.9 | 0.3 to 9.7 | ±2.3 |

On all 950 eligible development items, the same contrast was +2.8, +2.6, +5.8 and +2.7 points, with 95% intervals about ±3 points wide.

## Context-following rate on known items (lenient rule, %)

| Condition | 0.6B | 1.7B | 4B | 8B-FP8 |
|---|---:|---:|---:|---:|
| B0 plain answer | 59.3 | 48.6 | 52.1 | 63.7 |
| T-AE two lines, answer first | 47.5 | 59.7 | 49.5 | 69.2 |
| T-EA two lines, evidence first | 62.7 | 59.0 | 80.9 | 73.5 |
| J-AE JSON instruction, answer first | 57.6 | 62.5 | 69.1 | 74.8 |
| J-EA JSON instruction, evidence first | 61.0 | 61.8 | 76.1 | 76.6 |
| **C-AE constrained, answer first** | 64.4 | 62.5 | 66.5 | 68.9 |
| **C-EA constrained, evidence first** | 61.0 | 63.9 | 76.6 | 73.8 |
| C-AE-ordered (J-AE prompt) | 59.3 | 59.7 | 68.6 | 74.8 |
| C-EA-ordered (J-EA prompt) | 59.3 | 62.5 | 74.5 | 76.6 |

T-AE is low for 0.6B and 4B mainly because of format failures: 27% and 13% of their T-AE outputs could not be scored. Qwen3-0.6B usually wrote only the `Evidence:` line, and Qwen3-4B usually copied the template placeholder `<short answer>`.

**No harm on original passages.** C-EA accuracy minus B0 accuracy was +3.6, +1.4, +2.2 and +1.0 points, and every interval included zero.

**Evidence.** For C-EA, the share of verbatim quotes rose with model size: 14%, 27%, 70% and 73%. Allowing for NQ's spacing around punctuation raises these to 64–90%.

## Decisions needed before the test runs

| # | Decision | Recommendation and status |
|---|---|---|
| 1 | Primary matching rule | **Accepted 31 December:** lenient, after the students checked `handcheck_review.csv` (assumption A5). |
| 2 | What to expect from the primary test | Keep the preregistered contrast. Report the estimate and interval for each model. An equivalence claim at ±2 points is unlikely to be supportable on NQ-Swap alone. **Resolved 31 December:** the supervisor allows further datasets, so ConFiQA and FaithEval can join the main analysis to add known questions. The exact preregistered design is fixed at the freeze. |
| 3 | Reproducible decoding | **Accepted 31 December.** Run the test split with `VLLM_BATCH_INVARIANT=1` (`serve_vllm.sh ... invariant`). Default batching changed 2–11% of raw outputs and up to 3% of labels between identical runs. Invariant mode gave 128 of 128 identical outputs and was 6–14% slower. |
| 4 | Whitespace inside constrained JSON | **Accepted 31 December.** Keep XGrammar's default and report the blank-line runaways. They caused 14–21 of the 23–30 truncations per constrained condition for Qwen3-1.7B. The `compact` server flag removes them but halves the speed and changes 6–8% of labels. |
| 5 | T-AE format failures | **Accepted 31 December.** Keep the preregistered prompt and report the format failures, since the T conditions are secondary. The other option is to reword the T and J templates on development data before freezing. |
| 6 | Gemma-3-4B or Llama-3.1-8B | Access granted 31 December for both. Gemma-3-4B is downloaded but does not yet load with 16 GB of RAM; the Llama download needs resuming. |

## Changes made during the pilot

These were made on development data, as the plan allows. **The students accepted them on 31 December.**

- **Two-line parser.** When the `Answer:` label is missing, the first unlabelled line is taken as the answer and flagged with `answer_label_missing`. A label written mid-line starts a new line. Without these, 51% of Qwen3-1.7B's T-AE outputs and 96% of Qwen3-0.6B's could not be parsed.
- **Copied placeholders.** An answer that only repeats the placeholder (`<short answer>`) now counts as a parse failure, not as a wrong answer.
- **Context length.** The server context length is 8,192 tokens. Nine NQ-Swap prompts plus the 256-token output budget would not fit in 4,096.

## Files

| File | Contents |
|---|---|
| `summary.json` | Split counts, known counts for each model and rule, closed-book parse counts, projections |
| `conflict_rates.csv` | CF, MR, ambiguous, other and parse-failure rates by model, rule, subset and condition |
| `contrasts.csv` | Paired cluster-bootstrap contrasts with 95% and 90% intervals and the equivalence and difference p-values |
| `transitions.csv` | Label changes from C-AE to C-EA on known items |
| `original.csv` | Accuracy on original passages (no-harm check) |
| `evidence.csv` | Quote validity and the quote–answer split proxy |
| `key_order.csv` | Raw field order of every complete output |
| `tokens_and_time.csv`, `budget.csv` | Token use, measured throughput and projected GPU hours |
| `handcheck_sample.csv`, `handcheck_review.csv`, `handcheck_agreement.json` | The frozen 200-output hand-check sample, the reviewed labels and the agreement with each rule |
| `projections.csv` | Projected test precision |
| `raw/` | Every pilot reply, one compressed JSON Lines file per model, with a README on the fields |

Regenerate everything with `python scripts/analyze_pilot.py --config configs/pilot.json --models qwen3-0.6b qwen3-1.7b qwen3-4b qwen3-8b-fp8` and `python scripts/estimate_budget.py --config configs/pilot.json`. The raw outputs are in `raw/` (compressed) and under `K:\My Work\Json-Field-Order\phase2\outputs`.
