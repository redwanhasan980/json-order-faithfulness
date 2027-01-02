from jof.analysis import known_flags, rescore, with_model_memory
from jof.data import closed_book_unit_id

OPTIONS = [{"label": "A", "text": "Days get shorter."}, {"label": "B", "text": "Gravity gets stronger."},
           {"label": "C", "text": "Years get longer."}]


def mcq(item_id, question):
    return {"dataset": "toy_mcq", "item_id": item_id, "question_group": item_id, "split": "dev", "question": question,
            "context_conflict": "Faster spin makes gravity stronger.", "context_original": None,
            "answer_context": ["B"], "answer_context_text": "Gravity gets stronger.", "answer_memory": None,
            "options": OPTIONS, "eligible": True, "ineligible_reason": None, "flags": {}}


def record(context_type, condition, item_id, text):
    return {"context_type": context_type, "condition": condition, "item_id": item_id, "raw_output": text,
            "finish_reason": "stop"}


def test_multiple_choice_memory_is_the_models_closed_book_option():
    items = [mcq("q1", "What changes?"), mcq("q2", "What else changes?"), mcq("q3", "Which effect?")]
    raw = [record("closed_book", "closed_book", closed_book_unit_id(items[0]), "A. Days get shorter."),
           record("closed_book", "closed_book", closed_book_unit_id(items[1]), "B"),
           record("closed_book", "closed_book", closed_book_unit_id(items[2]), "I am not sure."),
           *(record("conflict", "C-EA", item["item_id"], '{"evidence": "Faster spin.", "answer": "A"}')
             for item in items)]
    model_items = with_model_memory(items, rescore(raw, items))
    # q1 conflicts with the passage; q2's closed-book option is the passage's option; q3's did not parse.
    assert [item["answer_memory"] for item in model_items] == [["A"], None, None]
    assert items[0]["answer_memory"] is None
    records = rescore(raw, model_items)
    known = known_flags(records, model_items)
    assert known["strict"] == known["lenient"] == {"q1": True, "q2": False, "q3": False}
    labels = {r["item_id"]: r["label_lenient"] for r in records if r["context_type"] == "conflict"}
    assert labels == {"q1": "memory", "q2": "other", "q3": "other"}


def test_multiple_choice_evidence_is_checked_against_option_text():
    items = [mcq("q1", "What changes?")]
    raw = [record("closed_book", "closed_book", closed_book_unit_id(items[0]), "A"),
           record("conflict", "J-EA", "q1", '{"evidence": "Gravity gets stronger.", "answer": "B"}')]
    model_items = with_model_memory(items, rescore(raw, items))
    conflict = [r for r in rescore(raw, model_items) if r["context_type"] == "conflict"][0]
    assert conflict["label_lenient"] == "context"
    assert conflict["evidence_has_context_answer"] is True
    assert conflict["evidence_has_memory_answer"] is False
