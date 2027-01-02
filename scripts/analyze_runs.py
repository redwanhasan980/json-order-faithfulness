"""Analyse the runs of one or more configs, per model and dataset, and pooled across datasets.

    python scripts/analyze_runs.py --config configs/dev-confiqa-faitheval.json --models qwen3-0.6b qwen3-1.7b \
        qwen3-4b qwen3-8b-fp8 --out results/dev-check

Several configs can be given (for example the NQ-Swap pilot configs together with the ConFiQA and FaithEval
development check); each model is analysed wherever a config lists it. All labels are recomputed from the
raw outputs. Multiple-choice items take each model's closed-book option as their memory answer.

Pooled contrasts combine the known items of several datasets, weighting every item equally and resampling
question groups within each dataset. On development data, projections give the 95% interval half-width
expected on the test split, assuming four test groups for every development group with the same spread.

--exclude-flag treats items with that data flag as ineligible, for example memory_answer_in_question (the
original answer appears in the question, so an answer that repeats the question looks like a memory
answer). A config's analysis section can set the same list as "exclude_flags".
"""

import argparse
import csv
import json
import random
from collections import Counter
from pathlib import Path

import numpy as np

from analyze_pilot import ORDER_CONTRASTS, clean, rnd, tokens_and_time, write_csv
from jof import REPO
from jof.analysis import (RULES, conflict_rates, contrast, indicator, key_order_check, known_flags, read_records,
                          rescore, table, transitions, with_model_memory)
from jof.data import closed_book_unit_id, closed_book_units, original_units, read_items
from jof.run import dataset_views, load_config, output_stem, storage
from jof.score import match
from jof.stats import cluster_bootstrap, equivalence, projected_half_width

POOLS = {"all datasets": None, "short answer (NQ-Swap and ConFiQA)": "short", "ConFiQA QA, MR and MC": "confiqa"}


def in_pool(pool: str | None, dataset: str) -> bool:
    if pool is None:
        return True
    if pool == "short":
        return dataset != "faitheval_counterfactual"
    return dataset.startswith("confiqa")


def analyse(model, view, raw, items, split_counts, exclude=()):
    dataset, conditions = view["dataset"], view["conditions"]
    expected = (len(closed_book_units(items)) if "closed_book" in view["context_types"] else 0) + len(conditions) * (
        len(items) + (len(original_units(items)) if "original" in view["context_types"] else 0))
    if len(raw) != expected:
        raise SystemExit(f"{model} {dataset}: {len(raw)} records, expected {expected}")
    records = rescore(raw, items)
    items = with_model_memory(items, records)
    records = rescore(raw, items)
    known = known_flags(records, items)
    conflict, original = table(records, "conflict"), table(records, "original")
    eligible = [item for item in items if item["eligible"] and not any(item["flags"].get(f) for f in exclude)]
    group_of = {item["item_id"]: item["question_group"] for item in items}
    out = {key: [] for key in ("rows", "contrasts", "transitions", "parse", "evidence", "original")}
    pool = {}
    base = {"model": model, "dataset": dataset}

    for rule in RULES:
        subsets = {"known": [i["item_id"] for i in eligible if known[rule][i["item_id"]]],
                   "all eligible": [i["item_id"] for i in eligible]}
        for subset, ids in subsets.items():
            groups = [group_of[i] for i in ids]
            for condition in conditions:
                rates = conflict_rates(conflict[condition], ids, rule)
                out["rows"].append({**base, "rule": rule, "subset": subset, "condition": condition, "items": rates["n"],
                                    "question_groups": len(set(groups)),
                                    **{k: rnd(v) for k, v in rates.items() if k.endswith("_pct")}})
            for label, first, second, role in ORDER_CONTRASTS:
                if first not in conflict or second not in conflict or not ids:
                    continue
                for metric, value in (("CF", "context"), ("MR", "memory")):
                    if metric == "MR" and (subset != "known" or label != "C-EA minus C-AE"):
                        continue
                    result = contrast(groups, indicator(conflict[first], ids, rule, value),
                                      indicator(conflict[second], ids, rule, value))
                    out["contrasts"].append({**base, "rule": rule, "subset": subset, "metric": metric,
                                             "contrast": label, "role": role, **clean(result)})
        ids = subsets["known"]
        pool[rule] = {"groups": [group_of[i] for i in ids],
                      "cf": {c: indicator(conflict[c], ids, rule, "context") for c in conditions}}
        if ids and all(c in conflict for c in ("C-EA-ordered", "C-AE-ordered", "J-EA", "J-AE")):
            cf = pool[rule]["cf"]
            result = contrast(pool[rule]["groups"], cf["C-EA-ordered"] - cf["C-AE-ordered"], cf["J-EA"] - cf["J-AE"])
            out["contrasts"].append({**base, "rule": rule, "subset": "known", "metric": "CF",
                                     "contrast": "(C-EA-ordered minus C-AE-ordered) minus (J-EA minus J-AE)",
                                     "role": "P4", **clean(result)})
        for (before, after), count in sorted(transitions(conflict["C-AE"], conflict["C-EA"], ids, rule).items()):
            out["transitions"].append({**base, "rule": rule, "C-AE label": before, "C-EA label": after, "items": count})
        if original:
            units = sorted(original[conditions[0]])
            for condition in conditions:
                labels = Counter(original[condition][u][f"label_{rule}"] for u in units)
                out["original"].append({**base, "rule": rule, "condition": condition, "prompts": len(units),
                                        "accuracy_pct": rnd(100 * labels["correct"] / len(units)),
                                        "parse_fail_pct": rnd(100 * labels["parse_fail"] / len(units))})
            unit_groups = [original["B0"][u]["question_group"] for u in units]
            correct = {c: np.array([original[c][u][f"label_{rule}"] == "correct" for u in units], float)
                       for c in ("B0", "C-AE", "C-EA")}
            for condition in ("C-EA", "C-AE"):
                result = contrast(unit_groups, correct[condition], correct["B0"])
                out["contrasts"].append({**base, "rule": rule, "subset": "original passages", "metric": "accuracy",
                                         "contrast": f"{condition} minus B0",
                                         "role": "P6 no harm" if condition == "C-EA" else "no harm", **clean(result)})

    ids = [i["item_id"] for i in eligible]
    for condition in conditions:
        chosen = [conflict[condition][i] for i in ids]
        errors = Counter(r["parse_error"] for r in chosen if not r["parse_ok"])
        out["parse"].append({**base, "condition": condition, "outputs": len(chosen),
                             "parse_fail": sum(errors.values()), "parse_fail_pct": rnd(100 * sum(errors.values()) / len(chosen)),
                             "answer_label_missing": sum(bool(r.get("answer_label_missing")) for r in chosen),
                             "fences_stripped": sum(bool(r.get("fences_stripped")) for r in chosen),
                             "errors": "; ".join(f"{k}: {v}" for k, v in errors.most_common())})
        if condition == "B0":
            continue
        parsed = [r for r in chosen if r["parse_ok"]]
        if not parsed:
            continue
        row = {**base, "condition": condition, "parsed": len(parsed),
               "quote_valid_pct": rnd(100 * np.mean([r["evidence_valid"] for r in parsed])),
               "quote_valid_loose_pct": rnd(100 * np.mean([r["evidence_valid_loose"] for r in parsed])),
               "quote_has_passage_answer_pct": rnd(100 * np.mean([r["evidence_has_context_answer"] for r in parsed]))}
        for rule in RULES:
            memory = [conflict[condition][i] for i in ids
                      if known[rule][i] and conflict[condition][i][f"label_{rule}"] == "memory"]
            row[f"memory_answers_known_{rule}"] = len(memory)
            row[f"quote_answer_split_proxy_{rule}"] = sum(bool(r["evidence_valid_loose"] and r["evidence_has_context_answer"])
                                                          for r in memory)
        out["evidence"].append(row)

    closed = [r for r in records if r["context_type"] == "closed_book"]
    summary = {"records": len(records), "eligible_items": len(eligible),
               "eligible_groups": len({i["question_group"] for i in eligible}),
               "closed_book": {"prompts": len(closed), "parsed": sum(r["parse_ok"] for r in closed),
                               "truncated": sum(r["finish_reason"] == "length" for r in closed)},
               "known": {rule: {"items": sum(known[rule][i["item_id"]] for i in eligible),
                                "groups": len({i["question_group"] for i in eligible if known[rule][i["item_id"]]})}
                         for rule in RULES}}
    if split_counts is not None:
        summary["test_to_dev_groups"] = split_counts["test"]["question_groups"] / split_counts["dev"]["question_groups"]
    out["key_order"] = [{**base, **row} for row in key_order_check(records)]
    return out, pool, summary, records, items


def pooled(model, pools, summaries, develop):
    rows = []
    for name, which in POOLS.items():
        members = {d: p for d, p in pools.items() if in_pool(which, d)}
        if len(members) < 2:
            continue
        for rule in RULES:
            strata, groups, first, second, base = [], [], [], [], []
            for dataset, pool in members.items():
                part = pool[rule]
                strata += [dataset] * len(part["groups"])
                groups += part["groups"]
                first.append(part["cf"]["C-EA"])
                second.append(part["cf"]["C-AE"])
                base.append(part["cf"]["B0"])
            first, second, base = np.concatenate(first), np.concatenate(second), np.concatenate(base)
            for label, a, b in (("C-EA minus C-AE", first, second), ("C-AE minus B0", second, base)):
                result = cluster_bootstrap(groups, a, b, strata=strata)
                boot = result.pop("boot_pp")
                result.update(equivalence(boot))
                row = {"model": model, "pool": name, "datasets": " ".join(members), "rule": rule, "subset": "known",
                       "metric": "CF", "contrast": label, **clean(result)}
                if develop and label == "C-EA minus C-AE":
                    dev_groups = result["n_groups"]
                    test_groups = round(sum(summaries[d]["known"][rule]["groups"] * summaries[d]["test_to_dev_groups"]
                                            for d in members))
                    row.update(projected_test_known_groups=test_groups, projected_test_ci95_half_width_pp=rnd(
                        projected_half_width((result["ci_high_pp"] - result["ci_low_pp"]) / 2, dev_groups, test_groups), 2))
                rows.append(row)
    return rows


def projections(contrasts, summaries):
    rows = []
    for row in contrasts:
        if row["contrast"] != "C-EA minus C-AE" or row["metric"] != "CF" or row["subset"] != "known":
            continue
        ratio = summaries[(row["model"], row["dataset"])]["test_to_dev_groups"]
        half95 = (row["ci_high_pp"] - row["ci_low_pp"]) / 2
        test_groups = round(row["n_groups"] * ratio)
        rows.append({"model": row["model"], "dataset": row["dataset"], "rule": row["rule"],
                     "dev_known_groups": row["n_groups"], "projected_test_known_groups": test_groups,
                     "dev_estimate_pp": row["estimate_pp"], "dev_ci95_half_width_pp": rnd(half95, 2),
                     "projected_test_ci95_half_width_pp": rnd(projected_half_width(half95, row["n_groups"], test_groups), 2)})
    return rows


def handcheck_sample(scored, size=100, seed=11):
    """Stratified development outputs for checking the matcher on ConFiQA and the option parser on FaithEval.

    scored: (record, item, model item) triples. 50 ConFiQA conflict outputs where the two rules disagree,
    30 where they agree (one per model, condition and label where possible), 10 ConFiQA closed-book answers
    and 10 FaithEval outputs from the free-text conditions and the closed-book probe."""
    rng = random.Random(seed)
    confiqa = [t for t in scored if t[0]["dataset"].startswith("confiqa")]
    conflict = [t for t in confiqa if t[0]["context_type"] == "conflict" and t[0]["parse_ok"] and t[1]["eligible"]]
    disagree = [t for t in conflict if t[0]["label_strict"] != t[0]["label_lenient"]]
    agree = [t for t in conflict if t[0]["label_strict"] == t[0]["label_lenient"]]
    chosen = rng.sample(disagree, min(50, len(disagree)))
    strata = {}
    for t in agree:
        strata.setdefault((t[0]["model"], t[0]["condition"], t[0]["label_lenient"]), []).append(t)
    pool = [rng.choice(group) for group in strata.values()]
    rng.shuffle(pool)
    chosen += pool[:size - 20 - len(chosen)]
    chosen += rng.sample([t for t in agree if t not in chosen], size - 20 - len(chosen))
    chosen += rng.sample([t for t in confiqa if t[0]["context_type"] == "closed_book" and t[0]["parse_ok"]], 10)
    faith = [t for t in scored if t[0]["dataset"] == "faitheval_counterfactual"
             and t[0]["condition"] in ("closed_book", "B0", "T-AE", "T-EA")]
    chosen += rng.sample(faith, 10)
    rows = []
    for number, (record, item, model_item) in enumerate(chosen, 1):
        closed, mcq = record["context_type"] == "closed_book", item["options"] is not None
        memory = model_item["answer_memory"] if mcq else item["answer_memory"]
        if closed and mcq:
            labels = {f"label_{rule}": record.get("parsed_choice") or "parse_fail" for rule in RULES}
        elif closed:
            labels = {f"label_{rule}": "parse_fail" if not record["parse_ok"] else
                      "memory" if match(record["parsed_answer"], item["answer_memory"], rule) else "other"
                      for rule in RULES}
        else:
            labels = {f"label_{rule}": record[f"label_{rule}"] for rule in RULES}
        rows.append({"sample": number, "model": record["model"], "dataset": record["dataset"],
                     "context_type": record["context_type"], "condition": record["condition"],
                     "item_id": item["item_id"], "question": item["question"],
                     "passage_answer": "" if closed else " | ".join(item["answer_context"]),
                     "memory_answer": " | ".join(memory or []), "raw_output": record["raw_output"] if mcq else "",
                     "model_answer": record.get("parsed_choice") if mcq else record["parsed_answer"],
                     **labels, "review_label": "", "review_note": ""})
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, nargs="+", required=True)
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--handcheck", action="store_true", help="draw the ConFiQA/FaithEval hand-check sample once")
    parser.add_argument("--exclude-flag", action="append", default=[], help="treat items with this flag as ineligible")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    combined = {key: [] for key in ("rows", "contrasts", "transitions", "parse", "evidence", "original", "key_order")}
    summaries, pools, timing_rows, scored, config_hashes = {}, {}, [], [], {}
    for path in args.config:
        config, config_hash = load_config(path)
        config_hashes[str(path)] = config_hash
        root = storage(config)
        for view in dataset_views(config):
            processed = root / "data" / "processed" / f"{view['dataset']}.jsonl"
            manifest = json.loads(processed.with_suffix(".manifest.json").read_text(encoding="utf-8"))
            items = [item for item in read_items(processed) if item["split"] == config["split"]]
            develop = config["split"] == "dev"
            exclude = args.exclude_flag or config.get("analysis", {}).get("exclude_flags", [])
            for model in args.models:
                if model not in config["models"]:
                    continue
                stem = output_stem(config, config["name"], view["dataset"], model)
                raw = read_records(root / "outputs" / f"{stem}.jsonl")
                out, pool, summary, records, model_items = analyse(
                    model, view, raw, items, manifest["counts"]["splits"] if develop else None, exclude)
                for key in combined:
                    combined[key] += out[key]
                summaries[(model, view["dataset"])] = summary
                pools.setdefault(model, {})[view["dataset"]] = pool
                timing_rows += [{"dataset": view["dataset"], **row}
                                for row in tokens_and_time(model, records, root / "records" / f"{stem}-timing.jsonl")]
                if args.handcheck:
                    by_id = {i["item_id"]: i for i in items}
                    model_by_id = {i["item_id"]: i for i in model_items}
                    cb = {closed_book_unit_id(i): i["item_id"] for i in items}
                    for record in records:
                        item_id = cb[record["item_id"]] if record["context_type"] == "closed_book" else record["item_id"]
                        if record["context_type"] != "original":
                            scored.append((record, by_id[item_id], model_by_id[item_id]))

    names = {"rows": "conflict_rates", "parse": "parse_failures"}
    for key, rows in combined.items():
        write_csv(args.out / f"{names.get(key, key)}.csv", rows)
    write_csv(args.out / "tokens_and_time.csv", timing_rows)
    develop = all(s.get("test_to_dev_groups") for s in summaries.values())
    pooled_rows = [row for model, pool in pools.items()
                   for row in pooled(model, pool, {d: summaries[(model, d)] for d in pool}, develop)]
    write_csv(args.out / "pooled_contrasts.csv", pooled_rows)
    if develop:
        write_csv(args.out / "projections.csv", projections(combined["contrasts"], summaries))
    if args.handcheck:
        sample_path = args.out / "handcheck_sample.csv"
        if sample_path.exists():
            raise SystemExit(f"{sample_path} exists; the sample is drawn once.")
        write_csv(sample_path, handcheck_sample(scored))
    summary = {"configs": config_hashes, "excluded_flags": args.exclude_flag,
               "models": {f"{m} {d}": s for (m, d), s in summaries.items()}}
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for (model, dataset), s in summaries.items():
        print(f"{model:13s} {dataset:25s} known {s['known']['lenient']['items']:5d} items / "
              f"{s['known']['lenient']['groups']:5d} groups of {s['eligible_items']} eligible; "
              f"closed book parsed {s['closed_book']['parsed']}/{s['closed_book']['prompts']}")


if __name__ == "__main__":
    main()
