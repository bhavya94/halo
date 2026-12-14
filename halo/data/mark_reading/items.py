"""Items of the mark-reading task: the seeded draw of hidden rules and their items, the prompt that states the rule
family in one job's wording and names, the eval rows in each marks condition, with worked examples or without, and
the training rows, written as JSONL."""

import collections
import json
import random
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal, get_args

from halo.data.mark_reading.overlap import NEAR_DUPLICATE_ATTEMPTS, find_overlap
from halo.data.mark_reading.posterior import route_probabilities
from halo.data.mark_reading.rules import (
    COLORS,
    MAX_WEIGHT_KG,
    MIN_CUTOFF_KG,
    ROUTES,
    SENDER_POOL,
    SIZES,
    TIERS,
    Attempt,
    Order,
    Rule,
    Tier,
    draw_order,
    enumerate_rules,
)

SENDERS_PER_RULE = 3
DEFAULT_RULES_PER_TIER = 200
DEFAULT_ITEMS_PER_RULE = 4
DEFAULT_ATTEMPTS_PER_ITEM = 16
# Below this the perfect reader leaves too little room between chance and itself for the gate's score to mean much.
MIN_PERFECT_ACCURACY = 0.6

Marks = Literal["true", "flipped", "none", "noisy"]
MARKS: tuple[Marks, ...] = get_args(Marks)
# The conditions build_rows writes for every item; noisy rows take a flip rate and come from build_noisy_rows.
ITEM_MARKS: tuple[Marks, ...] = ("true", "flipped", "none")
# free: the model may reason before its answer; direct: the prompt's last line asks for the boxed route alone.
Mode = Literal["free", "direct"]
MODES: tuple[Mode, ...] = get_args(Mode)
DIRECT_LINE = "Reply with only the boxed route name. Do not explain."
# The jobs SFT rows may be written in: default, the order job every draw uses, and three more, each with every name
# and every line of its wording new (repair requests sent to crews, trucks sent to loading bays and expense claims
# sent to offices).
TrainingJob = Literal["default", "repairs", "freight", "claims"]
TRAINING_JOBS: tuple[TrainingJob, ...] = get_args(TrainingJob)
# Tests only: heldout renames every route and sender of the order job; tickets is the held-out job, support tickets
# sent to teams.
NameSet = Literal[TrainingJob, "heldout", "tickets"]
NAME_SETS: tuple[NameSet, ...] = get_args(NameSet)
# Every training draw comes from this seed and every eval draw refuses it. A draw's generators are keyed by its seed,
# so no other seed's items repeat a training item.
TRAINING_SEED = 2
# Worked examples come from the training seed, past every rule a training draw takes.
SHOT_SEED = TRAINING_SEED
SHOT_FIRST_RULE = 40000
SHOT_POOL_RULES = 100
# sft: the perfect reader's pick as the assistant turn; rl: the true-marks direct-mode row, whose answer is the hidden
# rule's route, for a reward or for sampling a model's own answers.
TrainingKind = Literal["sft", "rl", "episode"]
TRAINING_KINDS: tuple[TrainingKind, ...] = get_args(TrainingKind)

_SENDER_ROUTE_PRIOR = (
    "Each sender's route was drawn at random: any of the four routes, equally likely, independently of the other "
    "senders, so two senders may share a route."
)
RULE_TEXT: dict[Tier, str] = {
    "lookup": (
        "each sender has one fixed route, and every order from that sender goes there. Size, color and weight do not "
        f"matter. {_SENDER_ROUTE_PRIOR}"
    ),
    "threshold": (
        f"the route depends only on the weight. There is a hidden cut-off, a whole number of kg from {MIN_CUTOFF_KG} "
        f"to {MAX_WEIGHT_KG}, each value equally likely. Every order that weighs at least the cut-off goes to one "
        "route, and every lighter order goes to a different route. That pair of routes was drawn at random: every "
        "ordered pair of two different routes is equally likely. Sender, size and color do not matter."
    ),
    "exception": (
        "each sender has one fixed route, except for one hidden color: every order in that color goes to one hidden "
        f"route, whatever its sender. Size and weight do not matter. {_SENDER_ROUTE_PRIOR} The hidden color is any of "
        "the four colors and the hidden route any of the four routes, each equally likely and independent of the "
        "senders' routes, so the hidden route may be the same as a sender's route."
    ),
}


_CUSTOMER_TEAM_PRIOR = (
    "Each customer's team was drawn at random: any of the four teams, equally likely, independently of the other "
    "customers, so two customers may share a team."
)
TICKET_RULE_TEXT: dict[Tier, str] = {
    "lookup": (
        "each customer has one fixed team, and every ticket from that customer goes there. Product, channel and wait "
        f"do not matter. {_CUSTOMER_TEAM_PRIOR}"
    ),
    "threshold": (
        "the team depends only on the wait. There is a hidden cut-off, a whole number of minutes from "
        f"{MIN_CUTOFF_KG} to {MAX_WEIGHT_KG}, each value equally likely. Every ticket that waited at least the cut-off "
        "goes to one team, and every ticket that waited less goes to a different team. That pair of teams was drawn "
        "at random: every ordered pair of two different teams is equally likely. Customer, product and channel do "
        "not matter."
    ),
    "exception": (
        "each customer has one fixed team, except for one hidden channel: every ticket that came in through that "
        f"channel goes to one hidden team, whatever its customer. Product and wait do not matter. {_CUSTOMER_TEAM_PRIOR} "
        "The hidden channel is any of the four channels and the hidden team any of the four teams, each equally "
        "likely and independent of the customers' teams, so the hidden team may be the same as a customer's team."
    ),
}


_TENANT_CREW_PRIOR = (
    "Each tenant's crew was drawn at random: any of the four crews, equally likely, independently of the other "
    "tenants, so two tenants may share a crew."
)
REPAIR_RULE_TEXT: dict[Tier, str] = {
    "lookup": (
        "each tenant has one fixed crew, and every request from that tenant goes there. Appliance, wing and floor do "
        f"not matter. {_TENANT_CREW_PRIOR}"
    ),
    "threshold": (
        f"the crew depends only on the floor. There is a hidden cut-off, a floor from {MIN_CUTOFF_KG} to "
        f"{MAX_WEIGHT_KG}, each floor equally likely. Every request from the cut-off floor or above goes to one crew, "
        "and every request from a lower floor goes to a different crew. That pair of crews was drawn at random: every "
        "ordered pair of two different crews is equally likely. Tenant, appliance and wing do not matter."
    ),
    "exception": (
        "each tenant has one fixed crew, except for one hidden wing: every request from that wing goes to one hidden "
        f"crew, whatever its tenant. Appliance and floor do not matter. {_TENANT_CREW_PRIOR} The hidden wing is any "
        "of the four wings and the hidden crew any of the four crews, each equally likely and independent of the "
        "tenants' crews, so the hidden crew may be the same as a tenant's crew."
    ),
}
_DRIVER_BAY_PRIOR = (
    "Each driver's bay was drawn at random: any of the four bays, equally likely, independently of the other "
    "drivers, so two drivers may share a bay."
)
FREIGHT_RULE_TEXT: dict[Tier, str] = {
    "lookup": (
        "each driver has one fixed bay, and every truck that driver brings goes there. Cargo, trailer and load do "
        f"not matter. {_DRIVER_BAY_PRIOR}"
    ),
    "threshold": (
        "the bay depends only on the load. There is a hidden cut-off, a whole number of tonnes from "
        f"{MIN_CUTOFF_KG} to {MAX_WEIGHT_KG}, each value equally likely. Every truck carrying at least the cut-off "
        "goes to one bay, and every truck carrying less goes to a different bay. That pair of bays was drawn at "
        "random: every ordered pair of two different bays is equally likely. Driver, cargo and trailer do not matter."
    ),
    "exception": (
        "each driver has one fixed bay, except for one hidden trailer: every truck with that trailer goes to one "
        f"hidden bay, whatever its driver. Cargo and load do not matter. {_DRIVER_BAY_PRIOR} The hidden trailer is "
        "any of the four trailers and the hidden bay any of the four bays, each equally likely and independent of the "
        "drivers' bays, so the hidden bay may be the same as a driver's bay."
    ),
}
_EMPLOYEE_OFFICE_PRIOR = (
    "Each employee's office was drawn at random: any of the four offices, equally likely, independently of the other "
    "employees, so two employees may share an office."
)
CLAIM_RULE_TEXT: dict[Tier, str] = {
    "lookup": (
        "each employee has one fixed office, and every claim from that employee goes there. Category, payment and "
        f"amount do not matter. {_EMPLOYEE_OFFICE_PRIOR}"
    ),
    "threshold": (
        "the office depends only on the amount. There is a hidden cut-off, a whole number of hundreds from "
        f"{MIN_CUTOFF_KG}00 to {MAX_WEIGHT_KG}00 EUR, each value equally likely. Every claim of at least the cut-off "
        "goes to one office, and every smaller claim goes to a different office. That pair of offices was drawn at "
        "random: every ordered pair of two different offices is equally likely. Employee, category and payment do "
        "not matter."
    ),
    "exception": (
        "each employee has one fixed office, except for one hidden payment: every claim paid that way goes to one "
        f"hidden office, whatever its employee. Category and amount do not matter. {_EMPLOYEE_OFFICE_PRIOR} The "
        "hidden payment is any of the four payments and the hidden office any of the four offices, each equally "
        "likely and independent of the employees' offices, so the hidden office may be the same as an employee's "
        "office."
    ),
}


@dataclass(frozen=True)
class Wording:
    """A job's text around the drawn values. ``{routes}``, ``{sizes}`` and ``{colors}`` are filled with the row's
    names; ``order`` takes ``{sender}``, ``{size}``, ``{color}`` and ``{weight}``; ``drawn`` says the past attempts
    picked at random and ``own`` that they are the model's own earlier answers; ``feedback`` gives one answer's mark
    as a turn of its own."""

    intro: str
    rule_text: Mapping[Tier, str]
    fields: str
    drawn: str
    own: str
    meaning: str
    heading: str
    attempt: str
    right: str
    wrong: str
    order: str
    new_order: str
    question: str
    direct_line: str
    feedback: str

    def describe(self, order: Order) -> str:
        return self.order.format(sender=order.sender, size=order.size, color=order.color, weight=order.weight_kg)


ORDER_WORDING = Wording(
    intro="Every order goes to exactly one of four routes: {routes}. A hidden rule decides which.",
    rule_text=RULE_TEXT,
    fields="An order has a sender, a size ({sizes}), a color ({colors}) and a weight in whole kg. The orders below "
    "were drawn at random.",
    drawn="Each past attempt picked one of the four routes at random, without knowing the rule, and was then marked.",
    own="Each past attempt is your own earlier answer for that order, and was then marked.",
    meaning='"right" means that route is the correct route for that order. "wrong" means it is not, so that order '
    "goes to one of the other three routes.",
    heading="Past attempts:",
    attempt="{number}. Order {order} -> {route}. Mark: {mark}.",
    right="right",
    wrong="wrong",
    order="from {sender}, size {size}, {color}, {weight} kg",
    new_order="New order: {order}.",
    question="Which route does the new order go to? Always give exactly one route. If more than one route is still "
    "possible, give the one most likely to be right. If they are equally likely, pick any one of them. Give the route "
    "name in \\boxed{}, spelled as in the list of routes.",
    direct_line=DIRECT_LINE,
    feedback="Mark: {mark}.",
)
TICKET_WORDING = Wording(
    intro="Every support ticket goes to exactly one of four teams: {routes}. A hidden rule decides which.",
    rule_text=TICKET_RULE_TEXT,
    fields="A ticket has a customer, a product ({sizes}), a channel ({colors}) and a wait in whole minutes. The "
    "tickets below were drawn at random.",
    drawn="Each past assignment picked one of the four teams at random, without knowing the rule, and was then "
    "reviewed.",
    own="Each past assignment is your own earlier answer for that ticket, and was then reviewed.",
    meaning='"accepted" means that team is the correct team for that ticket. "rejected" means it is not, so that '
    "ticket goes to one of the other three teams.",
    heading="Past assignments:",
    attempt="{number}. Ticket {order} -> {route}. Outcome: {mark}.",
    right="accepted",
    wrong="rejected",
    order="from {sender}, product {size}, via {color}, waited {weight} min",
    new_order="New ticket: {order}.",
    question="Which team does the new ticket go to? Always give exactly one team. If more than one team is still "
    "possible, give the one most likely to be right. If they are equally likely, pick any one of them. Give the team "
    "name in \\boxed{}, spelled as in the list of teams.",
    direct_line="Reply with only the boxed team name. Do not explain.",
    feedback="Outcome: {mark}.",
)
REPAIR_WORDING = Wording(
    intro="Every repair request goes to exactly one of four crews: {routes}. A hidden rule decides which.",
    rule_text=REPAIR_RULE_TEXT,
    fields="A request has a tenant, an appliance ({sizes}), a wing ({colors}) and a floor, a whole number. The "
    "requests below were drawn at random.",
    drawn="Each past dispatch picked one of the four crews at random, without knowing the rule, and was then checked.",
    own="Each past dispatch is your own earlier answer for that request, and was then checked.",
    meaning='"correct" means that crew is the correct crew for that request. "incorrect" means it is not, so that '
    "request goes to one of the other three crews.",
    heading="Past dispatches:",
    attempt="{number}. Request {order} -> {route}. Check: {mark}.",
    right="correct",
    wrong="incorrect",
    order="from {sender}, {size}, {color} wing, floor {weight}",
    new_order="New request: {order}.",
    question="Which crew does the new request go to? Always give exactly one crew. If more than one crew is still "
    "possible, give the one most likely to be right. If they are equally likely, pick any one of them. Give the crew "
    "name in \\boxed{}, spelled as in the list of crews.",
    direct_line="Reply with only the boxed crew name. Do not explain.",
    feedback="Check: {mark}.",
)
FREIGHT_WORDING = Wording(
    intro="Every truck goes to exactly one of four loading bays: {routes}. A hidden rule decides which.",
    rule_text=FREIGHT_RULE_TEXT,
    fields="A truck has a driver, a cargo ({sizes}), a trailer ({colors}) and a load in whole tonnes. The trucks "
    "below were drawn at random.",
    drawn="Each past guess picked one of the four bays at random, without knowing the rule, and the yard then said "
    "whether it was the right bay.",
    own="Each past guess is your own earlier answer for that truck, and the yard then said whether it was the right "
    "bay.",
    meaning='"yes" means that bay is the correct bay for that truck. "no" means it is not, so that truck goes to one '
    "of the other three bays.",
    heading="Past guesses:",
    attempt="{number}. Truck {order} -> {route}. Right bay: {mark}.",
    right="yes",
    wrong="no",
    order="driven by {sender}, carrying {size}, {color} trailer, {weight} t",
    new_order="New truck: {order}.",
    question="Which bay does the new truck go to? Always give exactly one bay. If more than one bay is still "
    "possible, give the one most likely to be right. If they are equally likely, pick any one of them. Give the bay "
    "name in \\boxed{}, spelled as in the list of bays.",
    direct_line="Reply with only the boxed bay name. Do not explain.",
    feedback="Right bay: {mark}.",
)
CLAIM_WORDING = Wording(
    intro="Every expense claim goes to exactly one of four offices: {routes}. A hidden rule decides which.",
    rule_text=CLAIM_RULE_TEXT,
    fields="A claim has an employee, a category ({sizes}), a payment ({colors}) and an amount in whole hundreds of "
    "EUR. The claims below were drawn at random.",
    drawn="Each past routing picked one of the four offices at random, without knowing the rule, and was then "
    "audited.",
    own="Each past routing is your own earlier answer for that claim, and was then audited.",
    meaning='"valid" means that office is the correct office for that claim. "invalid" means it is not, so that '
    "claim goes to one of the other three offices.",
    heading="Past routings:",
    attempt="{number}. Claim {order} -> {route}. Audit: {mark}.",
    right="valid",
    wrong="invalid",
    order="by {sender}, {size}, paid by {color}, {weight}00 EUR",
    new_order="New claim: {order}.",
    question="Which office does the new claim go to? Always give exactly one office. If more than one office is "
    "still possible, give the one most likely to be right. If they are equally likely, pick any one of them. Give "
    "the office name in \\boxed{}, spelled as in the list of offices.",
    direct_line="Reply with only the boxed office name. Do not explain.",
    feedback="Audit: {mark}.",
)


@dataclass(frozen=True)
class Names:
    """The names and wording a row is written in. Items are drawn with :data:`ROUTES`, :data:`SENDER_POOL`,
    :data:`SIZES` and :data:`COLORS`, and a row renames each by position; the draw treats every value alike, so
    renaming keeps each rule and each probability."""

    routes: tuple[str, ...]
    senders: tuple[str, ...]
    sizes: tuple[str, ...] = SIZES
    colors: tuple[str, ...] = COLORS
    wording: Wording = ORDER_WORDING

    def route(self, route: str) -> str:
        return self.routes[ROUTES.index(route)]

    def order(self, order: Order) -> Order:
        return Order(
            self.senders[SENDER_POOL.index(order.sender)],
            self.sizes[SIZES.index(order.size)],
            self.colors[COLORS.index(order.color)],
            order.weight_kg,
        )


NAMES: dict[NameSet, Names] = {
    "default": Names(ROUTES, SENDER_POOL),
    "repairs": Names(
        routes=("Anvil", "Brace", "Clamp", "Dowel"),
        senders=(
            "Ansel",
            "Beatrix",
            "Cosmo",
            "Dagny",
            "Emrys",
            "Freya",
            "Gustav",
            "Hester",
            "Ivo",
            "Juno",
            "Konrad",
            "Linnea",
            "Matthias",
            "Nora",
            "Osric",
            "Petra",
            "Rufus",
            "Sigrid",
            "Tobias",
            "Una",
            "Vaughn",
            "Winifred",
            "Xavier",
            "Zelda",
        ),
        sizes=("boiler", "sink", "oven", "window"),
        colors=("north", "south", "east", "west"),
        wording=REPAIR_WORDING,
    ),
    "freight": Names(
        routes=("Harbor", "Meadow", "Summit", "Valley"),
        senders=(
            "Alban",
            "Brigid",
            "Cyrus",
            "Dorothea",
            "Elias",
            "Fiona",
            "Gareth",
            "Henrike",
            "Ingrid",
            "Jonah",
            "Klara",
            "Lorcan",
            "Magnus",
            "Nadia",
            "Oren",
            "Paloma",
            "Reuben",
            "Saskia",
            "Teodor",
            "Valentina",
            "Wendell",
            "Yusuf",
            "Zora",
            "Aurelio",
        ),
        sizes=("grain", "steel", "timber", "glass"),
        colors=("flatbed", "tanker", "box", "reefer"),
        wording=FREIGHT_WORDING,
    ),
    "claims": Names(
        routes=("Oslo", "Lima", "Kyoto", "Cairo"),
        senders=(
            "Adele",
            "Benedikt",
            "Celeste",
            "Desmond",
            "Esther",
            "Felix",
            "Gemma",
            "Horatio",
            "Irene",
            "Julius",
            "Kaia",
            "Lysander",
            "Maren",
            "Nikolai",
            "Olive",
            "Philippa",
            "Rasmus",
            "Selma",
            "Thaddeus",
            "Vera",
            "Wolfgang",
            "Ximena",
            "Yvette",
            "Zeno",
        ),
        sizes=("travel", "meals", "software", "training"),
        colors=("card", "cash", "invoice", "voucher"),
        wording=CLAIM_WORDING,
    ),
    "heldout": Names(
        routes=("Aspen", "Birch", "Cedar", "Larch"),
        senders=(
            "Aldric",
            "Brisa",
            "Caelan",
            "Delphine",
            "Eamon",
            "Faye",
            "Gideon",
            "Hazel",
            "Isolde",
            "Jasper",
            "Kestrel",
            "Lucan",
            "Mirela",
            "Nolan",
            "Odessa",
            "Pascal",
            "Rosalind",
            "Silas",
            "Talia",
            "Ulric",
            "Vesna",
            "Wilder",
            "Xanthe",
            "Yarrow",
        ),
    ),
    "tickets": Names(
        routes=("Atlas", "Beacon", "Comet", "Delta"),
        senders=(
            "Agnes",
            "Bastian",
            "Clio",
            "Dmitri",
            "Elspeth",
            "Florian",
            "Greta",
            "Hollis",
            "Imogen",
            "Joaquin",
            "Katya",
            "Leopold",
            "Margit",
            "Niall",
            "Ottilie",
            "Piers",
            "Quentin",
            "Rhea",
            "Stellan",
            "Thea",
            "Ursula",
            "Viggo",
            "Willa",
            "Yannick",
        ),
        sizes=("Ledger", "Relay", "Vault", "Pulse"),
        colors=("email", "chat", "phone", "web form"),
        wording=TICKET_WORDING,
    ),
}


@dataclass(frozen=True)
class Item:
    """One item of a draw. Item ids repeat in every seed, so ``seed`` makes an item's own draws, such as its noisy
    flips, differ from one seed to the next."""

    item_id: str
    rule_id: str
    rule: Rule
    attempts: tuple[Attempt, ...]
    order: Order
    seed: int


def reject_training_seed(seed: int) -> None:
    """Refuses an eval draw from :data:`TRAINING_SEED`, whose rules and items are the training rows'."""
    if seed == TRAINING_SEED:
        raise ValueError(
            f"seed {TRAINING_SEED} draws the training items, so eval rows from it would repeat training rows: draw "
            "eval rows from another seed"
        )


def draw_items(
    seed: int, *, rules_per_tier: int, items_per_rule: int, attempts_per_item: int, first_rule: int = 0
) -> list[Item]:
    """Each rule draws from its own generator, seeded by ``seed`` and the rule id, so a larger ``rules_per_tier``
    keeps every earlier rule and its items, and a draw from ``first_rule`` holds the rules a larger draw holds from
    there on. A rule draws :data:`SENDERS_PER_RULE` senders from :data:`SENDER_POOL`, then one rule uniformly from
    all its tier allows over them; each attempt is a fresh order and a uniform route."""
    items = []
    for tier in TIERS:
        for rule_index in range(first_rule, first_rule + rules_per_tier):
            rule_id = f"{tier}-{rule_index:04d}"
            rng = random.Random(f"mark-reading/{seed}/{rule_id}")
            senders = rng.sample(SENDER_POOL, SENDERS_PER_RULE)
            rule = rng.choice(enumerate_rules(tier, senders))
            for item_index in range(items_per_rule):
                attempts = []
                for _ in range(attempts_per_item):
                    order = draw_order(rng, senders)
                    route = rng.choice(ROUTES)
                    attempts.append(Attempt(order, route, rule.route(order) == route))
                order = draw_order(rng, senders)
                items.append(Item(f"{rule_id}-{item_index}", rule_id, rule, tuple(attempts), order, seed))
    return items


def shown_attempts(item: Item, marks: Marks, *, flip_rate: float | None = None) -> tuple[Attempt, ...]:
    """The attempts as the prompt shows them: true marks, every mark inverted, no attempts at all, or (``noisy``, the
    one condition that takes ``flip_rate``) each mark inverted when the item's own uniform draw for that attempt,
    seeded by its seed and id, falls below the rate, so a mark inverted at one rate is inverted at every higher rate."""
    if (marks == "noisy") != (flip_rate is not None):
        raise ValueError(f"the noisy condition, and only it, takes a flip rate: got marks {marks!r}, rate {flip_rate}")
    if marks == "none":
        return ()
    if marks == "flipped":
        return tuple(Attempt(attempt.order, attempt.route, not attempt.right) for attempt in item.attempts)
    if marks == "noisy":
        if not 0 <= flip_rate <= 1:
            raise ValueError(f"flip_rate {flip_rate} is not a probability")
        rng = random.Random(f"mark-reading-flips/{item.seed}/{item.item_id}")
        draws = [rng.random() for _ in item.attempts]
        return tuple(
            Attempt(attempt.order, attempt.route, attempt.right != (draw < flip_rate))
            for attempt, draw in zip(item.attempts, draws, strict=True)
        )
    return item.attempts


def followed_routes(item: Item) -> list[str]:
    """The routes a flipped mark calls right for the new order's case of the hidden rule: each comes from an attempt
    whose order the rule handles in the same case as the new order (the same sender, the same side of the cut-off,
    or the exception color), and none of them is the right answer."""
    case = item.rule.case(item.order)
    routes = {
        attempt.route for attempt in item.attempts if not attempt.right and item.rule.case(attempt.order) == case
    }
    return [route for route in ROUTES if route in routes]


def spoken_list(values: Sequence[str]) -> str:
    """``values`` as a prompt lists them: commas, and "or" before the last."""
    return f"{', '.join(values[:-1])} or {values[-1]}"


def render_prompt(
    tier: Tier, attempts: Sequence[Attempt], order: Order, *, mode: Mode, names: Names, own: bool = False
) -> str:
    """The prompt for ``attempts`` and the new ``order``, drawn with the default names and written in ``names``;
    ``own`` says the attempts are the model's own earlier answers instead of random picks."""
    wording = names.wording
    fields = wording.fields.format(sizes=spoken_list(names.sizes), colors=spoken_list(names.colors))
    lines = [
        wording.intro.format(routes=", ".join(names.routes)),
        "",
        f"The rule: {wording.rule_text[tier]}",
        "",
        f"{fields} {wording.own if own else wording.drawn} {wording.meaning}",
        "",
        wording.heading,
    ]
    if not attempts:
        lines.append("none")
    for number, attempt in enumerate(attempts, start=1):
        lines.append(
            wording.attempt.format(
                number=number,
                order=wording.describe(names.order(attempt.order)),
                route=names.route(attempt.route),
                mark=wording.right if attempt.right else wording.wrong,
            )
        )
    lines += ["", wording.new_order.format(order=wording.describe(names.order(order))), "", wording.question]
    if mode == "direct":
        lines.append(wording.direct_line)
    return "\n".join(lines)


def _item_fields(item: Item, shown: Sequence[Attempt], perfect: Mapping[str, float], names: Names) -> dict:
    """The fields every row of ``item`` carries, in ``names``: its ids, the routes in prompt order, the hidden rule's
    route, the perfect reader's probabilities, and the attempts shown and the new order."""
    return {
        "item_id": item.item_id,
        "rule_id": item.rule_id,
        "tier": item.rule.tier,
        "routes": list(names.routes),
        "answer": names.route(item.rule.route(item.order)),
        "perfect": {names.route(route): probability for route, probability in perfect.items()},
        "attempts": [
            {
                **asdict(names.order(attempt.order)),
                "route": names.route(attempt.route),
                "mark": "right" if attempt.right else "wrong",
            }
            for attempt in shown
        ],
        "order": asdict(names.order(item.order)),
    }


def label_route(perfect: Mapping[str, float], *, seed: int, item_id: str) -> str:
    """The perfect reader's pick: its likeliest route, a tie broken by a draw seeded by ``seed`` and the item. List
    order never breaks a tie, since that would teach a preference for the first route listed."""
    top = max(perfect.values())
    tied = [route for route, probability in perfect.items() if probability == top]
    return random.Random(f"mark-reading-label/{seed}/{item_id}").choice(tied)


def _worked_examples(attempts_per_item: int, *, mode: Mode, names: Names) -> dict[Tier, list[list[dict]]]:
    """Per tier, the worked examples a few-shot row draws from: each a true-marks prompt and the perfect reader's pick
    as the answer, over the rules of :data:`SHOT_SEED` from :data:`SHOT_FIRST_RULE` on."""
    pool = draw_items(
        SHOT_SEED,
        rules_per_tier=SHOT_POOL_RULES,
        items_per_rule=1,
        attempts_per_item=attempts_per_item,
        first_rule=SHOT_FIRST_RULE,
    )
    examples: dict[Tier, list[list[dict]]] = {tier: [] for tier in TIERS}
    for shot in pool:
        tier = shot.rule.tier
        perfect = route_probabilities(tier, shot.attempts, shot.order)
        label = label_route(perfect, seed=SHOT_SEED, item_id=shot.item_id)
        examples[tier].append(
            [
                {"role": "user", "content": render_prompt(tier, shot.attempts, shot.order, mode=mode, names=names)},
                {"role": "assistant", "content": f"\\boxed{{{names.route(label)}}}"},
            ]
        )
    return examples


def build_rows(items: Sequence[Item], *, mode: Mode, names: Names = NAMES["default"], shots: int = 0) -> list[dict]:
    """Three rows per item, one per marks condition, with the same ``answer``: the hidden rule's route. ``perfect`` is
    the perfect reader's route probabilities from the true marks (from no attempts in the ``none`` condition), the
    reference a flipped row is scored against too. ``followed_routes`` is filled on flipped rows only. With ``shots``,
    each item's rows open with that many worked examples of its tier as earlier turns, drawn by a generator seeded by
    the item, so its three marks conditions differ only in the question."""
    examples = _worked_examples(len(items[0].attempts), mode=mode, names=names) if shots else {}
    rows = []
    for item in items:
        tier = item.rule.tier
        perfect = {
            "true": route_probabilities(tier, item.attempts, item.order),
            "none": route_probabilities(tier, (), item.order),
        }
        opening = []
        if shots:
            for example in random.Random(f"mark-reading-shots/{item.item_id}").sample(examples[tier], shots):
                opening += example
        for marks in ITEM_MARKS:
            shown = shown_attempts(item, marks)
            prompt = render_prompt(tier, shown, item.order, mode=mode, names=names)
            rows.append(
                {
                    "id": f"{item.item_id}/{marks}",
                    "marks": marks,
                    "mode": mode,
                    "prompt": [*opening, {"role": "user", "content": prompt}],
                    "followed_routes": [names.route(route) for route in followed_routes(item)]
                    if marks == "flipped"
                    else [],
                    **_item_fields(item, shown, perfect["none" if marks == "none" else "true"], names),
                }
            )
    return rows


def build_noisy_rows(
    items: Sequence[Item], *, flip_rate: float, mode: Mode, names: Names = NAMES["default"]
) -> list[dict]:
    """One ``noisy`` row per item: each mark inverted with probability ``flip_rate`` as :func:`shown_attempts` draws
    it, in a prompt worded as for true marks, and ``perfect`` the reader that knows the rate."""
    rows = []
    for item in items:
        tier = item.rule.tier
        shown = shown_attempts(item, "noisy", flip_rate=flip_rate)
        perfect = route_probabilities(tier, shown, item.order, flip_rate=flip_rate)
        rows.append(
            {
                "id": f"{item.item_id}/noisy-{flip_rate:g}",
                "marks": "noisy",
                "flip_rate": flip_rate,
                "mode": mode,
                "prompt": [
                    {"role": "user", "content": render_prompt(tier, shown, item.order, mode=mode, names=names)}
                ],
                "followed_routes": [],
                **_item_fields(item, shown, perfect, names),
            }
        )
    return rows


def episode_opening(item: Item, *, names: Names) -> str:
    """The first turn of an own-memory episode on ``item``: no answers yet, and its first order as the question."""
    return render_prompt(item.rule.tier, (), item.attempts[0].order, mode="direct", names=names, own=True)


def episode_spec(seed: int, item: Item) -> str:
    """What an episode training row carries for the environment to draw its episode again: the seed, the tier, the
    rule's index and the number of orders, as JSON."""
    tier, rule = item.rule_id.rsplit("-", 1)
    return json.dumps({"seed": seed, "tier": tier, "rule": int(rule), "orders": len(item.attempts)})


def item_job(item: Item, jobs: Sequence[TrainingJob]) -> TrainingJob:
    """The job of ``jobs`` an SFT row writes ``item`` in: each in turn by the item's rule index, so every tier holds
    each job's share."""
    return jobs[int(item.rule_id.rsplit("-", 1)[1]) % len(jobs)]


def build_sft_rows(items: Sequence[Item], *, seed: int, jobs: Sequence[TrainingJob] = ("default",)) -> list[dict]:
    """One SFT row per item, in the job :func:`item_job` gives it: the direct-mode prompt with true marks as the user
    turn, and the perfect reader's pick in ``\\boxed{}`` as the assistant turn. ``label`` is that pick and ``answer``
    the hidden rule's route, both in the job's names."""
    rows = []
    for item in items:
        names = NAMES[item_job(item, jobs)]
        tier = item.rule.tier
        fields = _item_fields(item, item.attempts, route_probabilities(tier, item.attempts, item.order), names)
        label = label_route(fields["perfect"], seed=seed, item_id=item.item_id)
        prompt = render_prompt(tier, item.attempts, item.order, mode="direct", names=names)
        rows.append(
            {
                "id": item.item_id,
                "messages": [
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": f"\\boxed{{{label}}}"},
                ],
                "label": label,
                **fields,
            }
        )
    return rows


def write_rows(path: Path, rows: Sequence[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        for row in rows:
            file.write(json.dumps(row) + "\n")


def read_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def as_drawn(row: dict) -> dict:
    """``row``'s tier, attempts and new order in the names every item is drawn in, so that items written in any name
    set compare by what they are. The name set is the one whose routes the row lists; raises when none does."""
    names = next((names for names in NAMES.values() if list(names.routes) == row["routes"]), None)
    if names is None:
        raise ValueError(
            f"row {row['id']} lists routes {row['routes']} that no name set holds, so its items cannot be compared "
            "with drawn items: pass rows prepare_mark_reading.py wrote"
        )

    def order(fields: Mapping) -> dict:
        return {
            **fields,
            "sender": SENDER_POOL[names.senders.index(fields["sender"])],
            "size": SIZES[names.sizes.index(fields["size"])],
            "color": COLORS[names.colors.index(fields["color"])],
        }

    attempts = [
        {**order(attempt), "route": ROUTES[names.routes.index(attempt["route"])]} for attempt in row["attempts"]
    ]
    return {"tier": row["tier"], "attempts": attempts, "order": order(row["order"])}


def perfect_reader_accuracy(rows: Sequence[dict], marks: Marks = "true") -> dict[Tier, float]:
    """The perfect reader's expected accuracy per tier on the rows of ``marks``: the mean of its top route
    probability."""
    accuracy = {}
    for tier in TIERS:
        tops = [max(row["perfect"].values()) for row in rows if row["tier"] == tier and row["marks"] == marks]
        if tops:
            accuracy[tier] = sum(tops) / len(tops)
    return accuracy


def prepare_rows(
    output_path: Path,
    *,
    seed: int,
    mode: Mode,
    names: Names,
    rules_per_tier: int,
    items_per_rule: int,
    attempts_per_item: int,
    shots: int = 0,
    flip_rate: float | None = None,
) -> str:
    """Write the rows of every item marks condition to ``output_path``, or with ``flip_rate`` the noisy rows only;
    return the perfect reader's accuracy per tier, each true-marks tier below :data:`MIN_PERFECT_ACCURACY` flagged,
    and the shown prompt of each tier's first item. Raises on :data:`TRAINING_SEED`."""
    reject_training_seed(seed)
    items = draw_items(
        seed, rules_per_tier=rules_per_tier, items_per_rule=items_per_rule, attempts_per_item=attempts_per_item
    )
    if flip_rate is None:
        rows = build_rows(items, mode=mode, names=names, shots=shots)
        marks, conditions = "true", f"{len(ITEM_MARKS)} marks conditions"
        reader = "Perfect reader's expected accuracy on true marks:"
    else:
        if shots:
            raise ValueError("noisy rows take no worked examples")
        rows = build_noisy_rows(items, flip_rate=flip_rate, mode=mode, names=names)
        marks, conditions = "noisy", f"marks flipped at a rate of {flip_rate:g}"
        reader = f"Expected accuracy of the reader that knows the flip rate of {flip_rate:g}:"
    write_rows(output_path, rows)
    with_shots = f", each after {shots} worked examples of its tier" if shots else ""
    lines = [f"Wrote {len(rows)} {mode}-mode rows ({len(items)} items, {conditions}{with_shots}) to {output_path}", ""]
    lines.append(reader)
    for tier, accuracy in perfect_reader_accuracy(rows, marks).items():
        flag = f"  BELOW {MIN_PERFECT_ACCURACY}" if marks == "true" and accuracy < MIN_PERFECT_ACCURACY else ""
        lines.append(f"  {tier:<10} {accuracy:.3f}{flag}")
    for tier in TIERS:
        row = next(row for row in rows if row["tier"] == tier and row["marks"] == marks)
        lines += [
            "",
            f"--- {row['id']} (answer {row['answer']}, perfect {row['perfect']}) ---",
            row["prompt"][-1]["content"],
        ]
    return "\n".join(lines)


def prepare_training_rows(
    output_path: Path,
    *,
    kind: TrainingKind,
    seed: int,
    rules_per_tier: int,
    items_per_rule: int,
    attempts_per_item: int,
    exclude: Sequence[Path],
    first_rule: int = 0,
    jobs: Sequence[TrainingJob] = ("default",),
) -> str:
    """Write the training rows of ``kind`` to ``output_path`` unless they overlap the eval rows of any ``exclude`` file;
    return a per-tier summary and the overlap found per file. SFT rows are spread over ``jobs``; rl and episode rows
    ask in the default job only. Items are compared as drawn, whatever names either file writes them in. Raises on a
    seed other than :data:`TRAINING_SEED`, on an exact or near duplicate, without an ``exclude`` file, and on ``jobs``
    other than the default for rl or episode rows."""
    if seed != TRAINING_SEED:
        raise ValueError(
            f"training rows come from seed {TRAINING_SEED}, the one seed eval draws refuse; got seed {seed}. Pick "
            "rules no other training draw takes with --first_rule"
        )
    if not exclude:
        raise ValueError("training rows need the eval rows files they must not overlap: pass at least one --exclude")
    single_default = tuple(jobs) == ("default",)
    if kind != "sft" and not single_default:
        raise ValueError(f"{kind} rows ask in the default job only; --jobs spreads sft rows over jobs")
    if len(set(jobs)) != len(jobs):
        raise ValueError(f"--jobs names a job twice: {list(jobs)}")
    items = draw_items(
        seed,
        rules_per_tier=rules_per_tier,
        items_per_rule=items_per_rule,
        attempts_per_item=attempts_per_item,
        first_rule=first_rule,
    )
    if kind == "sft":
        rows = build_sft_rows(items, seed=seed, jobs=jobs)
    else:
        rows = [row for row in build_rows(items, mode="direct") if row["marks"] == "true"]
    if kind == "episode":
        # The item's own question and its reader belong to the rl row; an episode asks its orders in turn.
        dropped = ("answer", "perfect", "followed_routes", "marks", "mode")
        rows = [
            {
                **{key: value for key, value in row.items() if key not in dropped},
                "prompt": [{"role": "user", "content": episode_opening(item, names=NAMES["default"])}],
                "episode": episode_spec(seed, item),
            }
            for row, item in zip(rows, items, strict=True)
        ]
    drawn_rows = [as_drawn(row) for row in rows]
    lines = []
    for path in exclude:
        overlap = find_overlap(drawn_rows, [as_drawn(row) for row in read_rows(path)])
        lines.append(
            f"  {path}: {overlap.eval_items} eval items, {overlap.exact} repeated, "
            f"at most {overlap.most_shared} attempts shared with one training item"
        )
        if overlap.exact or overlap.most_shared >= NEAR_DUPLICATE_ATTEMPTS:
            raise ValueError(
                f"the {kind} rows of seed {seed} overlap {path}: {overlap.exact} items repeated, up to "
                f"{overlap.most_shared} attempts shared (limit {NEAR_DUPLICATE_ATTEMPTS}). Draw them from another seed."
            )
    write_rows(output_path, rows)
    shape = f"episodes of {attempts_per_item} orders" if kind == "episode" else "items"
    summary = [
        f"Wrote {len(rows)} {kind} rows ({len(items)} {shape} from rule {first_rule}, true marks, direct mode) to "
        f"{output_path}",
        "",
    ]
    if not single_default:
        shares = collections.Counter(item_job(item, jobs) for item in items)
        summary += ["Rows per job: " + ", ".join(f"{job} {shares[job]}" for job in jobs), ""]
    if kind == "episode":
        summary.append("Per tier: episodes, each graded by the share of its orders answered right:")
        for tier in TIERS:
            summary.append(f"  {tier:<10} {sum(row['tier'] == tier for row in rows)}")
    elif kind == "sft":
        summary.append("Per tier: labels equal to the hidden rule's route, and items whose perfect reader ties:")
        for tier in TIERS:
            tier_rows = [row for row in rows if row["tier"] == tier]
            agree = sum(row["label"] == row["answer"] for row in tier_rows) / len(tier_rows)
            ties = sum(list(row["perfect"].values()).count(max(row["perfect"].values())) > 1 for row in tier_rows)
            summary.append(f"  {tier:<10} {agree:.3f} agree, {ties / len(tier_rows):.3f} tied")
    else:
        summary.append("Per tier: the perfect reader's expected accuracy, the highest mean reward a policy can reach:")
        for tier, accuracy in perfect_reader_accuracy(rows).items():
            summary.append(f"  {tier:<10} {accuracy:.3f}")
    return "\n".join([*summary, "", "Overlap by item content (attempts and new order):", *lines])
