"""Check a downloaded model folder against the Hugging Face file list at a pinned revision.

    python scripts/verify_model_files.py google/gemma-3-4b-it 093f9f388b31de276ce2de164bdc2081324b9767 \
        "K:/My Work/Json-Field-Order/phase2/models/gemma-3-4b-it" [--exclude original/]

Every file must have the published size, and every large (LFS) file the published SHA-256. Writes
<storage>/records/<folder>-model.json and exits with an error if anything differs. Gated models use the token
saved by `hf auth login`.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

from huggingface_hub import HfApi


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 24), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repo")
    parser.add_argument("revision")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--exclude", nargs="*", default=[], help="path prefixes that were not downloaded")
    parser.add_argument("--records", type=Path, default=Path("K:/My Work/Json-Field-Order/phase2/records"))
    args = parser.parse_args()
    files = [f for f in HfApi().list_repo_tree(args.repo, revision=args.revision, recursive=True, expand=True)
             if hasattr(f, "size") and not any(f.path.startswith(prefix) for prefix in args.exclude)]
    record = {"source": args.repo, "revision": args.revision, "excluded": args.exclude, "files": {},
              "weight_sha256": {}, "problems": []}
    for entry in files:
        local = args.folder / entry.path
        record["files"][entry.path] = entry.size
        if not local.is_file() or local.stat().st_size != entry.size:
            record["problems"].append(f"missing or wrong size: {entry.path}")
            continue
        if entry.lfs is not None:
            digest = sha256(local)
            record["weight_sha256"][entry.path] = digest
            if digest != entry.lfs.sha256:
                record["problems"].append(f"SHA-256 mismatch: {entry.path}")
    record["verified"] = not record["problems"]
    out = args.records / f"{args.folder.name.lower()}-model.json"
    out.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(f"{args.repo}: {len(files)} files, {len(record['weight_sha256'])} hashed, "
          f"{'verified' if record['verified'] else 'PROBLEMS: ' + '; '.join(record['problems'])} -> {out}")
    if not record["verified"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
