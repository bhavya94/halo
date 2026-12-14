#!/usr/bin/env python
"""The email job: the check passes an email that states an order's four values, with a time or a date at most beside
them, and refuses one that leaves a value out, names another, names a route or adds a number; the varied request gives
each order its own seeded tone, length, fact order and asides; the writer stores only checked emails, asks a refused
order again under a new seed, resumes by order and refuses a file of another writer, request or style; the rows are the
order job's rows with every order shown as its email, and refuse an order with no email and the training seed."""

import asyncio
import json
import re

import pytest

from halo.data.mark_reading.email_task import (
    EMAIL_REQUEST,
    VARIED_ASIDES,
    VARIED_EMAIL_REQUEST,
    VARIED_SENTENCES,
    VARIED_TONES,
    all_orders,
    build_email_rows,
    check_email,
    email_request,
    has_time_or_date,
    prepare_email_rows,
    read_emails,
)
from halo.data.mark_reading.items import TRAINING_SEED, build_rows, draw_items, read_rows
from halo.data.mark_reading.rules import COLORS, MAX_WEIGHT_KG, MIN_WEIGHT_KG, SENDER_POOL, SIZES, Order
from halo.entrypoints import mark_reading_emails
from halo.entrypoints.mark_reading_emails import write_order_emails
from tests.common.fake_chat_client import FakeChatClient, fake_completion

_ORDER = Order("Kelva", "XL", "teal", 12)
_GOOD = "Hi, this is Kelva. I'm sending a size XL parcel. It is teal and weighs 12 kg. Thanks!"
_DRAW = {"rules_per_tier": 2, "items_per_rule": 1, "attempts_per_item": 5}


def _email(order: Order) -> str:
    return f"Hello, {order.sender} here. My parcel is size {order.size}, {order.color}, {order.weight_kg} kg."


def test_all_orders_lists_every_value_combination_once():
    orders = all_orders()
    assert len(orders) == len(set(orders)) == len(SENDER_POOL) * len(SIZES) * len(COLORS) * MAX_WEIGHT_KG
    assert {order.weight_kg for order in orders} == set(range(MIN_WEIGHT_KG, MAX_WEIGHT_KG + 1))


def test_the_check_passes_an_email_that_states_every_value_and_no_other():
    assert check_email(_GOOD, _ORDER) is None
    assert check_email(_GOOD.replace("12 kg", "12kg"), _ORDER) is None
    assert check_email(_GOOD.replace("teal", "Teal"), _ORDER) is None
    assert check_email(_GOOD + " It is extra large.", _ORDER) is None
    assert check_email(_GOOD + " A large one.", _ORDER) is None
    assert (
        check_email("Fenna here: size S, small and gray (grey to some), 3 kg.", Order("Fenna", "S", "gray", 3)) is None
    )


@pytest.mark.parametrize(
    ("email", "field"),
    [
        (_GOOD.replace("Kelva", "a customer"), "sender"),
        (_GOOD + " Orrin says hello.", "sender"),
        (_GOOD.replace("size XL", "an extra large"), "size"),
        (_GOOD.replace("size XL", "size XL, not L,"), "size"),
        (_GOOD.replace("teal", "grey"), "color"),
        (_GOOD + " The box was amber before.", "color"),
        (_GOOD.replace("12 kg", "twelve kilograms"), "weight"),
        (_GOOD + " Order 4471.", "number"),
        (_GOOD.replace("12 kg", "12 pounds"), "weight"),
        (_GOOD + " It is fairly small for its weight.", "size"),
        (_GOOD + " It is not the XXL one.", "size"),
        (_GOOD + " It is wrapped in brown paper.", "color"),
        (_GOOD + " The box alone is 2 kg.", "weight"),
        (_GOOD + " That is about 26 lbs.", "weight"),
        (_GOOD + " Twelve kilos in all.", "weight"),
        (_GOOD + " Please send it by Pear.", "route"),
        (_GOOD + " It is full of limes.", "route"),
        (_GOOD + " I have 3 boxes.", "number"),
        (_GOOD + " Pick it up at 10 am from flat 4.", "number"),
        (_GOOD + " It must arrive within 2 days.", "number"),
        (_GOOD + " Leave it on the 3rd floor.", "number"),
    ],
)
def test_the_check_refuses_an_email_that_leaves_out_or_adds_a_value(email, field):
    reason = check_email(email, _ORDER)
    assert reason is not None and reason.startswith(f"{field}:")


def test_a_size_word_must_fit_the_size_letter():
    order = Order("Bram", "L", "teal", 4)
    assert check_email("Bram here: size L, a large teal box, 4 kg.", order) is None
    reason = check_email("Bram here: size L, an extra large teal box, 4 kg.", order)
    assert reason is not None and reason.startswith("size:")


@pytest.mark.parametrize(
    "aside",
    [
        " Please collect it at 10:30 on 14 March 2026.",
        " Pickup between 2 and 4 pm on Friday the 13th would suit me.",
        " Could you come by at 9 A.M. on 12/03?",
        " I'm free on December 3rd, 2026 from 8 o'clock.",
        " It is my aunt's birthday on 2026-12-24.",
        " Please pick it up today, the 14th.",
        " Please collect it on the 12th of March 2026.",
    ],
)
def test_the_check_passes_a_time_or_a_date_beside_the_four_values(aside):
    assert check_email(_GOOD + aside, _ORDER) is None
    assert has_time_or_date(_GOOD + aside)


def test_the_weight_is_not_counted_as_a_time_or_a_date():
    assert not has_time_or_date(_GOOD)
    assert not has_time_or_date("It weighs 12 kg, so please pick it up today.")


def test_the_varied_request_gives_each_order_its_own_seeded_brief():
    orders = all_orders()
    requests = [email_request(order, "varied") for order in orders]
    assert requests == [email_request(order, "varied") for order in orders]
    assert email_request(_ORDER, "plain") == EMAIL_REQUEST.format(sender="Kelva", size="XL", color="teal", weight=12)
    for order, request in zip(orders[:200], requests, strict=False):
        for fact in (
            f"name, {order.sender}",
            f"size, {order.size}",
            f"color, {order.color}",
            f"weight, {order.weight_kg} kg",
        ):
            assert request.count(fact) == 1, (fact, request)
    briefs = [
        re.search(
            r"tone (\w+) and make it (\d) sentences.*order, each value word for word: (.*?)\. Also include (.*?)\. Write",
            r,
        )
        for r in requests
    ]
    assert {brief[1] for brief in briefs} == set(VARIED_TONES)
    assert {int(brief[2]) for brief in briefs} == set(VARIED_SENTENCES)
    assert len({tuple(fact.split(",")[0] for fact in brief[3].split("; ")) for brief in briefs}) == 24
    aside_counts = {sum(aside in brief[4] for aside in VARIED_ASIDES) for brief in briefs}
    assert aside_counts == {1, 2}
    assert all(request.startswith(VARIED_EMAIL_REQUEST.split("{")[0]) for request in requests)


class _Writer(FakeChatClient):
    """Answers with a wrong color on seed 0 for the listed senders and a checked email otherwise."""

    def __init__(self, wrong_first=()):
        super().__init__()
        self.requests: list[dict] = []
        self._wrong_first = set(wrong_first)

    async def _create(self, **kwargs):
        self.requests.append(kwargs)
        request = kwargs["messages"][0]["content"]
        plain = re.search(r'name, (\w+)\. .*"size (\w+)", its color as "(\w+)" and its weight as "(\d+) kg"', request)
        if plain:
            order = Order(plain[1], plain[2], plain[3], int(plain[4]))
        else:
            fact = {
                key: re.search(rf"the {key}, (\w+)", request)[1]
                for key in ("customer's name", "size", "color", "weight")
            }
            order = Order(fact["customer's name"], fact["size"], fact["color"], int(fact["weight"]))
        if order.sender in self._wrong_first and kwargs.get("seed") == 0:
            return fake_completion(_email(order).replace(order.color, "purple"))
        return fake_completion(_email(order))


def _write(path, client, **overrides):
    settings = {
        "style": "plain",
        "model": "writer",
        "temperature": 0.7,
        "max_tokens": 64,
        "tries": 2,
        "max_workers": 64,
    }
    return asyncio.run(write_order_emails(path, client=client, **{**settings, **overrides}))


def test_the_writer_stores_checked_emails_retries_a_refusal_and_resumes(tmp_path, monkeypatch):
    # Six orders of six senders: only the first sender's first email names the wrong color.
    orders = [order for order in all_orders() if (order.size, order.color, order.weight_kg) == ("S", "teal", 5)][:6]
    monkeypatch.setattr(mark_reading_emails, "all_orders", lambda: orders)
    path = tmp_path / "emails.jsonl"
    client = _Writer(wrong_first={orders[0].sender})
    summary = _write(path, client)
    assert summary.startswith(f"6 of 6 orders hold a checked email in {path}: 6 written now, 0 refused")
    tries = {record["sender"]: record["tries"] for record in read_rows(path)}
    assert tries == {order.sender: 2 if order == orders[0] else 1 for order in orders}
    assert read_emails(path) == {order: _email(order) for order in orders}
    assert {request["seed"] for request in client.requests} == {0, 1}
    first = client.requests[0]["messages"][0]["content"]
    assert first in {
        EMAIL_REQUEST.format(sender=o.sender, size=o.size, color=o.color, weight=o.weight_kg) for o in orders
    }
    rerun = _Writer()
    assert _write(path, rerun).startswith("6 of 6 orders hold a checked email")
    assert rerun.requests == []
    with pytest.raises(ValueError, match="another writer or another request"):
        _write(path, _Writer(), model="other-writer")
    records = read_rows(path)
    path.write_text("".join(json.dumps({**record, "request": "an older request"}) + "\n" for record in records))
    with pytest.raises(ValueError, match="another writer or another request"):
        _write(path, _Writer())


def test_the_varied_writer_asks_each_order_its_brief_and_refuses_a_plain_file(tmp_path, monkeypatch):
    orders = all_orders()[:4]
    monkeypatch.setattr(mark_reading_emails, "all_orders", lambda: orders)
    path = tmp_path / "emails.jsonl"
    client = _Writer()
    assert _write(path, client, style="varied").startswith("4 of 4 orders hold a checked email")
    asked = {request["messages"][0]["content"] for request in client.requests}
    assert asked == {email_request(order, "varied") for order in orders}
    assert {record["request"] for record in read_rows(path)} == {VARIED_EMAIL_REQUEST}
    with pytest.raises(ValueError, match="another writer or another request"):
        _write(path, _Writer(), style="plain")


def test_the_writer_refuses_an_order_whose_every_try_fails_the_check(tmp_path, monkeypatch):
    orders = all_orders()[:3]
    monkeypatch.setattr(mark_reading_emails, "all_orders", lambda: orders)
    path = tmp_path / "emails.jsonl"
    summary = _write(path, _Writer(wrong_first={order.sender for order in orders}), tries=1)
    assert "0 written now, 3 refused after 1 tries" in summary
    assert "color: names" in summary
    assert not path.exists() or read_rows(path) == []


def test_email_rows_are_the_order_rows_with_each_order_shown_as_its_email():
    items = draw_items(9, **_DRAW)
    emails = {order: _email(order) for order in all_orders()}
    rows = build_email_rows(items, emails, mode="direct")
    plain = build_rows(items, mode="direct")
    assert [{k: v for k, v in row.items() if k != "prompt"} for row in rows] == [
        {k: v for k, v in row.items() if k != "prompt"} for row in plain
    ]
    for row in rows:
        prompt = row["prompt"][-1]["content"]
        shown = [Order(a["sender"], a["size"], a["color"], a["weight_kg"]) for a in row["attempts"]]
        new = Order(**{key: row["order"][key] for key in ("sender", "size", "color", "weight_kg")})
        for number, (order, attempt) in enumerate(zip(shown, row["attempts"], strict=True), start=1):
            assert (
                f"{number}. Email:\n> {_email(order)}\nRoute: {attempt['route']}. Mark: {attempt['mark']}." in prompt
            )
        assert f"New order, by email:\n> {_email(new)}\n" in prompt
        assert "Order from" not in prompt


def test_email_rows_refuse_an_order_with_no_email_and_the_training_seed(tmp_path):
    items = draw_items(9, **_DRAW)
    some = {order: _email(order) for order in all_orders()[:10]}
    with pytest.raises(ValueError, match="have no email"):
        build_email_rows(items, some, mode="direct")
    path = tmp_path / "emails.jsonl"
    path.write_text("".join(json.dumps({**vars(o), "email": _email(o)}) + "\n" for o in all_orders()))
    with pytest.raises(ValueError, match="training"):
        prepare_email_rows(tmp_path / "rows.jsonl", path, seed=TRAINING_SEED, mode="direct", **_DRAW)
    summary = prepare_email_rows(tmp_path / "rows.jsonl", path, seed=9, mode="direct", **_DRAW)
    assert summary.startswith(f"Wrote 18 direct-mode email rows (6 items, 3 marks conditions) to {tmp_path}")
    assert len(read_rows(tmp_path / "rows.jsonl")) == 18


def test_stored_emails_that_fail_the_check_are_refused_on_read(tmp_path):
    path = tmp_path / "emails.jsonl"
    path.write_text(json.dumps({**vars(_ORDER), "email": _GOOD.replace("teal", "coral")}) + "\n")
    with pytest.raises(ValueError, match="fails the check"):
        read_emails(path)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
