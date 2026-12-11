"""Validate a SchemaTax journal and report paired changes against a reference."""

import argparse
import json
from pathlib import Path
from statistics import mean

from schematax.analyze import paired_ci


COMMON_CONDITIONS = ("natural", "json_free", "json_constrained", "json_blind")
CONDITIONS = {
    "gsm8k": COMMON_CONDITIONS + ("json_constrained_answer_first", "json_constrained_answer_only"),
    "agnews": COMMON_CONDITIONS,
    "conll": COMMON_CONDITIONS,
}
GSM8K_KEY_ORDERS = {
    "json_constrained": ("reasoning", "answer"),
    "json_blind": ("reasoning", "answer"),
    "json_constrained_answer_first": ("answer", "reasoning"),
    "json_constrained_answer_only": ("answer",),
}


def load_journal(path, tasks, items):
    cells = {(task, condition): {} for task in tasks for condition in CONDITIONS[task]}
    with path.open(encoding="utf-8") as journal:
        for line_number, line in enumerate(journal, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                task, condition, item_id = row["task"], row["cond"], row["id"]
                if task not in tasks:
                    continue
                cell = cells[task, condition]
                if item_id in cell:
                    raise ValueError(f"duplicate key {(task, condition, item_id)!r}")
                if not 0 <= row["score"] <= 1 or not isinstance(row["text"], str):
                    raise ValueError("invalid score or raw response")
                cell[item_id] = row
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"{path}:{line_number}: {exc}") from exc

    for (task, condition), rows in cells.items():
        if len(rows) != items or rows.keys() != cells[task, "natural"].keys():
            raise ValueError(f"{path}: {task}/{condition} has {len(rows)} rows or mismatched item IDs")
    return cells


def object_key_order(raw):
    if not raw.lstrip().startswith("{"):
        return None
    try:
        return tuple(key for key, _ in json.loads(raw, object_pairs_hook=list))
    except json.JSONDecodeError:
        return None


def summarize(cells, reference=None):
    metrics = {}
    for (task, condition), rows in cells.items():
        name = f"{task}/{condition}"
        values = list(rows.values())
        entry = {
            "items": len(values),
            "score": mean(row["score"] for row in values),
            "parsed": sum(row["ok"] for row in values),
            "truncated": sum(row["finish"] == "length" for row in values),
            "mean_completion_tokens": mean(row["tokens"] for row in values),
        }
        if task == "gsm8k" and condition in GSM8K_KEY_ORDERS:
            complete = [row for row in values if row["finish"] == "stop"]
            expected = GSM8K_KEY_ORDERS[condition]
            entry["completed_order_checks"] = len(complete)
            entry["key_order_mismatches"] = [
                row["id"] for row in complete if object_key_order(row["text"]) != expected
            ]
        if reference is not None:
            other = reference[task, condition]
            if rows.keys() != other.keys():
                raise ValueError(f"{name}: reference item IDs differ")
            entry["reference_score"] = mean(row["score"] for row in other.values())
            entry["difference_from_reference_ci95"] = paired_ci(rows, other)
        metrics[name] = entry

    reasoning_first = ("gsm8k", "json_constrained")
    answer_first = ("gsm8k", "json_constrained_answer_first")
    report = {"rows": sum(len(rows) for rows in cells.values()), "conditions": metrics}
    if reasoning_first in cells:
        report["gsm8k_order_gap_ci95"] = paired_ci(cells[reasoning_first], cells[answer_first])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("journal", type=Path)
    parser.add_argument("--tasks", choices=CONDITIONS, nargs="+", default=list(CONDITIONS))
    parser.add_argument("--items", type=int, default=300)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.items < 1:
        parser.error("--items must be positive")
    try:
        cells = load_journal(args.journal, args.tasks, args.items)
        reference = load_journal(args.reference, args.tasks, args.items) if args.reference else None
        report = json.dumps(summarize(cells, reference), indent=2) + "\n"
        if args.output:
            args.output.write_text(report, encoding="utf-8")
        else:
            print(report, end="")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
