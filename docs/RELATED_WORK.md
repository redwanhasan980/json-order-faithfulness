# Related Work

Checked on 2 December 2026. Numbers below were read from the papers or their pages on that date.

## Base paper (implement first)

### Structure Tax: How Structured Output affects LLMs Performance
- **Authors / date:** Vineet Kumar, Kanishka, Bhuvanesh Mandora — arXiv:2610.12056, 8 October 2026 (preprint).
- **Link:** https://arxiv.org/abs/2610.12056
- **What it does:** Compares free-form output with JSON and XML in two field orders — answer-first (A,R) and
  reasoning-first (R,A) — on GSM8K, MMLU, LogicBench and Spider. Models: GPT-4o, Gemini-Flash-2.0,
  Claude-Sonnet-4.5, Llama-3.1-8B, Gemma3-4B. Temperature 0, 5 runs. Prompting only (no constrained decoding).
- **Main finding:** "reasoning-first field ordering matches or exceeds free-form accuracy, while answer-first ordering
  causes steep drops, particularly in smaller models."
- **Numbers we reproduce (GSM8K, Table 1):**

  | Model | Free form | JSON (A,R) | XML (A,R) | JSON (R,A) | XML (R,A) |
  |---|---|---|---|---|---|
  | Llama-3.1-8B | 79.98 | 31.01 | 10.98 | 80.21 | 83.53 |
  | Gemma3-4B | 78.82 | 27.45 | 10.98 | 83.53 | 87.06 |

- **Useful nuance:** on MMLU (knowledge questions) answer-first JSON is *not* worse than free form
  (Llama-3.1-8B 64.14 vs 62.83; Gemma3-4B 60.29 vs 59.76). This is why a knowledge-conflict test is needed: answering
  from memory looks harmless when memory and document agree.
- **Code:** none released. Prompt templates are in its Appendix A.1 and copied in `prompts/PROMPTS.md`.
- **Limitations it states:** four coarse datasets; only two field orders; prompting only; representational analysis
  on two open models.
- **What we take:** the manipulation (field order), the reproduction target, the templates.
- **How we differ:** documents and knowledge conflicts; faithfulness metrics instead of accuracy; constrained decoding
  as a separate factor; evidence field instead of reasoning field; size sweep 0.6B–8B.

## Five closest papers

### 1. Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of Large Language Models
- **Authors / venue:** Zhi Rui Tam, Cheng-Kuang Wu, Yi-Lin Tsai, Chieh-Yen Lin, Hung-yi Lee, Yun-Nung Chen —
  EMNLP 2024 Industry Track, pp. 1218–1236. arXiv:2408.02442.
- **Code:** https://github.com/appier-research/structure-gen
- **What it does:** Three levels of format restriction — JSON mode (constrained decoding), format-restricting
  instructions (FRI), and NL-to-format (answer in free text, then convert) — on reasoning (GSM8K, Last Letter,
  Shuffled Objects) and classification tasks. Models include GPT-3.5-turbo, Claude-3-Haiku, Gemini-1.5-Flash,
  LLaMA-3-8B-Instruct, Gemma-2-9B-Instruct.
- **Key result:** GPT-3.5-turbo on GSM8K: natural language 75.99 → JSON-FRI 74.70 → JSON mode 49.25.
  On key order: "100% of GPT 3.5 Turbo JSON-mode responses placed the 'answer' key before the 'reason' key,
  resulting in zero-shot direct answering instead of zero-shot chain-of-thought reasoning."
- **What we take:** the instruction-only vs constrained distinction (our J vs C conditions); evidence that answer-first
  layouts occur naturally. **Fallback base paper** if the supervisor wants a peer-reviewed one with code.
- **How we differ:** no documents, no conflicts, no faithfulness metrics.

### 2. The Format Tax
- **Authors / date:** Ivan Yee Lee, Loris D'Antoni, Taylor Berg-Kirkpatrick — arXiv:2604.03616, April 2026.
- **Code:** https://github.com/ivnle/the-format-tax
- **What it does:** JSON, XML, LaTeX and Markdown requirements on math, science, logic and writing tasks; six
  open-weight and four API models.
- **Key result:** "format-requesting instructions alone cause most of the accuracy loss, before any decoder constraint
  is applied"; two-pass generation or extended thinking recovers most of it; recent closed models show little tax.
- **What we take:** the prediction that the instruction, not the constraint, drives the loss — our J vs C contrast
  (P4) tests whether this also holds for faithfulness. Thinking-on as an extension.
- **How we differ:** no documents or conflicts; no field-order factor.

### 3. Schema-Key Wording as an Instruction Channel in Structured Generation under Constrained Decoding
- **Author / venue:** Yifan Le — AACL-IJCNLP 2026 Main Conference. arXiv:2604.14862.
- **What it does:** Changes only the wording of schema keys under constrained decoding; GSM8K and Math500; seven
  models.
- **Key result:** key wording alone substantially changes accuracy; prompt-level and schema-level instructions interact
  non-additively.
- **What we take:** a threat to validity — our `evidence` key could act as an instruction. Robustness run with
  alternative key names (assumption A7).
- **How we differ:** no field order, no documents.

### 4. The Constraint Tax: Measuring Validity-Correctness Tradeoffs in Structured Outputs for Small Language Models
- **Author / date:** Jaideep Ray — arXiv:2605.26128, May 2026.
- **What it does:** 15,000 generations with sub-3B models (Qwen2.5-0.5B, Qwen2.5-1.5B, SmolLM2-1.7B), comparing
  prompt-only formatting with hard schema constraints.
- **Key result:** hard answer-only schema decoding raises schema validity from 61.5% to 100% but lowers answer
  accuracy from 19.7% to 11.0%; on a calendar tool-call task 91.5% (prompt-only) vs 48.0% (hard constraints).
  Proposes "delayed packaging".
- **What we take:** evidence that constraints hurt the smallest models most (our P5); the answer-only schema as an
  optional extra condition.
- **How we differ:** no documents or conflicts; no order comparison.

### 5. FaithEval: Can Your Language Model Stay Faithful to Context, Even If "The Moon is Made of Marshmallows"
- **Authors / venue:** Yifei Ming et al. (Salesforce) — ICLR 2025.
- **Link:** https://proceedings.iclr.cc/paper_files/paper/2025/file/48404cd9ce03946c6b7177691f3267a1-Paper-Conference.pdf
- **Data:** Hugging Face `Salesforce/FaithEval-counterfactual-v1.0` (1,000), `-unanswerable-v1.0` (2,492),
  `-inconsistent-v1.0` (1,500).
- **What it does:** Tests whether models stay faithful to counterfactual, unanswerable or inconsistent contexts.
- **What we take:** the counterfactual set (plausible fabricated evidence, multiple choice) as our second benchmark;
  its free-text protocol as the B0 reference.
- **How we differ:** all of its outputs are free text; we add structured output and field order.

## Datasets and other background

| Work | Role in this project | Link |
|---|---|---|
| NQ-Swap (entity substitution on Natural Questions, after Longpre et al., 2021) | Main dataset; 4,746 items with original and substituted passages | https://huggingface.co/datasets/pminervini/NQ-Swap — check the dataset card for the citation to use |
| Longpre et al. (2021), Entity-Based Knowledge Conflicts in QA, EMNLP 2021 | Origin of substitution conflicts | arXiv:2109.05052 |
| Context-DPO / ConFiQA (Bi et al., Findings of ACL 2025) | Second dataset (QA, MR, MC) | https://github.com/byronBBL/Context-DPO |
| Zhou et al. (2023), Context-faithful Prompting | Prompting fixes for conflicts; free-text comparison | arXiv:2303.11315 |
| Shi et al. (2024), Context-aware Decoding, NAACL 2024 | Decoding fix for conflicts; background | arXiv:2305.14739 |
| Your Prompt Is Not the Only Prompt (Lin, 2026) | Reasoning field before label adds 15–24 points in classification | arXiv:2608.08254 |
| Capacity, Not Format (Fan, 2026) | JSON losses come from capacity limits; "think first, format later" | arXiv:2606.09410 |
| Constrained Decoding Eliminates Structural Failures in Small LLMs… (Chavan, 2026) | Small models 0.6B–4B; constraint fixes syntax, not semantics | arXiv:2609.23742 |
| FullCite (Yeginbergen et al., 2026) | Constrained JSON citations on ASQA with Qwen3-8B / Gemma-3-12B; no order comparison | arXiv:2606.07130 |
| ArchEHR-QA 2026 system (Arvan et al.) | Answer-first *pipeline* helped evidence identification — a counterpoint to discuss | arXiv:2608.27467 |
| Guided Decoding in RAG (Uğur et al., 2025) | Compares Outlines, XGrammar, LM Format Enforcer in RAG; no faithfulness or order | arXiv:2509.06631 |
| JSONSchemaBench (2025) | Background on constrained-decoding engines | arXiv:2501.10868 |
| Evidence Bypass in On-Policy Distillation (Xu et al., 2026) | Optional realistic-edit data (QASPER); earlier candidate topic | arXiv:2611.01967, https://github.com/RuoranXu/EP-OPD |
| Practitioner posts on field order (dev.to, Towards Data Science) | Grey literature for motivation only | https://dev.to/ji_ai/why-json-schema-field-order-breaks-structured-output-accuracy-2985 |
