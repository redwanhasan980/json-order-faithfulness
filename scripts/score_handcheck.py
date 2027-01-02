"""Agreement between reviewed labels and the two automatic matching rules.

    python scripts/score_handcheck.py results/pilot/handcheck_review.csv

The file is handcheck_sample.csv with the review_label column filled in. Conflict rows take context,
memory, ambiguous or other. Closed-book rows take memory (the answer gives the original answer) or other;
multiple-choice closed-book rows take the option label the output means. Any row can take parse_fail when no
answer can be read from the output. With a dataset column, agreement is also given per dataset.
PROPOSAL.md assumption A5 requires at least 95% agreement for the chosen rule.
"""

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

LABELS = {"context", "memory", "ambiguous", "other", "parse_fail"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("review", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    rows = list(csv.DictReader(args.review.open(encoding="utf-8")))
    reviewed = [row for row in rows if row["review_label"].strip()]
    bad = [row["sample"] for row in reviewed
           if row["review_label"].strip() not in LABELS and not re.fullmatch(r"[A-Z0-9]", row["review_label"].strip())]
    if bad:
        raise SystemExit(f"Unknown review labels in samples {bad}")
    result = {"reviewed": len(reviewed), "of": len(rows)}
    for rule in ("strict", "lenient"):
        agree = [row for row in reviewed if row[f"label_{rule}"] == row["review_label"].strip()]
        result[rule] = {"agreement_pct": round(100 * len(agree) / len(reviewed), 1), "agree": len(agree),
                        "disagreements": dict(Counter(f"{row[f'label_{rule}']} -> {row['review_label'].strip()}"
                                                      for row in reviewed if row not in agree))}
        by_type = {}
        for kind in ("conflict", "closed_book"):
            subset = [row for row in reviewed if row["context_type"] == kind]
            if subset:
                hits = sum(row[f"label_{rule}"] == row["review_label"].strip() for row in subset)
                by_type[kind] = f"{hits}/{len(subset)}"
        result[rule]["by_context_type"] = by_type
        if "dataset" in rows[0]:
            result[rule]["by_dataset"] = {
                name: f"{sum(r[f'label_{rule}'] == r['review_label'].strip() for r in reviewed if r['dataset'] == name)}/"
                      f"{sum(r['dataset'] == name for r in reviewed)}" for name in sorted({r["dataset"] for r in reviewed})}
    text = json.dumps(result, indent=2)
    print(text)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
