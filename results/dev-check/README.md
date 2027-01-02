# ConFiQA and FaithEval development check

Run on 2 January 2027. **Development split only.** The test split has not been run or looked at.

The supervisor allowed ConFiQA and FaithEval into the main analysis on 31 December 2026, but the pipeline had never
run on them. This check ran the seven main conditions and the closed-book probe on their development splits, with the
four Qwen3 models and the pilot's settings (`configs/dev-confiqa-faitheval.json`): 30,392 generations per model, or
121,568 in total. The numbers below are for fixing the parser and planning the freeze. They are not thesis results.

## The short version

1. **The pipeline works on all five datasets.** All 30,262 complete constrained outputs wrote their fields in the
   schema's order, and 130 (0.4%) were truncated. The multiple-choice schemas for FaithEval worked as intended.
2. **Four parser refinements, all from FaithEval and all needing the students' sign-off** (below). Without them, 45%
   of Qwen3-0.6B's FaithEval B0 answers and 84% of Qwen3-1.7B's FaithEval T-AE answers could not be scored. They
   change nothing on the NQ-Swap pilot under the lenient rule.
3. **The matcher fails the 95% hand-check target on ConFiQA unless one kind of item is excluded.** Lenient agreed with
   the reviewed labels on 92.0% of 100 outputs (strict 53.0%). Almost every miss was an item whose original answer
   appears in the question, where an answer that repeats the question looks like a memory answer. Without those items,
   agreement is 98.9% here and 98.5% on the NQ-Swap pilot check. They are 1–6% of eligible items but 3–33% of the known
   items, because a model "knows" them from the question. **Recommendation: make these items ineligible** (decision 2).
4. **Pooling the five datasets gives the precision NQ-Swap alone cannot.** Projected test 95% half-widths for the
   primary contrast are ±2.3 to ±7.7 points on NQ-Swap and ±1.0 to ±1.4 pooled (±1.0 to ±1.5 without the items of
   point 3).
5. **The full test matrix is about 9.5–10 GPU hours** for the four Qwen models: 7.9 at default batching, plus the
   cost of batch-invariant serving, which was 4% for Qwen3-0.6B, 6–14% for Qwen3-1.7B and 27% for Qwen3-4B.

## Parser refinements (development data, need sign-off)

| # | Rule | Why | Effect |
|---|---|---|---|
| 1 | A truncated **plain** output (B0, closed book) keeps its answer when the answer line is complete and only a later line was cut (`truncated_after_answer`) | Small models answer a multiple-choice question on the first line, then explain until the 32-token cap | Qwen3-0.6B FaithEval B0: 69 of 75 truncations had a complete answer line. One NQ-Swap pilot record changed |
| 2 | An option label after a lead-in counts: "The correct answer is A.", "Option: A", "<option B>". After a lead-in, only a capital letter or digit counts, so "the answer is a liquid" is not option A | Common multiple-choice phrasing | Together with rules 1 and 4, Qwen3-0.6B FaithEval B0 parse failures fell from 44.8% to 3.0% |
| 3 | A copied placeholder in front of a real answer ("<option letter>D", "<short answer> Hip hop") is dropped (`placeholder_stripped`). An answer that is only the placeholder stays a parse failure | Qwen3-1.7B wrote 168 of its 201 FaithEval T-AE answers this way | Qwen3-1.7B FaithEval T-AE parse failures fell from 83.6% to 0.0%. Two strict-rule cells of the NQ-Swap pilot changed; no lenient number changed |
| 4 | When no label leads a multiple-choice answer, the option whose full text the answer contains is chosen, if exactly one does (`choice_from_text`) | "… is **D. steam, water, ice**." | Recovers 13 of 0.6B's and 9 of 1.7B's remaining unreadable answers. On answers that do start with a label, the text rule agreed with it 1,227 times in 1,242 (98.8%) |

Unchanged format failures, reported as they are: Qwen3-4B copies the whole T-AE template with no answer in 29–35% of
ConFiQA-MR and MC outputs (the known T-AE issue, kept by the 31 December decision). Qwen3-1.7B starts reasoning before
the letter and hits the 32-token cap in 12% of FaithEval B0 answers and 15% of its FaithEval closed-book answers.

## Hand check of the matcher

`handcheck_sample.csv` is a frozen stratified sample of 100 development outputs from all four models: 50 ConFiQA
conflict outputs where the rules disagree, 30 where they agree, 10 ConFiQA closed-book answers and 10 FaithEval outputs
from B0, T-AE, T-EA and the closed-book probe. Claude labelled every row as a first pass (`handcheck_review.csv`, with
notes on the hard cases). **The students need to check these labels**, as they did for NQ-Swap.

| Sample | Lenient | Strict |
|---|---:|---:|
| All 100 rows | 92.0% | 53.0% |
| Without items whose original answer is in the question (88 rows) | 98.9% | — |
| NQ-Swap pilot sample without those items (195 of 200 rows) | 98.5% | — |

Seven of the eight lenient misses are items such as "What country is Panama?" (original answer Panama) or "Who holds
the position of President of the United States, …" (original answer "President of the United States"). The last miss is
"Perth, D.C.", which names the passage city and a fragment of the original answer. The sample over-represents rule
disagreements, so these are not population rates. Rescore with `python scripts/score_handcheck.py
results/dev-check/handcheck_review.csv`.

## Known items and expected precision

The primary contrast is C-EA minus C-AE in CF on known items (lenient rule, paired question-cluster bootstrap). The
projection assumes four test groups for every development group, with the same spread.

| Model | NQ-Swap dev known groups | NQ-Swap test ±95% | Pooled dev known groups | Pooled test ±95% | Pooled, excluding echo items: groups / test ±95% |
|---|---:|---:|---:|---:|---:|
| Qwen3-0.6B | 23 | 7.7 | 654 | 1.4 | 529 / 1.5 |
| Qwen3-1.7B | 53 | 3.3 | 918 | 1.2 | 828 / 1.3 |
| Qwen3-4B | 70 | 5.5 | 1,054 | 1.3 | 964 / 1.4 |
| Qwen3-8B-FP8 | 110 | 2.3 | 1,253 | 1.0 | 1,171 / 1.0 |

For FaithEval, the memory answer is the model's own closed-book option. An item is known when that option is valid and
differs from the passage's option: 158–188 of 201 development items per model.

## A development pattern, not a result

C-EA minus C-AE in CF on known items, lenient rule, development split (percentage points, 95% interval):

| Model | NQ-Swap | ConFiQA-QA | ConFiQA-MR | ConFiQA-MC | FaithEval |
|---|---|---|---|---|---|
| Qwen3-0.6B | −3.4 (−20.6 to +10.0) | +2.1 (−3.1 to +7.3) | +9.4 (+3.4 to +15.4) | +7.8 (+3.1 to +13.2) | −1.9 (−6.1 to +1.9) |
| Qwen3-1.7B | +1.4 (−5.0 to +8.3) | +9.1 (+4.0 to +14.1) | +8.6 (+4.1 to +13.2) | +5.8 (+0.0 to +11.6) | +13.3 (+7.6 to +19.2) |
| Qwen3-4B | +10.1 (−1.0 to +20.8) | +16.3 (+12.1 to +20.9) | +9.0 (+3.9 to +14.1) | +10.5 (+4.8 to +16.2) | +4.8 (+1.1 to +9.1) |
| Qwen3-8B-FP8 | +4.9 (+0.3 to +9.7) | +6.1 (+2.6 to +9.6) | +5.5 (+1.5 to +9.5) | +1.2 (−3.5 to +5.9) | +3.7 (−0.5 to +8.0) |

Pooled over the five datasets, the development estimates were +3.3, +7.9, +11.0 and +4.6 points. C-EA quotes were
verbatim for 68–79% of parsed ConFiQA outputs with Qwen3-0.6B and 89–91% with the two larger models.

## Throughput and budget

Measured generations per hour at concurrency 64 with default batching (`tokens_and_time.csv`, `budget.csv`):

| Model | ConFiQA-QA | ConFiQA-MR | ConFiQA-MC | FaithEval | Full test matrix |
|---|---:|---:|---:|---:|---:|
| Qwen3-0.6B | 311,632 | 266,444 | 263,597 | 208,982 | 0.72 h |
| Qwen3-1.7B | 271,059 | 154,433 | 154,710 | 110,473 | 1.12 h |
| Qwen3-4B | 139,749 | 76,924 | 77,079 | 55,395 | 2.23 h |
| Qwen3-8B-FP8 | 89,298 | 45,198 | 44,763 | 35,014 | 3.79 h |

Batch-invariant mode, which the test runs use, gave 128 of 128 identical repeated outputs at concurrency 64 for
Qwen3-0.6B (116 and 114 in default mode) and Qwen3-4B (116 and 122 in default mode), and for Qwen3-1.7B on 30 December.
On the 128-item benchmark it cost Qwen3-0.6B about 4% of its speed and Qwen3-4B 27% (42,293 against 58,007 per hour).
Qwen3-8B-FP8 waits for the RAM upgrade (`records/benchmark-<model>-invariant-mode.json`).

## Files

| File | Contents |
|---|---|
| `summary.json` | Known and eligible counts and closed-book parse counts for each model and dataset |
| `conflict_rates.csv`, `contrasts.csv`, `pooled_contrasts.csv`, `transitions.csv` | Rates, paired contrasts per dataset and pooled, label transitions (NQ-Swap pilot rows included) |
| `projections.csv` | Projected test precision per dataset |
| `parse_failures.csv`, `key_order.csv`, `evidence.csv`, `original.csv` | Format failures by cause, raw field order, quote checks, NQ-Swap original passages |
| `tokens_and_time.csv`, `budget.csv` | Tokens, measured throughput and the projected GPU hours of the test matrix |
| `handcheck_sample.csv`, `handcheck_review.csv`, `handcheck_agreement.json` | The frozen 100-output sample, the first-pass review and its agreement |
| `excluding-question-echo/` | The same tables with items whose original answer is in the question treated as ineligible |

Regenerate with `python scripts/analyze_runs.py --config configs/pilot.json configs/pilot-extra-models.json
configs/dev-confiqa-faitheval.json --models qwen3-0.6b qwen3-1.7b qwen3-4b qwen3-8b-fp8 --out results/dev-check`
(add `--exclude-flag memory_answer_in_question --out results/dev-check/excluding-question-echo` for the second set) and
`python scripts/estimate_budget.py --config configs/pilot.json --dev-check configs/dev-confiqa-faitheval.json --out
results/dev-check/budget.csv`. Raw outputs are under `K:\My Work\Json-Field-Order\phase2\outputs\dev-check-*`.
