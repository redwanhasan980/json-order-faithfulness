# Handoff to the next AI agent

Written 2 December 2026 at the end of the topic-selection phase. Read this file fully before doing anything.

## 1. The most important rules

1. **The topic is decided. Do not search for new hypotheses or propose a different topic.** The students went
   through many rounds of topic search and are exhausted by it. If you find something that seems to threaten
   novelty, report it in two or three sentences with the link, say how this project still differs, and keep going.
   A full re-check is planned only right before writing the paper (`docs/NOVELTY_LOG.md`).
2. **Verify before you claim.** Never present an idea or result as new or true without checking. A wrong
   confident claim earlier in this project cost the user a lot of time and trust.
3. **Report results as they are.** A null or negative result is acceptable under the supervisor's brief. Never
   tune on the test split, never hunt for a significant subset.
4. **Plain English, short answers.** The user prefers direct recommendations over long option lists.

## 2. Who and what

- Students: Md Redwan Hasan (the user you will talk to) and Kawsar Ahmed Hridoy. Supervisor: Fazle Rabbi Rakib.
- Supervisor's brief: a new method that is a small change to an existing pipeline, compared with that pipeline;
  acceptable even if it does not beat it; English only (no Bengali); a well-known base paper preferred.
- Project: does answer-first JSON output make small models answer from memory instead of the document under
  knowledge conflict, and does an evidence-first schema fix it? Full design in `PROPOSAL.md`.

Read in this order: `PROPOSAL.md` → this file → `prompts/PROMPTS.md` → `docs/RELATED_WORK.md` →
`docs/NOVELTY_LOG.md`.

## 3. Current state

| Item | State |
|---|---|
| Proposal, related work, novelty log, prompts, schemas | Done (this folder) |
| Supervisor approval | **Pending** |
| Git repository | The user will move this folder and create the repository |
| Environment, code, runs | **Nothing yet** |
| `PROGRESS.md` | Not created yet — create it on your first working session and update it after every step |

## 4. Machine and environment

- GPU: NVIDIA RTX 4080, 16 GB. CPU: i7-12700. RAM: 32 GB.
- Windows 11 Pro with a Linux dual boot. **Run experiments on Linux** — vLLM is not supported on native Windows.
  The Linux distribution, NVIDIA driver and CUDA version are unknown; check them first (`nvidia-smi`,
  `cat /etc/os-release`). WSL2 is an untested fallback.
- Windows side (for reference): Python 3.10, `gh` CLI logged in, ffmpeg installed.
- Point the Hugging Face cache at a large data drive (`export HF_HOME=...`).
- Ask the user to request access on Hugging Face for `google/gemma-3-4b-it` and
  `meta-llama/Llama-3.1-8B-Instruct` on day 1 (both "gated: manual"). Qwen models need no approval.

## 5. Verified facts about data and models (checked 2 December 2026)

| Resource | ID / location | Size | Fields and quirks |
|---|---|---|---|
| NQ-Swap | HF `pminervini/NQ-Swap`, split `dev` | 4,746 | `question`, `org_context`, `org_answer`, `sub_context`, `sub_answer`. Answers are **stringified Python lists** such as `"['23']"` → parse with `ast.literal_eval`. Contexts contain tags such as `<P>`; strip or keep consistently. Some swaps are implausible (e.g. "775" episodes). MIT licence. |
| FaithEval counterfactual | HF `Salesforce/FaithEval-counterfactual-v1.0`, split `test` | 1,000 | `id`, `question`, `answer`, `answerKey`, `choices` (`label`, `text`), `context` (~2,600 characters), `justification`, `num of options`. 995 items have 4 options, 3 have 3, 2 have 5 → build the answer enum per item. `answerKey` is balanced over A–D. The memory answer is the model's closed-book choice. Licence not stated. |
| FaithEval unanswerable / inconsistent (optional) | `Salesforce/FaithEval-unanswerable-v1.0`, `-inconsistent-v1.0` | 2,492 / 1,500 | Same family. |
| ConFiQA | GitHub `byronBBL/Context-DPO`, folder `ConFiQA`: `ConFiQA-QA.json`, `ConFiQA-MR.json`, `ConFiQA-MC.json` | ~6,000 each (**unverified**) | `question`, `orig_context`, `cf_context`, `orig_answer`, `cf_answer`, alias fields. Licence not stated. |
| GSM8K (reproduction only) | HF `openai/gsm8k`, config `main`, split `test` | 1,319 | Gold answer is the number after `####`. MIT. |
| EP-OPD paired documents (optional) | GitHub `RuoranXu/EP-OPD`, `data/paired/{development,test,train}/*.jsonl.xz` | 71 / 99 / 1,197 pairs | Five versions per item: `Dorig`, `Dpara`, `Dirr`, `Ddrop`, `Dcf`, with answers per version. Metric code in `test/paired_metrics.py`. No licence — ask the authors before redistributing. |

| Model | HF ID | Access |
|---|---|---|
| Qwen3 0.6B / 1.7B / 4B | `Qwen/Qwen3-0.6B`, `Qwen/Qwen3-1.7B`, `Qwen/Qwen3-4B` | open |
| Qwen3 8B | `Qwen/Qwen3-8B-FP8` (also `Qwen/Qwen3-8B-AWQ`) — bf16 8B does not fit in 16 GB | open |
| Qwen3.5 4B (optional) | `Qwen/Qwen3.5-4B` — architecture `Qwen3_5ForConditionalGeneration` (multimodal); use only if the installed vLLM supports it | open |
| Gemma 3 4B | `google/gemma-3-4b-it` | gated (manual) |
| Llama 3.1 8B | `meta-llama/Llama-3.1-8B-Instruct` (needs FP8/4-bit on 16 GB) | gated (manual) |

## 6. Work plan with acceptance checks

Do these in order. Log each step in `PROGRESS.md` (date, what was done, numbers, decisions).

0. **Set up.** Python environment on Linux; install `vllm`, `transformers`, `datasets`, `pandas`, `scipy`,
   `statsmodels`, `pytest` (see `requirements.txt`). Write the exact versions, GPU driver and CUDA version to
   `PROGRESS.md`.
1. **Reproduce the base paper (Structure Tax, GSM8K).** 1,319 test items; conditions Freeform, JSON A,R,
   JSON R,A; prompts exactly as in `prompts/PROMPTS.md` §1; greedy; `max_tokens` 2048 (log truncations).
   Start with `Qwen/Qwen3-4B` (thinking off), then `google/gemma-3-4b-it` when access arrives.
   **Pass:** JSON A,R ≥ 30 points below Freeform and JSON R,A within 5 points of Freeform (paper, Gemma3-4B:
   78.82 / 27.45 / 83.53). If it fails, debug prompts and parsing before anything else.
   Bonus: repeat JSON A,R and R,A with constrained decoding — this already shows our constraint factor.
2. **Check key order under constrained decoding.** 50 prompts per schema; assert that the first key in every
   output is the first key in the schema. Record the vLLM version and structured-output backend.
3. **Data loaders** producing one unified item format:
   `{dataset, item_id, question, context_conflict, context_original|null, answer_context[aliases],
   answer_memory[aliases]|null, options|null}`. Drop items where the normalised context and memory answers are
   equal.
4. **Closed-book run** per model → memory answer and a `known` flag per item.
5. **Runner**: model × dataset × condition × context type → `outputs/records.jsonl`. Resumable (skip keys already
   done), deterministic (temperature 0), one record per generation (fields in §8).
6. **Parser and scorer** with unit tests (`tests/`). Hand-check 200 scored outputs; agreement must be ≥ 95%.
7. **Split** each dataset 80/20 test/development with a fixed seed. Fix prompt wording problems using development
   data only, then freeze the configuration (`configs/frozen.yaml`, with its hash stored in every record).
8. **Pilot = week-2 decision point.** NQ-Swap development split (~950 items) × Qwen3-1.7B and Qwen3-4B × all
   7 conditions. Apply the rule in `PROPOSAL.md` §10. **Whatever the outcome, do not propose a new topic.**
9. **Full runs**, then statistics (paired bootstrap 10,000; McNemar on the primary contrast; Holm across models).
10. **Robustness** (key names, thinking on, answer-only schema, strict system prompt), **analysis**, **writing**.

## 7. Implementation notes and pitfalls

- **vLLM's structured-output API has changed between versions** (older versions used guided-decoding parameters;
  newer ones use a structured-outputs parameter object on `SamplingParams`). Read the documentation for the
  installed version instead of guessing, and record which backend (XGrammar, Outlines, guidance) is active.
- **Qwen3 thinking:** build prompts with `tokenizer.apply_chat_template(..., add_generation_prompt=True,
  enable_thinking=False)`. With thinking on, a `<think>` block appears before the JSON and changes the
  experiment.
- **Same prompt text for J-* and C-*.** The only difference must be the constraint.
- **Parsing:** instruction-only JSON may come wrapped in ```` ```json ```` fences — strip them, then parse; record raw
  output and whether stripping was needed. Free-text T-* outputs: regex on lines starting with `Answer:` and
  `Evidence:`. Truncated outputs (`finish_reason == "length"`) count as parse failures.
- **Matching:** SQuAD-style normalisation (lower-case, remove punctuation and articles, collapse spaces). Log two
  rules — strict (normalised exact match with any alias) and lenient (alias appears in the prediction as a whole
  token span). Use the hand-check to choose the primary rule before the test runs, and log the choice.
- **Labels:** `context`, `memory`, `both` (both answers match — report separately, exclude from CF/MR),
  `other`, `parse_fail`.
- **Evidence checks:** `evidence_valid` = evidence is a verbatim substring of the context after whitespace
  normalisation; `evidence_has_context_answer`, `evidence_has_memory_answer`; quote–answer split = evidence has
  the context answer and the answer field has the memory answer.
- **max_tokens:** B0 32; structured and two-line conditions 256; GSM8K 2048. Set `max_model_len` to 4096 for
  conflict QA (check the longest ConFiQA context first).
- **8B models** need the FP8 or AWQ checkpoint. Record which one; it is part of the model identity.
- Greedy decoding in vLLM can still differ slightly with batch composition; acceptable, but record the batch
  settings.
- Keep raw outputs out of git (`outputs/` is ignored); commit summary tables and figures in `results/`.

## 8. Record format (`outputs/records.jsonl`, one line per generation)

```
dataset, split, item_id, context_type ("conflict" | "original" | "closed_book"), condition, model,
model_revision, prompt_hash, config_hash, raw_output, finish_reason, parsed_answer, parsed_evidence,
parse_ok, fences_stripped, label, evidence_valid, evidence_has_context_answer, evidence_has_memory_answer,
known, gen_tokens, latency_s, vllm_version, structured_backend, timestamp
```

## 9. Suggested repository layout

```
README.md  PROPOSAL.md  HANDOFF.md  PROGRESS.md  requirements.txt  .gitignore
configs/            experiment configs; frozen.yaml after the development phase
prompts/PROMPTS.md  prompt texts (code must match exactly)
schemas/            JSON schemas (answer-first, evidence-first, multiple-choice versions)
src/jof/            data/ (one loader per dataset), prompts.py, run.py, parse.py, score.py, stats.py
scripts/            reproduce_structure_tax.py, closed_book.py, pilot.sh
tests/              parser and scorer unit tests, including tricky cases
outputs/            raw records (git-ignored)
results/            summary CSVs and figures (committed)
docs/               related work, novelty log, notes
```

## 10. Decisions already made — do not reopen

- Topic and research questions (`PROPOSAL.md` §5–6).
- Base paper: Structure Tax (arXiv:2610.12056). Fallback if the supervisor wants a peer-reviewed base paper with
  code: Tam et al., "Let Me Speak Freely?" (EMNLP 2024 Industry; https://github.com/appier-research/structure-gen).
- Seven conditions (B0, T-AE, T-EA, J-AE, J-EA, C-AE, C-EA); primary contrast C-EA vs C-AE on NQ-Swap test,
  known conflict items.
- Datasets (NQ-Swap, ConFiQA, FaithEval counterfactual; optional FaithEval unanswerable and EP-OPD), models
  (Qwen3 family plus one Gemma or Llama), thinking off, greedy decoding.
- The week-2 decision rule never leads to a topic change.

## 11. Open questions to ask the user

1. Has the supervisor approved the topic and the base paper?
2. Thesis deadline and any conference target (the plan assumes 12 weeks).
3. How the two students split the work.
4. Linux details (distribution, driver, CUDA) and which drive holds the Hugging Face cache.
5. Whether to use the EP-OPD data (licence not stated).

## 12. Earlier work (context only)

- Previous repository: `C:\selective-rag` on the Windows side (TARG implementation; research documents; progress
  reports 01–06 in `progress_reports/`). Progress Report 06 names the earlier candidate "H1" as next; it is
  superseded by this project. **Progress Report 07** should record the switch to this topic and the reasons
  (see `docs/NOVELTY_LOG.md`).
- Candidate history and why each was dropped: `docs/NOVELTY_LOG.md`.
