import re

from jof import REPO
from jof.prompts import (B0_ENDING, C_ENDING, CLOSED_BOOK_ENDING, CLOSED_BOOK_SYSTEM, CONDITIONS, J_AE_ENDING,
                         J_EA_ENDING, SYSTEM, T_AE_ENDING, T_EA_ENDING, closed_book_message, load_schema, mcq_ending,
                         schema_text, user_message)

DOC = (REPO / "prompts" / "PROMPTS.md").read_text(encoding="utf-8")
SECTION_2 = DOC.split("## 2. Conflict-QA prompts", 1)[1]


def blocks_after(heading: str) -> list[str]:
    part = SECTION_2.split(heading, 1)[1]
    part = re.split(r"\n### ", part, maxsplit=1)[0]
    return [block.strip("\n") for block in re.findall(r"```\n(.*?)```", part, re.S)]


def test_prompt_texts_match_the_prompt_file():
    general = blocks_after("General rules:")
    assert general[0] == SYSTEM
    assert general[1] == "Context: {context}\n\nQuestion: {question}"
    assert blocks_after("### B0")[0] == B0_ENDING
    assert blocks_after("### T-AE")[0] == T_AE_ENDING
    assert blocks_after("### T-EA")[0] == T_EA_ENDING
    assert blocks_after("### J-AE")[0] == J_AE_ENDING
    assert blocks_after("### J-EA")[0] == J_EA_ENDING
    assert blocks_after("### C-AE and C-EA")[0] == C_ENDING
    assert blocks_after("### Closed-book")[0] == "Question: {question}\n\n" + CLOSED_BOOK_ENDING
    assert f"System: `{CLOSED_BOOK_SYSTEM}`" in SECTION_2


def test_constrained_pair_shares_one_prompt():
    first = user_message("ctx", "q?", CONDITIONS["C-AE"])
    assert first == user_message("ctx", "q?", CONDITIONS["C-EA"])
    assert first == "Context: ctx\n\nQuestion: q?\n\n" + C_ENDING
    assert user_message("ctx", "q?", CONDITIONS["C-AE-ordered"]) == user_message("ctx", "q?", CONDITIONS["J-AE"])


def test_schema_order_is_preserved():
    assert list(load_schema("answer_first")["properties"]) == ["answer", "evidence"]
    assert list(load_schema("evidence_first")["properties"]) == ["evidence", "answer"]
    assert schema_text(load_schema("answer_first")) != schema_text(load_schema("evidence_first"))


def test_multiple_choice_prompts_and_schemas():
    options = [{"label": "1", "text": "x"}, {"label": "2", "text": "y"}, {"label": "3", "text": "z"}]
    assert load_schema("evidence_first", ["1", "2", "3"])["properties"]["answer"]["enum"] == ["1", "2", "3"]
    assert load_schema("evidence_first")["properties"]["answer"] == {"type": "string"}
    text = user_message("ctx", "q?", CONDITIONS["B0"], options)
    assert text == "Context: ctx\n\nQuestion: q?\nOptions:\n1. x\n2. y\n3. z\n\nAnswer with the letter of the correct option.\nAnswer:"
    assert "<option letter>" in mcq_ending(CONDITIONS["J-EA"])
    assert "the letter of the correct option" in mcq_ending(CONDITIONS["C-EA"])
    assert closed_book_message("q?") == "Question: q?\n\n" + CLOSED_BOOK_ENDING
