import hashlib

import pytest

from jof.run import OutputLock, check_data, check_server_mode, dataset_views, output_stem

SINGLE = {"name": "pilot", "dataset": "nq_swap", "context_types": ["conflict"], "conditions": ["B0"], "split": "dev"}
MULTI = {"name": "frozen", "split": "test", "concurrency": 64,
         "datasets": {"nq_swap": {"context_types": ["conflict", "original"], "conditions": ["C-AE", "C-EA"]},
                      "confiqa_qa": {"context_types": ["closed_book", "conflict"], "conditions": ["B0"]}}}


def test_single_dataset_configs_run_unchanged():
    assert dataset_views(SINGLE) == [SINGLE]
    assert dataset_views(SINGLE, "nq_swap") == [SINGLE]
    with pytest.raises(SystemExit):
        dataset_views(SINGLE, "confiqa_qa")
    assert output_stem(SINGLE, "pilot", "nq_swap", "qwen3-4b") == "pilot-qwen3-4b"


def test_multi_dataset_configs_run_each_dataset_with_its_own_plan():
    views = dataset_views(MULTI)
    assert [view["dataset"] for view in views] == ["nq_swap", "confiqa_qa"]
    assert views[0]["conditions"] == ["C-AE", "C-EA"] and views[0]["split"] == "test"
    assert views[1]["context_types"] == ["closed_book", "conflict"] and views[1]["concurrency"] == 64
    assert [view["dataset"] for view in dataset_views(MULTI, "confiqa_qa")] == ["confiqa_qa"]
    with pytest.raises(SystemExit):
        dataset_views(MULTI, "faitheval_counterfactual")
    assert output_stem(MULTI, "frozen", "confiqa_qa", "qwen3-4b") == "frozen-confiqa_qa-qwen3-4b"


def test_server_mode_must_match_the_launcher_identity():
    config = {"server_mode": {"batch_invariant": True, "compact_json": False}}
    check_server_mode(config, {"batch_invariant": True, "compact_json": False})
    with pytest.raises(SystemExit):
        check_server_mode(config, {"batch_invariant": False, "compact_json": False})
    with pytest.raises(SystemExit):
        check_server_mode(config, {"compact_json": False})
    check_server_mode({}, {"batch_invariant": False})


def test_processed_data_must_match_the_frozen_hash(tmp_path):
    path = tmp_path / "toy.jsonl"
    path.write_bytes(b'{"item_id": "a"}\n')
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = {"revision": "abc"}
    check_data({"dataset": "toy", "data": {"toy": {"processed_sha256": digest, "revision": "abc"}}}, path, manifest)
    check_data({"dataset": "toy"}, path, manifest)
    with pytest.raises(SystemExit):
        check_data({"dataset": "toy", "data": {"toy": {"processed_sha256": "0" * 64, "revision": "abc"}}}, path, manifest)
    with pytest.raises(SystemExit):
        check_data({"dataset": "toy", "data": {"toy": {"processed_sha256": digest, "revision": "def"}}}, path, manifest)


def test_output_lock_refuses_a_second_writer(tmp_path):
    out = tmp_path / "run-qwen3-4b.jsonl"
    with OutputLock(out):
        assert out.with_suffix(".lock").exists()
        with pytest.raises(SystemExit):
            with OutputLock(out):
                pass
    assert not out.with_suffix(".lock").exists()
