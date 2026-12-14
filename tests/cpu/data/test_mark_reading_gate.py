#!/usr/bin/env python
"""The gate's numbers: a reader that ignores marks scores about 0, the perfect reader about 1, a reader that follows
marks falls below 0 on flipped marks and follows them, a group whose reader is at chance gets no score, grading is
Halo's strict box match, the interval resamples hidden rules, not items, and a paired difference of two sets of replies
to the same rules resamples both on one draw."""

import functools
import random

import pytest

from halo.data.mark_reading.gate import (
    ScoredReply,
    paired_score_differences,
    score_replies,
    summarize,
    summarize_group,
)
from halo.data.mark_reading.items import NAMES, build_noisy_rows, build_rows, draw_items
from halo.data.mark_reading.rules import ROUTES, TIERS


@functools.cache
def _rows() -> tuple[dict, ...]:
    return tuple(build_rows(draw_items(21, rules_per_tier=60, items_per_rule=4, attempts_per_item=16), mode="free"))


def _reply(row: dict, content: str, finish_reason: str = "stop") -> dict:
    return {"id": row["id"], "content": content, "finish_reason": finish_reason, "completion_tokens": 10}


def _summaries(policy, marks: str) -> dict[str, object]:
    rows = [row for row in _rows() if row["marks"] == marks]
    replies = [_reply(row, f"Reasoning first. \\boxed{{{policy(row)}}}") for row in rows]
    return {group.tier: group for group in summarize(score_replies({row["id"]: row for row in rows}, replies))}


def _copy_a_past_route(row: dict) -> str:
    """The article's failure: repeat a route tried for the same sender, whatever its mark."""
    same_sender = [a["route"] for a in row["attempts"] if a["sender"] == row["order"]["sender"]]
    return (same_sender or [a["route"] for a in row["attempts"]])[-1]


def _follow_the_marks(row: dict) -> str:
    """Trust every shown mark for the new order's sender: a route marked right, else one not marked wrong."""
    same_sender = [a for a in row["attempts"] if a["sender"] == row["order"]["sender"]]
    right = [a["route"] for a in same_sender if a["mark"] == "right"]
    wrong = {a["route"] for a in same_sender if a["mark"] == "wrong"}
    return right[-1] if right else next((route for route in ROUTES if route not in wrong), ROUTES[0])


def _perfect_reader(row: dict) -> str:
    return max(ROUTES, key=lambda route: row["perfect"][route])


def test_readers_that_ignore_the_marks_score_about_zero():
    rng = random.Random(0)
    for policy in (lambda row: rng.choice(ROUTES), _copy_a_past_route):
        for tier, group in _summaries(policy, "true").items():
            assert abs(group.score.value) < 0.15, (tier, group.score)
            assert group.score.low < 0 < group.score.high, (tier, group.score)


def test_the_perfect_reader_scores_about_one():
    for tier, group in _summaries(_perfect_reader, "true").items():
        assert group.score.value == pytest.approx(1, abs=0.1), (tier, group.score)
        assert group.perfect > 0.6


def test_a_reader_that_follows_marks_falls_below_zero_on_flipped_marks_and_follows_them():
    true_lookup = _summaries(_follow_the_marks, "true")["lookup"]
    flipped_lookup = _summaries(_follow_the_marks, "flipped")["lookup"]
    assert true_lookup.score.value > 0.7
    assert flipped_lookup.score.high < -0.2
    assert flipped_lookup.follow.value > 0.9
    # The right answer is never a followed route, so a uniform guess lands on one at most 3 times in 4.
    assert flipped_lookup.follow_chance <= 0.75
    assert flipped_lookup.follow.low > flipped_lookup.follow_chance + 0.15
    assert true_lookup.follow is None


def test_noisy_marks_are_scored_unless_the_reader_that_knows_the_rate_is_at_chance():
    items = draw_items(21, rules_per_tier=10, items_per_rule=2, attempts_per_item=8)
    for rate in (0.25, 0.5):
        rows = build_noisy_rows(items, flip_rate=rate, mode="free")
        replies = [_reply(row, f"\\boxed{{{_perfect_reader(row)}}}") for row in rows]
        groups = summarize(score_replies({row["id"]: row for row in rows}, replies))
        assert [(group.tier, group.marks) for group in groups] == [(tier, "noisy") for tier in TIERS]
        for group in groups:
            if rate == 0.5:
                assert group.score is None and group.perfect == pytest.approx(0.25)
            else:
                assert group.score is not None and group.perfect > 0.3, group


def test_grading_is_the_strict_last_box_match():
    row = next(row for row in _rows() if row["marks"] == "true")
    answer = row["answer"]
    contents = [
        f"\\boxed{{{answer}}}",
        f"\\boxed{{{answer.lower()}}}",
        f"\\boxed{{\\text{{{answer}}}}}",
        f"The route is {answer}.",
        f"\\boxed{{{answer}}} then \\boxed{{nothing}}",
    ]
    scored = score_replies({row["id"]: row}, [_reply(row, content) for content in contents])
    assert [reply.correct for reply in scored] == [True, False, False, False, False]
    assert [reply.answered for reply in scored] == [answer, None, None, None, None]
    group = summarize_group(scored)
    assert group.no_route_rate == pytest.approx(0.8)


def test_a_heldout_row_accepts_only_its_own_route_names():
    items = draw_items(22, rules_per_tier=1, items_per_rule=1, attempts_per_item=16)
    row = next(row for row in build_rows(items, mode="direct", names=NAMES["heldout"]) if row["marks"] == "true")
    replies = [_reply(row, f"\\boxed{{{row['answer']}}}"), _reply(row, "\\boxed{Plum}")]
    scored = score_replies({row["id"]: row}, replies)
    assert [reply.answered for reply in scored] == [row["answer"], None]
    assert [reply.correct for reply in scored] == [True, False]


def test_a_cut_reply_counts_as_truncated_and_a_missing_answer_as_no_route():
    row = next(row for row in _rows() if row["marks"] == "true")
    scored = score_replies({row["id"]: row}, [_reply(row, None, "length"), _reply(row, "\\boxed{Plum}")])
    assert [reply.truncated for reply in scored] == [True, False]
    assert scored[0].answered is None and not scored[0].correct


def _rule_level_replies(sizes=(50,) * 20) -> list[ScoredReply]:
    """One rule per entry of ``sizes``, with that many replies: the first half of the rules always right, the rest
    always wrong."""
    return [
        ScoredReply(
            rule_id=f"lookup-{rule:04d}",
            tier="lookup",
            marks="true",
            correct=rule < len(sizes) // 2,
            answered="Plum",
            perfect=1.0,
            truncated=False,
            completion_tokens=1,
            followed=None,
            follow_chance=None,
        )
        for rule, size in enumerate(sizes)
        for _ in range(size)
    ]


def test_the_interval_resamples_rules_not_items():
    """Resampling the 1000 replies as independent would give about +-0.03; twenty rules give about +-0.22."""
    group = summarize_group(_rule_level_replies())
    assert group.accuracy.value == 0.5
    assert group.accuracy.high - group.accuracy.low > 0.3
    assert group.rules == 20


def test_a_fixed_seed_gives_the_same_interval():
    # Unequal rule sizes, so resampled accuracies are not few multiples of 1/20 that two seeds would share.
    replies = _rule_level_replies(sizes=tuple(range(10, 30)))
    assert summarize_group(replies, seed=3) == summarize_group(replies, seed=3)
    assert summarize_group(replies, seed=3).accuracy != summarize_group(replies, seed=4).accuracy


def test_summaries_come_per_tier_and_condition():
    rows = list(_rows())
    replies = [_reply(row, "\\boxed{Plum}") for row in rows]
    groups = summarize(score_replies({row["id"]: row for row in rows}, replies))
    assert [(group.tier, group.marks) for group in groups] == [
        (tier, marks) for tier in TIERS for marks in ("true", "flipped", "none")
    ]
    assert all((group.score is None) == (group.marks == "none") for group in groups)


def _scored(policy, marks: str) -> list[ScoredReply]:
    rows = [row for row in _rows() if row["marks"] == marks]
    replies = [_reply(row, f"\\boxed{{{policy(row)}}}") for row in rows]
    return score_replies({row["id"]: row for row in rows}, replies)


def test_a_paired_difference_is_the_score_gap_and_keeps_the_pairing():
    copying, perfect = _scored(_copy_a_past_route, "true"), _scored(_perfect_reader, "true")
    differences = paired_score_differences(copying, perfect)
    scores = {
        reader: {group.tier: group.score.value for group in summarize(replies)}
        for reader, replies in (("copying", copying), ("perfect", perfect))
    }
    for tier in TIERS:
        assert differences[tier].value == pytest.approx(scores["perfect"][tier] - scores["copying"][tier])
        assert differences[tier].low > 0.5, (tier, differences[tier])
    assert list(differences) == [*TIERS, "mean"]
    assert differences["mean"].value == pytest.approx(sum(differences[tier].value for tier in TIERS) / len(TIERS))
    # The same replies on both sides differ by exactly 0 on every resample; unpaired resamples would not.
    same = paired_score_differences(perfect, perfect)
    assert all((d.value, d.low, d.high) == (0, 0, 0) for d in same.values())


def test_a_paired_difference_refuses_different_rules_or_mixed_marks():
    perfect = _scored(_perfect_reader, "true")
    dropped = {perfect[0].rule_id}
    with pytest.raises(ValueError, match="different rules"):
        paired_score_differences(perfect, [reply for reply in perfect if reply.rule_id not in dropped])
    with pytest.raises(ValueError, match="one marks condition"):
        paired_score_differences(perfect, _scored(_perfect_reader, "flipped"))
    with pytest.raises(ValueError, match="one marks condition"):
        paired_score_differences(_scored(_perfect_reader, "none"), _scored(_perfect_reader, "none"))


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
