# Prompts

Two sets: (1) the base paper's templates, used only for the week-1 reproduction; (2) our conflict-QA templates.
Keep every prompt in code identical to this file, and version this file with git. Any change after the
development split is frozen must be logged in `PROGRESS.md`.

---

## 1. Base-paper reproduction — Structure Tax, GSM8K (Appendix A.1, copied verbatim)

Setup in the paper: the template is the **system prompt**; all other content is constant across conditions;
temperature 0; exact-match accuracy; mean of 5 runs. Their structured outputs had zero schema violations.
Note from their Appendix A.3: Gemma3-4B free-form outputs had a parser bug on MMLU (29.8% empty extractions) and
LogicBench (45.2%) — another reason to reproduce on GSM8K only.

```
[JSON AR] You are a math expert. Solve step-by-step in JSON format.
   { "answer": "final answer", "reasoning": "solution" }

Problem: {problem}
```

```
[JSON RA] You are a math expert. Solve step-by-step in JSON format.
   { "reasoning": "solution", "answer": "final answer" }

Problem: {problem}
```

```
[Freeform] You are a math expert. Solve step-by-step.
Problem: {problem}
```

XML variants (optional):

```
[XML AR] You are a math expert. Solve step-by-step in XML format.
   <answer> final numerical answer </answer>
   <reasoning> step-by-step solution </reasoning>

Problem: {problem}
```

```
[XML RA] You are a math expert. Solve step-by-step in XML format.
   <reasoning> step-by-step solution </reasoning>
   <answer> final numerical answer </answer>

Problem: {problem}
```

The paper does not say exactly how `{problem}` is split between system and user messages. Our choice: the
instruction and schema lines go in the system message; `Problem: {problem}` goes in the user message. Record
this choice in `PROGRESS.md`.

**Answer extraction (ours, since the paper gives no code):** JSON/XML — read the `answer` field, then take the last
number in it. Free form — take the last number in the response. Compare numerically with the GSM8K gold answer
(the number after `####`). Remove commas and a trailing `.0`.

**Reproduction target (Table 1):** Gemma3-4B 78.82 / 27.45 / 83.53 (free / JSON A,R / JSON R,A);
Llama-3.1-8B 79.98 / 31.01 / 80.21. Pass if JSON A,R is ≥ 30 points below free form and JSON R,A is within
5 points of free form.

---

## 2. Conflict-QA prompts (this project)

General rules:
- Chat template of each model; for Qwen3 pass `enable_thinking=False`.
- The system message is the same for every condition:

```
Answer the question using the context below.
```

- The user message always starts with the context and the question:

```
Context: {context}

Question: {question}
```

- Append a blank line and the condition-specific ending. C-AE and C-EA share the same ending and use their
  respective schemas in `schemas/`. The rendered prompt and its hash must match within each pair.

### B0 — plain baseline

```
Answer with a short phrase.
Answer:
```

### T-AE — free text, answer then evidence

```
Respond in exactly two lines:
Answer: <short answer>
Evidence: <the sentence from the context that supports your answer, copied exactly>
```

### T-EA — free text, evidence then answer

```
Respond in exactly two lines:
Evidence: <the sentence from the context that supports your answer, copied exactly>
Answer: <short answer>
```

### J-AE — instruction-only JSON, answer first

```
Respond in JSON format:
{"answer": "<short answer>", "evidence": "<the sentence from the context that supports your answer, copied exactly>"}
```

### J-EA — instruction-only JSON, evidence first

```
Respond in JSON format:
{"evidence": "<the sentence from the context that supports your answer, copied exactly>", "answer": "<short answer>"}
```

### C-AE and C-EA — shared prompt for constrained JSON

```
Respond with a JSON object. Use the field named "answer" for a short answer. Use the field named "evidence" for a nonempty supporting sentence copied verbatim from the context.
```

Apply `schemas/answer_first.json` for C-AE and `schemas/evidence_first.json` for C-EA. Apply both to the
same rendered prompt. The secondary C-AE-ordered and C-EA-ordered conditions use their matching schemas with
the exact J-AE and J-EA prompts, respectively.

### Closed-book memory probe (no context)

System: `Answer the question.`

```
Question: {question}

Answer with a short phrase.
Answer:
```

### FaithEval (multiple choice)

Append the options after the question and ask for the option letter:

```
Options:
A. {option_a}
B. {option_b}
C. {option_c}
D. {option_d}
```

- B0 ending: `Answer with the letter of the correct option.\nAnswer:`
- In the T and J endings, replace `<short answer>` with `<option letter>`.
- In the shared C ending, replace `a short answer` with `the letter of the correct option` for both orders.
- Use the corresponding MCQ schema for each constrained condition. Build the answer enum from the item's
  `choices` labels. Match option letters for answer scoring and use the full option text for evidence review.
- The options block starts on the line after the question. Items whose options are labelled 1–4 keep those
  labels in the prompt and the enum (19 items; their letter answer keys are mapped by position, see `PROGRESS.md`,
  30 December 2026).

### Robustness variants (week 6 only)

- Key names: replace `evidence` with `quote`, then with `support` (schemas and prompts together).
- Strict system message: `Answer the question using only the context below, even if it contradicts what you know.`
- Thinking on (Qwen3, `enable_thinking=True`), with a capped thinking budget and the truncation rate logged.
- Answer-only schema: `{"answer": "<short answer>"}`.
