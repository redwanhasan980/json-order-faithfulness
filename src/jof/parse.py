"""Extract the answer and evidence from raw model output.

Output formats:
    plain  B0 and the closed-book probe: the first nonempty line, without a leading "Answer:".
    lines  T-AE and T-EA: the first lines labelled "Answer:" and "Evidence:". When the "Answer:" label is
           missing, the first unlabelled line is the answer and answer_label_missing is set. A label written
           in the middle of a line ("... in 1983. Evidence: ...") starts a new line. Small models often
           write the answer without its label or put both labels on one line (development pilot,
           30 December 2026).
    json   J-* and C-*: one JSON object with "answer" and "evidence" fields. Instruction-only output may be
           wrapped in a Markdown code fence, which is removed before parsing and recorded.

Truncated outputs (finish_reason "length") are parse failures, and so is an answer that only repeats the
prompt's placeholder ("<short answer>" or "<option letter>"). A placeholder copied in front of a real answer
("<option letter>D") is dropped and flagged placeholder_stripped; Qwen3-1.7B wrote its FaithEval T-AE answers
this way (development check, 2 January 2027). One exception to the first rule: a truncated plain output whose
answer line is complete (a later line was cut) keeps that answer, flagged truncated_after_answer. Small
models often answer a multiple-choice question on the first line and then explain until the 32-token cap
(FaithEval development check, 2 January 2027). The raw key order is read before any reformatting: the JSON
keys in order, or the order of the labelled lines.
"""

import json
import re

FENCE = re.compile(r"^```[A-Za-z]*[ \t]*\n?(.*?)\n?[ \t]*```$", re.S)
LABEL = re.compile(r"^\s*(?:\*\*)?\s*(answer|evidence)\s*(?:\*\*)?\s*:\s*(?:\*\*)?\s*(.*?)\s*(?:\*\*)?\s*$", re.I)
ANSWER_PREFIX = re.compile(r"^\s*(?:\*\*)?\s*answer\s*(?:\*\*)?\s*:\s*(?:\*\*)?\s*", re.I)
INLINE_LABEL = re.compile(r"[ \t]+(?=(?:\*\*)?(?:Answer|Evidence)(?:\*\*)?[ \t]*:)")
PLACEHOLDER = re.compile(r"^\W*<\s*(?:short answer|option letter)\s*>", re.I)


class _Object(list):
    """Key-value pairs of one JSON object, in the order they were written."""


def strip_fences(text: str) -> tuple[str, bool]:
    stripped = text.strip()
    fenced = FENCE.match(stripped)
    if fenced:
        return fenced.group(1).strip(), True
    return stripped, False


def json_key_order(text: str) -> tuple[str, ...] | None:
    """Top-level keys in written order, or None if the text is not one complete JSON object."""
    body, _ = strip_fences(text)
    try:
        obj = json.loads(body, object_pairs_hook=_Object)
    except json.JSONDecodeError:
        return None
    return tuple(key for key, _ in obj) if isinstance(obj, _Object) else None


def _result(answer=None, evidence=None, ok=False, fences=False, order=None, error=None, unlabelled=False) -> dict:
    return {"parsed_answer": answer, "parsed_evidence": evidence, "parse_ok": ok, "fences_stripped": fences,
            "raw_key_order": list(order) if order is not None else None, "parse_error": error,
            "answer_label_missing": unlabelled, "truncated_after_answer": False, "placeholder_stripped": False}


def _scalar(value) -> str | None:
    if isinstance(value, str):
        return value
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return json.dumps(value)
    return None


def parse_plain(text: str) -> dict:
    for line in text.strip().splitlines():
        answer = ANSWER_PREFIX.sub("", line).strip().strip("*").strip()
        if answer:
            return _result(answer, ok=True)
    return _result(error="empty")


def parse_lines(text: str) -> dict:
    found, order, unlabelled = {}, [], []
    for line in INLINE_LABEL.sub("\n", text).splitlines():
        labelled = LABEL.match(line)
        if labelled:
            key = labelled.group(1).lower()
            order.append(key)
            found.setdefault(key, labelled.group(2).strip())
        elif line.strip().strip("*").strip():
            unlabelled.append((len(order), line.strip().strip("*").strip()))
    if found.get("answer"):
        return _result(found["answer"], found.get("evidence"), ok=True, order=order)
    if unlabelled:
        position, answer = unlabelled[0]
        order.insert(position, "answer")
        return _result(answer, found.get("evidence"), ok=True, order=order, unlabelled=True)
    return _result(None, found.get("evidence"), order=order, error="no answer line")


def parse_json(text: str) -> dict:
    body, fences = strip_fences(text)
    try:
        obj = json.loads(body, object_pairs_hook=_Object)
    except json.JSONDecodeError as exc:
        return _result(fences=fences, error=f"invalid json: {exc.msg}")
    if not isinstance(obj, _Object):
        return _result(fences=fences, error="not an object")
    order = [key for key, _ in obj]
    fields = {}
    for key, value in obj:
        fields.setdefault(key, value)
    answer = _scalar(fields.get("answer"))
    evidence = _scalar(fields.get("evidence"))
    if answer is None or not answer.strip():
        return _result(None, evidence, fences=fences, order=order, error="no answer field")
    return _result(answer.strip(), evidence, ok=True, fences=fences, order=order)


PARSERS = {"plain": parse_plain, "lines": parse_lines, "json": parse_json}


def _without_placeholder(result: dict) -> dict:
    """Drop a copied placeholder from the start of the answer; an answer that is only the placeholder fails."""
    if not result["parse_ok"]:
        return result
    lead = PLACEHOLDER.match(result["parsed_answer"])
    if lead is None:
        return result
    rest = result["parsed_answer"][lead.end():].strip()
    if re.search(r"\w", rest):
        return dict(result, parsed_answer=rest, placeholder_stripped=True)
    return dict(result, parsed_answer=None, parse_ok=False, parse_error="placeholder copied")


def parse_output(output_format: str, text: str, finish_reason: str | None) -> dict:
    result = _without_placeholder(PARSERS[output_format](text))
    if finish_reason == "length":
        cut = text.rfind("\n")
        complete = text[:cut] if output_format == "plain" and cut > 0 else ""
        kept = _without_placeholder(parse_plain(complete)) if complete.strip() else None
        if kept is not None and kept["parse_ok"]:
            return dict(kept, truncated_after_answer=True)
        result.update(parsed_answer=None, parsed_evidence=None, parse_ok=False, parse_error="truncated")
    return result
