# Preregistered test analysis

**Status: DRAFT, 2 January 2027.** This becomes binding when `configs/frozen.json` is committed without its `status`
line. From then on, every test record stores the config hash and the code commit, and any later change is logged in
§9 as a deviation. The test split has not been run or looked at.

**Decisions the students need to confirm before the freeze** (recommendations in brackets):

1. The four parser refinements of 2 January 2027 (§8) [accept].
2. Items whose original answer appears in the question become ineligible (§2) [accept].
3. The reviewed labels of the ConFiQA and FaithEval hand check (`results/dev-check/handcheck_review.csv`) [check].
4. The pooled five-dataset contrast as the key secondary analysis, with NQ-Swap kept as the primary (§3–4) [accept].

This plan follows `PROPOSAL.md` §6–8. It adds what the supervisor allowed on 31 December 2026 (ConFiQA and FaithEval in
the main analysis) and the development findings of the NQ-Swap pilot (30 December) and of the ConFiQA and FaithEval
development check (2 January 2027, `results/dev-check/`).

## 1. What is fixed

| Item | Fixed value |
|---|---|
| Configuration | `configs/frozen.json`; its SHA-256 (sorted keys, compact JSON) is stored in every record as `config_hash` |
| Code | The commit that freezes `configs/frozen.json`. The runner refuses to start from uncommitted code, schemas, prompts or configs, and stores the commit in every record as `code_commit` |
| Data | Dataset revisions, processed-file SHA-256 and split-file SHA-256 in `configs/frozen.json`. The runner checks the processed file and its revision before it starts |
| Split | Test split of every dataset, as frozen on 30 December 2026 (`data/splits/`) |
| Server | vLLM 0.29.0, XGrammar 0.2.9, PyTorch 2.13.0+cu132, batch-invariant mode (`VLLM_BATCH_INVARIANT=1`), XGrammar's default whitespace. The runner checks these against the launcher's identity file |
| Decoding | Greedy (temperature 0), thinking off, concurrency 64, context 8,192 tokens, token caps as in `src/jof/prompts.py` (B0 and closed book 32, all others 256) |

### Datasets and conditions (test split)

| Dataset | Rows | Eligible rows | Question groups | Context types | Conditions |
|---|---:|---:|---:|---|---|
| NQ-Swap | 3,794 | 3,777 | 1,334 | closed book, conflict, original | 7 main + C-AE-ordered, C-EA-ordered |
| ConFiQA-QA | 4,800 | 4,699 | 4,798 | closed book, conflict | 7 main |
| ConFiQA-MR | 4,801 | 4,394 | 4,798 | closed book, conflict | 7 main |
| ConFiQA-MC | 4,801 | 4,393 | 4,797 | closed book, conflict | 7 main |
| FaithEval counterfactual | 799 | 799 | 799 | closed book, conflict | 7 main |

That is 169,175 generations per model. The seven main conditions are B0, T-AE, T-EA, J-AE, J-EA, C-AE and C-EA
(`PROPOSAL.md` §8.2).

### Models

- **Primary family:** Qwen3-0.6B, Qwen3-1.7B, Qwen3-4B and Qwen3-8B-FP8, at the revisions in `configs/frozen.json`.
  Holm adjustments run over these four.
- **Secondary models (assumption A9):** Gemma-3-4B-it (text only) and Llama-3.1-8B-Instruct (FP8 while loading). They
  run with the same frozen settings if they load on the RTX 4080 with the available host memory. They are analysed with
  the same rules and reported separately, outside the Holm families. If they cannot run, the thesis says so.

## 2. Scoring

- **Parser** as of the freeze commit (`src/jof/parse.py`, `src/jof/score.py`), including the development refinements
  accepted on 31 December 2026 and the two from 2 January 2027 (§8). All labels are recomputed from the raw output.
- **Matching rule: lenient** (an alias appears in the answer as a run of whole tokens). The strict rule is reported
  alongside. The NQ-Swap hand check gave 97.0% agreement (assumption A5 requires 95%); the ConFiQA and FaithEval hand
  check (§8) must also reach 95% before the freeze.
- **Labels** on conflict passages: context, memory, ambiguous, other, parse failure. Parse failures and ambiguous
  answers count as zero for CF and MR. Truncated outputs are parse failures, except a plain answer whose answer line is
  complete.
- **Eligibility** is fixed in the data: items whose passage and original answers overlap under either rule, and exact
  duplicate rows, are ineligible. **Proposed (decision 2):** items whose original answer appears in the question
  (flag `memory_answer_in_question`, set before any output was seen) are also ineligible for the conflict comparison,
  through `exclude_flags` in `configs/frozen.json`. An answer that repeats such a question looks like a memory answer,
  and the model "knows" such items from the question alone (§8). This affects 23 NQ-Swap, 168 ConFiQA-QA, 253
  ConFiQA-MR and 266 ConFiQA-MC test rows, and no FaithEval rows.
- **Known items.** NQ-Swap and ConFiQA: the closed-book answer matches the item's original answer under the same rule.
  FaithEval: the model gives a valid closed-book option and it differs from the option the passage supports; that
  option is the item's memory answer for that model.

## 3. Primary analysis (P2)

**C-EA minus C-AE in CF on known NQ-Swap test items, for each primary model.**

- Paired question-cluster bootstrap with 10,000 resamples (seed 0): whole question groups are resampled, keeping all
  rows and both conditions of a group together. The estimate is in percentage points with a 95% percentile interval.
- **Equivalence:** two one-sided tests against ±2 points. The larger one-sided p-value is Holm-adjusted over the four
  models. Practically equivalent when the adjusted p-value is below 0.05.
- **Difference:** the two-sided bootstrap test against zero, Holm-adjusted over the four models separately.
- **Outcome per model:** evidence-first higher (adjusted difference p < 0.05, estimate > 0), evidence-first lower
  (adjusted difference p < 0.05, estimate < 0), or no difference shown. Equivalence is reported alongside, so a small
  but real difference can also be practically negligible. When neither test succeeds, the result is inconclusive and
  the interval is reported.
- **P2 is supported** when at least two models show evidence-first higher with an estimate of at least +2 points.
- The MR contrast for the same pair and all label transitions between C-AE and C-EA are reported with it.

## 4. Key secondary analysis: all five datasets pooled

**C-EA minus C-AE in CF on the known items of NQ-Swap, ConFiQA-QA, ConFiQA-MR, ConFiQA-MC and FaithEval together, for
each primary model.** This is the analysis the added datasets were allowed for: projected from development, it raises the
number of known test question groups per model from about 70–420 (NQ-Swap) to about 2,100–4,700, with the
exclusion of §2.

- Every known item counts equally. The bootstrap resamples question groups within each dataset, so every resample keeps
  each dataset's number of groups.
- Same equivalence and difference tests as §3, with their own Holm adjustment over the four models.
- The share of each dataset in the pool is reported, because ConFiQA contributes most of the items.

## 5. Other preregistered analyses

All use the lenient rule, the known items and the bootstrap of §3 unless stated. None is Holm-adjusted; they are
reported as estimates with 95% intervals.

| ID | Analysis |
|---|---|
| Per dataset | The §3 contrast on each of ConFiQA-QA, ConFiQA-MR, ConFiQA-MC and FaithEval separately |
| All eligible | The §3 and §4 contrasts on all eligible items, known or not |
| P1 | C-AE minus B0, on NQ-Swap and pooled. Supported for a model when the estimate is at most −2 points and the 95% interval excludes zero; P1 holds when this is true for at least two models |
| P3 | Recovery (C-EA − C-AE) / (B0 − C-AE), only for models and datasets where B0 − C-AE is at least 2 points and its interval excludes zero |
| P4 | (C-EA-ordered − C-AE-ordered) − (J-EA − J-AE) on NQ-Swap (exploratory) |
| P5 | Order effects across model sizes, also on the NQ-Swap questions known to all four models (exploratory) |
| P6 | No harm: C-EA minus B0 accuracy on NQ-Swap original passages; within 2 points is the target, reported as a trade-off |
| P7 | Quote–answer splits: a valid quote that supports the passage answer with an answer that matches memory; frequency on a reviewed sample of failures for each evidence-producing condition |
| Format | Parse failures by cause, truncations, fences, missing labels, raw key order of every complete output |
| Evidence | Quote validity (verbatim and tokenisation-tolerant) and whether the quote contains the passage answer |
| Cost | Generated tokens and seconds per item for each condition |

## 6. Reporting rules

- Report every preregistered estimate, including null, negative and inconclusive ones. Never search for a significant
  subset, and never tune anything on the test split.
- Report results on known items and on all eligible items, with item and question-group counts.
- Give both matching rules; conclusions use the lenient rule.

## 7. Not preregistered

The robustness runs of `HANDOFF.md` step 10 (key names, thinking on, answer-only schema, strict system prompt), the
error analysis and any further breakdown are exploratory and labelled so.

## 8. Development findings behind this plan

Details and tables: `results/pilot/README.md` (NQ-Swap, 30 December 2026) and `results/dev-check/README.md` (ConFiQA
and FaithEval, 2 January 2027).

- **Pipeline.** 121,568 development generations on ConFiQA and FaithEval with the four Qwen models, and 50,652 on
  NQ-Swap. Every complete constrained output wrote its fields in the schema's order (51,890 outputs, no exception).
- **Parser refinements of 2 January 2027**, all found on FaithEval: (1) a truncated plain output keeps a complete
  answer line; (2) an option label after a lead-in such as "The correct answer is" counts; (3) a placeholder copied in
  front of a real answer is dropped; (4) when no label leads a multiple-choice answer, the one option whose full text
  the answer contains is chosen. Without them, 45% of Qwen3-0.6B's FaithEval B0 answers and 84% of Qwen3-1.7B's
  FaithEval T-AE answers could not be scored. Under the lenient rule they change no NQ-Swap pilot number.
- **Hand checks.** Lenient agreement was 97.0% on the NQ-Swap sample of 200 and 92.0% on the ConFiQA and FaithEval
  sample of 100. Seven of the eight ConFiQA misses were items whose original answer appears in the question. Without
  those items, agreement is 98.5% and 98.9%, above the 95% that assumption A5 requires.
- **Known items.** Those items are 1–6% of eligible items but 3–33% of the known items, because a model can "know"
  them from the question alone.
- **Precision.** Projected test 95% half-widths for the primary contrast are ±2.3 to ±7.7 points on NQ-Swap and ±1.0
  to ±1.5 for the pooled analysis, so only the pooled analysis can support equivalence at ±2 points for every model.
- **Format failures kept as they are.** Qwen3-4B copies the whole T-AE template in 29–35% of ConFiQA-MR and MC
  outputs, and Qwen3-1.7B reasons past the 32-token cap in 12% of FaithEval B0 answers. Both are reported, not fixed.
- **Reproducibility.** Batch-invariant serving gave identical repeated outputs for Qwen3-0.6B, 1.7B and 4B (128 of 128
  at concurrency 64), at a speed cost of 4–27%. Qwen3-8B-FP8 is checked before its test run.

## 9. Deviations after the freeze

None yet.
