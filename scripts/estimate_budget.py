"""Project GPU hours for the full test matrix from the frozen split sizes and measured throughput.

    python scripts/estimate_budget.py --config configs/pilot.json

Scheduled generations per model on the test split:
    NQ-Swap   conflict rows x 9 conditions (7 main + 2 matched-prompt), original passages x 7, closed book
    ConFiQA   QA, MR and MC conflict rows x 7, closed book
    FaithEval counterfactual rows x 7, closed book

Rates: the pilot's measured generations per hour for each model (all NQ-Swap blocks pooled), and for
models without a pilot, the C-AE/C-EA benchmark rate on 128 development items. ConFiQA and FaithEval
prompts are longer than NQ-Swap's median, so their hours are a lower bound until measured.
"""

import argparse
import csv
import json
from pathlib import Path

from jof import REPO
from jof.run import load_config, storage

DATASETS = ("nq_swap", "confiqa_qa", "confiqa_mr", "confiqa_mc", "faitheval_counterfactual")


def scheduled(manifests: dict) -> dict:
    test = {name: manifests[name]["counts"]["splits"]["test"] for name in DATASETS}
    nq = test["nq_swap"]
    plan = {"nq_swap": nq["rows"] * 9 + nq["original_passage_prompts"] * 7 + nq["closed_book_prompts"]}
    for name in DATASETS[1:]:
        plan[name] = test[name]["rows"] * 7 + test[name]["closed_book_prompts"]
    return plan


def pilot_rate(path: Path) -> float | None:
    if not path.exists():
        return None
    entries = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return sum(e["n"] for e in entries) / sum(e["seconds"] for e in entries) * 3600


def benchmark_rate(path: Path) -> float | None:
    if not path.exists():
        return None
    passes = json.loads(path.read_text(encoding="utf-8"))["passes"]
    return sum(p["items"] for p in passes) / sum(p["seconds"] for p in passes) * 3600


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--models", nargs="+", default=["qwen3-0.6b", "qwen3-1.7b", "qwen3-4b", "qwen3-8b-fp8"])
    parser.add_argument("--out", type=Path, default=REPO / "results" / "pilot" / "budget.csv")
    args = parser.parse_args()
    config, _ = load_config(args.config)
    root = storage(config)
    manifests = {name: json.loads((root / "data" / "processed" / f"{name}.manifest.json").read_text(encoding="utf-8"))
                 for name in DATASETS}
    plan = scheduled(manifests)
    rows = []
    for model in args.models:
        rate = pilot_rate(root / "records" / f"{config['name']}-{model}-timing.jsonl")
        source = "pilot, all blocks"
        if rate is None:
            rate = benchmark_rate(root / "records" / f"benchmark-{model}.json")
            source = "benchmark, C-AE and C-EA on 128 items"
        if rate is None:
            continue
        for dataset, generations in plan.items():
            rows.append({"model": model, "dataset": dataset, "scheduled_generations": generations,
                         "measured_generations_per_hour": round(rate), "rate_source": source,
                         "gpu_hours": round(generations / rate, 2)})
        total = sum(plan.values())
        rows.append({"model": model, "dataset": "all", "scheduled_generations": total,
                     "measured_generations_per_hour": round(rate), "rate_source": source,
                     "gpu_hours": round(total / rate, 2)})
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        if row["dataset"] == "all":
            print(f"{row['model']}: {row['scheduled_generations']:,} generations, {row['gpu_hours']} GPU hours "
                  f"at {row['measured_generations_per_hour']:,}/h ({row['rate_source']})")


if __name__ == "__main__":
    main()
