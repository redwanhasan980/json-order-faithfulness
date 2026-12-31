"""Analyse the NQ-Swap development pilot and write the decision-point tables to results/pilot/.

    python scripts/analyze_pilot.py --config configs/pilot.json --models qwen3-0.6b qwen3-1.7b qwen3-4b qwen3-8b-fp8

Development data only. All labels are recomputed from the raw outputs. Both matching rules are
reported because the primary rule is chosen after the hand check. The hand-check sample is drawn once;
later runs keep its membership and refresh its answers and automatic labels, in handcheck_sample.csv
and in the reviewed copy handcheck_review.csv.
"""

import argparse
import csv
import json
import random
from collections import Counter
from pathlib import Path

import numpy as np

from jof import REPO
from jof.analysis import (CONFLICT_LABELS, conflict_rates, contrast, indicator, key_order_check, known_flags,
                          read_records, rescore, table, transitions)
from jof.data import closed_book_unit_id, read_items
from jof.run import load_config, storage
from jof.score import RULES, match
from jof.stats import projected_half_width

ORDER_CONTRASTS = [  # (name, first, second, role)
    ("C-EA minus C-AE", "C-EA", "C-AE", "primary (P2)"),
    ("C-AE minus B0", "C-AE", "B0", "P1"),
    ("C-EA minus B0", "C-EA", "B0", "context for P3"),
    ("J-EA minus J-AE", "J-EA", "J-AE", "exploratory"),
    ("T-EA minus T-AE", "T-EA", "T-AE", "exploratory"),
    ("C-EA-ordered minus C-AE-ordered", "C-EA-ordered", "C-AE-ordered", "secondary (RQ3)"),
    ("C-AE-ordered minus J-AE", "C-AE-ordered", "J-AE", "constraint effect, answer first (RQ3)"),
    ("C-EA-ordered minus J-EA", "C-EA-ordered", "J-EA", "constraint effect, evidence first (RQ3)"),
]


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def rnd(value, digits=1):
    return None if value is None else round(float(value), digits)


def clean(result: dict) -> dict:
    """Counts stay integers, p-values keep four decimals, everything else two."""
    return {k: v if k.startswith("n_") else rnd(v, 4 if k.startswith("p_") else 2) for k, v in result.items()}


def analyse_model(name, records, items, conditions, test_groups, dev_groups):
    known = known_flags(records, items)
    conflict = table(records, "conflict")
    original = table(records, "original")
    eligible = [item for item in items if item["eligible"]]
    group_of = {item["item_id"]: item["question_group"] for item in items}
    rows, contrasts, trans, original_rows, evidence_rows = [], [], [], [], []

    for rule in RULES:
        subsets = {"known": [i["item_id"] for i in eligible if known[rule][i["item_id"]]],
                   "all eligible": [i["item_id"] for i in eligible]}
        for subset, ids in subsets.items():
            for condition in conditions:
                rates = conflict_rates(conflict[condition], ids, rule)
                rows.append({"model": name, "rule": rule, "subset": subset, "condition": condition,
                             "items": rates["n"], "question_groups": len({group_of[i] for i in ids}),
                             **{key: rnd(value) for key, value in rates.items() if key.endswith("_pct")}})
            groups = [group_of[i] for i in ids]
            for label, first, second, role in ORDER_CONTRASTS:
                if first not in conflict or second not in conflict:
                    continue
                result = contrast(groups, indicator(conflict[first], ids, rule, "context"),
                                  indicator(conflict[second], ids, rule, "context"))
                contrasts.append({"model": name, "rule": rule, "subset": subset, "metric": "CF", "contrast": label,
                                  "role": role, **clean(result)})
                if subset == "known" and label == "C-EA minus C-AE":
                    mr = contrast(groups, indicator(conflict[first], ids, rule, "memory"),
                                  indicator(conflict[second], ids, rule, "memory"))
                    contrasts.append({"model": name, "rule": rule, "subset": subset, "metric": "MR", "contrast": label,
                                      "role": "primary pair, memory rate", **clean(mr)})
            if subset == "known":
                ids_dd = ids
                a = indicator(conflict["C-EA-ordered"], ids_dd, rule, "context") - indicator(conflict["C-AE-ordered"], ids_dd, rule, "context")
                b = indicator(conflict["J-EA"], ids_dd, rule, "context") - indicator(conflict["J-AE"], ids_dd, rule, "context")
                result = contrast(groups, a, b)
                contrasts.append({"model": name, "rule": rule, "subset": subset, "metric": "CF",
                                  "contrast": "(C-EA-ordered minus C-AE-ordered) minus (J-EA minus J-AE)",
                                  "role": "P4", **clean(result)})
                for (before, after), count in sorted(transitions(conflict["C-AE"], conflict["C-EA"], ids, rule).items()):
                    trans.append({"model": name, "rule": rule, "C-AE label": before, "C-EA label": after, "items": count})

        units = sorted(original["B0"])
        unit_groups = [original["B0"][u]["question_group"] for u in units]
        for condition in conditions:
            labels = Counter(original[condition][u][f"label_{rule}"] for u in units)
            original_rows.append({"model": name, "rule": rule, "condition": condition, "prompts": len(units),
                                  "accuracy_pct": rnd(100 * labels["correct"] / len(units)),
                                  "parse_fail_pct": rnd(100 * labels["parse_fail"] / len(units))})
        for condition in ("C-EA", "C-AE"):
            first = np.array([original[condition][u][f"label_{rule}"] == "correct" for u in units], float)
            base = np.array([original["B0"][u][f"label_{rule}"] == "correct" for u in units], float)
            result = contrast(unit_groups, first, base)
            contrasts.append({"model": name, "rule": rule, "subset": "original passages", "metric": "accuracy",
                              "contrast": f"{condition} minus B0", "role": "P6 no harm" if condition == "C-EA" else "no harm",
                              **clean(result)})

    known_ids = {rule: [i["item_id"] for i in eligible if known[rule][i["item_id"]]] for rule in RULES}
    for condition in conditions:
        if condition == "B0":
            continue
        for context_type, by_item, ids in (("conflict", conflict[condition], [i["item_id"] for i in eligible]),
                                           ("original", original[condition], sorted(original[condition]))):
            parsed = [by_item[i] for i in ids if by_item[i]["parse_ok"]]
            if not parsed:
                continue
            row = {"model": name, "context_type": context_type, "condition": condition, "parsed": len(parsed),
                   "quote_valid_pct": rnd(100 * np.mean([r["evidence_valid"] for r in parsed])),
                   "quote_valid_loose_pct": rnd(100 * np.mean([r["evidence_valid_loose"] for r in parsed])),
                   "quote_has_passage_answer_pct": rnd(100 * np.mean([r["evidence_has_context_answer"] for r in parsed]))}
            if context_type == "conflict":
                for rule in RULES:
                    memory = [by_item[i] for i in known_ids[rule] if by_item[i][f"label_{rule}"] == "memory"]
                    split = [r for r in memory if r["evidence_valid_loose"] and r["evidence_has_context_answer"]]
                    row[f"memory_answers_known_{rule}"] = len(memory)
                    row[f"quote_answer_split_proxy_{rule}"] = len(split)
            evidence_rows.append(row)

    closed = [r for r in records if r["context_type"] == "closed_book"]
    known_summary = {rule: {"known_items": len(known_ids[rule]),
                            "known_groups": len({group_of[i] for i in known_ids[rule]}),
                            "eligible_items": len(eligible),
                            "eligible_groups": len({i["question_group"] for i in eligible})} for rule in RULES}
    projections = []
    for row in contrasts:
        if row["contrast"] != "C-EA minus C-AE" or row["metric"] != "CF" or row["subset"] != "known":
            continue
        half95 = (row["ci_high_pp"] - row["ci_low_pp"]) / 2
        half90 = (row["ci90_high_pp"] - row["ci90_low_pp"]) / 2
        dev_g = row["n_groups"]
        test_g = round(dev_g * test_groups / dev_groups)
        projections.append({"model": name, "rule": row["rule"], "dev_known_groups": dev_g,
                            "projected_test_known_groups": test_g, "dev_estimate_pp": row["estimate_pp"],
                            "dev_ci95_half_width_pp": rnd(half95, 2),
                            "projected_test_ci95_half_width_pp": rnd(projected_half_width(half95, dev_g, test_g), 2),
                            "projected_test_ci90_half_width_pp": rnd(projected_half_width(half90, dev_g, test_g), 2)})
    return {"rows": rows, "contrasts": contrasts, "transitions": trans, "original": original_rows,
            "evidence": evidence_rows, "known": known_summary, "projections": projections,
            "closed_book": {"prompts": len(closed), "parsed": sum(r["parse_ok"] for r in closed),
                            "truncated": sum(r["finish_reason"] == "length" for r in closed)},
            "key_order": [dict(model=name, **row) for row in key_order_check(records)]}


def tokens_and_time(name, records, timing_path):
    rows = []
    by = {}
    for record in records:
        by.setdefault((record["context_type"], record["condition"]), []).append(record)
    timing = {}
    if timing_path.exists():
        for line in timing_path.read_text(encoding="utf-8").splitlines():
            entry = json.loads(line)
            timing.setdefault((entry["context_type"], entry["condition"]), []).append(entry)
    for key, group in by.items():
        entries = timing.get(key, [])
        seconds = sum(e["seconds"] for e in entries)
        n = sum(e["n"] for e in entries)
        rows.append({"model": name, "context_type": key[0], "condition": key[1], "outputs": len(group),
                     "mean_prompt_tokens": rnd(np.mean([r["prompt_tokens"] for r in group])),
                     "mean_gen_tokens": rnd(np.mean([r["gen_tokens"] for r in group])),
                     "max_gen_tokens": int(max(r["gen_tokens"] for r in group)),
                     "truncated": sum(r["finish_reason"] == "length" for r in group),
                     "block_seconds": rnd(seconds), "items_per_hour": round(n / seconds * 3600) if seconds else None,
                     "gen_tokens_per_s": rnd(sum(e["gen_tokens"] for e in entries) / seconds) if seconds else None})
    return rows


def handcheck_sample(all_records, items_by_id, size=200, seed=7):
    """Stratified development outputs for the manual check of the answer matcher."""
    rng = random.Random(seed)
    conflict = [r for r in all_records if r["context_type"] == "conflict" and r["parse_ok"]
                and items_by_id[r["item_id"]]["eligible"]]
    closed = [r for r in all_records if r["context_type"] == "closed_book" and r["parse_ok"]]
    disagree = [r for r in conflict if r["label_strict"] != r["label_lenient"]]
    agree = [r for r in conflict if r["label_strict"] == r["label_lenient"]]
    chosen = rng.sample(disagree, min(70, len(disagree)))
    strata = {}
    for r in agree:
        strata.setdefault((r["model"], r["condition"], r["label_lenient"]), []).append(r)
    pool = [rng.choice(group) for group in strata.values()]
    rng.shuffle(pool)
    chosen += pool[:size - 40 - len(chosen)]
    rest = [r for r in agree if r not in chosen]
    chosen += rng.sample(rest, size - 40 - len(chosen))
    chosen += rng.sample(closed, 40)
    rows = []
    for number, r in enumerate(chosen, 1):
        if r["context_type"] == "closed_book":
            item = rng.choice([i for i in items_by_id.values() if closed_book_unit_id(i) == r["item_id"]])
        else:
            item = items_by_id[r["item_id"]]
        rows.append({"sample": number, "model": r["model"], "context_type": r["context_type"], "condition": r["condition"],
                     "item_id": item["item_id"], "question": item["question"],
                     "passage_answer": " | ".join(item["answer_context"]) if r["context_type"] == "conflict" else "",
                     "original_answer": " | ".join(item["answer_memory"]), "model_answer": r["parsed_answer"],
                     **sample_labels(r, item), "review_label": "", "review_note": ""})
    return rows


def sample_labels(record, item) -> dict:
    """Automatic labels for one sampled output; closed-book answers are compared with the item's original answer."""
    if record["context_type"] != "closed_book":
        return {f"label_{rule}": record[f"label_{rule}"] for rule in RULES}
    if not record["parse_ok"]:
        return {f"label_{rule}": "parse_fail" for rule in RULES}
    return {f"label_{rule}": "memory" if match(record["parsed_answer"], item["answer_memory"], rule) else "other"
            for rule in RULES}


def refresh_handcheck(rows, all_records, items_by_id):
    """Keep a drawn sample fixed: recompute its answers and automatic labels, and leave review columns alone."""
    index = {(r["model"], r["context_type"], r["condition"], r["item_id"]): r for r in all_records}
    for row in rows:
        item = items_by_id[row["item_id"]]
        unit = closed_book_unit_id(item) if row["context_type"] == "closed_book" else item["item_id"]
        record = index[(row["model"], row["context_type"], row["condition"], unit)]
        row.update(model_answer=record["parsed_answer"], **sample_labels(record, item))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--out", type=Path, default=REPO / "results" / "pilot")
    args = parser.parse_args()
    config, config_hash = load_config(args.config)
    root = storage(config)
    manifest = json.loads((root / "data" / "processed" / f"{config['dataset']}.manifest.json").read_text(encoding="utf-8"))
    items = [item for item in read_items(root / "data" / "processed" / f"{config['dataset']}.jsonl")
             if item["split"] == config["split"]]
    items_by_id = {item["item_id"]: item for item in items}
    counts = manifest["counts"]["splits"]
    args.out.mkdir(parents=True, exist_ok=True)

    combined = {key: [] for key in ("rows", "contrasts", "transitions", "original", "evidence", "projections", "key_order")}
    summary = {"config_hash": config_hash, "dataset": manifest["dataset"], "revision": manifest["revision"],
               "split": config["split"], "split_counts": counts, "models": {}}
    timing_rows, all_records = [], []
    for name in args.models:
        path = root / "outputs" / f"{config['name']}-{name}.jsonl"
        records = rescore(read_records(path), items)
        expected = len(config["conditions"]) * (len(items) + counts["dev"]["original_passage_prompts"]) + \
            counts["dev"]["closed_book_prompts"]
        if len(records) != expected:
            raise SystemExit(f"{path.name}: {len(records)} records, expected {expected}")
        known = known_flags(records, items)
        for record in records:
            if record["context_type"] == "closed_book":
                continue
            for rule in ("strict", "lenient"):
                record[f"known_{rule}"] = known[rule].get(record["item_id"])
        result = analyse_model(name, records, items, config["conditions"], counts["test"]["question_groups"],
                               counts["dev"]["question_groups"])
        for key in combined:
            combined[key] += result[key]
        summary["models"][name] = {"records": len(records), "known": result["known"], "closed_book": result["closed_book"]}
        timing_rows += tokens_and_time(name, records, root / "records" / f"{config['name']}-{name}-timing.jsonl")
        all_records += records

    for key, rows in combined.items():
        write_csv(args.out / f"{key if key != 'rows' else 'conflict_rates'}.csv", rows)
    write_csv(args.out / "tokens_and_time.csv", timing_rows)
    sample_path, review_path = args.out / "handcheck_sample.csv", args.out / "handcheck_review.csv"
    if sample_path.exists():
        sample = refresh_handcheck(list(csv.DictReader(sample_path.open(encoding="utf-8"))), all_records, items_by_id)
    else:
        sample = handcheck_sample(all_records, items_by_id)
    write_csv(sample_path, sample)
    if review_path.exists():
        review = list(csv.DictReader(review_path.open(encoding="utf-8")))
        write_csv(review_path, refresh_handcheck(review, all_records, items_by_id))
    summary["projections"] = combined["projections"]
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
