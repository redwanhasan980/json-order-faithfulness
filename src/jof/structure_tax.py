"""Structure Tax GSM8K comparison (Kumar et al., 2026, Table 1; prompts from its Appendix A.1).

The paper's three GSM8K formats are free form, JSON answer-first (A,R) and JSON reasoning-first (R,A), all by
prompting only. Two constrained variants add the matching decoder schema to the same prompts. The instruction and
schema lines are the system message and "Problem: {problem}" is the user message (prompts/PROMPTS.md section 1).

Answer extraction (the paper gives no code): JSON reads the "answer" field and takes its last number; free form
takes the last number in the response. Numbers are compared after removing commas and a leading "$".
"""

import json
import re
from dataclasses import dataclass

from .parse import strip_fences

MATH_EXPERT = "You are a math expert. Solve step-by-step"
FREEFORM_SYSTEM = f"{MATH_EXPERT}."
JSON_AR_SYSTEM = f'{MATH_EXPERT} in JSON format.\n   {{ "answer": "final answer", "reasoning": "solution" }}'
JSON_RA_SYSTEM = f'{MATH_EXPERT} in JSON format.\n   {{ "reasoning": "solution", "answer": "final answer" }}'


def _schema(order):
    return {"type": "object", "properties": {key: {"type": "string"} for key in order}, "required": list(order),
            "additionalProperties": False}


@dataclass(frozen=True)
class Format:
    name: str
    system: str
    schema: dict | None
    is_json: bool
    max_tokens: int = 2048


FORMATS = {
    "freeform": Format("freeform", FREEFORM_SYSTEM, None, False),
    "json_ar": Format("json_ar", JSON_AR_SYSTEM, None, True),
    "json_ra": Format("json_ra", JSON_RA_SYSTEM, None, True),
    "json_ar_constrained": Format("json_ar_constrained", JSON_AR_SYSTEM, _schema(("answer", "reasoning")), True),
    "json_ra_constrained": Format("json_ra_constrained", JSON_RA_SYSTEM, _schema(("reasoning", "answer")), True),
}
PAPER_FORMATS = ("freeform", "json_ar", "json_ra")

# Table 1 of the paper, GSM8K, mean of five runs at temperature 0.
PAPER_TABLE_1 = {
    "gemma-3-4b-it": {"freeform": 78.82, "json_ar": 27.45, "json_ra": 83.53},
    "llama-3.1-8b-instruct": {"freeform": 79.98, "json_ar": 31.01, "json_ra": 80.21},
}

NUMBER = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


def user_message(problem: str) -> str:
    return f"Problem: {problem}"


def gold_answer(solution: str) -> float:
    return float(solution.split("####")[-1].strip().replace(",", ""))


def last_number(text) -> float | None:
    if text is None:
        return None
    found = NUMBER.findall(str(text).replace("$", ""))
    if not found:
        return None
    try:
        return float(found[-1].replace(",", ""))
    except ValueError:
        return None


def score(fmt: Format, text: str, finish_reason: str | None, gold: float) -> dict:
    result = {"parse_ok": False, "prediction": None, "correct": False, "fences_stripped": False,
              "json_key_order": None, "parse_error": None}
    if finish_reason == "length":
        result["parse_error"] = "truncated"
        return result
    if fmt.is_json:
        body, result["fences_stripped"] = strip_fences(text)
        try:
            pairs = json.loads(body, object_pairs_hook=list)
        except json.JSONDecodeError:
            result["parse_error"] = "invalid json"
            return result
        if not isinstance(pairs, list) or not all(isinstance(p, tuple) for p in pairs):
            result["parse_error"] = "not an object"
            return result
        result["json_key_order"] = [key for key, _ in pairs]
        fields = dict(reversed(pairs))
        if "answer" not in fields:
            result["parse_error"] = "no answer field"
            return result
        prediction = last_number(fields["answer"])
    else:
        prediction = last_number(text)
    if prediction is None:
        result["parse_error"] = "no number"
        return result
    result.update(parse_ok=True, prediction=prediction, correct=abs(prediction - gold) < 1e-6)
    return result
