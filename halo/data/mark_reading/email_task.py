"""The email job, a test job no model trained on: each order reaches the prompt as an email that a writer model wrote
from the order's four values, in a plain style or a varied one, checked to state each value and no other. Rules,
attempts, marks and the perfect reader are the order job's, so the perfect reader still works on the values while the
model reads the text, and the rows score like the gate's."""

import itertools
import random
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Literal

from halo.data.mark_reading.items import (
    ITEM_MARKS,
    MIN_PERFECT_ACCURACY,
    ORDER_WORDING,
    RULE_TEXT,
    Item,
    Mode,
    build_rows,
    draw_items,
    perfect_reader_accuracy,
    read_rows,
    reject_training_seed,
    spoken_list,
    write_rows,
)
from halo.data.mark_reading.rules import COLORS, MAX_WEIGHT_KG, MIN_WEIGHT_KG, ROUTES, SENDER_POOL, SIZES, Order

EMAIL_REQUEST = (
    "Write a short email, two to four sentences, from a customer who is sending a parcel, and sign it with the "
    'customer\'s name, {sender}. Give the parcel\'s size as "size {size}", its color as "{color}" and its weight as '
    '"{weight} kg". Write your own sentences rather than repeating these instructions. Mention no other size, color, '
    "number, date or person's name, and nothing about routes or delivery options. Reply with the email text only, "
    "with no subject line."
)
# A varied email's brief, drawn from its order alone: a tone, a length, the order of the four values and one or two
# asides that do not bear on the route.
VARIED_EMAIL_REQUEST = (
    "Write an email from a customer who is sending a parcel. Make its tone {tone} and make it {sentences} sentences "
    "long. Give these four facts in this order, each value word for word: {facts}. Also include {asides}. Write your "
    "own sentences rather than repeating these instructions. Name no other person, size, color or weight, write no "
    "number other than the weight except in a time or a date, and name no route or delivery option. Reply with the "
    "email text only, with no subject line."
)
VARIED_TONES = ("formal", "casual", "rushed", "apologetic", "chatty")
VARIED_SENTENCES = range(2, 7)
VARIED_ASIDES = (
    "a greeting",
    "the reason for sending the parcel",
    "a wish about how the parcel is picked up",
    "a pickup time",
    "a date",
)
EmailStyle = Literal["plain", "varied"]
EMAIL_REQUESTS: dict[EmailStyle, str] = {"plain": EMAIL_REQUEST, "varied": VARIED_EMAIL_REQUEST}
EMAIL_FIELDS = (
    "Each order arrives as a customer's email, which gives its sender, a size ({sizes}), a color ({colors}) and a "
    "weight in whole kg. The orders below were drawn at random."
)
_SENDERS = re.compile(r"\b(" + "|".join(SENDER_POOL) + r")\b")
_SIZES = re.compile(r"\b(" + "|".join(SIZES) + r")\b")
_COLORS = re.compile(r"\b(" + "|".join(COLORS) + r")\b", re.IGNORECASE)
_NUMBERS = re.compile(r"\d+(?:[.,]\d+)?")
# Size and color words an email may use only for the order's own value; any other names another size or color.
_SIZE_IN_WORDS = {"small": {"S"}, "medium": {"M"}, "large": {"L", "XL"}, "extra large": {"XL"}}
_COLOR_IN_WORDS = {"grey": "gray"}
_SIZE_WORDS = re.compile(r"\b(extra[ -]large|extra[ -]small|small|medium|large|XXS|XS|XXL|XXXL)\b", re.IGNORECASE)
_COLOR_WORDS = re.compile(
    r"\b(red|blue|green|yellow|orange|purple|violet|pink|brown|black|white|grey|silver|gold|golden|navy|beige|"
    r"turquoise|cyan|magenta|maroon|olive|cream|ivory|lavender|crimson|scarlet|indigo|aqua|peach|tan)\b",
    re.IGNORECASE,
)
_ROUTE_NAMES = re.compile(r"\b(" + "|".join(ROUTES) + r")s?\b", re.IGNORECASE)
_KG = re.compile(r"(\d+(?:[.,]\d+)?)\s?(?:kg|kgs|kilos?|kilograms?)\b", re.IGNORECASE)
_KG_UNITS = re.compile(r"(?<![^\W\d_])(?:kgs?|kilos?|kilograms?)\b", re.IGNORECASE)
_OTHER_UNITS = re.compile(r"\d+(?:[.,]\d+)?\s?(?:lbs?|pounds?|grams?|g|oz|ounces?|tons?|tonnes?)\b", re.IGNORECASE)
_MONTH = (
    r"(?:January|February|March|April|May|June|July|August|September|October|November|December"
    r"|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec)(?!\w)\.?"
)
_DAY = r"\d{1,2}(?:st|nd|rd|th)?"
_YEAR = r"(?:,?\s\d{4})?"
_CLOCK = r"\d{1,2}(?::\d{2})?"
_TIME_OR_DATE = re.compile(
    rf"\b{_CLOCK}(?:\s?(?:-|–|to|and)\s?{_CLOCK})?\s?(?i:a\.?m\.?|p\.?m\.?)(?!\w)"
    r"|\b\d{1,2}:\d{2}\b"
    r"|\b\d{1,2}\s?o'clock\b"
    rf"|\b{_MONTH}\s{_DAY}{_YEAR}\b"
    rf"|\b{_DAY}\s(?:of\s)?{_MONTH}{_YEAR}"
    r"|\b(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day,?\s(?:the\s)?\d{1,2}(?:st|nd|rd|th)\b"
    r"|(?<=\bthe\s)\d{1,2}(?:st|nd|rd|th)\b(?=\s*[.,;!?)]|\s*$|\sof\b)"
    r"|\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b"
    r"|\b\d{4}-\d{2}-\d{2}\b"
)


def all_orders() -> list[Order]:
    """Every order the draw can make, so one emails file serves every seed."""
    weights = range(MIN_WEIGHT_KG, MAX_WEIGHT_KG + 1)
    return [Order(*values) for values in itertools.product(SENDER_POOL, SIZES, COLORS, weights)]


def _varied_brief(order: Order) -> dict[str, str]:
    """The tone, length, fact order and asides of ``order``'s varied email, seeded by the order so a rerun asks the same."""
    rng = random.Random(f"{order.sender}|{order.size}|{order.color}|{order.weight_kg}")
    facts = [
        f"the customer's name, {order.sender}",
        f"the size, {order.size}",
        f"the color, {order.color}",
        f"the weight, {order.weight_kg} kg",
    ]
    rng.shuffle(facts)
    asides = rng.sample(VARIED_ASIDES, rng.choice((1, 2)))
    return {
        "tone": rng.choice(VARIED_TONES),
        "sentences": str(rng.choice(VARIED_SENTENCES)),
        "facts": "; ".join(facts),
        "asides": " and ".join(asides),
    }


def email_request(order: Order, style: EmailStyle) -> str:
    """What the writer is asked for ``order``: the plain request, or the varied one filled with the order's brief."""
    if style == "plain":
        return EMAIL_REQUEST.format(sender=order.sender, size=order.size, color=order.color, weight=order.weight_kg)
    return VARIED_EMAIL_REQUEST.format(**_varied_brief(order))


def has_time_or_date(email: str) -> bool:
    """Whether ``email`` holds a clock time or a date, the only places a number other than the weight may stand."""
    return _TIME_OR_DATE.search(_KG.sub(" ", email)) is not None


def order_of(fields: Mapping) -> Order:
    """The order a row's attempt, a row's new order or a stored email names by its fields."""
    return Order(fields["sender"], fields["size"], fields["color"], fields["weight_kg"])


def check_email(email: str, order: Order) -> str | None:
    """Why ``email`` does not state ``order``, or ``None`` when it does: it names the sender and no other sender of
    the pool, the size as a capital S, M, L or XL and no other size in letters or words, the color and no other color
    word, and no route; it gives the weight as "N kg" and no other weight in any unit or in words; and every other number is part
    of a clock time or a date."""
    found = {
        "sender": set(_SENDERS.findall(email)),
        # A time's "A.M." or "P.M." is not size M.
        "size": set(_SIZES.findall(_TIME_OR_DATE.sub(" ", email))),
        "color": {color.lower() for color in _COLORS.findall(email)},
        "route": {route.capitalize() for route in _ROUTE_NAMES.findall(email)},
        "weight": set(_KG.findall(email)),
    }
    wanted = {
        "sender": {order.sender},
        "size": {order.size},
        "color": {order.color},
        "route": set(),
        "weight": {str(order.weight_kg)},
    }
    for field, values in found.items():
        if values != wanted[field]:
            return f"{field}: names {sorted(values)}, not {sorted(wanted[field])}"
    if not re.search(rf"\b{order.weight_kg}\s?kg\b", email):
        return f"weight: no '{order.weight_kg} kg'"
    if words := [
        w for w in _SIZE_WORDS.findall(email) if order.size not in _SIZE_IN_WORDS.get(w.lower().replace("-", " "), ())
    ]:
        return f"size: names {words} in words, not size {order.size}"
    if words := [w for w in _COLOR_WORDS.findall(email) if _COLOR_IN_WORDS.get(w.lower()) != order.color]:
        return f"color: names {words} besides {order.color}"
    if len(_KG_UNITS.findall(email)) > len(_KG.findall(email)):
        return "weight: names a weight in words"
    if other := _OTHER_UNITS.findall(email):
        return f"weight: names {other} besides '{order.weight_kg} kg'"
    if numbers := _NUMBERS.findall(_TIME_OR_DATE.sub(" ", _KG.sub(" ", email))):
        return f"number: names {sorted(set(numbers))}, which is neither the weight nor in a time or a date"
    return None


def read_emails(path: Path) -> dict[Order, str]:
    """The stored emails by order. Raises on an email that fails :func:`check_email`."""
    emails = {}
    for record in read_rows(path):
        order = order_of(record)
        reason = check_email(record["email"], order)
        if reason is not None:
            raise ValueError(f"{path}: the email for {order} fails the check ({reason})")
        emails[order] = record["email"]
    return emails


def _quoted(email: str) -> list[str]:
    return [f"> {line}" if line else ">" for line in email.strip().splitlines()]


def render_email_prompt(row: Mapping, emails: Mapping[Order, str], *, mode: Mode) -> str:
    """The prompt of an order-job row in the default names, each order shown as its email; the rest is the order
    job's wording."""
    wording = ORDER_WORDING
    fields = EMAIL_FIELDS.format(sizes=spoken_list(SIZES), colors=spoken_list(COLORS))
    lines = [
        wording.intro.format(routes=", ".join(row["routes"])),
        "",
        f"The rule: {RULE_TEXT[row['tier']]}",
        "",
        f"{fields} {wording.drawn} {wording.meaning}",
        "",
        wording.heading,
    ]
    if not row["attempts"]:
        lines.append("none")
    for number, attempt in enumerate(row["attempts"], start=1):
        lines += [
            f"{number}. Email:",
            *_quoted(emails[order_of(attempt)]),
            f"Route: {attempt['route']}. Mark: {attempt['mark']}.",
        ]
    lines += ["", "New order, by email:", *_quoted(emails[order_of(row["order"])]), "", wording.question]
    if mode == "direct":
        lines.append(wording.direct_line)
    return "\n".join(lines)


def build_email_rows(items: Sequence[Item], emails: Mapping[Order, str], *, mode: Mode) -> list[dict]:
    """The order job's rows of ``items`` in the default names, each prompt rewritten with every order as its email.
    Raises naming the orders that have no email."""
    rows = build_rows(items, mode=mode)
    needed = {order_of(fields) for row in rows for fields in (*row["attempts"], row["order"])}
    missing = sorted(needed - set(emails), key=str)
    if missing:
        raise ValueError(f"{len(missing)} orders have no email, such as {missing[:3]}; write the emails first")
    for row in rows:
        row["prompt"] = [{"role": "user", "content": render_email_prompt(row, emails, mode=mode)}]
    return rows


def prepare_email_rows(
    output_path: Path,
    emails_path: Path,
    *,
    seed: int,
    mode: Mode,
    rules_per_tier: int,
    items_per_rule: int,
    attempts_per_item: int,
) -> str:
    """Write the email rows of ``seed`` to ``output_path``; return the perfect reader's accuracy per tier on true marks,
    flagged below :data:`MIN_PERFECT_ACCURACY`, and the first true-marks prompt. Raises on the training seed."""
    reject_training_seed(seed)
    items = draw_items(
        seed, rules_per_tier=rules_per_tier, items_per_rule=items_per_rule, attempts_per_item=attempts_per_item
    )
    rows = build_email_rows(items, read_emails(emails_path), mode=mode)
    write_rows(output_path, rows)
    lines = [
        f"Wrote {len(rows)} {mode}-mode email rows ({len(items)} items, {len(ITEM_MARKS)} marks conditions) to "
        f"{output_path}",
        "",
    ]
    lines.append("Perfect reader's expected accuracy on true marks:")
    for tier, accuracy in perfect_reader_accuracy(rows).items():
        flag = f"  BELOW {MIN_PERFECT_ACCURACY}" if accuracy < MIN_PERFECT_ACCURACY else ""
        lines.append(f"  {tier:<10} {accuracy:.3f}{flag}")
    first = next(row for row in rows if row["marks"] == "true")
    lines += ["", f"--- {first['id']} (answer {first['answer']}) ---", first["prompt"][-1]["content"]]
    return "\n".join(lines)
