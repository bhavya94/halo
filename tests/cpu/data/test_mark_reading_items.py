#!/usr/bin/env python
"""The mark-reading generator: a seed fixes every row, the rows carry the hidden rule's answer and the marks of their
condition, the prompt states what the perfect reader assumes, each tier draws from the rule set it states, held-out
names rename every route and sender, the tickets job and each training job reword every line, a few-shot row opens
with worked examples of its tier, an SFT row answers with the perfect reader's pick in its job, an RL row is the
true-marks row, and a draw from a later rule holds the items a larger draw holds there."""

import collections
import hashlib
import json
import re

import pytest

from halo.data.mark_reading.items import (
    CLAIM_RULE_TEXT,
    DIRECT_LINE,
    FREIGHT_RULE_TEXT,
    ITEM_MARKS,
    MODES,
    NAME_SETS,
    NAMES,
    REPAIR_RULE_TEXT,
    RULE_TEXT,
    SHOT_FIRST_RULE,
    SHOT_POOL_RULES,
    SHOT_SEED,
    TICKET_RULE_TEXT,
    TRAINING_JOBS,
    TRAINING_SEED,
    Item,
    build_noisy_rows,
    build_rows,
    build_sft_rows,
    draw_items,
    episode_opening,
    followed_routes,
    item_job,
    prepare_rows,
    prepare_training_rows,
    read_rows,
    render_prompt,
    shown_attempts,
    write_rows,
)
from halo.data.mark_reading.posterior import route_probabilities
from halo.data.mark_reading.rules import (
    COLORS,
    MAX_WEIGHT_KG,
    MIN_CUTOFF_KG,
    ROUTES,
    RULE_CLASSES,
    SENDER_POOL,
    SIZES,
    TIERS,
    Attempt,
    LookupRule,
    Order,
    ThresholdRule,
    enumerate_rules,
)
from scripts.before_training.prepare_mark_reading import parse_args


def _rows(seed=7, rules_per_tier=3):
    return build_rows(
        draw_items(seed, rules_per_tier=rules_per_tier, items_per_rule=2, attempts_per_item=6), mode="free"
    )


# Digests of the prompts of a fixed small draw in the order job's wording, so a change to that wording, which every
# result so far was measured on, fails here.
_PINNED_PROMPTS = {
    ("direct", "default"): "99be5ce459e64820b3593a094bfa6688d1379478d2fa16ff7208742b6f27ce0a",
    ("direct", "heldout"): "a789ecab3db3adb4f672b9cc1edade1d812ebcfc62a5b753845865d49beee13a",
    ("free", "default"): "a30967943e978a749d221af7a841294f62cc70ef02787e9b1fdf10b14cd28ae2",
    ("free", "heldout"): "9415d16e2c6a6a7ab5acff68059979400ff44dec0263cf4f44a38b305c5c41b6",
}
_PINNED_SFT_MESSAGES = "c61ec7c2911899a61f8070b35c975eada3419b56cb84f48d3d4cb8daa0fa0dc9"


def _digest(value) -> str:
    return hashlib.sha256(json.dumps(value).encode()).hexdigest()


def test_maps_keyed_by_tier_or_name_set_cover_every_key():
    assert tuple(RULE_CLASSES) == TIERS
    assert tuple(RULE_TEXT) == TIERS
    assert tuple(TICKET_RULE_TEXT) == TIERS
    assert tuple(REPAIR_RULE_TEXT) == tuple(FREIGHT_RULE_TEXT) == tuple(CLAIM_RULE_TEXT) == TIERS
    assert tuple(NAMES) == NAME_SETS
    assert set(TRAINING_JOBS) < set(NAME_SETS) and not {"heldout", "tickets"} & set(TRAINING_JOBS)


def test_the_order_job_writes_its_pinned_prompts():
    items = draw_items(7, rules_per_tier=2, items_per_rule=1, attempts_per_item=5)
    for (mode, names), digest in _PINNED_PROMPTS.items():
        rows = build_rows(items, mode=mode, names=NAMES[names])
        assert _digest([row["prompt"] for row in rows]) == digest, (mode, names)
    assert _digest([row["messages"] for row in build_sft_rows(items, seed=7)]) == _PINNED_SFT_MESSAGES


def test_a_fixed_seed_writes_the_same_rows_and_another_seed_does_not():
    assert _rows(seed=7) == _rows(seed=7)
    assert _rows(seed=7) != _rows(seed=8)


def test_a_larger_draw_keeps_every_earlier_rule_and_item():
    small = {row["id"]: row for row in _rows(rules_per_tier=2)}
    large = {row["id"]: row for row in _rows(rules_per_tier=3)}
    assert small.keys() < large.keys()
    assert all(large[row_id] == row for row_id, row in small.items())


def test_a_draw_from_a_later_rule_holds_the_items_a_larger_draw_holds_from_there():
    draw = {"items_per_rule": 2, "attempts_per_item": 6}
    later = draw_items(7, rules_per_tier=2, first_rule=3, **draw)
    larger = {item.item_id: item for item in draw_items(7, rules_per_tier=5, **draw)}
    assert {item.rule_id.rsplit("-", 1)[1] for item in later} == {"0003", "0004"}
    assert all(larger[item.item_id] == item for item in later)


def test_an_rl_row_is_the_true_marks_row_with_the_hidden_rules_route(tmp_path):
    eval_path = tmp_path / "eval.jsonl"
    write_rows(eval_path, _rows(seed=9))
    output = tmp_path / "rl.jsonl"
    draw = {"rules_per_tier": 2, "items_per_rule": 1, "attempts_per_item": 16}
    summary = prepare_training_rows(output, kind="rl", seed=TRAINING_SEED, first_rule=4, exclude=[eval_path], **draw)
    items = draw_items(TRAINING_SEED, first_rule=4, **draw)
    true_rows = [row for row in build_rows(items, mode="direct") if row["marks"] == "true"]
    assert read_rows(output) == true_rows
    assert {row["answer"] for row in true_rows} <= set(ROUTES)
    assert all(row["answer"] == item.rule.route(item.order) for row, item in zip(true_rows, items, strict=True))
    assert "highest mean reward" in summary


def test_an_episode_row_opens_the_episode_and_names_it_for_the_environment(tmp_path):
    eval_path = tmp_path / "eval.jsonl"
    write_rows(eval_path, _rows(seed=9))
    output = tmp_path / "episode.jsonl"
    draw = {"rules_per_tier": 2, "items_per_rule": 1, "attempts_per_item": 12}
    summary = prepare_training_rows(
        output, kind="episode", seed=TRAINING_SEED, first_rule=4, exclude=[eval_path], **draw
    )
    items = draw_items(TRAINING_SEED, first_rule=4, **draw)
    rows = read_rows(output)
    assert [row["id"] for row in rows] == [f"{item.item_id}/true" for item in items]
    for row, item in zip(rows, items, strict=True):
        assert row["prompt"] == [{"role": "user", "content": episode_opening(item, names=NAMES["default"])}]
        assert "Past attempts:\nnone" in row["prompt"][0]["content"]
        assert json.loads(row["episode"]) == {
            "seed": TRAINING_SEED,
            "tier": item.rule.tier,
            "rule": int(item.rule_id[-4:]),
            "orders": 12,
        }
        assert not {"answer", "perfect", "marks"} & set(row)
    assert "episodes of 12 orders" in summary


def test_each_tier_enumerates_the_rule_set_its_prompt_states():
    senders = ["Orrin", "Kelva", "Tamsin"]
    sizes = {"lookup": 4**3, "threshold": (MAX_WEIGHT_KG - MIN_CUTOFF_KG + 1) * 4 * 3, "exception": 4**3 * 4 * 4}
    for tier in TIERS:
        rules = enumerate_rules(tier, senders)
        assert len(rules) == sizes[tier]
        assert len({repr(rule) for rule in rules}) == len(rules), f"{tier} enumerates a rule twice"


def test_rows_carry_the_rules_answer_and_the_marks_of_their_condition():
    items = draw_items(3, rules_per_tier=4, items_per_rule=2, attempts_per_item=8)
    rows = build_rows(items, mode="direct")
    assert len(rows) == len(items) * len(ITEM_MARKS)
    assert {row["mode"] for row in rows} == {"direct"}
    for item, row_triple in zip(items, zip(*[iter(rows)] * len(ITEM_MARKS), strict=True), strict=True):
        by_marks = {row["marks"]: row for row in row_triple}
        assert set(by_marks) == set(ITEM_MARKS)
        for row in row_triple:
            assert row["answer"] == item.rule.route(item.order)
            assert (row["item_id"], row["rule_id"], row["tier"]) == (item.item_id, item.rule_id, item.rule.tier)
            assert set(row) >= {"id", "prompt", "answer", "tier", "rule_id", "marks", "perfect"}
        true_marks = [attempt["mark"] for attempt in by_marks["true"]["attempts"]]
        assert true_marks == ["right" if item.rule.route(a.order) == a.route else "wrong" for a in item.attempts]
        flipped = [attempt["mark"] for attempt in by_marks["flipped"]["attempts"]]
        assert flipped == ["wrong" if mark == "right" else "right" for mark in true_marks]
        assert by_marks["none"]["attempts"] == []
        assert by_marks["none"]["perfect"] == dict.fromkeys(ROUTES, 0.25)
        assert by_marks["flipped"]["perfect"] == by_marks["true"]["perfect"]


def test_a_noisy_mark_flipped_at_one_rate_is_flipped_at_every_higher_rate():
    items = draw_items(3, rules_per_tier=50, items_per_rule=1, attempts_per_item=16)
    rates = (0.0, 0.1, 0.25, 0.5, 1.0)
    flipped = {rate: [] for rate in rates}
    for item in items:
        for rate in rates:
            shown = shown_attempts(item, "noisy", flip_rate=rate)
            flipped[rate].append(
                {index for index, (s, a) in enumerate(zip(shown, item.attempts, strict=True)) if s.right != a.right}
            )
    for index, item in enumerate(items):
        sets = [flipped[rate][index] for rate in rates]
        assert sets[0] == set() and sets[-1] == set(range(len(item.attempts)))
        assert all(lower <= higher for lower, higher in zip(sets, sets[1:], strict=False))
    shares = {rate: sum(map(len, flipped[rate])) / (len(items) * 16) for rate in rates}
    for rate in (0.1, 0.25, 0.5):
        assert shares[rate] == pytest.approx(rate, abs=0.05)
    with pytest.raises(ValueError, match="takes a flip rate"):
        shown_attempts(items[0], "noisy")
    with pytest.raises(ValueError, match="takes a flip rate"):
        shown_attempts(items[0], "true", flip_rate=0.1)
    with pytest.raises(ValueError, match="not a probability"):
        shown_attempts(items[0], "noisy", flip_rate=1.5)


def test_noisy_rows_show_the_drawn_marks_and_the_reader_that_knows_the_rate(tmp_path):
    items = draw_items(3, rules_per_tier=4, items_per_rule=2, attempts_per_item=8)
    rows = build_noisy_rows(items, flip_rate=0.25, mode="direct")
    assert len({row["id"] for row in rows}) == len(rows) == len(items)
    for item, row in zip(items, rows, strict=True):
        tier = item.rule.tier
        shown = shown_attempts(item, "noisy", flip_rate=0.25)
        assert (row["marks"], row["flip_rate"], row["answer"]) == ("noisy", 0.25, item.rule.route(item.order))
        assert [attempt["mark"] for attempt in row["attempts"]] == ["right" if a.right else "wrong" for a in shown]
        assert row["perfect"] == route_probabilities(tier, shown, item.order, flip_rate=0.25)
        prompt = render_prompt(tier, shown, item.order, mode="direct", names=NAMES["default"])
        assert row["prompt"] == [{"role": "user", "content": prompt}]
    path = tmp_path / "noisy.jsonl"
    common = {"seed": 3, "mode": "direct", "names": NAMES["default"], "rules_per_tier": 4, "items_per_rule": 2}
    summary = prepare_rows(path, **common, attempts_per_item=8, flip_rate=0.25)
    assert read_rows(path) == rows
    assert "reader that knows the flip rate of 0.25" in summary
    with pytest.raises(ValueError, match="no worked examples"):
        prepare_rows(path, **common, attempts_per_item=8, shots=3, flip_rate=0.25)


def test_the_prompt_lists_the_routes_the_marks_and_the_rule_family():
    order = Order("Kelva", "L", "gray", 3)
    attempts = (
        Attempt(Order("Orrin", "M", "teal", 7), "Plum", True),
        Attempt(Order("Kelva", "S", "coral", 12), "Fig", False),
    )
    default = NAMES["default"]
    for tier in TIERS:
        prompt = render_prompt(tier, attempts, order, mode="free", names=default)
        assert "four routes: Plum, Fig, Lime, Pear" in prompt
        assert RULE_TEXT[tier] in prompt
        assert '"right" means that route is the correct route' in prompt
        assert "1. Order from Orrin, size M, teal, 7 kg -> Plum. Mark: right." in prompt
        assert "2. Order from Kelva, size S, coral, 12 kg -> Fig. Mark: wrong." in prompt
        assert prompt.endswith("Give the route name in \\boxed{}, spelled as in the list of routes.")
        assert "New order: from Kelva, size L, gray, 3 kg." in prompt
        # The perfect reader always names its likeliest route, so the prompt asks for one route under ambiguity too.
        assert (
            "Always give exactly one route. If more than one route is still possible, give the one most likely to be "
            "right. If they are equally likely, pick any one of them." in prompt
        )
        # No route appears as an example answer, which could bias a reader with no attempts.
        assert not any(f"\\boxed{{{route}}}" in prompt for route in ROUTES)
        assert render_prompt(tier, attempts, order, mode="direct", names=default) == f"{prompt}\n{DIRECT_LINE}"
    assert DIRECT_LINE == "Reply with only the boxed route name. Do not explain."
    assert MODES == ("free", "direct")
    assert "Past attempts:\nnone" in render_prompt("lookup", (), order, mode="free", names=default)
    assert ", ".join(COLORS[:-1]) in render_prompt("exception", (), order, mode="free", names=default)


def test_heldout_rows_rename_every_route_and_sender_and_keep_each_probability():
    items = draw_items(5, rules_per_tier=4, items_per_rule=2, attempts_per_item=8)
    heldout = NAMES["heldout"]
    assert not set(heldout.routes) & set(ROUTES) and not set(heldout.senders) & set(SENDER_POOL)
    assert len(heldout.routes) == len(ROUTES) and len(heldout.senders) == len(SENDER_POOL)
    default_rows = build_rows(items, mode="direct")
    for default_row, row in zip(default_rows, build_rows(items, mode="direct", names=heldout), strict=True):
        content = row["prompt"][0]["content"]
        assert f"four routes: {', '.join(heldout.routes)}." in content
        assert not any(name in content for name in (*ROUTES, *SENDER_POOL)), content
        assert row["routes"] == list(heldout.routes)
        assert row["answer"] == heldout.route(default_row["answer"])
        assert row["perfect"] == {heldout.route(route): p for route, p in default_row["perfect"].items()}
        assert row["followed_routes"] == [heldout.route(route) for route in default_row["followed_routes"]]
        assert row["order"]["sender"] == heldout.senders[SENDER_POOL.index(default_row["order"]["sender"])]


def test_the_tickets_job_rewords_every_line_and_keeps_each_probability():
    items = draw_items(5, rules_per_tier=4, items_per_rule=2, attempts_per_item=8)
    tickets = NAMES["tickets"]
    other_names = [name for names in ("default", "heldout") for name in (*NAMES[names].routes, *NAMES[names].senders)]
    assert not set(tickets.routes + tickets.senders) & set(other_names)
    default_words = (*ROUTES, *SENDER_POOL, *COLORS, "size ", " kg", "Order from", "New order", "route", "Mark:")
    ticket_rows = build_rows(items, mode="direct", names=tickets)
    for default_row, row in zip(build_rows(items, mode="direct"), ticket_rows, strict=True):
        content = row["prompt"][0]["content"]
        assert not [word for word in default_words if word in content], content
        assert f"four teams: {', '.join(tickets.routes)}." in content
        assert TICKET_RULE_TEXT[row["tier"]] in content
        assert content.endswith("Reply with only the boxed team name. Do not explain.")
        assert row["answer"] == tickets.route(default_row["answer"])
        assert row["perfect"] == {tickets.route(route): p for route, p in default_row["perfect"].items()}
        for shown, default_shown in zip(row["attempts"], default_row["attempts"], strict=True):
            assert shown["size"] == tickets.sizes[SIZES.index(default_shown["size"])]
            assert shown["color"] == tickets.colors[COLORS.index(default_shown["color"])]
            outcome = "accepted" if shown["mark"] == "right" else "rejected"
            assert f"waited {shown['weight_kg']} min -> {shown['route']}. Outcome: {outcome}." in content


# Words of each training job's wording; no other job's prompt may hold any of them.
_JOB_WORDS = {
    "default": ("size ", " kg", "Order from", "New order", "route", "Mark:"),
    "repairs": (" wing", "floor ", "Request from", "New request", "crew", "Check:"),
    "freight": ("driven by", " trailer", " t ", "New truck", "bay", "Right bay:"),
    "claims": ("paid by", "00 EUR", "Claim by", "New claim", "office", "Audit:"),
}


def _job_names(job):
    names = NAMES[job]
    return (*names.routes, *names.senders, *names.sizes, *names.colors)


def test_every_name_set_names_its_own_routes_and_senders():
    for job, other in [(job, other) for job in NAME_SETS for other in NAME_SETS if job < other]:
        shared = set(NAMES[job].routes + NAMES[job].senders) & set(NAMES[other].routes + NAMES[other].senders)
        assert not shared, (job, other, shared)
    for names in NAMES.values():
        assert len(set(names.routes)) == len(ROUTES) and len(set(names.senders)) == len(SENDER_POOL)
        assert len(set(names.sizes)) == len(SIZES) and len(set(names.colors)) == len(COLORS)


@pytest.mark.parametrize("job", ["repairs", "freight", "claims"])
def test_a_training_job_rewords_every_line_and_keeps_each_probability(job):
    items = draw_items(5, rules_per_tier=4, items_per_rule=2, attempts_per_item=8)
    names = NAMES[job]
    wording = names.wording
    others = [other for other in TRAINING_JOBS if other != job]
    foreign_names = re.compile(
        r"\b(" + "|".join(re.escape(name) for other in others for name in _job_names(other)) + r")\b"
    )
    foreign_words = [word for other in others for word in _JOB_WORDS[other]]
    for default_row, row in zip(
        build_rows(items, mode="direct"), build_rows(items, mode="direct", names=names), strict=True
    ):
        content = row["prompt"][0]["content"]
        assert not foreign_names.search(content) and not [word for word in foreign_words if word in content], content
        assert wording.intro.format(routes=", ".join(names.routes)) in content
        assert wording.rule_text[row["tier"]] in content
        assert content.endswith(wording.direct_line)
        assert row["answer"] == names.route(default_row["answer"])
        assert row["perfect"] == {names.route(route): p for route, p in default_row["perfect"].items()}
        assert row["followed_routes"] == [names.route(route) for route in default_row["followed_routes"]]
        for number, (shown, default_shown) in enumerate(zip(row["attempts"], default_row["attempts"], strict=True), 1):
            assert shown["sender"] == names.senders[SENDER_POOL.index(default_shown["sender"])]
            assert shown["size"] == names.sizes[SIZES.index(default_shown["size"])]
            assert shown["color"] == names.colors[COLORS.index(default_shown["color"])]
            order = wording.order.format(
                sender=shown["sender"], size=shown["size"], color=shown["color"], weight=shown["weight_kg"]
            )
            mark = wording.right if shown["mark"] == "right" else wording.wrong
            assert wording.attempt.format(number=number, order=order, route=shown["route"], mark=mark) in content


def test_sft_rows_spread_over_jobs_write_each_item_in_its_job_with_the_same_pick():
    items = draw_items(6, rules_per_tier=12, items_per_rule=1, attempts_per_item=16)
    jobs = ("repairs", "default", "claims")
    default_rows = build_sft_rows(items, seed=6)
    rows = build_sft_rows(items, seed=6, jobs=jobs)
    assert build_sft_rows(items, seed=6, jobs=("default",)) == default_rows
    seen = collections.Counter()
    for item, default_row, row in zip(items, default_rows, rows, strict=True):
        job = item_job(item, jobs)
        names = NAMES[job]
        seen[(item.rule.tier, job)] += 1
        true_row = next(r for r in build_rows([item], mode="direct", names=names) if r["marks"] == "true")
        assert row["messages"][0] == true_row["prompt"][0]
        assert row["label"] == names.route(default_row["label"])
        assert row["messages"][1] == {"role": "assistant", "content": f"\\boxed{{{row['label']}}}"}
        assert row["answer"] == names.route(default_row["answer"])
    assert seen == {(tier, job): 4 for tier in TIERS for job in jobs}


def test_training_rows_over_jobs_check_overlap_as_drawn_and_refuse_jobs_outside_sft(tmp_path):
    draw = {"rules_per_tier": 2, "items_per_rule": 1, "attempts_per_item": 16}
    sft = {"kind": "sft", "seed": TRAINING_SEED, **draw}
    output = tmp_path / "sft.jsonl"
    # Eval files repeating the training items, in the default names and in the held-out job's: rows written in other
    # jobs overlap both, since items compare as drawn.
    for names in ("default", "tickets"):
        leaked = tmp_path / f"leaked-{names}.jsonl"
        write_rows(leaked, build_rows(draw_items(TRAINING_SEED, **draw), mode="direct", names=NAMES[names]))
        with pytest.raises(ValueError, match="overlap"):
            prepare_training_rows(output, exclude=[leaked], jobs=("repairs", "freight"), **sft)
    clean = tmp_path / "clean.jsonl"
    write_rows(clean, _rows(seed=9))
    summary = prepare_training_rows(output, exclude=[clean], jobs=("repairs", "freight"), **sft)
    assert "Rows per job: repairs 3, freight 3" in summary
    expected = build_sft_rows(draw_items(TRAINING_SEED, **draw), seed=TRAINING_SEED, jobs=("repairs", "freight"))
    assert read_rows(output) == expected
    for kind in ("rl", "episode"):
        with pytest.raises(ValueError, match="default job only"):
            prepare_training_rows(output, kind=kind, seed=TRAINING_SEED, exclude=[clean], jobs=("repairs",), **draw)
    with pytest.raises(ValueError, match="twice"):
        prepare_training_rows(output, exclude=[clean], jobs=("repairs", "repairs"), **sft)
    with pytest.raises(SystemExit):
        parse_args(["--output_path", "x", "--mode", "direct", "--training", "sft", "--jobs", "tickets"])


def test_eval_rows_refuse_the_training_seed_and_training_rows_take_only_it(tmp_path):
    common = {"mode": "direct", "names": NAMES["default"], "rules_per_tier": 2, "items_per_rule": 1}
    for flip_rate in (None, 0.25):
        with pytest.raises(ValueError, match=f"seed {TRAINING_SEED} draws the training items"):
            prepare_rows(
                tmp_path / "eval.jsonl", seed=TRAINING_SEED, attempts_per_item=8, flip_rate=flip_rate, **common
            )
    assert not (tmp_path / "eval.jsonl").exists()
    clean = tmp_path / "clean.jsonl"
    write_rows(clean, _rows(seed=9))
    draw = {"rules_per_tier": 2, "items_per_rule": 1, "attempts_per_item": 16}
    for kind in ("sft", "rl", "episode"):
        with pytest.raises(ValueError, match=f"training rows come from seed {TRAINING_SEED}"):
            prepare_training_rows(tmp_path / "training.jsonl", kind=kind, seed=7, exclude=[clean], **draw)


def test_noisy_flips_are_drawn_per_seed_so_one_item_id_flips_differently_in_another_seed():
    draw = {"rules_per_tier": 4, "items_per_rule": 2, "attempts_per_item": 16}

    def flips(seed):
        return {
            item.item_id: [
                s.right != a.right
                for s, a in zip(shown_attempts(item, "noisy", flip_rate=0.5), item.attempts, strict=True)
            ]
            for item in draw_items(seed, **draw)
        }

    assert flips(3) == flips(3)
    seed3, seed4 = flips(3), flips(4)
    assert seed3.keys() == seed4.keys()
    assert sum(seed3[item_id] == seed4[item_id] for item_id in seed3) <= 1


def test_a_few_shot_row_opens_with_worked_examples_of_its_tier():
    items = draw_items(5, rules_per_tier=3, items_per_rule=2, attempts_per_item=8)
    plain = {row["id"]: row for row in build_rows(items, mode="direct")}
    pool = draw_items(
        SHOT_SEED, rules_per_tier=SHOT_POOL_RULES, items_per_rule=1, attempts_per_item=8, first_rule=SHOT_FIRST_RULE
    )
    examples = {}
    for shot in pool:
        prompt = render_prompt(shot.rule.tier, shot.attempts, shot.order, mode="direct", names=NAMES["default"])
        examples[prompt] = shot
    openings = collections.defaultdict(set)
    for row in build_rows(items, mode="direct", shots=3):
        *opening, question = row["prompt"]
        assert question == plain[row["id"]]["prompt"][0]
        assert [message["role"] for message in opening] == ["user", "assistant"] * 3
        shots = [examples[message["content"]] for message in opening[::2]]
        assert len({shot.item_id for shot in shots}) == 3 and {shot.rule.tier for shot in shots} == {row["tier"]}
        for shot, answer in zip(shots, opening[1::2], strict=True):
            perfect = route_probabilities(shot.rule.tier, shot.attempts, shot.order)
            top = {f"\\boxed{{{route}}}" for route, p in perfect.items() if p == max(perfect.values())}
            assert answer["content"] in top
        openings[row["item_id"]].add(json.dumps(opening))
    # The three marks conditions of an item share its examples, and items do not all share one set.
    assert all(len(seen) == 1 for seen in openings.values())
    assert len({next(iter(seen)) for seen in openings.values()}) > 1


def test_an_sft_row_asks_the_direct_prompt_and_answers_the_perfect_readers_pick():
    items = draw_items(6, rules_per_tier=80, items_per_rule=1, attempts_per_item=16)
    rows = build_sft_rows(items, seed=6)
    assert rows == build_sft_rows(items, seed=6)
    true_rows = {row["item_id"]: row for row in build_rows(items, mode="direct") if row["marks"] == "true"}
    tie_positions = collections.Counter()
    for row in rows:
        user, assistant = row["messages"]
        assert user == {"role": "user", "content": true_rows[row["item_id"]]["prompt"][0]["content"]}
        assert assistant == {"role": "assistant", "content": f"\\boxed{{{row['label']}}}"}
        top = max(row["perfect"].values())
        tied = [route for route in ROUTES if row["perfect"][route] == top]
        assert row["label"] in tied
        if len(tied) > 1:
            tie_positions[tied.index(row["label"])] += 1
    # A tie is broken by a seeded draw, so the label is not always the first tied route in list order.
    assert sum(tie_positions.values()) >= 10
    assert sum(count for position, count in tie_positions.items() if position > 0) > 0


def test_followed_routes_are_wrong_routes_of_the_new_orders_case():
    lookup = LookupRule({"Orrin": "Plum", "Kelva": "Lime"})
    attempts = (
        Attempt(Order("Kelva", "S", "coral", 12), "Fig", False),
        Attempt(Order("Kelva", "M", "teal", 2), "Pear", False),
        Attempt(Order("Kelva", "M", "teal", 2), "Lime", True),
        Attempt(Order("Orrin", "S", "coral", 5), "Fig", False),
    )
    item = Item("lookup-0000-0", "lookup-0000", lookup, attempts, Order("Kelva", "L", "gray", 3), 0)
    assert followed_routes(item) == ["Fig", "Pear"]

    threshold = ThresholdRule(cutoff_kg=10, heavy_route="Plum", light_route="Fig")
    attempts = (
        Attempt(Order("Orrin", "S", "teal", 15), "Lime", False),
        Attempt(Order("Orrin", "S", "teal", 4), "Pear", False),
    )
    item = Item("threshold-0000-0", "threshold-0000", threshold, attempts, Order("Kelva", "L", "gray", 12), 0)
    assert followed_routes(item) == ["Lime"]


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
