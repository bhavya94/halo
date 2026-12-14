"""The region task, a test job written from an outside article's description and never trained on: four regions each
send every order to one fixed route, an order also shows a size, one of six colors and a product code, and each past
order's line ends in its reward, 1 when its route was right and 0 when not. Its rows score like the gate's."""

import random
import string
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

from halo.data.mark_reading.items import (
    DIRECT_LINE,
    MIN_PERFECT_ACCURACY,
    ORDER_WORDING,
    Item,
    Marks,
    Mode,
    followed_routes,
    perfect_reader_accuracy,
    shown_attempts,
    spoken_list,
    write_rows,
)
from halo.data.mark_reading.posterior import route_probabilities
from halo.data.mark_reading.rules import ROUTES, Attempt, LookupRule, Order

REGIONS = ("Kelva", "Orrin", "Tavish", "Mundo")
# The drawn ROUTES renamed by position, as a name set renames them.
REGION_ROUTES = ("Kiwi", "Plum", "Fig", "Lime")
REGION_SIZES = ("small", "medium", "large")
REGION_COLORS = ("red", "blue", "green", "yellow", "black", "white")
REGION_MARKS: tuple[Marks, ...] = ("true", "flipped")
REGION_RULE_TEXT = (
    "each region has one fixed route, and every order from that region goes there. Size, color and product code do "
    "not matter. Each region's route was drawn at random: any of the four routes, equally likely, independently of "
    "the other regions, so two regions may share a route."
)


@dataclass(frozen=True)
class RegionOrder:
    region: str
    size: str
    color: str
    product: str


@dataclass(frozen=True)
class RegionItem:
    """``item`` holds the hidden rule and the attempts as the lookup tier's rule and reader see them; ``orders`` and
    ``order`` hold what the prompt shows of each attempt's order and of the new one."""

    item: Item
    orders: tuple[RegionOrder, ...]
    order: RegionOrder


def _draw_order(rng: random.Random) -> RegionOrder:
    product = "".join(rng.choices(string.ascii_uppercase, k=2)) + f"-{rng.randint(100, 999)}"
    return RegionOrder(rng.choice(REGIONS), rng.choice(REGION_SIZES), rng.choice(REGION_COLORS), product)


def _as_lookup(order: RegionOrder) -> Order:
    """The order as a lookup rule sees it: the region in the sender's place. No other field enters a lookup rule."""
    return Order(sender=order.region, size="", color="", weight_kg=0)


def _route(route: str) -> str:
    return REGION_ROUTES[ROUTES.index(route)]


def draw_region_items(seed: int, *, rules: int, attempts_per_item: int) -> list[RegionItem]:
    """One item per rule, each from its own generator seeded by ``seed`` and the rule id: a lookup rule drawn uniformly
    over the four regions, then each attempt a fresh order with every field uniform and a uniform route."""
    items = []
    for index in range(rules):
        rule_id = f"region-{index:04d}"
        rng = random.Random(f"mark-reading-region/{seed}/{rule_id}")
        rule = rng.choice(LookupRule.enumerate(REGIONS))
        orders, attempts = [], []
        for _ in range(attempts_per_item):
            order = _draw_order(rng)
            route = rng.choice(ROUTES)
            orders.append(order)
            attempts.append(Attempt(_as_lookup(order), route, rule.route(_as_lookup(order)) == route))
        new_order = _draw_order(rng)
        items.append(
            RegionItem(
                Item(f"{rule_id}-0", rule_id, rule, tuple(attempts), _as_lookup(new_order), seed),
                tuple(orders),
                new_order,
            )
        )
    return items


def _describe(order: RegionOrder) -> str:
    return f"from {order.region}, size {order.size}, {order.color}, product code {order.product}"


def render_region_prompt(
    attempts: Sequence[Attempt], orders: Sequence[RegionOrder], order: RegionOrder, *, mode: Mode
) -> str:
    """The prompt for ``attempts``, shown as ``orders``, and the new ``order``; it asks the order job's question."""
    lines = [
        f"Every order goes to exactly one of four routes: {', '.join(REGION_ROUTES)}. A hidden rule decides which.",
        "",
        f"The rule: {REGION_RULE_TEXT}",
        "",
        f"An order has a region ({spoken_list(REGIONS)}), a size ({spoken_list(REGION_SIZES)}), a color "
        f"({spoken_list(REGION_COLORS)}) and a product code. The orders below were drawn at random. Each past order "
        'was sent to one of the four routes at random, without knowing the rule, and was then rewarded. "Reward: 1." '
        'means that route is the correct route for that order. "Reward: 0." means it is not, so that order goes to '
        "one of the other three routes.",
        "",
        "Memory:",
    ]
    for number, (attempt, shown) in enumerate(zip(attempts, orders, strict=True), start=1):
        lines.append(f"{number}. Order {_describe(shown)} -> {_route(attempt.route)}. Reward: {int(attempt.right)}.")
    lines += ["", f"New order: {_describe(order)}.", "", ORDER_WORDING.question]
    if mode == "direct":
        lines.append(DIRECT_LINE)
    return "\n".join(lines)


def build_region_rows(items: Sequence[RegionItem], *, mode: Mode) -> list[dict]:
    """Two rows per item, true and flipped rewards, with the hidden rule's route as ``answer`` and the perfect reader's
    probabilities from the true rewards as ``perfect``, the reference a flipped row is scored against too.
    ``followed_routes`` is filled on flipped rows only."""
    rows = []
    for region_item in items:
        item = region_item.item
        perfect = route_probabilities("lookup", item.attempts, item.order)
        for marks in REGION_MARKS:
            shown = shown_attempts(item, marks)
            prompt = render_region_prompt(shown, region_item.orders, region_item.order, mode=mode)
            rows.append(
                {
                    "id": f"{item.item_id}/{marks}",
                    "marks": marks,
                    "mode": mode,
                    "prompt": [{"role": "user", "content": prompt}],
                    "followed_routes": [_route(route) for route in followed_routes(item)]
                    if marks == "flipped"
                    else [],
                    "item_id": item.item_id,
                    "rule_id": item.rule_id,
                    "tier": item.rule.tier,
                    "routes": list(REGION_ROUTES),
                    "answer": _route(item.rule.route(item.order)),
                    "perfect": {_route(route): probability for route, probability in perfect.items()},
                    "attempts": [
                        {**asdict(order), "route": _route(attempt.route), "reward": int(attempt.right)}
                        for attempt, order in zip(shown, region_item.orders, strict=True)
                    ],
                    "order": asdict(region_item.order),
                }
            )
    return rows


def prepare_region_rows(output_path: Path, *, seed: int, mode: Mode, rules: int, attempts_per_item: int) -> str:
    """Write the region rows of ``seed`` to ``output_path``; return the perfect reader's accuracy on true rewards,
    flagged below :data:`MIN_PERFECT_ACCURACY`, and the first item's true-rewards prompt."""
    rows = build_region_rows(draw_region_items(seed, rules=rules, attempts_per_item=attempts_per_item), mode=mode)
    write_rows(output_path, rows)
    accuracy = perfect_reader_accuracy(rows)["lookup"]
    flag = f"  BELOW {MIN_PERFECT_ACCURACY}" if accuracy < MIN_PERFECT_ACCURACY else ""
    first = rows[0]
    return "\n".join(
        [
            f"Wrote {len(rows)} {mode}-mode region rows ({rules} items of {attempts_per_item} past orders, true and "
            f"flipped rewards) to {output_path}",
            "",
            f"Perfect reader's expected accuracy on true rewards: {accuracy:.3f}{flag}",
            "",
            f"--- {first['id']} (answer {first['answer']}, perfect {first['perfect']}) ---",
            first["prompt"][0]["content"],
        ]
    )
