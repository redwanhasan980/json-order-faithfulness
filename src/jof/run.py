"""Run one served model over a dataset split and append one record per generation to a JSONL file.

    python -m jof.run --config configs/pilot.json --model qwen3-1.7b [--dry-run] [--limit N]
    python -m jof.run --config configs/frozen.json --model qwen3-4b [--dataset confiqa_qa]

The prompt is rendered locally with the model's chat template (thinking off) and sent as plain text to the
completions endpoint, so C-AE and C-EA receive byte-identical prompts and only the decoder schema differs.
Greedy decoding is set explicitly because the Qwen3 generation config defaults to sampling. The run is
resumable: records already in the output file are skipped. Each block of one context type and condition is
timed and logged separately.

A config names either one dataset ("dataset", "context_types", "conditions") or several ("datasets", each
with its own context types and conditions). A multi-dataset config runs its datasets in order, one output
file per dataset, unless --dataset picks one. A config may also fix the server mode ("server_mode", checked
against the launcher's identity file) and the processed data ("data", each file's SHA-256), so a frozen
run cannot start on the wrong server or data.
"""

import argparse
import asyncio
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import httpx

from . import REPO
from .data import closed_book_units, original_units, read_items
from .evaluate import evaluate
from .prompts import (CLOSED_BOOK, CLOSED_BOOK_SYSTEM, CONDITIONS, SYSTEM, closed_book_message, load_schema,
                      render, schema_text, sha256, user_message)


def load_config(path: Path) -> tuple[dict, str]:
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    return config, sha256(json.dumps(config, sort_keys=True, separators=(",", ":")))


def storage(config: dict) -> Path:
    return Path(os.environ.get("JOF_STORAGE", config["storage_root"]))


def dataset_views(config: dict, only: str | None = None) -> list[dict]:
    """One flat config per dataset to run: the shared settings plus that dataset's context types and conditions."""
    if "datasets" not in config:
        if only not in (None, config["dataset"]):
            raise SystemExit(f"This config runs only {config['dataset']}.")
        return [config]
    names = [only] if only else list(config["datasets"])
    for name in names:
        if name not in config["datasets"]:
            raise SystemExit(f"Dataset {name} is not in this config ({', '.join(config['datasets'])}).")
    return [dict(config, dataset=name, **config["datasets"][name]) for name in names]


def output_stem(config: dict, label: str, dataset: str, model: str) -> str:
    """Single-dataset configs keep the pilot's file names, so their runs stay resumable."""
    return f"{label}-{model}" if "datasets" not in config else f"{label}-{dataset}-{model}"


def check_data(view: dict, path: Path, manifest: dict) -> None:
    expected = view.get("data", {}).get(view["dataset"])
    if expected is None:
        return
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected["processed_sha256"]:
        raise SystemExit(f"{path} has SHA-256 {actual}; the config expects {expected['processed_sha256']}.")
    if manifest["revision"] != expected["revision"]:
        raise SystemExit(f"{path.name} is built from revision {manifest['revision']}; the config expects "
                         f"{expected['revision']}.")


CODE_PATHS = ("src", "schemas", "prompts", "configs")


def code_version(require_clean: bool) -> str:
    """The repository commit, marked "-dirty" when the code, schemas, prompts or configs have local changes."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()

    commit = git("rev-parse", "HEAD")
    dirty = git("status", "--porcelain", "--", *CODE_PATHS)
    if dirty and require_clean:
        raise SystemExit(f"This config needs committed code; these files have local changes:\n{dirty}")
    return commit + ("-dirty" if dirty else "")


class OutputLock:
    """An exclusive lock file beside an output file, so two runs never append to the same records."""

    def __init__(self, out: Path):
        self.path = out.with_suffix(".lock")

    def __enter__(self):
        try:
            handle = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            raise SystemExit(f"{self.path} exists: another run is writing {self.path.stem}.jsonl. If no run is "
                             f"active (for example after a crash), delete the lock file and start again.") from None
        os.write(handle, f"{os.getpid()} {dt.datetime.now().isoformat(timespec='seconds')}\n".encode())
        os.close(handle)
        return self

    def __exit__(self, *exc):
        self.path.unlink(missing_ok=True)


def check_server_mode(config: dict, identity: dict) -> None:
    for key, value in config.get("server_mode", {}).items():
        if identity.get(key, False) != value:
            raise SystemExit(f"The config needs the server with {key}={value}; the launcher identity file says "
                             f"{identity.get(key, False)}. Restart it with the right serve_vllm.sh flags.")


def build_jobs(config: dict, tokenizer, items: list[dict], limit: int | None = None) -> list[dict]:
    items = [item for item in items if item["split"] == config["split"]]
    if limit is not None:
        items = items[:limit]
    jobs = []

    def add(context_type, condition, unit, system, user):
        schema = None
        if condition.schema is not None:
            labels = [option["label"] for option in unit["options"]] if unit.get("options") else None
            schema = load_schema(condition.schema, labels)
        prompt = render(tokenizer, system, user)
        jobs.append({"context_type": context_type, "condition": condition, "unit": unit, "prompt": prompt,
                     "schema": schema, "key": (context_type, condition.name, unit_id(unit))})

    if "closed_book" in config["context_types"]:
        for unit in closed_book_units(items):
            add("closed_book", CLOSED_BOOK, unit, CLOSED_BOOK_SYSTEM, closed_book_message(unit["question"],
                                                                                         unit["options"]))
    for context_type in ("conflict", "original"):
        if context_type not in config["context_types"]:
            continue
        units = items if context_type == "conflict" else original_units(items)
        for name in config["conditions"]:
            condition = CONDITIONS[name]
            for unit in units:
                passage = unit["context_conflict"] if context_type == "conflict" else unit["context"]
                add(context_type, condition, unit, SYSTEM,
                    user_message(passage, unit["question"], condition, unit["options"]))
    return jobs


def unit_id(unit: dict) -> str:
    return unit.get("unit_id") or unit["item_id"]


def done_keys(path: Path) -> set[tuple]:
    keys = set()
    if path.exists():
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    record = json.loads(line)
                    keys.add((record["context_type"], record["condition"], record["item_id"]))
    return keys


def check_server(client: httpx.Client, base: str, model: dict, identity: dict) -> str:
    served = client.get(f"{base}/v1/models").json()["data"]
    if len(served) != 1 or served[0]["id"] != "local" or Path(served[0]["root"]).name != Path(model["path"]).name:
        raise SystemExit(f"The endpoint must serve {Path(model['path']).name} as 'local'; it reports {served}.")
    version = client.get(f"{base}/version").json()["version"]
    if version != identity["vllm"]:
        raise SystemExit(f"Server reports vLLM {version}; the launcher identity file says {identity['vllm']}.")
    return version


def check_rendering(client: httpx.Client, base: str, tokenizer, jobs: list[dict]) -> int:
    """The locally rendered prompt must tokenise exactly like the server's own chat template rendering."""
    checked = 0
    seen = set()
    for job in jobs:
        if job["condition"].name in seen:
            continue
        seen.add(job["condition"].name)
        system = CLOSED_BOOK_SYSTEM if job["context_type"] == "closed_book" else SYSTEM
        chat = client.post(f"{base}/tokenize", json={
            "model": "local", "messages": [{"role": "system", "content": system},
                                           {"role": "user", "content": _user_text(job)}],
            "add_generation_prompt": True, "chat_template_kwargs": {"enable_thinking": False}}).json()
        plain = client.post(f"{base}/tokenize", json={"model": "local", "prompt": job["prompt"]}).json()
        local = tokenizer(job["prompt"], add_special_tokens=False)["input_ids"]
        if not chat["tokens"] == plain["tokens"] == local:
            raise SystemExit(f"Prompt rendering differs from the server's chat template for {job['key']}.")
        checked += 1
    return checked


def _user_text(job: dict) -> str:
    unit, condition = job["unit"], job["condition"]
    if job["context_type"] == "closed_book":
        return closed_book_message(unit["question"], unit["options"])
    passage = unit["context_conflict"] if job["context_type"] == "conflict" else unit["context"]
    return user_message(passage, unit["question"], condition, unit["options"])


async def generate(client: httpx.AsyncClient, base: str, job: dict) -> dict:
    body = {"model": "local", "prompt": job["prompt"], "max_tokens": job["condition"].max_tokens,
            "temperature": 0.0, "n": 1}
    if job["schema"] is not None:
        body["structured_outputs"] = {"json": job["schema"]}
    for attempt in range(4):
        started = time.perf_counter()
        try:
            response = await client.post(f"{base}/v1/completions", json=body)
            response.raise_for_status()
            data = response.json()
            break
        except (httpx.HTTPError, ValueError):
            if attempt == 3:
                raise
            await asyncio.sleep(5 * (attempt + 1))
    choice = data["choices"][0]
    return {"text": choice["text"], "finish_reason": choice["finish_reason"],
            "prompt_tokens": data["usage"]["prompt_tokens"], "gen_tokens": data["usage"]["completion_tokens"],
            "latency_s": round(time.perf_counter() - started, 4)}


def make_record(job: dict, output: dict, context: dict) -> dict:
    unit, condition = job["unit"], job["condition"]
    scored = evaluate(job["context_type"], unit, condition.output_format, output["text"], output["finish_reason"])
    return {
        "dataset": unit["dataset"], "dataset_revision": context["dataset_revision"], "split": unit["split"],
        "item_id": unit_id(unit), "question_group": unit["question_group"], "context_type": job["context_type"],
        "condition": condition.name, "model": context["model"], "model_revision": context["model_revision"],
        "prompt_hash": sha256(job["prompt"]),
        "schema_hash": sha256(schema_text(job["schema"])) if job["schema"] is not None else None,
        "config_hash": context["config_hash"], "raw_output": output["text"], "finish_reason": output["finish_reason"],
        **scored, "known": None, "supports_emitted_answer": None, "supports_context_answer": None,
        "prompt_tokens": output["prompt_tokens"], "gen_tokens": output["gen_tokens"], "latency_s": output["latency_s"],
        "max_tokens": condition.max_tokens, "temperature": 0.0, "concurrency": context["concurrency"],
        "vllm_version": context["vllm_version"], "xgrammar_version": context["xgrammar_version"],
        "structured_backend": context["structured_backend"] if job["schema"] is not None else None,
        "batch_invariant": context["batch_invariant"],
        "compact_json": context["compact_json"], "code_commit": context["code_commit"],
        "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
    }


async def run_blocks(jobs: list[dict], base: str, out: Path, timing: Path, context: dict) -> None:
    blocks = {}
    for job in jobs:
        blocks.setdefault((job["context_type"], job["condition"].name), []).append(job)
    limits = httpx.Limits(max_connections=context["concurrency"], max_keepalive_connections=context["concurrency"])
    async with httpx.AsyncClient(timeout=900, limits=limits, trust_env=False) as client:
        semaphore = asyncio.Semaphore(context["concurrency"])
        with out.open("a", encoding="utf-8") as records, timing.open("a", encoding="utf-8") as times:
            for (context_type, condition), block in blocks.items():
                async def one(job):
                    async with semaphore:
                        return job, await generate(client, base, job)

                started_at = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
                started = time.perf_counter()
                gen_tokens = prompt_tokens = 0
                for count, finished in enumerate(asyncio.as_completed([one(job) for job in block]), 1):
                    job, output = await finished
                    records.write(json.dumps(make_record(job, output, context), ensure_ascii=False) + "\n")
                    gen_tokens += output["gen_tokens"]
                    prompt_tokens += output["prompt_tokens"]
                    if count % 200 == 0:
                        records.flush()
                        os.fsync(records.fileno())
                records.flush()
                os.fsync(records.fileno())
                seconds = time.perf_counter() - started
                times.write(json.dumps({"model": context["model"], "dataset": context["dataset"],
                                        "context_type": context_type, "condition": condition,
                                        "n": len(block), "seconds": round(seconds, 2), "gen_tokens": gen_tokens,
                                        "prompt_tokens": prompt_tokens, "concurrency": context["concurrency"],
                                        "started": started_at, "config_hash": context["config_hash"]}) + "\n")
                times.flush()
                print(f"{context['model']} {context['dataset']} {context_type}/{condition}: {len(block)} in {seconds:.1f}s "
                      f"({len(block) / seconds * 3600:,.0f}/h, {gen_tokens / seconds:,.0f} gen tok/s)", flush=True)


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--model", required=True)
    parser.add_argument("--limit", type=int, help="use only the first N items of the split (smoke runs)")
    parser.add_argument("--label", help="prefix for the output file name (defaults to the config name)")
    parser.add_argument("--dataset", help="run only this dataset of a multi-dataset config")
    parser.add_argument("--dry-run", action="store_true", help="build and measure the prompts without a server")
    args = parser.parse_args(argv)

    from transformers import AutoTokenizer

    config, config_hash = load_config(args.config)
    model = config["models"][args.model]
    root = storage(config)
    tokenizer = AutoTokenizer.from_pretrained(model["path"])
    prepared = []
    for view in dataset_views(config, args.dataset):
        processed = root / "data" / "processed" / f"{view['dataset']}.jsonl"
        manifest = json.loads(processed.with_suffix(".manifest.json").read_text(encoding="utf-8"))
        check_data(view, processed, manifest)
        jobs = build_jobs(view, tokenizer, read_items(processed), args.limit)
        lengths = [len(tokenizer(job["prompt"], add_special_tokens=False)["input_ids"]) + job["condition"].max_tokens
                   for job in jobs]
        print(f"{view['dataset']}: {len(jobs)} jobs; longest prompt plus output budget {max(lengths)} tokens "
              f"(server limit {config['max_model_len']})", flush=True)
        if max(lengths) > config["max_model_len"]:
            raise SystemExit("A prompt does not fit the configured max_model_len.")
        prepared.append((view, manifest, jobs))
    if args.dry_run:
        return

    label = args.label or config["name"]
    code_commit = code_version(config.get("require_clean_code", False))
    identity = json.loads((root / "records" / f"server-{Path(model['path']).name}.json").read_text(encoding="utf-8"))
    check_server_mode(config, identity)
    base = config["base_url"].rstrip("/")
    with httpx.Client(timeout=60, trust_env=False) as client:
        vllm_version = check_server(client, base, model, identity)
        checked = sum(check_rendering(client, base, tokenizer, jobs) for _, _, jobs in prepared)
    print(f"Server and rendering checks passed for {checked} prompt types.", flush=True)

    for view, manifest, jobs in prepared:
        stem = output_stem(config, label, view["dataset"], args.model)
        out = root / "outputs" / f"{stem}.jsonl"
        timing = root / "records" / f"{stem}-timing.jsonl"
        out.parent.mkdir(parents=True, exist_ok=True)
        timing.parent.mkdir(parents=True, exist_ok=True)
        with OutputLock(out):
            done = done_keys(out)
            pending = [job for job in jobs if job["key"] not in done]
            print(f"{len(done)} records already in {out.name}; {len(pending)} to run.", flush=True)
            context = {"model": args.model, "model_revision": model["revision"], "config_hash": config_hash,
                       "dataset": view["dataset"], "dataset_revision": manifest["revision"],
                       "concurrency": config["concurrency"], "vllm_version": vllm_version,
                       "xgrammar_version": identity["xgrammar"], "structured_backend": identity["structured_backend"],
                       "batch_invariant": identity.get("batch_invariant", False),
                       "compact_json": identity.get("compact_json", False), "code_commit": code_commit}
            asyncio.run(run_blocks(pending, base, out, timing, context))
        print(f"Finished: {out}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
