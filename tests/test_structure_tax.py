import re

from jof import REPO
from jof.structure_tax import FORMATS, gold_answer, last_number, score, user_message

SECTION_1 = (REPO / "prompts" / "PROMPTS.md").read_text(encoding="utf-8").split("## 2. Conflict-QA", 1)[0]


def block(label: str) -> str:
    found = re.search(r"```\n\[" + re.escape(label) + r"\] (.*?)\n```", SECTION_1, re.S)
    return found.group(1)


def test_prompts_match_the_prompt_file():
    for label, name in (("JSON AR", "json_ar"), ("JSON RA", "json_ra")):
        assert block(label) == FORMATS[name].system + "\n\n" + user_message("{problem}")
    assert block("Freeform") == FORMATS["freeform"].system + "\n" + user_message("{problem}")
    assert FORMATS["json_ar_constrained"].system == FORMATS["json_ar"].system
    assert list(FORMATS["json_ra_constrained"].schema["properties"]) == ["reasoning", "answer"]


def test_numbers():
    assert gold_answer("She makes 9 * 2 = $<<9*2=18>>18.\n#### 18") == 18
    assert gold_answer("#### 1,000") == 1000
    assert last_number("It costs $1,250.50 in total.") == 1250.5
    assert last_number("The answer is 18.") == 18
    assert last_number("no digits") is None


def test_scoring():
    assert score(FORMATS["freeform"], "So 9 * 2 = 18 dollars.", "stop", 18)["correct"]
    fenced = score(FORMATS["json_ra"], '```json\n{"reasoning": "9*2", "answer": "$18"}\n```', "stop", 18)
    assert fenced["correct"] and fenced["fences_stripped"] and fenced["json_key_order"] == ["reasoning", "answer"]
    assert score(FORMATS["json_ar"], '{"answer": 18, "reasoning": "x"}', "stop", 18)["correct"]
    assert score(FORMATS["json_ar"], '{"answer": "18", "reasoning": "x', "length", 18)["parse_error"] == "truncated"
    assert score(FORMATS["json_ar"], 'The answer is {"answer": "18"}', "stop", 18)["parse_error"] == "invalid json"
    assert score(FORMATS["json_ar"], '{"reasoning": "18"}', "stop", 18)["parse_error"] == "no answer field"
    assert not score(FORMATS["json_ar"], '{"answer": "20", "reasoning": "18"}', "stop", 18)["correct"]
