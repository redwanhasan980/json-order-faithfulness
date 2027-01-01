"""Build the unified conflict items and freeze the development/test splits.

    python scripts/prepare_datasets.py [--storage "K:/My Work/Json-Field-Order/phase2"]

Reads the pinned raw files under <storage>/data/raw, writes <storage>/data/processed/<dataset>.jsonl with
a manifest beside it, and writes the split membership (item and group IDs only, no text) to
data/splits/<dataset>.json in this repository. Run it before any model output is reviewed. Rerunning it
must reproduce the committed split files exactly.
"""

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from jof.data import DEV_FRACTION, SEED, apply_splits, closed_book_units, load_confiqa, load_faitheval, load_nq_swap, original_units  # noqa: E402

SOURCES = {
    "nq_swap": {"source": "https://huggingface.co/datasets/pminervini/NQ-Swap", "upstream_split": "dev",
                "revision": "3801dbf037c6f58b0e79246f2a8073ebe5656dad", "licence": "MIT",
                "files": ["nq_swap/dev-00000-of-00001.parquet"]},
    "confiqa_qa": {"source": "https://github.com/byronBBL/Context-DPO/tree/main/ConFiQA", "upstream_split": "all",
                   "revision": "557dadeeb9f47407890a5626128ca99907770b22", "licence": "not stated",
                   "files": ["confiqa/ConFiQA-QA.json"]},
    "confiqa_mr": {"source": "https://github.com/byronBBL/Context-DPO/tree/main/ConFiQA", "upstream_split": "all",
                   "revision": "557dadeeb9f47407890a5626128ca99907770b22", "licence": "not stated",
                   "files": ["confiqa/ConFiQA-MR.json"]},
    "confiqa_mc": {"source": "https://github.com/byronBBL/Context-DPO/tree/main/ConFiQA", "upstream_split": "all",
                   "revision": "557dadeeb9f47407890a5626128ca99907770b22", "licence": "not stated",
                   "files": ["confiqa/ConFiQA-MC.json"]},
    "faitheval_counterfactual": {"source": "https://huggingface.co/datasets/Salesforce/FaithEval-counterfactual-v1.0",
                                 "upstream_split": "test", "revision": "e655f7c8750aabe431eeeda63fa5c019a2567b18",
                                 "licence": "not stated", "files": ["faitheval_counterfactual/test-00000-of-00001.parquet"]},
}


def load(name: str, raw: Path) -> list[dict]:
    path = raw / SOURCES[name]["files"][0]
    if name == "nq_swap":
        return load_nq_swap(path)
    if name.startswith("confiqa_"):
        return load_confiqa(path, name.split("_")[1].upper())
    return load_faitheval(path)


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def counts(items: list[dict]) -> dict:
    by_split = {}
    for split in ("dev", "test"):
        chosen = [item for item in items if item["split"] == split]
        eligible = [item for item in chosen if item["eligible"]]
        by_split[split] = {
            "rows": len(chosen), "question_groups": len({item["question_group"] for item in chosen}),
            "eligible_rows": len(eligible), "eligible_question_groups": len({item["question_group"] for item in eligible}),
            "original_passage_prompts": len(original_units(chosen)), "closed_book_prompts": len(closed_book_units(chosen)),
        }
    reasons = Counter(item["ineligible_reason"].split(" of ")[0] if item["ineligible_reason"] else "eligible"
                      for item in items)
    flags = Counter(flag for item in items for flag, value in item["flags"].items() if value)
    return {"rows": len(items), "question_groups": len({item["question_group"] for item in items}),
            "splits": by_split, "eligibility": dict(reasons), "flags": dict(flags)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--storage", type=Path, default=Path("K:/My Work/Json-Field-Order/phase2"))
    parser.add_argument("--datasets", nargs="+", default=list(SOURCES))
    args = parser.parse_args()
    raw, processed = args.storage / "data" / "raw", args.storage / "data" / "processed"
    processed.mkdir(parents=True, exist_ok=True)
    (REPO / "data" / "splits").mkdir(parents=True, exist_ok=True)

    for name in args.datasets:
        items = load(name, raw)
        apply_splits(items)
        dev_groups = {item["question_group"] for item in items if item["split"] == "dev"}
        test_groups = {item["question_group"] for item in items if item["split"] == "test"}
        if dev_groups & test_groups or len({item["item_id"] for item in items}) != len(items):
            raise SystemExit(f"{name}: split overlap or duplicate item IDs")
        meta = {key: value for key, value in SOURCES[name].items() if key != "files"}
        meta.update(dataset=name, files={f: file_hash(raw / f) for f in SOURCES[name]["files"]}, seed=SEED,
                    dev_fraction=DEV_FRACTION, group_key="case-folded question, whitespace collapsed (sha1[:12])",
                    counts=counts(items))
        with (processed / f"{name}.jsonl").open("w", encoding="utf-8", newline="\n") as handle:
            for item in items:
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")
        meta["processed_sha256"] = file_hash(processed / f"{name}.jsonl")
        (processed / f"{name}.manifest.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        split_file = dict(meta, items=[[item["item_id"], item["question_group"], item["split"],
                                        item["ineligible_reason"]] for item in items])
        split_file.pop("processed_sha256")
        (REPO / "data" / "splits" / f"{name}.json").write_text(
            json.dumps(split_file, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        c = meta["counts"]
        print(f"{name}: {c['rows']} rows, {c['question_groups']} groups | dev {c['splits']['dev']['rows']} rows / "
              f"{c['splits']['dev']['question_groups']} groups | test {c['splits']['test']['rows']} rows / "
              f"{c['splits']['test']['question_groups']} groups | {c['eligibility']} | flags {c['flags']}")


if __name__ == "__main__":
    main()
