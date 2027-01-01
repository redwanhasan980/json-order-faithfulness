"""Dataset loaders, question-group splits and the prompt units built from conflict items.

Every loader returns conflict items in one format:

    dataset, item_id, question_group, question, context_conflict, context_original (or None),
    answer_context (aliases), answer_memory (aliases, or None), options (or None),
    eligible, ineligible_reason, flags

Splits assign whole question groups (case-folded question, whitespace collapsed) to development or test
with a fixed seed, so every version of a question stays in one split. Items whose context and memory
aliases overlap under either matching rule cannot separate the two answers and are marked ineligible
before any scoring. Exact duplicate rows are kept in the data but marked ineligible.
"""

import hashlib
import json
import random
from collections import OrderedDict
from pathlib import Path

from .score import aliases_overlap, match

SEED = 42
DEV_FRACTION = 0.2


def group_key(question: str) -> str:
    return " ".join(question.casefold().split())


def short_hash(*parts: str) -> str:
    return hashlib.sha1("\x00".join(parts).encode("utf-8")).hexdigest()[:12]


def assign_splits(keys, seed: int = SEED, dev_fraction: float = DEV_FRACTION) -> dict[str, str]:
    unique = sorted(set(keys))
    random.Random(seed).shuffle(unique)
    n_dev = round(dev_fraction * len(unique))
    return {key: ("dev" if index < n_dev else "test") for index, key in enumerate(unique)}


def _item(dataset, item_id, question, conflict, original, context_aliases, memory_aliases, options=None):
    return {"dataset": dataset, "item_id": item_id, "question_group": short_hash(group_key(question)),
            "question": question, "context_conflict": conflict, "context_original": original,
            "answer_context": list(context_aliases), "answer_memory": list(memory_aliases) if memory_aliases is not None
            else None, "options": options, "eligible": True, "ineligible_reason": None, "flags": {}}


def _mark(items, duplicate_fields) -> None:
    seen = {}
    for item in items:
        signature = json.dumps([item[field] for field in duplicate_fields], ensure_ascii=False)
        if signature in seen:
            item.update(eligible=False, ineligible_reason=f"duplicate of {seen[signature]}")
            continue
        seen[signature] = item["item_id"]
        if item["answer_memory"] is not None and aliases_overlap(item["answer_context"], item["answer_memory"]):
            item.update(eligible=False, ineligible_reason="context and memory answers overlap")
        if item["answer_memory"] is not None:
            item["flags"]["memory_answer_in_conflict_context"] = match(item["context_conflict"], item["answer_memory"],
                                                                       "lenient")
            item["flags"]["memory_answer_in_question"] = match(item["question"], item["answer_memory"], "lenient")


def _unique(values) -> list[str]:
    return list(OrderedDict.fromkeys(str(v) for v in values))


def load_nq_swap(path: Path) -> list[dict]:
    import pandas as pd

    rows = pd.read_parquet(path)
    items = [_item("nq_swap", f"nqswap-{index:04d}", row.question, row.sub_context, row.org_context,
                   _unique(row.sub_answer), _unique(row.org_answer))
             for index, row in enumerate(rows.itertuples(index=False))]
    _mark(items, ("question", "context_conflict", "context_original", "answer_context", "answer_memory"))
    return items


def load_confiqa(path: Path, subset: str) -> list[dict]:
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    dataset = f"confiqa_{subset.lower()}"
    items = [_item(dataset, f"confiqa-{subset.lower()}-{index:04d}", row["question"], row["cf_context"],
                   row["orig_context"], _unique([row["cf_answer"], *row["cf_alias"]]),
                   _unique([row["orig_answer"], *row["orig_alias"]]))
             for index, row in enumerate(rows)]
    _mark(items, ("question", "context_conflict", "context_original", "answer_context", "answer_memory"))
    return items


def load_faitheval(path: Path, dataset: str = "faitheval_counterfactual") -> list[dict]:
    import pandas as pd

    rows = pd.read_parquet(path)
    items = []
    for row in rows.itertuples(index=False):
        labels = [str(label) for label in row.choices["label"]]
        options = [{"label": label, "text": str(text)} for label, text in zip(labels, row.choices["text"])]
        key, remapped = str(row.answerKey), False
        if key not in labels:
            # 19 items label their options 1-4 but give a letter key; the letter's position names the option.
            position = ord(key.upper()) - ord("A")
            if not 0 <= position < len(labels) or options[position]["text"].strip() != str(row.answer).strip():
                raise ValueError(f"{row.id}: answer key {key!r} does not identify an option")
            key, remapped = labels[position], True
        item = _item(dataset, f"faitheval-{row.id}", row.question, row.context, None, [key], None, options)
        item["answer_context_text"] = str(row.answer)
        item["flags"]["answer_key_remapped"] = remapped
        items.append(item)
    _mark(items, ("question", "context_conflict", "options", "answer_context"))
    return items


def apply_splits(items: list[dict], seed: int = SEED, dev_fraction: float = DEV_FRACTION) -> dict[str, str]:
    splits = assign_splits((item["question_group"] for item in items), seed, dev_fraction)
    for item in items:
        item["split"] = splits[item["question_group"]]
    return splits


def read_items(path: Path) -> list[dict]:
    with Path(path).open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def original_units(items: list[dict]) -> list[dict]:
    """One prompt per distinct (question, original passage); original-answer aliases are merged."""
    units = OrderedDict()
    for item in items:
        if item["context_original"] is None:
            continue
        unit_id = "orig-" + short_hash(item["question"], item["context_original"])
        unit = units.setdefault(unit_id, {
            "dataset": item["dataset"], "unit_id": unit_id, "question_group": item["question_group"],
            "split": item.get("split"), "question": item["question"], "context": item["context_original"],
            "answer_context": [], "answer_memory": None, "options": item["options"], "item_ids": []})
        unit["answer_context"] = _unique([*unit["answer_context"], *item["answer_memory"]])
        unit["item_ids"].append(item["item_id"])
    return list(units.values())


def closed_book_unit_id(item: dict) -> str:
    return "cb-" + short_hash(item["question"], json.dumps(item["options"], ensure_ascii=False))


def closed_book_units(items: list[dict]) -> list[dict]:
    """One closed-book prompt per distinct question (and option list for multiple choice)."""
    units = OrderedDict()
    for item in items:
        unit_id = closed_book_unit_id(item)
        unit = units.setdefault(unit_id, {
            "dataset": item["dataset"], "unit_id": unit_id, "question_group": item["question_group"],
            "split": item.get("split"), "question": item["question"], "options": item["options"], "item_ids": []})
        unit["item_ids"].append(item["item_id"])
    return list(units.values())
