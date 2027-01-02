"""The frozen test configuration must name the committed split files, known conditions and its own models."""

import hashlib
import json

from jof import REPO
from jof.prompts import CONDITIONS
from jof.run import dataset_views, load_config

FROZEN, _ = load_config(REPO / "configs" / "frozen.json")


def test_frozen_split_files_match_the_committed_splits():
    for name, data in FROZEN["data"].items():
        text = (REPO / "data" / "splits" / f"{name}.json").read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(text).hexdigest() == data["split_file_sha256"], name
        assert json.loads(text)["revision"] == data["revision"], name


def test_frozen_config_is_complete():
    assert FROZEN["split"] == "test" and FROZEN["require_clean_code"]
    assert FROZEN["server_mode"]["batch_invariant"] is True and FROZEN["server_mode"]["compact_json"] is False
    assert set(FROZEN["data"]) == set(FROZEN["datasets"])
    for view in dataset_views(FROZEN):
        assert all(condition in CONDITIONS for condition in view["conditions"])
        assert {"B0", "C-AE", "C-EA"} <= set(view["conditions"]) and "closed_book" in view["context_types"]
    assert set(FROZEN["analysis"]["holm_family"]) <= set(FROZEN["models"])
    assert FROZEN["analysis"]["matching_rule"] == "lenient"
