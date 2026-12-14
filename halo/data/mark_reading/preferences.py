"""Preference rows from a model's own sampled answers to mark-reading training rows, judged by the hidden rule's route:
DPO pairs of a right and a wrong answer, and KTO rows that label every answer."""

import random
from collections.abc import Mapping, Sequence
from typing import Literal, get_args

from halo.rewards.graders.verifiable import accuracy_reward

PreferenceKind = Literal["dpo", "kto"]
PREFERENCE_KINDS: tuple[PreferenceKind, ...] = get_args(PreferenceKind)


def _judged_samples(row: dict, sample_runs: Sequence[Mapping[str, dict]]) -> list[tuple[str, bool]]:
    """Each run's answer to ``row`` with whether its last box names the row's ``answer``, by Halo's ``accuracy``."""
    contents = [run[row["id"]]["content"] or "" for run in sample_runs]
    rewards = accuracy_reward(contents, [row["answer"]] * len(contents))
    return [(content, bool(reward)) for content, reward in zip(contents, rewards, strict=True)]


def build_dpo_pairs(rows: Sequence[dict], sample_runs: Sequence[Mapping[str, dict]], *, seed: int) -> list[dict]:
    """One pair per row whose sampled answers hold both a right and a wrong answer: one right answer chosen and one
    wrong answer rejected, each drawn by a generator seeded by ``seed`` and the row. A row whose answers all agree
    gives no pair. Each run maps a row id to its reply."""
    pairs = []
    for row in rows:
        samples = _judged_samples(row, sample_runs)
        right = [content for content, correct in samples if correct]
        wrong = [content for content, correct in samples if not correct]
        if not right or not wrong:
            continue
        rng = random.Random(f"mark-reading-pair/{seed}/{row['id']}")
        pairs.append(
            {
                "id": row["id"],
                "tier": row["tier"],
                "answer": row["answer"],
                "right_samples": len(right),
                "samples": len(samples),
                "prompt": row["prompt"],
                "chosen": [{"role": "assistant", "content": rng.choice(right)}],
                "rejected": [{"role": "assistant", "content": rng.choice(wrong)}],
            }
        )
    return pairs


def build_kto_rows(rows: Sequence[dict], sample_runs: Sequence[Mapping[str, dict]]) -> list[dict]:
    """One row per sampled answer, labelled desirable when it names the row's ``answer``."""
    kto_rows = []
    for row in rows:
        for index, (content, correct) in enumerate(_judged_samples(row, sample_runs)):
            kto_rows.append(
                {
                    "id": f"{row['id']}/{index}",
                    "tier": row["tier"],
                    "answer": row["answer"],
                    "prompt": row["prompt"],
                    "completion": [{"role": "assistant", "content": content}],
                    "label": correct,
                }
            )
    return kto_rows
