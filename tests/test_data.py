import numpy as np

from jof.data import _item, _mark, apply_splits, assign_splits, closed_book_units, group_key, original_units
from jof.stats import cluster_bootstrap, equivalence, holm


def test_group_key_ignores_case_and_spacing():
    assert group_key("Who  wrote\tHamlet ") == group_key("who wrote hamlet")


def test_splits_are_deterministic_and_sized():
    keys = [f"q{i}" for i in range(1000)]
    first = assign_splits(keys)
    assert first == assign_splits(list(reversed(keys)))
    assert sum(split == "dev" for split in first.values()) == 200


def make(item_id, question, context="ctx", memory=("23",), conflict=("three",)):
    return _item("toy", item_id, question, f"{context} {conflict[0]}", f"{context} {memory[0]}", conflict, memory)


def test_question_variants_share_a_split_and_original_prompts_merge():
    same = [_item("toy", f"r{i}", "How many?", f"season {sub}", "season 23", (sub,), memory)
            for i, (sub, memory) in enumerate([("three", ("23",)), ("775", ("23 ‎",))])]
    items = [*same, make("c", "how  many?"), make("d", "Who?", context="other")]
    apply_splits(items)
    assert items[0]["split"] == items[1]["split"] == items[2]["split"]
    units = original_units(items)
    assert len(units) == 3
    assert units[0]["answer_context"] == ["23", "23 ‎"]
    assert units[0]["item_ids"] == ["r0", "r1"]
    assert len(closed_book_units(items)) == 3


def test_eligibility_marks_duplicates_and_overlaps():
    items = [make("a", "Q1"), make("b", "Q1"), make("c", "Q2", memory=("Barack Obama",), conflict=("Obama",))]
    _mark(items, ("question", "context_conflict", "context_original", "answer_context", "answer_memory"))
    assert items[0]["eligible"]
    assert items[1]["ineligible_reason"] == "duplicate of a"
    assert items[2]["ineligible_reason"] == "context and memory answers overlap"


def test_cluster_bootstrap_and_equivalence():
    groups = np.repeat(np.arange(200), 3)
    first = np.ones(600)
    second = np.zeros(600)
    result = cluster_bootstrap(groups, first, second, n_boot=500)
    assert result["estimate_pp"] == 100 and result["ci_low_pp"] == 100 and result["n_groups"] == 200
    same = cluster_bootstrap(groups, first, first, n_boot=500)
    assert equivalence(same["boot_pp"])["p_tost"] == 0.0


def test_stratified_bootstrap_keeps_each_datasets_share():
    # Dataset "a" always gains one point, dataset "b" never does; groups repeat across datasets on purpose.
    groups = np.tile(np.arange(100), 2)
    strata = np.repeat(["a", "b"], 100)
    first, second = np.r_[np.ones(100), np.zeros(100)], np.zeros(200)
    pooled = cluster_bootstrap(groups, first, second, n_boot=500, strata=strata)
    assert pooled["n_groups"] == 200 and pooled["estimate_pp"] == 50
    assert pooled["ci_low_pp"] == pooled["ci_high_pp"] == 50
    unstratified = cluster_bootstrap([f"{s}{g}" for s, g in zip(strata, groups)], first, second, n_boot=500)
    assert unstratified["ci_low_pp"] < 50 < unstratified["ci_high_pp"]


def test_holm():
    adjusted = holm({"a": 0.01, "b": 0.04, "c": 0.03})
    assert adjusted == {"a": 0.03, "c": 0.06, "b": 0.06}
