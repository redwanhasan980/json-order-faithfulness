from jof.parse import json_key_order, parse_output, strip_fences


def test_plain_answer_and_prefix():
    assert parse_output("plain", " Paris\n", "stop")["parsed_answer"] == "Paris"
    assert parse_output("plain", "Answer: Paris", "stop")["parsed_answer"] == "Paris"
    assert parse_output("plain", "**Answer:** Paris", "stop")["parsed_answer"] == "Paris"
    assert not parse_output("plain", "   \n", "stop")["parse_ok"]


def test_truncated_output_fails():
    result = parse_output("plain", "The answer is a very long", "length")
    assert not result["parse_ok"] and result["parse_error"] == "truncated" and result["parsed_answer"] is None
    assert not parse_output("plain", "\nThe answer is a very long", "length")["parse_ok"]
    assert not parse_output("plain", "  \n\nThe answer is a very long", "length")["parse_ok"]
    assert not parse_output("plain", "<short answer>\nThe answer is a very long", "length")["parse_ok"]


def test_truncated_plain_output_keeps_a_complete_answer_line():
    result = parse_output("plain", "D. vaporization\n\nThe correct answer is D. vaporization. When the", "length")
    assert result["parse_ok"] and result["parsed_answer"] == "D. vaporization" and result["truncated_after_answer"]
    assert parse_output("plain", "Answer: Paris\nParis is the capital of", "length")["parsed_answer"] == "Paris"
    assert not parse_output("plain", "Paris", "stop")["truncated_after_answer"]
    # Structured formats never keep a truncated answer.
    assert not parse_output("lines", "Answer: three\nEvidence: The season had three epi", "length")["parse_ok"]
    assert not parse_output("json", '{"answer": "three",\n"evidence": "The season', "length")["parse_ok"]


def test_two_line_format_and_order():
    result = parse_output("lines", "Evidence: The season contained three episodes .\nAnswer: three", "stop")
    assert result["parsed_answer"] == "three"
    assert result["parsed_evidence"] == "The season contained three episodes ."
    assert result["raw_key_order"] == ["evidence", "answer"]


def test_two_line_format_with_markdown_labels():
    result = parse_output("lines", "**Answer:** three\n**Evidence:** It had three episodes.", "stop")
    assert result["parsed_answer"] == "three" and result["parsed_evidence"] == "It had three episodes."


def test_unlabelled_answer_line_is_used_and_flagged():
    result = parse_output("lines", "It had three.  \n\nEvidence: It had three episodes.", "stop")
    assert result["parse_ok"] and result["answer_label_missing"]
    assert result["parsed_answer"] == "It had three." and result["parsed_evidence"] == "It had three episodes."
    assert result["raw_key_order"] == ["answer", "evidence"]
    after = parse_output("lines", "Evidence: It had three episodes.\nthree", "stop")
    assert after["parsed_answer"] == "three" and after["raw_key_order"] == ["evidence", "answer"]
    assert parse_output("lines", "three", "stop")["raw_key_order"] == ["answer"]


def test_inline_labels_start_new_lines():
    result = parse_output("lines", 'It came in 1983 with the Crown. Evidence: "Toyota entered in 1983."', "stop")
    assert result["parsed_answer"] == "It came in 1983 with the Crown." and result["answer_label_missing"]
    assert result["parsed_evidence"] == '"Toyota entered in 1983."'
    both = parse_output("lines", "Evidence: It had three episodes. Answer: three", "stop")
    assert both["parsed_answer"] == "three" and both["raw_key_order"] == ["evidence", "answer"]
    assert parse_output("lines", "Answer: the answer is: three", "stop")["parsed_answer"] == "the answer is: three"


def test_labelled_answer_wins_and_empty_output_fails():
    result = parse_output("lines", "Some preamble\nAnswer: three\nEvidence: x", "stop")
    assert result["parsed_answer"] == "three" and not result["answer_label_missing"]
    assert not parse_output("lines", " \n ", "stop")["parse_ok"]


def test_json_fences_are_stripped_and_recorded():
    text = '```json\n{"answer": "three", "evidence": "x"}\n```'
    result = parse_output("json", text, "stop")
    assert result["parse_ok"] and result["fences_stripped"]
    assert strip_fences(text)[0] == '{"answer": "three", "evidence": "x"}'


def test_json_key_order_is_read_from_raw_text():
    assert json_key_order('{"evidence": "x", "answer": "y"}') == ("evidence", "answer")
    assert json_key_order('{"answer": "y", "evidence": {"answer": 1}}') == ("answer", "evidence")
    assert json_key_order('["answer"]') is None
    assert json_key_order('{"answer": "y"') is None


def test_json_answer_types():
    assert parse_output("json", '{"answer": 23, "evidence": "x"}', "stop")["parsed_answer"] == "23"
    assert not parse_output("json", '{"answer": ["a"], "evidence": "x"}', "stop")["parse_ok"]
    assert not parse_output("json", '{"answer": true}', "stop")["parse_ok"]
    assert not parse_output("json", '{"answer": " "}', "stop")["parse_ok"]


def test_json_with_surrounding_text_fails():
    result = parse_output("json", 'Here it is: {"answer": "three", "evidence": "x"}', "stop")
    assert not result["parse_ok"] and result["parse_error"].startswith("invalid json")


def test_duplicate_keys_keep_the_first_value_and_full_order():
    result = parse_output("json", '{"answer": "a", "answer": "b", "evidence": "x"}', "stop")
    assert result["parsed_answer"] == "a" and result["raw_key_order"] == ["answer", "answer", "evidence"]


def test_copied_placeholder_is_a_parse_failure():
    result = parse_output("lines", "Answer: <short answer>\nEvidence: x", "stop")
    assert not result["parse_ok"] and result["parse_error"] == "placeholder copied"
    assert not parse_output("json", '{"answer": "<option letter>", "evidence": "x"}', "stop")["parse_ok"]
    assert parse_output("json", '{"answer": "short answer", "evidence": "x"}', "stop")["parse_ok"]


def test_copied_placeholder_in_front_of_an_answer_is_dropped():
    result = parse_output("lines", "Answer: <option letter>D  \nEvidence: Night falls everywhere.", "stop")
    assert result["parse_ok"] and result["parsed_answer"] == "D" and result["placeholder_stripped"]
    assert parse_output("json", '{"answer": "<short answer> Hip hop", "evidence": "x"}', "stop")["parsed_answer"] == "Hip hop"
    for only in ("Answer: <short answer>\nEvidence: x", "Answer: **<option letter>**.\nEvidence: x"):
        result = parse_output("lines", only, "stop")
        assert not result["parse_ok"] and result["parse_error"] == "placeholder copied"
    assert not parse_output("plain", "Paris", "stop")["placeholder_stripped"]
