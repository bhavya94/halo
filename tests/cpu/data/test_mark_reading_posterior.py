#!/usr/bin/env python
"""The perfect mark reader: the brief's worked example, agreement with rejection sampling from the generator's own
prior, the same answer whether or not it enumerates senders the item never shows, and, at a known flip rate, marks
weighed by how often they are true."""

import math
import random
from collections import Counter

import pytest

from halo.data.mark_reading.items import draw_items, shown_attempts
from halo.data.mark_reading.posterior import route_probabilities
from halo.data.mark_reading.rules import ROUTES, TIERS, Attempt, ExceptionRule, LookupRule, Order, enumerate_rules

_SAMPLES = 200_000
_MIN_KEPT = 1500
# Standard errors of a kept fraction allowed: wide enough that the sampling seed cannot flake it.
_STANDARD_ERRORS = 5


def _rule_senders(rule) -> list[str]:
    """The senders the generator drew the rule over; a threshold rule names none, so its items' senders stand in."""
    if isinstance(rule, LookupRule):
        return list(rule.sender_routes)
    if isinstance(rule, ExceptionRule):
        return list(rule.lookup.sender_routes)
    return []


def test_the_briefs_example():
    attempts = (
        Attempt(Order("Orrin", "M", "teal", 7), "Plum", True),
        Attempt(Order("Kelva", "S", "coral", 12), "Fig", False),
    )
    kelva = route_probabilities("lookup", attempts, Order("Kelva", "L", "gray", 3))
    assert kelva["Fig"] == 0
    assert kelva["Plum"] == kelva["Lime"] == kelva["Pear"] == pytest.approx(1 / 3)
    assert route_probabilities("lookup", attempts, Order("Orrin", "XL", "amber", 20)) == {
        "Plum": 1.0,
        "Fig": 0.0,
        "Lime": 0.0,
        "Pear": 0.0,
    }


@pytest.mark.parametrize("flip_rate", [0.0, 0.25])
def test_agrees_with_rejection_sampling_from_the_prior(flip_rate):
    """Rules drawn from the tier's full set over the rule's own senders, each mark the rule gives inverted with
    probability ``flip_rate``, and kept when every mark matches the shown one."""
    items = draw_items(11, rules_per_tier=3, items_per_rule=1, attempts_per_item=3)
    rng = random.Random(0)
    for item in items:
        tier = item.rule.tier
        shown = shown_attempts(item, "noisy", flip_rate=flip_rate)
        senders = _rule_senders(item.rule) or sorted({a.order.sender for a in item.attempts} | {item.order.sender})
        prior = enumerate_rules(tier, senders)
        kept: Counter[str] = Counter()
        for _ in range(_SAMPLES):
            rule = rng.choice(prior)
            if all(((rule.route(a.order) == a.route) != (rng.random() < flip_rate)) == a.right for a in shown):
                kept[rule.route(item.order)] += 1
        total = sum(kept.values())
        assert total > _MIN_KEPT, f"{item.item_id}: too few kept samples ({total}) for the tolerance"
        exact = route_probabilities(tier, shown, item.order, flip_rate=flip_rate)
        tolerance = _STANDARD_ERRORS * math.sqrt(0.25 / total)
        for route in ROUTES:
            assert kept[route] / total == pytest.approx(exact[route], abs=tolerance), (item.item_id, route)


def test_enumerating_only_the_shown_senders_changes_nothing():
    for item in draw_items(5, rules_per_tier=6, items_per_rule=2, attempts_per_item=3):
        tier = item.rule.tier
        senders = _rule_senders(item.rule)
        if not senders:
            continue
        counts: Counter[str] = Counter()
        for rule in enumerate_rules(tier, senders):
            if all((rule.route(a.order) == a.route) == a.right for a in item.attempts):
                counts[rule.route(item.order)] += 1
        total = sum(counts.values())
        assert route_probabilities(tier, item.attempts, item.order) == pytest.approx(
            {route: counts[route] / total for route in ROUTES}
        )


def test_every_tier_puts_the_answer_where_the_marks_force_it():
    order = Order("Orrin", "M", "teal", 9)
    attempts = (Attempt(Order("Orrin", "M", "teal", 9), "Lime", True),)
    for tier in TIERS:
        assert route_probabilities(tier, attempts, order)["Lime"] == 1.0


def test_marks_no_rule_produces_are_refused():
    order = Order("Orrin", "M", "teal", 9)
    attempts = (Attempt(order, "Lime", True), Attempt(order, "Lime", False))
    with pytest.raises(ValueError, match="no lookup rule fits"):
        route_probabilities("lookup", attempts, order)


def test_a_known_flip_rate_weighs_each_mark_by_how_often_it_is_true():
    attempts = (
        Attempt(Order("Orrin", "M", "teal", 7), "Plum", True),
        Attempt(Order("Kelva", "S", "coral", 12), "Fig", False),
    )
    # Fig for Kelva contradicts the wrong mark (weight 1/4); each other route agrees with it (weight 3/4).
    kelva = route_probabilities("lookup", attempts, Order("Kelva", "L", "gray", 3), flip_rate=0.25)
    assert kelva["Fig"] == pytest.approx(0.1)
    assert kelva["Plum"] == kelva["Lime"] == kelva["Pear"] == pytest.approx(0.3)
    order = Order("Orrin", "M", "teal", 9)
    contradicting = (Attempt(order, "Lime", True), Attempt(order, "Lime", False))
    assert route_probabilities("lookup", contradicting, order, flip_rate=0.25) == pytest.approx(
        dict.fromkeys(ROUTES, 0.25)
    )


def test_the_reader_inverts_marks_flipped_at_rate_one_and_learns_nothing_at_one_half():
    for item in draw_items(5, rules_per_tier=10, items_per_rule=2, attempts_per_item=8):
        tier = item.rule.tier
        true = route_probabilities(tier, item.attempts, item.order)
        inverted = [Attempt(attempt.order, attempt.route, not attempt.right) for attempt in item.attempts]
        assert route_probabilities(tier, item.attempts, item.order, flip_rate=0.0) == true
        assert route_probabilities(tier, inverted, item.order, flip_rate=1.0) == pytest.approx(true)
        assert route_probabilities(tier, inverted, item.order, flip_rate=0.5) == pytest.approx(
            dict.fromkeys(ROUTES, 0.25)
        )


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
