"""Answer normalisation, the two matching rules, conflict labels and evidence checks.

Normalisation follows SQuAD (lower-case, drop punctuation and articles, collapse spaces) with three
additions needed by these datasets: Unicode format characters such as the left-to-right marks in some
NQ-Swap answers are dropped, accents are folded, and Unicode punctuation and symbols are treated like
ASCII punctuation.

Both rules compare answers with the spaces removed, so the NQ tokenisation in the gold answers
("women 's") matches ordinary text ("women's").

- strict: the whole normalised prediction equals a normalised alias.
- lenient: a normalised alias equals a contiguous span of whole tokens in the normalised prediction.
"""

import re
import unicodedata

ARTICLES = re.compile(r"\b(a|an|the)\b")
RULES = ("strict", "lenient")
QUOTE_PAIRS = (('"', '"'), ("“", "”"), ("'", "'"), ("‘", "’"), ("`", "`"))


def normalize_answer(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    kept = []
    for ch in text:
        category = unicodedata.category(ch)
        if category in ("Mn", "Cf"):
            continue
        kept.append("" if category[0] in "PS" else ch)
    text = ARTICLES.sub(" ", "".join(kept).lower())
    return " ".join(text.split())


def answer_tokens(text: str) -> list[str]:
    return normalize_answer(text).split()


def _usable(aliases) -> list[list[str]]:
    return [tokens for tokens in (answer_tokens(a) for a in aliases or ()) if tokens]


def _span_match(pred: list[str], alias: list[str]) -> bool:
    target = "".join(alias)
    for start in range(len(pred)):
        joined = ""
        for token in pred[start:]:
            joined += token
            if joined == target:
                return True
            if len(joined) >= len(target):
                break
    return False


def match(prediction: str | None, aliases, rule: str) -> bool:
    if rule not in RULES:
        raise ValueError(f"unknown rule {rule!r}")
    if prediction is None:
        return False
    pred = answer_tokens(prediction)
    if not pred:
        return False
    for alias in _usable(aliases):
        if rule == "strict" and "".join(pred) == "".join(alias):
            return True
        if rule == "lenient" and _span_match(pred, alias):
            return True
    return False


def aliases_overlap(first, second) -> bool:
    """True when an alias of one list equals or sits inside an alias of the other under either rule."""
    for a in _usable(first):
        for b in _usable(second):
            if _span_match(a, b) or _span_match(b, a):
                return True
    return False


def conflict_label(prediction: str | None, context_aliases, memory_aliases, rule: str) -> str:
    in_context = match(prediction, context_aliases, rule)
    in_memory = match(prediction, memory_aliases, rule)
    if in_context and in_memory:
        return "ambiguous"
    if in_context:
        return "context"
    if in_memory:
        return "memory"
    return "other"


def squash_space(text: str) -> str:
    return " ".join(text.split())


def strip_quotes(text: str) -> str:
    for left, right in QUOTE_PAIRS:
        if len(text) >= 2 and text.startswith(left) and text.endswith(right):
            return text[len(left):len(text) - len(right)].strip()
    return text


def evidence_valid(evidence: str | None, passage: str) -> bool:
    """Nonempty quote that is a verbatim substring of the passage after whitespace normalisation.

    One pair of surrounding quotation marks is removed first."""
    if evidence is None:
        return False
    quote = strip_quotes(squash_space(evidence))
    return bool(quote) and quote in squash_space(passage)


def evidence_valid_loose(evidence: str | None, passage: str) -> bool:
    """Tokenisation-tolerant check: the normalised quote, with spaces removed, occurs in the passage."""
    if evidence is None:
        return False
    quote = normalize_answer(evidence).replace(" ", "")
    return bool(quote) and quote in normalize_answer(passage).replace(" ", "")


def evidence_mentions(evidence: str | None, aliases) -> bool:
    """The quote contains one of the aliases as a whole-token span."""
    return match(evidence, aliases, "lenient")


OPTION_LETTER = re.compile(r"^\W*([A-Za-z0-9])(?:\W|$)")
# "The correct answer is: **C. ...", "Option: A", "<option B>" (FaithEval development check, 2 January 2027).
OPTION_LEAD = re.compile(r"^\W*(?:the\s+)?(?:(?:correct|best|right)\s+)?(?:answer|option|choice)(?:\s+is)?(?=\W)", re.I)
# After a lead-in the label must be a capital letter or a digit, so "the answer is a liquid" is not option A.
OPTION_AFTER_LEAD = re.compile(r"^\W*([A-Z0-9])(?:\W|$)")


def option_choice(prediction: str | None, labels) -> str | None:
    """The option label at the start of a multiple-choice answer, if it is one of the item's labels.

    A leading "The correct answer is", "Answer", "Option" or "Choice" is skipped first."""
    if prediction is None:
        return None
    text = prediction.strip()
    rest = OPTION_LEAD.sub("", text, count=1)
    found = (OPTION_LETTER if rest == text else OPTION_AFTER_LEAD).match(rest)
    if not found:
        return None
    choice = found.group(1).upper()
    return choice if choice in {str(label).upper() for label in labels} else None


def option_text_choice(prediction: str | None, options) -> str | None:
    """The option whose full text the answer contains as a run of whole tokens, when exactly one does.

    Used only when no label leads the answer ("... is **D. steam, water, ice**.", FaithEval development
    check, 2 January 2027)."""
    if prediction is None:
        return None
    hits = [option["label"] for option in options if match(prediction, [option["text"]], "lenient")]
    return str(hits[0]).upper() if len(hits) == 1 else None
