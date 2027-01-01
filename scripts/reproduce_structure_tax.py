"""Run the Structure Tax GSM8K comparison against one served model and summarise it.

    python scripts/reproduce_structure_tax.py --config configs/structure-tax-gsm8k.json --model gemma-3-4b-it
    python scripts/reproduce_structure_tax.py --config configs/structure-tax-gsm8k.json --model gemma-3-4b-it --summarize-only

All 1,319 GSM8K test problems, the paper's three formats plus the two constrained variants, one greedy run.
Records go to <storage>/outputs/structure-tax-gsm8k-<model>.jsonl (resumable) and the summary to
results/structure_tax/<model>.json.
"""

import argparse
import asyncio
import datetime as dt
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import httpx
import numpy as np
import pandas as pd

from jof import REPO
from jof.prompts import render, schema_text, sha256
from jof.run import check_server, generate, load_config, storage
from jof.stats import cluster_bootstrap
from jof.structure_tax import FORMATS, PAPER_TABLE_1, gold_answer, score, user_message

EXPECTED_ORDER = {"json_ar": ["answer", "reasoning"], "json_ra": ["reasoning", "answer"],
                  "json_ar_constrained": ["answer", "reasoning"], "json_ra_constrained": ["reasoning", "answer"]}
CONTRASTS = [("json_ra", "json_ar"), ("freeform", "json_ar"), ("json_ra", "freeform"),
             ("json_ra_constrained", "json_ar_constrained"), ("json_ar_constrained", "json_ar"),
             ("json_ra_constrained", "json_ra")]


def load_problems(root: Path, dataset: dict) -> pd.DataFrame:
    path = root / dataset["file"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != dataset["sha256"]:
        raise SystemExit(f"{path} does not match the pinned SHA-256")
    return pd.read_parquet(path)


def build_jobs(tokenizer, problems: pd.DataFrame, formats) -> list[dict]:
    jobs = []
    for name in formats:
        fmt = FORMATS[name]
        for index, row in enumerate(problems.itertuples(index=False)):
            jobs.append({"format": fmt, "condition": fmt, "index": index, "gold": gold_answer(row.answer),
                         "messages": [{"role": "system", "content": fmt.system},
                                      {"role": "user", "content": user_message(row.question)}],
                         "prompt": render(tokenizer, fmt.system, user_message(row.question)), "schema": fmt.schema,
                         "key": (name, index)})
    return jobs


def check_rendering(client, base, tokenizer, jobs) -> None:
    seen = set()
    for job in jobs:
        if job["format"].name in seen:
            continue
        seen.add(job["format"].name)
        chat = client.post(f"{base}/tokenize", json={"model": "local", "messages": job["messages"],
                                                      "add_generation_prompt": True,
                                                      "chat_template_kwargs": {"enable_thinking": False}}).json()
        plain = client.post(f"{base}/tokenize", json={"model": "local", "prompt": job["prompt"]}).json()
        local = tokenizer(job["prompt"], add_special_tokens=False)["input_ids"]
        if not chat["tokens"] == plain["tokens"] == local:
            raise SystemExit(f"Prompt rendering differs from the server's chat template for {job['format'].name}.")


async def run(jobs, base, out: Path, context: dict) -> None:
    limits = httpx.Limits(max_connections=context["concurrency"], max_keepalive_connections=context["concurrency"])
    async with httpx.AsyncClient(timeout=1800, limits=limits, trust_env=False) as client:
        semaphore = asyncio.Semaphore(context["concurrency"])

        async def one(job):
            async with semaphore:
                return job, await generate(client, base, job)

        with out.open("a", encoding="utf-8") as records:
            for name in dict.fromkeys(job["format"].name for job in jobs):
                block = [job for job in jobs if job["format"].name == name]
                started = time.perf_counter()
                for count, finished in enumerate(asyncio.as_completed([one(job) for job in block]), 1):
                    job, output = await finished
                    scored = score(job["format"], output["text"], output["finish_reason"], job["gold"])
                    records.write(json.dumps({
                        "model": context["model"], "model_revision": context["model_revision"], "format": name,
                        "index": job["index"], "gold": job["gold"], "prompt_hash": sha256(job["prompt"]),
                        "schema_hash": sha256(schema_text(job["schema"])) if job["schema"] else None,
                        "config_hash": context["config_hash"], "raw_output": output["text"],
                        "finish_reason": output["finish_reason"], **scored,
                        "prompt_tokens": output["prompt_tokens"], "gen_tokens": output["gen_tokens"],
                        "latency_s": output["latency_s"], "max_tokens": job["format"].max_tokens, "temperature": 0.0,
                        "concurrency": context["concurrency"], "vllm_version": context["vllm_version"],
                        "xgrammar_version": context["xgrammar_version"],
                        "batch_invariant": context["batch_invariant"],
                        "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")},
                        ensure_ascii=False) + "\n")
                    if count % 200 == 0:
                        records.flush()
                        os.fsync(records.fileno())
                records.flush()
                os.fsync(records.fileno())
                seconds = time.perf_counter() - started
                print(f"{context['model']} {name}: {len(block)} in {seconds:.1f}s", flush=True)


def summarize(model: str, path: Path, n_problems: int) -> dict:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    by = {}
    for row in rows:
        by.setdefault(row["format"], {})[row["index"]] = row
    summary = {"model": model, "problems": n_problems, "formats": {}, "contrasts": [],
               "paper_table_1": PAPER_TABLE_1.get(model)}
    for name, cell in by.items():
        if len(cell) != n_problems:
            raise SystemExit(f"{name}: {len(cell)} of {n_problems} problems")
        values = list(cell.values())
        complete = [r for r in values if r["finish_reason"] == "stop" and r["json_key_order"]]
        expected = EXPECTED_ORDER.get(name)
        summary["formats"][name] = {
            "accuracy_pct": round(100 * np.mean([r["correct"] for r in values]), 2),
            "correct": int(sum(r["correct"] for r in values)),
            "parse_fail": int(sum(not r["parse_ok"] for r in values)),
            "truncated": int(sum(r["finish_reason"] == "length" for r in values)),
            "fences_stripped": int(sum(r["fences_stripped"] for r in values)),
            "mean_gen_tokens": round(float(np.mean([r["gen_tokens"] for r in values])), 1),
            "key_order_mismatches": (sum(r["json_key_order"] != expected for r in complete) if expected else None),
            "paper_pct": (PAPER_TABLE_1.get(model) or {}).get(name)}
    for first, second in CONTRASTS:
        if first in by and second in by:
            ids = sorted(by[first])
            result = cluster_bootstrap(ids, [by[first][i]["correct"] for i in ids],
                                       [by[second][i]["correct"] for i in ids])
            result.pop("boot_pp")
            summary["contrasts"].append({"contrast": f"{first} minus {second}",
                                         **{k: (v if k.startswith("n_") else round(float(v), 2))
                                            for k, v in result.items()}})
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--summarize-only", action="store_true")
    args = parser.parse_args()
    config, config_hash = load_config(args.config)
    model = config["models"][args.model]
    root = storage(config)
    problems = load_problems(root, config["dataset"])
    out = root / "outputs" / f"{config['name']}-{args.model}.jsonl"

    if not args.summarize_only:
        from transformers import AutoTokenizer

        tokenizer = AutoTokenizer.from_pretrained(model["path"])
        jobs = build_jobs(tokenizer, problems, config["formats"])
        identity = json.loads((root / "records" / f"server-{Path(model['path']).name}.json").read_text(encoding="utf-8"))
        base = config["base_url"].rstrip("/")
        with httpx.Client(timeout=60, trust_env=False) as client:
            vllm_version = check_server(client, base, model, identity)
            check_rendering(client, base, tokenizer, jobs)
        done = set()
        if out.exists():
            done = {(r["format"], r["index"]) for r in map(json.loads, out.read_text(encoding="utf-8").splitlines())}
        pending = [job for job in jobs if job["key"] not in done]
        print(f"{len(jobs)} jobs, {len(done)} done, {len(pending)} to run", flush=True)
        context = {"model": args.model, "model_revision": model["revision"], "config_hash": config_hash,
                   "concurrency": config["concurrency"], "vllm_version": vllm_version,
                   "xgrammar_version": identity["xgrammar"], "batch_invariant": identity.get("batch_invariant", False)}
        asyncio.run(run(pending, base, out, context))

    summary = summarize(args.model, out, len(problems))
    summary["config_hash"] = config_hash
    target = REPO / "results" / "structure_tax" / f"{args.model}.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for name, cell in summary["formats"].items():
        print(f"{name:22s} {cell['accuracy_pct']:6.2f}%  paper {cell['paper_pct']}  parse_fail {cell['parse_fail']}  "
              f"truncated {cell['truncated']}  tokens {cell['mean_gen_tokens']}  order mismatches {cell['key_order_mismatches']}")
    for row in summary["contrasts"]:
        print(f"{row['contrast']:45s} {row['estimate_pp']:+.2f} pp [{row['ci_low_pp']:+.2f}, {row['ci_high_pp']:+.2f}]")


if __name__ == "__main__":
    sys.exit(main())
