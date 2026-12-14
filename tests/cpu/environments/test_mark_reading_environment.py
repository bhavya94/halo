#!/usr/bin/env python
"""The mark_reading_episode environment: it draws each episode again from its row's spec, answers each turn with the
true mark and the next order, grades the share of orders answered right, recovers a cut or empty turn without
counting it, counts orders past max_turns as wrong, and refuses a row it cannot play."""

import pytest

from halo.configs.grpo_environmental import EnvironmentConfig
from halo.data.mark_reading.episode import draw_episode, feedback_turn
from halo.data.mark_reading.items import NAMES, draw_items, episode_opening, episode_spec
from halo.data.mark_reading.rules import ROUTES
from halo.environments.registry import build_environment, get_registered_environments
from halo.environments.tasks.mark_reading import MarkReadingEpisodeEnvironment

_SEED = 2
_ITEMS = draw_items(_SEED, rules_per_tier=2, items_per_rule=1, attempts_per_item=12, first_rule=30000)


def _env(**overrides) -> MarkReadingEpisodeEnvironment:
    config = EnvironmentConfig(environment_type="mark_reading_episode", **overrides)
    return build_environment("mark_reading_episode", config.to_env_config())


def _start(env, item):
    ids, _ = env.reset([episode_opening(item, names=NAMES["default"])], [{"episode": episode_spec(_SEED, item)}])
    return ids


def _truth(item) -> list[str]:
    return [item.rule.route(attempt.order) for attempt in item.attempts]


def test_it_is_a_built_in_and_draws_each_episode_again_from_its_spec():
    assert "mark_reading_episode" in get_registered_environments()
    for item in _ITEMS:
        assert draw_episode(episode_spec(_SEED, item)) == item


@pytest.mark.parametrize("item", _ITEMS[::2], ids=lambda item: item.rule.tier)
def test_each_answer_gets_its_true_mark_and_the_next_order_and_the_grade_is_the_share_right(item):
    env = _env()
    ids = _start(env, item)
    truth = _truth(item)
    picks = [route if turn % 3 else next(r for r in ROUTES if r != route) for turn, route in enumerate(truth)]
    replies = [f"\\boxed{{{pick}}}" for pick in picks]
    replies[4] = "I cannot tell yet."
    picks[4] = None
    steps = [env.step(ids, [reply], [{}])[0] for reply in replies]
    assert [step.done for step in steps] == [False] * 11 + [True]
    trajectory = steps[-1].trajectory
    users = [message.content for message in trajectory.messages if message.role == "user"]
    assert users[0] == episode_opening(item, names=NAMES["default"])
    assert len(users) == 12
    for turn, text in enumerate(users[1:]):
        mark = "right" if picks[turn] == truth[turn] else "wrong"
        assert text.startswith(f"Mark: {mark}.\n\nNew order: ")
        assert text == feedback_turn(item, turn, picks[turn], names=NAMES["default"])
    right = sum(pick == route for pick, route in zip(picks, truth, strict=True))
    assert right == 7
    assert trajectory.total_reward == pytest.approx(right / 12)
    metrics = env.rollout_metrics(trajectory)
    first = sum(pick == route for pick, route in zip(picks[:6], truth[:6], strict=True)) / 6
    assert metrics["outcome/right_first_half"] == pytest.approx(first)
    assert metrics["outcome/right_second_half"] == pytest.approx((right - 6 * first) / 6)


def test_a_cut_or_empty_turn_is_nudged_and_not_counted_as_an_answer():
    env = _env()
    item = _ITEMS[0]
    ids = _start(env, item)
    (step,) = env.step(ids, ["\\boxed{Pl"], [{"finish_reason": "length"}])
    assert not step.done and step.trajectory.messages[-1].content == env.LENGTH_CUTOFF_NUDGE
    (step,) = env.step(ids, ["  "], [{}])
    assert not step.done and step.trajectory.messages[-1].content == env.EMPTY_TURN_NUDGE
    assert step.trajectory.info["right"] == []
    for route in _truth(item):
        (step,) = env.step(ids, [f"\\boxed{{{route}}}"], [{}])
    assert step.done and not step.truncated
    assert step.trajectory.total_reward == pytest.approx(1.0)


def test_orders_past_max_turns_count_as_wrong():
    env = _env(max_turns=12)
    item = _ITEMS[0]
    ids = _start(env, item)
    env.step(ids, ["\\boxed{Pl"], [{"finish_reason": "length"}])
    for route in _truth(item)[:11]:
        (step,) = env.step(ids, [f"\\boxed{{{route}}}"], [{}])
    assert step.done and step.truncated
    assert step.trajectory.total_reward == pytest.approx(11 / 12)


def test_a_row_it_cannot_play_is_refused():
    item = _ITEMS[0]
    opening = episode_opening(item, names=NAMES["default"])
    with pytest.raises(ValueError, match="'episode' column"):
        _env().reset([opening], [{}])
    with pytest.raises(ValueError, match="not the opening its spec draws"):
        _env().reset([episode_opening(_ITEMS[1], names=NAMES["default"])], [{"episode": episode_spec(_SEED, item)}])
    with pytest.raises(ValueError, match="cannot finish within max_turns=10"):
        _env(max_turns=10).reset([opening], [{"episode": episode_spec(_SEED, item)}])


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
