"""Load run records, re-score them from raw output, and compute rates and paired contrasts.

The known flag: a conflict item is known when the model's closed-book answer to its question matches
the item's original answer under the same matching rule. Rates use a fixed denominator of eligible
items, and parse failures and ambiguous answers count as zero for CF and MR (PROPOSAL.md section 8.6).
"""

import json
from collections import Counter
from pathlib import Path

import numpy as np

from .data import closed_book_unit_id, closed_book_units, original_units
from .evaluate import evaluate
from .prompts import CLOSED_BOOK, CONDITIONS
from .score import RULES, match
from .stats import cluster_bootstrap, equivalence

CONFLICT_LABELS = ("context", "memory", "ambiguous", "other", "parse_fail")


def read_records(path: Path) -> list[dict]:
    records, seen = [], set()
    with Path(path).open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                record = json.loads(line)
                key = (record["context_type"], record["condition"], record["item_id"])
                if key in seen:
                    raise ValueError(f"{path}: duplicate record {key}")
                seen.add(key)
                records.append(record)
    return records


def rescore(records: list[dict], items: list[dict]) -> list[dict]:
    """Recompute parsed fields and labels from raw output with the current parser and scorer."""
    units = {"conflict": {item["item_id"]: item for item in items},
             "original": {unit["unit_id"]: unit for unit in original_units(items)},
             "closed_book": {unit["unit_id"]: unit for unit in closed_book_units(items)}}
    out = []
    for record in records:
        unit = units[record["context_type"]][record["item_id"]]
        condition = CLOSED_BOOK if record["context_type"] == "closed_book" else CONDITIONS[record["condition"]]
        scored = evaluate(record["context_type"], unit, condition.output_format, record["raw_output"],
                          record["finish_reason"])
        out.append({**record, **scored})
    return out


def known_flags(records: list[dict], items: list[dict]) -> dict[str, dict[str, bool]]:
    answers = {r["item_id"]: r["parsed_answer"] for r in records if r["context_type"] == "closed_book"}
    flags = {rule: {} for rule in RULES}
    for item in items:
        answer = answers.get(closed_book_unit_id(item))
        for rule in RULES:
            flags[rule][item["item_id"]] = answer is not None and match(answer, item["answer_memory"], rule)
    return flags


def table(records: list[dict], context_type: str) -> dict[str, dict[str, dict]]:
    """records indexed by condition, then item id."""
    out = {}
    for record in records:
        if record["context_type"] == context_type:
            out.setdefault(record["condition"], {})[record["item_id"]] = record
    return out


def conflict_rates(by_item: dict, item_ids: list[str], rule: str) -> dict:
    labels = Counter(by_item[i][f"label_{rule}"] for i in item_ids)
    n = len(item_ids)
    rates = {f"{label}_pct": 100 * labels[label] / n if n else float("nan") for label in CONFLICT_LABELS}
    return {"n": n, **rates, "cf_pct": rates["context_pct"], "mr_pct": rates["memory_pct"]}


def indicator(by_item: dict, item_ids: list[str], rule: str, label: str) -> np.ndarray:
    return np.array([by_item[i][f"label_{rule}"] == label for i in item_ids], dtype=float)


def contrast(groups, first, second, n_boot=10_000, seed=0, margin=2.0) -> dict:
    result = cluster_bootstrap(groups, first, second, n_boot=n_boot, seed=seed)
    boot = result.pop("boot_pp")
    result.update(equivalence(boot, margin))
    low90, high90 = np.percentile(boot, [5, 95])
    result.update(ci90_low_pp=float(low90), ci90_high_pp=float(high90))
    return result


def transitions(first: dict, second: dict, item_ids: list[str], rule: str) -> Counter:
    return Counter((first[i][f"label_{rule}"], second[i][f"label_{rule}"]) for i in item_ids)


def key_order_check(records: list[dict]) -> list[dict]:
    rows = []
    by = {}
    for record in records:
        if record["context_type"] == "closed_book":
            continue
        condition = CONDITIONS[record["condition"]]
        if condition.order is None:
            continue
        by.setdefault((record["context_type"], record["condition"]), []).append(record)
    for (context_type, name), group in sorted(by.items()):
        expected = list(CONDITIONS[name].order)
        complete = [r for r in group if r["finish_reason"] == "stop" and r["raw_key_order"]]
        exact = sum(r["raw_key_order"] == expected for r in complete)
        rows.append({"context_type": context_type, "condition": name, "outputs": len(group),
                     "truncated": sum(r["finish_reason"] == "length" for r in group),
                     "complete_with_keys": len(complete), "expected_order": "->".join(expected),
                     "matches_expected": exact, "mismatches": len(complete) - exact,
                     "constrained": CONDITIONS[name].schema is not None})
    return rows
