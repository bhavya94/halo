"""The gate's numbers for a model's replies to mark-reading rows: accuracy through Halo's ``accuracy`` reward, the score
against the perfect reader, the rate of answers that follow a flipped mark, and intervals from resampling rules."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np

from halo.data.mark_reading.items import MARKS
from halo.data.mark_reading.rules import ROUTES, TIERS
from halo.inference.response import FINISH_REASON_LENGTH
from halo.rewards.graders.verifiable import accuracy_reward

CHANCE = 1 / len(ROUTES)
BOOTSTRAP_RESAMPLES = 2000
INTERVAL_LEVEL = 0.95


@dataclass(frozen=True)
class ScoredReply:
    """One reply. ``answered`` is the route its last box names, ``None`` when it names none. ``followed`` is set on
    flipped rows that have followed routes only: whether the answer is one of them."""

    rule_id: str
    tier: str
    marks: str
    correct: bool
    answered: str | None
    perfect: float
    truncated: bool
    completion_tokens: int
    followed: bool | None
    follow_chance: float | None


@dataclass(frozen=True)
class Estimate:
    value: float
    low: float
    high: float


@dataclass(frozen=True)
class GroupSummary:
    """One tier in one marks condition. ``score`` is ``None`` where the perfect reader is at chance: without marks, and
    with marks flipped at a rate of one half; ``follow`` is ``None`` outside the flipped condition."""

    tier: str
    marks: str
    replies: int
    rules: int
    accuracy: Estimate
    perfect: float
    score: Estimate | None
    no_route_rate: float
    truncated_rate: float
    mean_completion_tokens: float
    follow: Estimate | None
    follow_chance: float | None
    follow_replies: int


def answered_route(content: str, routes: Sequence[str]) -> str | None:
    """The route of ``routes`` that Halo's ``accuracy`` reward accepts for ``content``, ``None`` when it names none."""
    return next((route for route in routes if accuracy_reward([content], [route])[0]), None)


def score_replies(rows_by_id: Mapping[str, dict], replies: Sequence[dict]) -> list[ScoredReply]:
    """Grades each reply's ``content`` (the answer, never the reasoning) with ``accuracy_reward`` against the row's
    answer; ``answered`` is the route of the row's own list that the same reward accepts, if any."""
    rows = [rows_by_id[reply["id"]] for reply in replies]
    contents = [reply["content"] or "" for reply in replies]
    rewards = accuracy_reward(contents, [row["answer"] for row in rows])
    scored = []
    for row, reply, content, reward in zip(rows, replies, contents, rewards, strict=True):
        answered = answered_route(content, row["routes"])
        followed_routes = row["followed_routes"]
        scored.append(
            ScoredReply(
                rule_id=row["rule_id"],
                tier=row["tier"],
                marks=row["marks"],
                correct=bool(reward),
                answered=answered,
                perfect=max(row["perfect"].values()),
                truncated=reply["finish_reason"] == FINISH_REASON_LENGTH,
                completion_tokens=reply["completion_tokens"],
                followed=answered in followed_routes if followed_routes else None,
                follow_chance=len(followed_routes) / len(ROUTES) if followed_routes else None,
            )
        )
    return scored


def _ratio(numerator: np.ndarray, denominator: np.ndarray, counts: np.ndarray) -> np.ndarray:
    """``numerator / denominator`` summed per rule, for every resample's rule counts (one row per resample)."""
    return (counts @ numerator) / (counts @ denominator)


def _rule_score(per_rule: np.ndarray, counts: np.ndarray) -> np.ndarray:
    """The score for each resample's rule counts, from per-rule rows of replies, correct answers and perfect accuracy."""
    replies, correct, perfect = per_rule
    return (_ratio(correct, replies, counts) - CHANCE) / (_ratio(perfect, replies, counts) - CHANCE)


def _from_resamples(value: float, values: np.ndarray) -> Estimate:
    tail = (1 - INTERVAL_LEVEL) / 2 * 100
    low, high = np.nanpercentile(values, [tail, 100 - tail])
    return Estimate(value, float(low), float(high))


def _estimate(statistic, point_counts: np.ndarray, resample_counts: np.ndarray) -> Estimate:
    # A resample can draw no rule that has followed routes; its ratio is NaN and carries no information.
    with np.errstate(invalid="ignore", divide="ignore"):
        values = statistic(resample_counts)
    return _from_resamples(float(statistic(point_counts[None, :])[0]), values)


def summarize_group(scored: Sequence[ScoredReply], *, seed: int = 0) -> GroupSummary:
    """The hidden rule is the resampled unit: every resample draws the group's rules with replacement and keeps all
    replies of each drawn rule (every item and every seed), because items of one rule are not independent."""
    rule_ids = sorted({reply.rule_id for reply in scored})
    index = {rule_id: position for position, rule_id in enumerate(rule_ids)}
    per_rule = np.zeros((6, len(rule_ids)))
    for reply in scored:
        column = index[reply.rule_id]
        per_rule[:, column] += (
            1,
            reply.correct,
            reply.perfect,
            reply.followed is not None,
            bool(reply.followed),
            reply.follow_chance or 0.0,
        )
    replies, correct, perfect, follow_den, follow_num, follow_chance = per_rule
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(rule_ids), size=(BOOTSTRAP_RESAMPLES, len(rule_ids)))
    resample_counts = np.stack([np.bincount(row, minlength=len(rule_ids)) for row in draws]).astype(float)
    point_counts = np.ones(len(rule_ids))

    def accuracy(counts):
        return _ratio(correct, replies, counts)

    def score(counts):
        return (accuracy(counts) - CHANCE) / (_ratio(perfect, replies, counts) - CHANCE)

    first = scored[0]
    # A reader at chance leaves the score's denominator at zero.
    with_marks = first.marks != "none" and perfect.sum() > CHANCE * replies.sum() + 1e-9
    flipped = first.marks == "flipped" and follow_den.sum() > 0
    follow = _estimate(lambda c: _ratio(follow_num, follow_den, c), point_counts, resample_counts) if flipped else None
    return GroupSummary(
        tier=first.tier,
        marks=first.marks,
        replies=len(scored),
        rules=len(rule_ids),
        accuracy=_estimate(accuracy, point_counts, resample_counts),
        perfect=float(perfect.sum() / replies.sum()),
        score=_estimate(score, point_counts, resample_counts) if with_marks else None,
        no_route_rate=sum(reply.answered is None for reply in scored) / len(scored),
        truncated_rate=sum(reply.truncated for reply in scored) / len(scored),
        mean_completion_tokens=sum(reply.completion_tokens for reply in scored) / len(scored),
        follow=follow,
        follow_chance=float(follow_chance.sum() / follow_den.sum()) if flipped else None,
        follow_replies=int(follow_den.sum()),
    )


def summarize(scored: Sequence[ScoredReply], *, seed: int = 0) -> list[GroupSummary]:
    """One summary per tier and marks condition present, in tier then marks order."""
    summaries = []
    for tier in TIERS:
        for marks in MARKS:
            group = [reply for reply in scored if reply.tier == tier and reply.marks == marks]
            if group:
                summaries.append(summarize_group(group, seed=seed))
    return summaries


def paired_score_differences(
    first: Sequence[ScoredReply], second: Sequence[ScoredReply], *, seed: int = 0
) -> dict[str, Estimate]:
    """Per tier, the score of ``second`` minus the score of ``first``, and under ``"mean"`` the mean of those
    differences over the tiers: two sets of replies to the same rules in one marks condition that has marks. Each
    resample draws a tier's rules once and scores both sets on that draw, so the interval keeps the pairing. Raises
    when the sets cover different rules or more than one marks condition."""
    marks = {reply.marks for reply in (*first, *second)}
    if len(marks) != 1 or marks == {"none"}:
        raise ValueError(f"paired differences need one marks condition with marks, not {sorted(marks)}")
    rng = np.random.default_rng(seed)
    differences, points, resampled = {}, [], []
    for tier in TIERS:
        groups = [[reply for reply in replies if reply.tier == tier] for replies in (first, second)]
        rule_ids = sorted({reply.rule_id for reply in groups[0]})
        if rule_ids != sorted({reply.rule_id for reply in groups[1]}):
            raise ValueError(f"{tier}: the two sets of replies cover different rules")
        if not rule_ids:
            continue
        index = {rule_id: position for position, rule_id in enumerate(rule_ids)}
        per_rule = np.zeros((2, 3, len(rule_ids)))
        for which, group in enumerate(groups):
            for reply in group:
                per_rule[which, :, index[reply.rule_id]] += (1, reply.correct, reply.perfect)
        draws = rng.integers(0, len(rule_ids), size=(BOOTSTRAP_RESAMPLES, len(rule_ids)))
        counts = np.stack([np.bincount(row, minlength=len(rule_ids)) for row in draws]).astype(float)
        ones = np.ones((1, len(rule_ids)))
        point = float(_rule_score(per_rule[1], ones)[0] - _rule_score(per_rule[0], ones)[0])
        values = _rule_score(per_rule[1], counts) - _rule_score(per_rule[0], counts)
        differences[tier] = _from_resamples(point, values)
        points.append(point)
        resampled.append(values)
    differences["mean"] = _from_resamples(float(np.mean(points)), np.mean(resampled, axis=0))
    return differences
