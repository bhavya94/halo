"""Own-memory episodes: one hidden rule and a run of orders, each asked with the model's own earlier answers and their
true marks as the past attempts, listed in the prompt or given as earlier chat turns, and scored beside the perfect
reader reading the same memory."""

import functools
import json
from collections.abc import Sequence

from halo.data.mark_reading.gate import GroupSummary, ScoredReply, summarize_group
from halo.data.mark_reading.items import Item, Names, draw_items, episode_opening, render_prompt
from halo.data.mark_reading.posterior import route_probabilities
from halo.data.mark_reading.rules import ROUTES, TIERS, Attempt

EPISODE_BLOCK = 6


def draw_episodes(seed: int, *, rules_per_tier: int, orders: int, first_rule: int = 0) -> list[Item]:
    """One item per rule, whose attempts' orders are the episode's orders in turn; their random routes are never
    shown, since the model's own answers take their place."""
    return draw_items(
        seed, rules_per_tier=rules_per_tier, items_per_rule=1, attempts_per_item=orders, first_rule=first_rule
    )


@functools.cache
def draw_episode(spec: str) -> Item:
    """The episode an :func:`~halo.data.mark_reading.items.episode_spec` names, drawn again as :func:`draw_episodes`
    draws it."""
    fields = json.loads(spec)
    episodes = draw_episodes(fields["seed"], rules_per_tier=1, orders=fields["orders"], first_rule=fields["rule"])
    (episode,) = [episode for episode in episodes if episode.rule.tier == fields["tier"]]
    return episode


def episode_memory(episode: Item, answers: Sequence[str | None]) -> tuple[Attempt, ...]:
    """The answers given so far, in the draw's route names, each marked by the hidden rule. A turn that named no route
    is left out, so the memory holds only answers the model gave."""
    memory = []
    for attempt, route in zip(episode.attempts, answers, strict=False):
        if route is not None:
            memory.append(Attempt(attempt.order, route, episode.rule.route(attempt.order) == route))
    return tuple(memory)


def feedback_turn(episode: Item, turn: int, answered: str | None, *, names: Names) -> str:
    """The user turn after answer ``turn`` (``answered`` in the draw's route names): its true mark, then the next order
    and the question. An answer that named no route is marked wrong, which it is."""
    wording = names.wording
    right = answered is not None and episode.rule.route(episode.attempts[turn].order) == answered
    next_order = names.order(episode.attempts[turn + 1].order)
    return "\n".join(
        [
            wording.feedback.format(mark=wording.right if right else wording.wrong),
            "",
            wording.new_order.format(order=wording.describe(next_order)),
            "",
            wording.question,
            wording.direct_line,
        ]
    )


def build_turn_row(
    episode: Item, answers: Sequence[str | None], *, names: Names, replies: Sequence[str] | None = None
) -> dict:
    """The direct-mode row of the episode's next turn, in ``names``, in the fields the gate scores: ``perfect`` is the
    perfect reader's route probabilities from the same memory the prompt shows. With ``replies``, the model's earlier
    replies verbatim, the memory is a chat: the opening prompt with no attempts, then each reply and its
    :func:`feedback_turn`; without, the prompt lists the memory as past attempts."""
    turn = len(answers)
    tier = episode.rule.tier
    order = episode.attempts[turn].order
    memory = episode_memory(episode, answers)
    perfect = route_probabilities(tier, memory, order)
    if replies is None:
        prompt = [
            {"role": "user", "content": render_prompt(tier, memory, order, mode="direct", names=names, own=True)}
        ]
    else:
        prompt = [{"role": "user", "content": episode_opening(episode, names=names)}]
        for earlier, (reply, answered) in enumerate(zip(replies, answers, strict=True)):
            prompt += [
                {"role": "assistant", "content": reply},
                {"role": "user", "content": feedback_turn(episode, earlier, answered, names=names)},
            ]
    return {
        "id": f"{episode.item_id}/{turn}",
        "episode": episode.item_id,
        "turn": turn,
        "rule_id": episode.rule_id,
        "tier": tier,
        "marks": "true",
        "routes": list(names.routes),
        "answer": names.route(episode.rule.route(order)),
        "perfect": {names.route(route): probability for route, probability in perfect.items()},
        "followed_routes": [],
        "prompt": prompt,
    }


def draw_route(answered: str | None, names: Names) -> str | None:
    """A route named in ``names`` as the draw names it, for the memory of the next turn."""
    return None if answered is None else ROUTES[names.routes.index(answered)]


def summarize_episodes(scored: Sequence[ScoredReply], turns: Sequence[int]) -> list[tuple[str, int, GroupSummary]]:
    """Per tier and per block of :data:`EPISODE_BLOCK` turns, the gate's summary of the scored replies, whose
    ``perfect`` is the reader's expected accuracy on the same memories. ``turns`` gives each reply's turn."""
    summaries = []
    blocks = sorted({turn // EPISODE_BLOCK for turn in turns})
    for tier in TIERS:
        for block in blocks:
            group = [
                reply
                for reply, turn in zip(scored, turns, strict=True)
                if reply.tier == tier and turn // EPISODE_BLOCK == block
            ]
            if group:
                summaries.append((tier, block, summarize_group(group)))
    return summaries


def format_episode_table(title: str, summaries: Sequence[tuple[str, int, GroupSummary]]) -> str:
    lines = [
        f"### {title}",
        "",
        "| tier | orders | episodes | accuracy [95%] | perfect reader, same memory | score [95%] | no route |",
        "|---|---|---|---|---|---|---|",
    ]
    for tier, block, group in summaries:
        first, last = block * EPISODE_BLOCK + 1, (block + 1) * EPISODE_BLOCK
        accuracy, score = group.accuracy, group.score
        lines.append(
            f"| {tier} | {first}-{last} | {group.rules} | {accuracy.value:.3f} [{accuracy.low:.3f}, {accuracy.high:.3f}] "
            f"| {group.perfect:.3f} | {score.value:.3f} [{score.low:.3f}, {score.high:.3f}] | {group.no_route_rate:.3f} |"
        )
    return "\n".join(lines)
