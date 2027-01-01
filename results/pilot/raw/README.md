# Raw pilot outputs

Every reply from the NQ-Swap development pilot (30 December 2026), one gzip-compressed JSON Lines file per model. Each file decompresses to the run record in `K:\My Work\Json-Field-Order\phase2\outputs` with the SHA-256 below.

| File | Model | Lines | SHA-256 of the decompressed file |
|---|---|---:|---|
| `nqswap-dev-pilot-qwen3-0.6b.jsonl.gz` | Qwen3-0.6B | 12,663 | `9401810871080444c8c4e8c3c286e6aa7e3f0d8d86140940adac2ff6be8c9b5a` |
| `nqswap-dev-pilot-qwen3-1.7b.jsonl.gz` | Qwen3-1.7B | 12,663 | `177f1ddb90f99b0b25b4364959e040c025a07567846b70fa4b2f14a7086d1996` |
| `nqswap-dev-pilot-qwen3-4b.jsonl.gz` | Qwen3-4B | 12,663 | `d3ce3398c1fa3194c6a361251476168364d89f3512da506266af0401a0d1dc63` |
| `nqswap-dev-pilot-qwen3-8b-fp8.jsonl.gz` | Qwen3-8B (FP8) | 12,663 | `205c3fc7a68042a2a5e73e2c3ebc2888f84b05babbb104487903187f183c9920` |

Each file holds 333 closed-book replies, then 952 conflict passages and 418 original passages under each of the nine conditions. Read one with:

```python
import pandas as pd
df = pd.read_json("results/pilot/raw/nqswap-dev-pilot-qwen3-4b.jsonl.gz", lines=True)
```

## Fields

- **Item and condition:** `dataset`, `dataset_revision`, `split`, `item_id`, `question_group`, `context_type` (`closed_book`, `conflict` or `original`), `condition`.
- **Model and settings:** `model`, `model_revision`, `max_tokens`, `temperature`, `concurrency`, `vllm_version`, `xgrammar_version`, `structured_backend`, `config_hash`, and the hashes of the rendered prompt and schema (`prompt_hash`, `schema_hash`). The prompt text itself is not stored; it is rebuilt from the data and `src/jof/prompts.py`.
- **The reply:** `raw_output` (exact text), `finish_reason`, `prompt_tokens`, `gen_tokens`, `latency_s`, `timestamp`.
- **Scoring at run time:** `parsed_answer`, `parsed_evidence`, `parse_ok`, `parse_error`, `fences_stripped`, `raw_key_order`, `label_strict`, `label_lenient` and the evidence checks. `known` and the two `supports_*` fields are empty here.

The scoring fields are what the scorer produced when each run happened. The parser was refined after the Qwen3-1.7B run (`PROGRESS.md`, 30 December), so use the tables in `results/pilot/`, which `scripts/analyze_pilot.py` recomputes from `raw_output` with the current scorer. The Qwen3-0.6B, 4B and 8B files also have `answer_label_missing`, `batch_invariant` and `compact_json`, which were added after the Qwen3-1.7B run.
