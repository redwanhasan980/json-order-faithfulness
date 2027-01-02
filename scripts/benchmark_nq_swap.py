"""Time C-AE and C-EA on the same warmed NQ-Swap development batch and check the raw key order.

    python scripts/benchmark_nq_swap.py --config configs/pilot.json --model qwen3-1.7b [--items 128]

Warms both schemas, then runs each condition on the same batch from a cold prefix cache, in the order
AE, EA, EA, AE, so neither schema benefits from running second. The two passes of each condition also
measure run-to-run agreement of greedy decoding at the batch concurrency, and a further pair of passes at
concurrency 1 measures it without batching. Writes the timings, token counts, truncations, key-order
checks and agreement to <storage>/records/benchmark-<model><suffix>.json; --suffix keeps runs in another server
mode (for example "-invariant-mode") apart from the default-mode records.
"""

import argparse
import asyncio
import json
import statistics
import time
from pathlib import Path

import httpx
from transformers import AutoTokenizer

from jof.data import read_items
from jof.evaluate import evaluate
from jof.parse import json_key_order
from jof.run import build_jobs, generate, load_config, storage


async def timed(client, base, jobs, concurrency):
    semaphore = asyncio.Semaphore(concurrency)

    async def one(job):
        async with semaphore:
            return await generate(client, base, job)

    started = time.perf_counter()
    outputs = await asyncio.gather(*(one(job) for job in jobs))
    return time.perf_counter() - started, outputs


async def run(base, by_condition, concurrency):
    limits = httpx.Limits(max_connections=concurrency, max_keepalive_connections=concurrency)
    async with httpx.AsyncClient(timeout=900, limits=limits, trust_env=False) as client:
        for jobs in by_condition.values():
            await timed(client, base, jobs[:8], concurrency)
        passes, texts = [], {}
        for name in ("C-AE", "C-EA", "C-EA", "C-AE"):
            (await client.post(f"{base}/reset_prefix_cache")).raise_for_status()
            seconds, outputs = await timed(client, base, by_condition[name], concurrency)
            texts.setdefault(name, []).append(outputs)
            expected = tuple(json.loads(json.dumps(by_condition[name][0]["schema"]))["properties"])
            complete = [o for o in outputs if o["finish_reason"] == "stop"]
            orders = [json_key_order(o["text"]) for o in complete]
            passes.append({
                "condition": name, "items": len(outputs), "seconds": round(seconds, 2),
                "items_per_hour": round(len(outputs) / seconds * 3600), "gen_tokens": sum(o["gen_tokens"] for o in outputs),
                "prompt_tokens": sum(o["prompt_tokens"] for o in outputs),
                "mean_gen_tokens": round(statistics.mean(o["gen_tokens"] for o in outputs), 1),
                "truncated": sum(o["finish_reason"] == "length" for o in outputs),
                "complete_order_checks": len(complete), "key_order_mismatches": sum(order != expected for order in orders),
                "expected_order": list(expected)})
            print(json.dumps(passes[-1]), flush=True)
        agreement = {f"{name} at concurrency {concurrency}": compare(by_condition[name], *runs)
                     for name, runs in texts.items()}
        for name in ("C-AE", "C-EA"):
            subset = by_condition[name][:32]
            runs = [(await timed(client, base, subset, 1))[1] for _ in range(2)]
            agreement[f"{name} at concurrency 1"] = compare(subset, *runs)
        for label, result in agreement.items():
            print(label, json.dumps(result), flush=True)
        return passes, agreement


def compare(jobs, first, second):
    """Share of identical raw outputs and identical labels between two runs of the same prompts."""
    def labels(job, output):
        scored = evaluate("conflict", job["unit"], "json", output["text"], output["finish_reason"])
        return scored["label_strict"], scored["label_lenient"]

    pairs = list(zip(jobs, first, second))
    return {"prompts": len(pairs), "identical_text": sum(a["text"] == b["text"] for _, a, b in pairs),
            "identical_strict_label": sum(labels(j, a)[0] == labels(j, b)[0] for j, a, b in pairs),
            "identical_lenient_label": sum(labels(j, a)[1] == labels(j, b)[1] for j, a, b in pairs)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--items", type=int, default=128)
    parser.add_argument("--suffix", default="", help="appended to the output file name, e.g. -invariant-mode")
    args = parser.parse_args()
    config, config_hash = load_config(args.config)
    model = config["models"][args.model]
    root = storage(config)
    tokenizer = AutoTokenizer.from_pretrained(model["path"])
    items = sorted((item for item in read_items(root / "data" / "processed" / f"{config['dataset']}.jsonl")
                    if item["split"] == "dev"), key=lambda item: item["item_id"])[:args.items]
    bench = dict(config, context_types=["conflict"], conditions=["C-AE", "C-EA"])
    jobs = build_jobs(bench, tokenizer, items)
    by_condition = {name: [job for job in jobs if job["condition"].name == name] for name in ("C-AE", "C-EA")}
    assert [job["prompt"] for job in by_condition["C-AE"]] == [job["prompt"] for job in by_condition["C-EA"]]
    passes, agreement = asyncio.run(run(config["base_url"].rstrip("/"), by_condition, config["concurrency"]))
    identity = json.loads((root / "records" / f"server-{Path(model['path']).name}.json").read_text(encoding="utf-8"))
    report = {"model": args.model, "model_revision": model["revision"], "config_hash": config_hash,
              "items": len(items), "concurrency": config["concurrency"], "server": identity, "passes": passes, "repeat_agreement": agreement,
              "identical_prompts": True}
    out = root / "records" / f"benchmark-{args.model}{args.suffix}.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
