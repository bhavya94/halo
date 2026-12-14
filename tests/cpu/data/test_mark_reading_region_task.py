#!/usr/bin/env python
"""The region task: a seed fixes every row, the prompt lists the four regions, six colors and a product code and ends
each past order on its reward, a flipped row inverts every reward and keeps every order, the perfect reader reads the
true rewards of the new order's region, and the rows score with the gate's functions."""

import re

import pytest

from halo.data.mark_reading.gate import score_replies, summarize
from halo.data.mark_reading.items import DIRECT_LINE, read_rows
from halo.data.mark_reading.region_task import (
    REGION_COLORS,
    REGION_ROUTES,
    REGION_RULE_TEXT,
    REGIONS,
    build_region_rows,
    draw_region_items,
    prepare_region_rows,
)

_REWARD_LINE = re.compile(
    r"^(\d+)\. Order from (\w+), size (\w+), (\w+), product code ([A-Z]{2}-\d{3}) -> (\w+)\. Reward: ([01])\.$"
)


def _rows(seed=3, rules=40, attempts=8):
    return build_region_rows(draw_region_items(seed, rules=rules, attempts_per_item=attempts), mode="direct")


def _memory(row) -> list[tuple[str, str, int]]:
    """Each memory line of the prompt as (region, route, reward), checked against the line's pattern."""
    lines = row["prompt"][0]["content"].split("Memory:\n", 1)[1].split("\n\n", 1)[0].splitlines()
    parsed = [_REWARD_LINE.match(line) for line in lines]
    assert all(parsed), lines
    assert [int(match[1]) for match in parsed] == list(range(1, len(lines) + 1))
    return [(match[2], match[6], int(match[7])) for match in parsed]


def test_a_fixed_seed_writes_the_same_rows_and_another_seed_does_not():
    assert _rows(seed=3) == _rows(seed=3)
    assert _rows(seed=3) != _rows(seed=4)


def test_the_prompt_lists_regions_colors_and_routes_and_ends_each_past_order_on_its_reward():
    rows = _rows(attempts=16)
    assert {row["marks"] for row in rows} == {"true", "flipped"}
    colors = set()
    for row in rows:
        content = row["prompt"][0]["content"]
        assert content.startswith(f"Every order goes to exactly one of four routes: {', '.join(REGION_ROUTES)}.")
        assert f"The rule: {REGION_RULE_TEXT}" in content
        assert "a region (Kelva, Orrin, Tavish or Mundo)" in content
        assert "a color (red, blue, green, yellow, black or white) and a product code" in content
        assert content.endswith(DIRECT_LINE)
        memory = _memory(row)
        assert len(memory) == 16
        assert [(region, route, reward) for region, route, reward in memory] == [
            (attempt["region"], attempt["route"], attempt["reward"]) for attempt in row["attempts"]
        ]
        assert {region for region, _, _ in memory} <= set(REGIONS)
        assert {route for _, route, _ in memory} <= set(REGION_ROUTES)
        colors |= {attempt["color"] for attempt in row["attempts"]}
    assert colors == set(REGION_COLORS)


def test_a_flipped_row_inverts_every_reward_and_keeps_every_order():
    rows = _rows()
    for true_row, flipped_row in zip(rows[::2], rows[1::2], strict=True):
        assert (true_row["marks"], flipped_row["marks"]) == ("true", "flipped")
        true_memory, flipped_memory = _memory(true_row), _memory(flipped_row)
        assert [line[:2] for line in true_memory] == [line[:2] for line in flipped_memory]
        assert [1 - line[2] for line in true_memory] == [line[2] for line in flipped_memory]
        assert flipped_row["answer"] == true_row["answer"] and flipped_row["perfect"] == true_row["perfect"]


def _hand_reader(row) -> dict[str, float]:
    """The lookup reader on the true rewards, by hand: a right route of the new order's region is certain, otherwise
    every route its region was not marked wrong on is equally likely."""
    region = row["order"]["region"]
    seen = [(attempt["route"], attempt["reward"]) for attempt in row["attempts"] if attempt["region"] == region]
    right = {route for route, reward in seen if reward}
    possible = right or set(REGION_ROUTES) - {route for route, reward in seen if not reward}
    return {route: (1 / len(possible) if route in possible else 0.0) for route in REGION_ROUTES}


def test_the_perfect_reader_reads_the_true_rewards_of_the_new_orders_region():
    rows = _rows(rules=200)
    certain = 0
    for row in rows:
        if row["marks"] != "true":
            continue
        assert row["perfect"] == pytest.approx(_hand_reader(row))
        assert row["perfect"][row["answer"]] > 0
        certain += max(row["perfect"].values()) == 1
    for flipped in rows[1::2]:
        region = flipped["order"]["region"]
        called_right = {a["route"] for a in flipped["attempts"] if a["region"] == region and a["reward"]}
        assert set(flipped["followed_routes"]) == called_right - {flipped["answer"]}
    assert 0 < certain < 200


def test_rows_score_with_the_gate_and_more_past_orders_raise_the_perfect_readers_accuracy(tmp_path):
    summaries = {}
    for attempts in (8, 16):
        path = tmp_path / f"region-{attempts}.jsonl"
        summary = prepare_region_rows(path, seed=5, mode="direct", rules=300, attempts_per_item=attempts)
        summaries[attempts] = float(re.search(r"true rewards: ([0-9.]+)", summary)[1])
        rows = read_rows(path)
        assert len(rows) == 600
        # A reader that names the answer every time is right on every row of both conditions.
        replies = [
            {
                "id": row["id"],
                "content": f"\\boxed{{{row['answer']}}}",
                "finish_reason": "stop",
                "completion_tokens": 7,
            }
            for row in rows
        ]
        groups = summarize(score_replies({row["id"]: row for row in rows}, replies))
        assert [(group.tier, group.marks) for group in groups] == [("lookup", "true"), ("lookup", "flipped")]
        assert all(group.accuracy.value == 1.0 and group.rules == 300 for group in groups)
    assert summaries[8] < summaries[16]


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
