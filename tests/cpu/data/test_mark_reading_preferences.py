#!/usr/bin/env python
"""Preference rows from sampled answers: a DPO pair chooses a right answer and rejects a wrong one, a row whose answers
all agree gives no pair, the draw is seeded, and a KTO row labels each answer by the hidden rule's route."""

import pytest

from halo.data.mark_reading.preferences import build_dpo_pairs, build_kto_rows


def _row(row_id, answer="Fig"):
    return {"id": row_id, "tier": "lookup", "answer": answer, "prompt": [{"role": "user", "content": row_id}]}


def _runs(answers_by_row):
    """One run per sample index: each maps a row id to a reply whose content boxes the given route."""
    samples = len(next(iter(answers_by_row.values())))
    return [
        {row_id: {"content": f"\\boxed{{{answers[index]}}}"} for row_id, answers in answers_by_row.items()}
        for index in range(samples)
    ]


def test_a_pair_chooses_a_right_answer_and_rejects_a_wrong_one():
    rows = [_row("mixed"), _row("all-right"), _row("all-wrong")]
    runs = _runs(
        {
            "mixed": ["Fig", "Plum", "Fig", "Lime"],
            "all-right": ["Fig", "Fig", "Fig", "Fig"],
            "all-wrong": ["Plum", "Lime", "Pear", "Plum"],
        }
    )
    pairs = build_dpo_pairs(rows, runs, seed=3)
    assert [pair["id"] for pair in pairs] == ["mixed"]
    (pair,) = pairs
    assert pair["chosen"] == [{"role": "assistant", "content": "\\boxed{Fig}"}]
    assert pair["rejected"][0]["content"] in ("\\boxed{Plum}", "\\boxed{Lime}")
    assert pair["prompt"] == rows[0]["prompt"]
    assert (pair["right_samples"], pair["samples"]) == (2, 4)


def test_the_rejected_answer_is_drawn_by_the_seed():
    rows = [_row(f"row-{index}") for index in range(40)]
    runs = _runs({row["id"]: ["Fig", "Plum", "Lime", "Pear"] for row in rows})
    rejected = [pair["rejected"][0]["content"] for pair in build_dpo_pairs(rows, runs, seed=3)]
    assert rejected == [pair["rejected"][0]["content"] for pair in build_dpo_pairs(rows, runs, seed=3)]
    assert len(set(rejected)) == 3


def test_a_kto_row_labels_each_answer_by_the_hidden_rules_route():
    rows = [_row("a", answer="Pear")]
    kto = build_kto_rows(rows, _runs({"a": ["Pear", "Fig", "no box"]}))
    assert [(row["id"], row["label"]) for row in kto] == [("a/0", True), ("a/1", False), ("a/2", False)]
    assert kto[0]["completion"] == [{"role": "assistant", "content": "\\boxed{Pear}"}]


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
