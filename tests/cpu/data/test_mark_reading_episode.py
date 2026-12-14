#!/usr/bin/env python
"""Own-memory episodes: the memory holds the model's own answers marked by the hidden rule, a turn that named no
route is left out, each turn's row shows that memory and scores against the perfect reader reading it, a chat turn
gives back the last answer's true mark, and the summary splits the turns into blocks."""

import pytest

from halo.data.mark_reading.episode import (
    EPISODE_BLOCK,
    build_turn_row,
    draw_episodes,
    draw_route,
    episode_memory,
    feedback_turn,
    summarize_episodes,
)
from halo.data.mark_reading.gate import score_replies
from halo.data.mark_reading.items import NAMES
from halo.data.mark_reading.posterior import route_probabilities
from halo.data.mark_reading.rules import ROUTES

_EPISODES = draw_episodes(4, rules_per_tier=2, orders=12)


def test_the_memory_marks_each_answer_by_the_hidden_rule_and_skips_a_turn_without_one():
    episode = _EPISODES[0]
    answers = ["Plum", None, "Fig", "Pear"]
    memory = episode_memory(episode, answers)
    kept = [(attempt.order, route) for attempt, route in zip(episode.attempts, answers, strict=False) if route]
    assert [(attempt.order, attempt.route) for attempt in memory] == kept
    assert all(attempt.right == (episode.rule.route(attempt.order) == attempt.route) for attempt in memory)


@pytest.mark.parametrize("names", ["default", "tickets"])
def test_a_turn_row_shows_the_memory_as_own_answers_and_the_reader_reads_the_same_memory(names):
    episode = _EPISODES[-1]
    answers = [ROUTES[turn % len(ROUTES)] for turn in range(5)]
    row = build_turn_row(episode, answers, names=NAMES[names])
    content = row["prompt"][0]["content"]
    assert (row["id"], row["turn"]) == (f"{episode.item_id}/5", 5)
    assert "your own earlier answer" in content and "at random, without knowing the rule" not in content
    assert content.count(" -> ") == 5 and "6. " not in content
    order = episode.attempts[5].order
    perfect = route_probabilities(episode.rule.tier, episode_memory(episode, answers), order)
    assert row["perfect"] == {NAMES[names].route(route): p for route, p in perfect.items()}
    assert row["answer"] == NAMES[names].route(episode.rule.route(order))
    assert "none" in build_turn_row(episode, [], names=NAMES[names])["prompt"][0]["content"]
    assert draw_route(NAMES[names].route("Lime"), NAMES[names]) == "Lime" and draw_route(None, NAMES[names]) is None


@pytest.mark.parametrize("names", ["default", "tickets"])
def test_a_feedback_turn_marks_the_answer_by_the_hidden_rule_and_a_missing_route_wrong(names):
    episode = _EPISODES[0]
    wording = NAMES[names].wording
    truth = episode.rule.route(episode.attempts[0].order)
    other = next(route for route in ROUTES if route != truth)

    def mark(answered):
        return feedback_turn(episode, 0, answered, names=NAMES[names]).split("\n")[0]

    assert mark(truth) == wording.feedback.format(mark=wording.right)
    assert mark(other) == wording.feedback.format(mark=wording.wrong)
    assert mark(None) == wording.feedback.format(mark=wording.wrong)


def test_the_summary_splits_each_tier_into_blocks_of_turns():
    rows, replies = [], []
    for episode in _EPISODES:
        for turn in range(12):
            row = build_turn_row(episode, ["Plum"] * turn, names=NAMES["default"])
            rows.append(row)
            replies.append(
                {"id": row["id"], "content": "\\boxed{Plum}", "finish_reason": "stop", "completion_tokens": 4}
            )
    scored = score_replies({row["id"]: row for row in rows}, replies)
    summaries = summarize_episodes(scored, [row["turn"] for row in rows])
    assert [(tier, block) for tier, block, _ in summaries] == [
        (tier, block) for tier in ("lookup", "threshold", "exception") for block in range(12 // EPISODE_BLOCK)
    ]
    for tier, block, group in summaries:
        expected = [
            reply.correct
            for reply, row in zip(scored, rows, strict=True)
            if row["tier"] == tier and row["turn"] // EPISODE_BLOCK == block
        ]
        assert group.replies == EPISODE_BLOCK * 2 and group.accuracy.value == sum(expected) / len(expected)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
