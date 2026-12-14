#!/usr/bin/env python
"""Overlap between training items and eval items: an item seen in training is found by its content in any marks
condition and in any name set, attempts shared with a training item are counted, rows without attempts are left out,
the training-rows writer refuses rows of every kind that overlap an eval file, and no eval seed but the refused
training seed repeats an item of any training draw."""

import pytest

from halo.data.mark_reading.items import (
    NAMES,
    SHOT_FIRST_RULE,
    SHOT_POOL_RULES,
    TRAINING_KINDS,
    TRAINING_SEED,
    as_drawn,
    build_rows,
    build_sft_rows,
    draw_items,
    prepare_training_rows,
    reject_training_seed,
    write_rows,
)
from halo.data.mark_reading.overlap import NEAR_DUPLICATE_ATTEMPTS, find_overlap, item_content
from halo.data.mark_reading.region_task import build_region_rows, draw_region_items

_DRAW = {"rules_per_tier": 3, "items_per_rule": 2, "attempts_per_item": 16}


def test_an_item_has_one_content_in_every_marks_condition_with_attempts():
    rows = build_rows(draw_items(1, **_DRAW), mode="direct")
    by_item = {}
    for row in rows:
        if row["marks"] != "none":
            by_item.setdefault(row["item_id"], set()).add(item_content(row))
    assert all(len(contents) == 1 for contents in by_item.values())
    sft = {row["item_id"]: item_content(row) for row in build_sft_rows(draw_items(1, **_DRAW), seed=1)}
    assert all(sft[item_id] == next(iter(contents)) for item_id, contents in by_item.items())


def test_the_same_items_overlap_fully_and_another_seed_does_not():
    training = build_sft_rows(draw_items(1, **_DRAW), seed=1)
    same = find_overlap(training, build_rows(draw_items(1, **_DRAW), mode="free"))
    assert (same.eval_items, same.exact, same.most_shared) == (18, 18, 16)
    other = find_overlap(training, build_rows(draw_items(2, **_DRAW), mode="direct"))
    assert other.eval_items == 18 and other.exact == 0
    assert other.most_shared < NEAR_DUPLICATE_ATTEMPTS


def test_shared_attempts_count_a_near_duplicate_with_a_different_new_order():
    training = build_sft_rows(draw_items(1, **_DRAW), seed=1)
    eval_row = dict(next(row for row in build_rows(draw_items(1, **_DRAW), mode="direct") if row["marks"] == "true"))
    eval_row["order"] = {**eval_row["order"], "weight_kg": eval_row["order"]["weight_kg"] % 20 + 1}
    eval_row["attempts"] = eval_row["attempts"][:10]
    overlap = find_overlap(training, [eval_row])
    assert (overlap.exact, overlap.most_shared) == (0, 10)


def test_rows_without_attempts_are_left_out():
    training = build_sft_rows(draw_items(1, **_DRAW), seed=1)
    control = [row for row in build_rows(draw_items(1, **_DRAW), mode="direct") if row["marks"] == "none"]
    assert find_overlap(training, control).eval_items == 0


@pytest.mark.parametrize("kind", TRAINING_KINDS)
def test_the_training_writer_refuses_overlap_and_a_missing_eval_file(tmp_path, kind):
    # Eval rows of the training items, written in the held-out job's names, as a leaked eval file would hold them.
    leaked = tmp_path / "leaked.jsonl"
    write_rows(leaked, build_rows(draw_items(TRAINING_SEED, **_DRAW), mode="direct", names=NAMES["tickets"]))
    output = tmp_path / f"{kind}.jsonl"
    with pytest.raises(ValueError, match="overlap"):
        prepare_training_rows(output, kind=kind, seed=TRAINING_SEED, exclude=[leaked], **_DRAW)
    assert not output.exists()
    with pytest.raises(ValueError, match="--exclude"):
        prepare_training_rows(output, kind=kind, seed=TRAINING_SEED, exclude=[], **_DRAW)
    clean = tmp_path / "clean.jsonl"
    write_rows(clean, build_rows(draw_items(1, **_DRAW), mode="direct", names=NAMES["tickets"]))
    summary = prepare_training_rows(output, kind=kind, seed=TRAINING_SEED, exclude=[clean], **_DRAW)
    assert "0 repeated" in summary and output.exists()


def test_items_compare_as_drawn_in_every_name_set_and_rows_of_no_name_set_are_refused():
    items = draw_items(1, **_DRAW)
    drawn = [as_drawn(row) for row in build_rows(items, mode="direct")]
    for names in NAMES:
        renamed = [as_drawn(row) for row in build_rows(items, mode="direct", names=NAMES[names])]
        assert renamed == drawn, names
        # Compared as written, renamed rows repeat none of the drawn items; compared as drawn, every one.
        written = find_overlap(build_rows(items, mode="direct"), build_rows(items, mode="direct", names=NAMES[names]))
        assert written.exact == (18 if names == "default" else 0)
        assert find_overlap(drawn, renamed).exact == 18
    region_rows = build_region_rows(draw_region_items(1, rules=2, attempts_per_item=4), mode="direct")
    with pytest.raises(ValueError, match="no name set holds"):
        as_drawn(region_rows[0])


# The training draws the recipes' commands make, all from the training seed: the SFT rows (item A's jobs write the
# same items), DPO's sampling rows, the RL rows, the environment's episodes and the worked examples.
_TRAINING_DRAWS = (
    {"first_rule": 0, "rules_per_tier": 16000, "attempts_per_item": 16},
    {"first_rule": 16000, "rules_per_tier": 6000, "attempts_per_item": 16},
    {"first_rule": 22000, "rules_per_tier": 3000, "attempts_per_item": 16},
    {"first_rule": 30000, "rules_per_tier": 1000, "attempts_per_item": 12},
    {"first_rule": SHOT_FIRST_RULE, "rules_per_tier": SHOT_POOL_RULES, "attempts_per_item": 16},
)


def _key(item):
    return item.rule.tier, tuple((attempt.order, attempt.route) for attempt in item.attempts), item.order


def test_no_eval_seed_from_0_to_20_repeats_a_training_item_and_the_training_seed_is_refused():
    training = {_key(item) for draw in _TRAINING_DRAWS for item in draw_items(TRAINING_SEED, items_per_rule=1, **draw)}
    assert len(training) == 3 * sum(draw["rules_per_tier"] for draw in _TRAINING_DRAWS)
    for seed in range(21):
        if seed == TRAINING_SEED:
            with pytest.raises(ValueError, match="draws the training items"):
                reject_training_seed(seed)
            continue
        reject_training_seed(seed)
        repeats = [
            item.item_id
            for item in draw_items(seed, rules_per_tier=200, items_per_rule=4, attempts_per_item=16)
            if _key(item) in training
        ]
        assert not repeats, (seed, repeats[:5])
    # The check finds a repeat where one exists: the training seed's own eval-shaped draw holds the SFT items.
    leaked = draw_items(TRAINING_SEED, rules_per_tier=200, items_per_rule=4, attempts_per_item=16)
    assert sum(_key(item) in training for item in leaked) == 600


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
