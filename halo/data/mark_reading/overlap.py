"""Overlap between training items and eval items, by item content: every prompt shares the instruction text, so two
items are compared by what they show, the attempts and the new order."""

from collections import Counter, defaultdict
from collections.abc import Hashable, Sequence
from dataclasses import dataclass

# An eval item and a training item sharing this many attempts count as near duplicates: half of the gate's 16.
NEAR_DUPLICATE_ATTEMPTS = 8


@dataclass(frozen=True)
class Overlap:
    """``exact``: eval items whose content a training item repeats. ``most_shared``: the most attempts any training
    item shares with any eval item of its tier, counted with repeats."""

    eval_items: int
    exact: int
    most_shared: int


def _attempt(attempt: dict) -> Hashable:
    return (attempt["sender"], attempt["size"], attempt["color"], attempt["weight_kg"], attempt["route"])


def item_content(row: dict) -> Hashable:
    """What an item shows apart from the instruction text and the marks: its tier, each attempt's order and route in
    turn, and the new order. Rows of one item in any marks condition but ``none`` give the same content."""
    order = row["order"]
    new_order = (order["sender"], order["size"], order["color"], order["weight_kg"])
    return (row["tier"], tuple(_attempt(attempt) for attempt in row["attempts"]), new_order)


def find_overlap(training_rows: Sequence[dict], eval_rows: Sequence[dict]) -> Overlap:
    """Compares every eval item that shows attempts with every training item of its tier. ``none`` rows show only the
    new order, so they are left out: a new order repeats by chance and carries no attempt to learn from."""
    training = {item_content(row) for row in training_rows}
    holders: dict[Hashable, list[tuple[int, int]]] = defaultdict(list)
    for index, row in enumerate(training_rows):
        for attempt, count in Counter(_attempt(attempt) for attempt in row["attempts"]).items():
            holders[(row["tier"], attempt)].append((index, count))
    eval_items = {item_content(row): row for row in eval_rows if row["attempts"]}
    most_shared = 0
    for row in eval_items.values():
        shared: Counter[int] = Counter()
        for attempt, count in Counter(_attempt(attempt) for attempt in row["attempts"]).items():
            for index, training_count in holders.get((row["tier"], attempt), ()):
                shared[index] += min(count, training_count)
        if shared:
            most_shared = max(most_shared, max(shared.values()))
    return Overlap(
        eval_items=len(eval_items), exact=sum(content in training for content in eval_items), most_shared=most_shared
    )
