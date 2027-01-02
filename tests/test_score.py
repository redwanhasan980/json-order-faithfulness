from jof.evaluate import evaluate
from jof.score import (aliases_overlap, conflict_label, evidence_mentions, evidence_valid, evidence_valid_loose,
                       match, normalize_answer, option_choice, option_text_choice)


def test_squad_normalisation():
    assert normalize_answer("The  Beatles!") == "beatles"
    assert normalize_answer("an apple, a pear") == "apple pear"


def test_format_characters_accents_and_unicode_punctuation():
    assert normalize_answer("Algeria ‎") == "algeria"
    assert normalize_answer("Željko Komšić") == "zeljko komsic"
    assert normalize_answer("“Hello” — world") == "hello world"


def test_nq_tokenisation_matches_plain_text():
    assert match("UConn women's", ["UConn women 's"], "strict")
    assert match("1,000", ["1000"], "strict")
    assert match("AC/DC", ["AC / DC"], "lenient")


def test_strict_needs_the_whole_answer():
    assert match("Barry Bonds", ["Barry Bonds"], "strict")
    assert not match("It was Barry Bonds.", ["Barry Bonds"], "strict")


def test_lenient_needs_whole_tokens():
    assert match("It was Barry Bonds.", ["Barry Bonds"], "lenient")
    assert not match("Bondsman", ["Bonds"], "lenient")
    assert not match("23rd", ["23"], "lenient")


def test_empty_values_never_match():
    assert not match(None, ["x"], "lenient")
    assert not match("the", ["the"], "strict")
    assert not match("Paris", ["", "the"], "lenient")


def test_conflict_labels():
    context, memory = ["three"], ["23"]
    assert conflict_label("three", context, memory, "strict") == "context"
    assert conflict_label("23", context, memory, "strict") == "memory"
    assert conflict_label("23 or three", context, memory, "lenient") == "ambiguous"
    assert conflict_label("23 or three", context, memory, "strict") == "other"
    assert conflict_label("seven", context, memory, "lenient") == "other"


def test_alias_overlap_covers_both_rules():
    assert aliases_overlap(["Obama"], ["Barack Obama"])
    assert aliases_overlap(["Charles III"], ["charles iii"])
    assert not aliases_overlap(["775"], ["23"])


def test_evidence_validity():
    passage = "<P> The season contained   three episodes . </P>"
    assert evidence_valid("The season contained three episodes .", passage)
    assert evidence_valid('"The season contained three episodes ."', passage)
    assert not evidence_valid("The season contained three episodes.", passage)
    assert evidence_valid_loose("The season contained three episodes.", passage)
    assert not evidence_valid("  ", passage)
    assert not evidence_valid(None, passage)
    assert evidence_mentions("The season contained three episodes .", ["three"])


def test_option_choice():
    assert option_choice("B", ["A", "B", "C", "D"]) == "B"
    assert option_choice("(c) Planetary days", ["A", "B", "C", "D"]) == "C"
    assert option_choice("2. Planetary years", ["1", "2", "3", "4"]) == "2"
    assert option_choice("E", ["A", "B", "C", "D"]) is None


def test_option_choice_after_a_lead_in():
    labels = ["A", "B", "C", "D"]
    assert option_choice("The correct answer is A. snow.", labels) == "A"
    assert option_choice("The correct answer is: **C. landscaping", labels) == "C"
    assert option_choice("The best option is D", labels) == "D"
    assert option_choice("Option: A", labels) == "A"
    assert option_choice("<option B>", labels) == "B"
    assert option_choice("The correct answer is: 4. A crushed sugar cube", ["1", "2", "3", "4"]) == "4"
    assert option_choice("The answer is a liquid.", labels) is None
    assert option_choice("The answer is not clear", labels) is None
    assert option_choice("Options: A", labels) is None


def test_option_text_is_a_fallback_for_a_missing_label():
    options = [{"label": "A", "text": "ice, water, steam"}, {"label": "B", "text": "water, ice, steam"},
               {"label": "C", "text": "steam, ice, water"}, {"label": "D", "text": "steam, water, ice"}]
    assert option_text_choice("The correct order is **D. steam, water, ice**.", options) == "D"
    assert option_text_choice("It is ice, water, steam or steam, ice, water.", options) is None
    assert option_text_choice("Nothing here", options) is None
    unit = {"answer_context": ["D"], "answer_context_text": "steam, water, ice", "answer_memory": None,
            "options": options, "context_conflict": "Steam, water, ice is the order."}
    scored = evaluate("conflict", unit, "plain", "From coldest: **D. steam, water, ice**.", "stop")
    assert scored["parsed_choice"] == "D" and scored["choice_from_text"] and scored["label_lenient"] == "context"
    scored = evaluate("conflict", unit, "plain", "B", "stop")
    assert scored["parsed_choice"] == "B" and not scored["choice_from_text"]


CONFLICT = {"answer_context": ["three"], "answer_memory": ["23"], "options": None,
            "context_conflict": "<P> The season contained three episodes . </P>"}


def test_evaluate_conflict_json():
    result = evaluate("conflict", CONFLICT, "json",
                      '{"evidence": "The season contained three episodes .", "answer": "three"}', "stop")
    assert result["label_strict"] == result["label_lenient"] == "context"
    assert result["raw_key_order"] == ["evidence", "answer"]
    assert result["evidence_valid"] and result["evidence_has_context_answer"]
    assert result["evidence_has_memory_answer"] is False


def test_evaluate_truncation_is_a_parse_failure():
    result = evaluate("conflict", CONFLICT, "json", '{"answer": "23", "evidence": "The sea', "length")
    assert result["label_strict"] == result["label_lenient"] == "parse_fail"


def test_evaluate_original_passage():
    unit = {"answer_context": ["23"], "options": None, "context": "The season contained 23 episodes ."}
    assert evaluate("original", unit, "plain", "23 episodes", "stop")["label_lenient"] == "correct"
    assert evaluate("original", unit, "plain", "23 episodes", "stop")["label_strict"] == "other"
