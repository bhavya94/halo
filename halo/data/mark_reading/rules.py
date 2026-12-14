"""The world of the mark-reading task: an order's fields, a past attempt, the three tiers of hidden routing rule, and
the full set of rules each tier allows, which both the draw and the perfect reader enumerate."""

import itertools
import random
from collections.abc import Hashable, Sequence
from dataclasses import dataclass
from typing import ClassVar, Literal, get_args

ROUTES = ("Plum", "Fig", "Lime", "Pear")
SIZES = ("S", "M", "L", "XL")
COLORS = ("teal", "coral", "gray", "amber")
MIN_WEIGHT_KG = 1
MAX_WEIGHT_KG = 20
# A cut-off of MIN_WEIGHT_KG would send every order to the heavy route, so the lowest is one above it.
MIN_CUTOFF_KG = MIN_WEIGHT_KG + 1
SENDER_POOL = (
    "Orrin",
    "Kelva",
    "Tamsin",
    "Bram",
    "Ysolde",
    "Corvin",
    "Maelis",
    "Dorran",
    "Fenna",
    "Halvard",
    "Ilsa",
    "Jorund",
    "Liora",
    "Marek",
    "Nessa",
    "Oswin",
    "Perrin",
    "Quilla",
    "Rhosyn",
    "Sabine",
    "Tovin",
    "Ulla",
    "Varek",
    "Wenna",
)

Tier = Literal["lookup", "threshold", "exception"]
TIERS: tuple[Tier, ...] = get_args(Tier)


@dataclass(frozen=True)
class Order:
    sender: str
    size: str
    color: str
    weight_kg: int


@dataclass(frozen=True)
class Attempt:
    """A route tried for an order, and whether the hidden rule sends that order there (its true mark)."""

    order: Order
    route: str
    right: bool


def draw_order(rng: random.Random, senders: Sequence[str]) -> Order:
    """Every field is drawn uniformly and independently of the hidden rule: the sender from ``senders``, the size from
    :data:`SIZES`, the color from :data:`COLORS`, and the weight as a whole number of kg from :data:`MIN_WEIGHT_KG` to
    :data:`MAX_WEIGHT_KG`."""
    return Order(
        sender=rng.choice(senders),
        size=rng.choice(SIZES),
        color=rng.choice(COLORS),
        weight_kg=rng.randint(MIN_WEIGHT_KG, MAX_WEIGHT_KG),
    )


@dataclass(frozen=True)
class LookupRule:
    """Each sender has one fixed route."""

    tier: ClassVar[Tier] = "lookup"

    sender_routes: dict[str, str]

    @classmethod
    def enumerate(cls, senders: Sequence[str]) -> list["LookupRule"]:
        return [
            cls(dict(zip(senders, routes, strict=True))) for routes in itertools.product(ROUTES, repeat=len(senders))
        ]

    def case(self, order: Order) -> Hashable:
        return ("sender", order.sender)

    def route(self, order: Order) -> str:
        return self.sender_routes[order.sender]


@dataclass(frozen=True)
class ThresholdRule:
    """Orders weighing at least ``cutoff_kg`` go to ``heavy_route``, lighter ones to a different ``light_route``."""

    tier: ClassVar[Tier] = "threshold"

    cutoff_kg: int
    heavy_route: str
    light_route: str

    @classmethod
    def enumerate(cls, senders: Sequence[str]) -> list["ThresholdRule"]:
        return [
            cls(cutoff, heavy, light)
            for cutoff in range(MIN_CUTOFF_KG, MAX_WEIGHT_KG + 1)
            for heavy, light in itertools.permutations(ROUTES, 2)
        ]

    def case(self, order: Order) -> Hashable:
        return ("heavy",) if order.weight_kg >= self.cutoff_kg else ("light",)

    def route(self, order: Order) -> str:
        return self.heavy_route if order.weight_kg >= self.cutoff_kg else self.light_route


@dataclass(frozen=True)
class ExceptionRule:
    """A lookup rule, except that every order in ``exception_color`` goes to ``exception_route``."""

    tier: ClassVar[Tier] = "exception"

    lookup: LookupRule
    exception_color: str
    exception_route: str

    @classmethod
    def enumerate(cls, senders: Sequence[str]) -> list["ExceptionRule"]:
        return [
            cls(lookup, color, route)
            for lookup in LookupRule.enumerate(senders)
            for color in COLORS
            for route in ROUTES
        ]

    def case(self, order: Order) -> Hashable:
        return ("color",) if order.color == self.exception_color else self.lookup.case(order)

    def route(self, order: Order) -> str:
        return self.exception_route if order.color == self.exception_color else self.lookup.route(order)


Rule = LookupRule | ThresholdRule | ExceptionRule
RULE_CLASSES: dict[Tier, type[Rule]] = {cls.tier: cls for cls in (LookupRule, ThresholdRule, ExceptionRule)}


def enumerate_rules(tier: Tier, senders: Sequence[str]) -> list[Rule]:
    """Every rule ``tier`` allows over ``senders``, each once: the draw picks uniformly from this list, which is the
    prior the prompt states and the perfect reader assumes."""
    return RULE_CLASSES[tier].enumerate(senders)
