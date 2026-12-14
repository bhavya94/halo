"""The perfect mark reader: the exact route probabilities of a new order given the marks on past attempts, each mark
true or, at a flip rate the reader knows, inverted independently with that probability."""

from collections.abc import Sequence

from halo.data.mark_reading.rules import ROUTES, Attempt, Order, Tier, enumerate_rules


def route_probabilities(
    tier: Tier, attempts: Sequence[Attempt], order: Order, *, flip_rate: float = 0.0
) -> dict[str, float]:
    """Each route's probability for ``order``: every rule of ``tier`` is equally likely before the marks, as the prompt
    states, and each mark is inverted independently with probability ``flip_rate``, so a rule weighs
    ``1 - flip_rate`` for each mark it agrees with and ``flip_rate`` for each it contradicts; at the default 0 only the
    rules that agree with every mark count, each once. Rules are enumerated over the senders the item shows, since a
    sender it never shows changes no route it asks about. Raises when no rule has weight, which at a flip rate of 0
    only marks the rule did not produce can cause."""
    senders = sorted({attempt.order.sender for attempt in attempts} | {order.sender})
    weights = dict.fromkeys(ROUTES, 0.0)
    for rule in enumerate_rules(tier, senders):
        weight = 1.0
        for attempt in attempts:
            weight *= 1 - flip_rate if (rule.route(attempt.order) == attempt.route) == attempt.right else flip_rate
            if not weight:
                break
        weights[rule.route(order)] += weight
    total = sum(weights.values())
    if not total:
        raise ValueError(
            f"no {tier} rule fits the marks of these {len(attempts)} attempts at a flip rate of {flip_rate:g}: give "
            "route_probabilities the rate at which the marks were flipped"
        )
    return {route: weights[route] / total for route in ROUTES}
