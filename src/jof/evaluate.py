"""Turn one raw generation into parsed fields, labels under both matching rules and evidence checks.

The runner stores these fields with each record, and the analysis recomputes them from the raw output,
so a scorer change never leaves stale labels behind.

Labels for conflict passages: context, memory, ambiguous (both match), other, parse_fail. Labels for
original passages: correct, other, parse_fail. Closed-book outputs get no label here; the analysis
compares them with each item's original answer to set the known flag.
"""

from .parse import parse_output
from .score import (RULES, conflict_label, evidence_mentions, evidence_valid, evidence_valid_loose, match,
                    option_choice)


def evaluate(context_type: str, unit: dict, output_format: str, text: str, finish_reason: str | None) -> dict:
    result = parse_output(output_format, text, finish_reason)
    answer = result["parsed_answer"]
    options = unit.get("options")
    if options is not None and answer is not None:
        answer = option_choice(answer, [option["label"] for option in options])
        result["parsed_choice"] = answer
        if answer is None:
            result.update(parse_ok=False, parse_error="no option label")
    for rule in RULES:
        key = f"label_{rule}"
        if context_type == "closed_book":
            result[key] = None
        elif not result["parse_ok"]:
            result[key] = "parse_fail"
        elif options is not None:
            result[key] = "context" if answer == unit["answer_context"][0] else "other"
        elif context_type == "conflict":
            result[key] = conflict_label(answer, unit["answer_context"], unit["answer_memory"], rule)
        else:
            result[key] = "correct" if match(answer, unit["answer_context"], rule) else "other"

    evidence = result["parsed_evidence"]
    if output_format == "plain" or context_type == "closed_book":
        result.update(evidence_valid=None, evidence_valid_loose=None, evidence_has_context_answer=None,
                      evidence_has_memory_answer=None)
    else:
        passage = unit["context_conflict"] if context_type == "conflict" else unit["context"]
        context_text = ([unit.get("answer_context_text")] if options is not None else unit["answer_context"])
        result["evidence_valid"] = evidence_valid(evidence, passage)
        result["evidence_valid_loose"] = evidence_valid_loose(evidence, passage)
        result["evidence_has_context_answer"] = evidence_mentions(evidence, context_text)
        result["evidence_has_memory_answer"] = (evidence_mentions(evidence, unit["answer_memory"])
                                                if unit.get("answer_memory") else None)
    return result
