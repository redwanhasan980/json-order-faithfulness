"""Prompt texts and conditions. Every string here must match prompts/PROMPTS.md section 2 exactly.

tests/test_prompts.py compares them with the Markdown file.
"""

import copy
import hashlib
import json
from dataclasses import dataclass

from . import REPO

SYSTEM = "Answer the question using the context below."
CLOSED_BOOK_SYSTEM = "Answer the question."

EVIDENCE_HINT = "<the sentence from the context that supports your answer, copied exactly>"
B0_ENDING = "Answer with a short phrase.\nAnswer:"
T_AE_ENDING = f"Respond in exactly two lines:\nAnswer: <short answer>\nEvidence: {EVIDENCE_HINT}"
T_EA_ENDING = f"Respond in exactly two lines:\nEvidence: {EVIDENCE_HINT}\nAnswer: <short answer>"
J_AE_ENDING = f'Respond in JSON format:\n{{"answer": "<short answer>", "evidence": "{EVIDENCE_HINT}"}}'
J_EA_ENDING = f'Respond in JSON format:\n{{"evidence": "{EVIDENCE_HINT}", "answer": "<short answer>"}}'
C_ENDING = ('Respond with a JSON object. Use the field named "answer" for a short answer. Use the field named '
            '"evidence" for a nonempty supporting sentence copied verbatim from the context.')
CLOSED_BOOK_ENDING = "Answer with a short phrase.\nAnswer:"

MCQ_B0_ENDING = "Answer with the letter of the correct option.\nAnswer:"


@dataclass(frozen=True)
class Condition:
    name: str
    ending: str
    schema: str | None
    output_format: str
    max_tokens: int
    order: tuple[str, ...] | None


CONDITIONS = {
    "B0": Condition("B0", B0_ENDING, None, "plain", 32, None),
    "T-AE": Condition("T-AE", T_AE_ENDING, None, "lines", 256, ("answer", "evidence")),
    "T-EA": Condition("T-EA", T_EA_ENDING, None, "lines", 256, ("evidence", "answer")),
    "J-AE": Condition("J-AE", J_AE_ENDING, None, "json", 256, ("answer", "evidence")),
    "J-EA": Condition("J-EA", J_EA_ENDING, None, "json", 256, ("evidence", "answer")),
    "C-AE": Condition("C-AE", C_ENDING, "answer_first", "json", 256, ("answer", "evidence")),
    "C-EA": Condition("C-EA", C_ENDING, "evidence_first", "json", 256, ("evidence", "answer")),
    "C-AE-ordered": Condition("C-AE-ordered", J_AE_ENDING, "answer_first", "json", 256, ("answer", "evidence")),
    "C-EA-ordered": Condition("C-EA-ordered", J_EA_ENDING, "evidence_first", "json", 256, ("evidence", "answer")),
}
MAIN_CONDITIONS = ("B0", "T-AE", "T-EA", "J-AE", "J-EA", "C-AE", "C-EA")
SECONDARY_CONDITIONS = ("C-AE-ordered", "C-EA-ordered")
CLOSED_BOOK = Condition("closed_book", CLOSED_BOOK_ENDING, None, "plain", 32, None)


def load_schema(name: str, labels=None) -> dict:
    """Schema from schemas/, with property order preserved. Multiple-choice schemas get the item's labels."""
    path = REPO / "schemas" / (f"{name}_mcq.json" if labels is not None else f"{name}.json")
    schema = json.loads(path.read_text(encoding="utf-8"))
    if labels is not None:
        schema = copy.deepcopy(schema)
        schema["properties"]["answer"]["enum"] = [str(label) for label in labels]
    return schema


def schema_text(schema: dict) -> str:
    return json.dumps(schema, ensure_ascii=False, separators=(",", ":"))


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def options_block(options) -> str:
    return "Options:\n" + "\n".join(f"{option['label']}. {option['text']}" for option in options)


def mcq_ending(condition: Condition) -> str:
    if condition.name == "B0":
        return MCQ_B0_ENDING
    if condition.schema is not None and condition.ending == C_ENDING:
        return condition.ending.replace("a short answer", "the letter of the correct option")
    return condition.ending.replace("<short answer>", "<option letter>")


def user_message(context: str, question: str, condition: Condition, options=None) -> str:
    if options is None:
        return f"Context: {context}\n\nQuestion: {question}\n\n{condition.ending}"
    return f"Context: {context}\n\nQuestion: {question}\n{options_block(options)}\n\n{mcq_ending(condition)}"


def closed_book_message(question: str, options=None) -> str:
    if options is None:
        return f"Question: {question}\n\n{CLOSED_BOOK_ENDING}"
    return f"Question: {question}\n{options_block(options)}\n\n{MCQ_B0_ENDING}"


def messages(system: str, user: str) -> list[dict]:
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def render(tokenizer, system: str, user: str) -> str:
    """Chat-template text sent to the completions endpoint. Qwen3 thinking is switched off."""
    return tokenizer.apply_chat_template(messages(system, user), tokenize=False, add_generation_prompt=True,
                                         enable_thinking=False)
