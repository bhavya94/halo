"""Mark-reading tables of the results pack, recomputed from the stored replies with Halo's own scoring.

Writes to the output directory: fresh-seed scores of each reported model and of each training seed, dev scores of
each run's checkpoints, the gate, held-out names and held-out job, own-memory episodes, the wrong-feedback curve, the
jobs left out of training and the region task, the hosted benchmark, latency, and the fresh-seed scores of
``competition/eval.sh`` behind upstream vLLM's image. Each holds a compact table first, then the full tables
``eval_mark_reading.py`` prints. Intervals resample hidden rules with seed 0, as the report does.
Run it in the Halo image from the repository root on the directory the evals wrote to, or on a copy with its layout.

Usage: python competition/results/mark_reading_tables.py <raw dir> <output dir>
"""

import argparse
import asyncio
import json
import re
import shutil
import statistics
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from halo.data.mark_reading.gate import GroupSummary, score_replies, summarize
from halo.data.mark_reading.items import DEFAULT_ATTEMPTS_PER_ITEM, read_rows
from halo.data.mark_reading.rules import TIERS
from halo.entrypoints.mark_reading_eval import (
    FORMAT_NO_ROUTE_LIMIT,
    benchmark_mark_reading,
    load_benchmark_models,
    report_mark_reading_eval,
    run_mark_reading_episodes,
)
from halo.inference.openai_client import build_openai_client

FRESH_SEEDS = (11, 12, 13)
# Each reported model and the served name its fresh-seed replies files carry.
FRESH_MODELS = {
    "base": "Qwen--Qwen3-4B-Instruct-2507",
    "stage 1": "mark-reading-sft-seed2-checkpoint-556",
    "SFT at learning rate 2e-5, step 556": "--mnt--gate--merged--sft-lr2e-5-step556",
    "SFT with the first replay rows, step 671": "--mnt--gate--merged--sft-replay-step671",
    "final SFT, replay rows, step 671": "--mnt--gate--merged--sft-replay-final-671",
    "environment run on the 150-step schedule, step 50": "--mnt--gate--merged--mr-env-full-50",
    "submission, environment stage at seed 43, step 50": "--mnt--gate--merged--mr-env-seed43-50",
}
# Each model of FRESH_MODELS that competition/eval.sh scored behind upstream vLLM's image, and the served name its
# replies files under upstream/ carry.
UPSTREAM_MODELS = {
    "base": "Qwen--Qwen3-4B-Instruct-2507",
    "submission, environment stage at seed 43, step 50": "rayasthaila--qwen3-4b-mark-reading",
}
# Each reported run and its dev replies files under replies/dev/, by step.
DEV_RUNS = {
    "stage 1 SFT": {step: f"sft-seed2/checkpoint-{step}.jsonl" for step in (50, 100, 150, 300, 450, 556)},
    "stage 1 SFT, reproduced": {556: "repro/checkpoints/sft-qwen3-4b-mark-reading-lora/checkpoint-556.jsonl"},
    "SFT at learning rate 2e-5": {step: f"sft-seed2-lr2e-5/checkpoint-{step}.jsonl" for step in (150, 300, 450, 556)},
    "SFT with the first replay rows": {
        step: f"sft-seed2-replay/checkpoint-{step}.jsonl" for step in (150, 300, 450, 600, 671)
    },
    "final SFT, replay rows": {
        **{step: f"sft-seed2-replay-final/checkpoint-{step}.jsonl" for step in (300, 450, 600)},
        671: "sft-replay-final-671.jsonl",
    },
    "final SFT, reproduced": {671: "repro-replay.jsonl"},
    "DPO from base": {step: f"dpo-seed2/checkpoint-{step}.jsonl" for step in (125, 250, 258)},
    "GRPO run 1 from base, temperature 1.0": {
        step: f"mr-rl1-full/checkpoint-{step}.jsonl" for step in (125, 250, 375, 500)
    },
    "GRPO run 2 from base, temperature 1.5": {
        step: f"mr-rl2-t15/checkpoint-{step}.jsonl" for step in (125, 250, 375, 500)
    },
    "GRPO run 3 from base, 16 answers a question": {
        step: f"mr-rl3-g16/checkpoint-{step}.jsonl" for step in (125, 250, 375, 500)
    },
    "environment pilot from stage 1": {40: "env-pilot-40.jsonl"},
    "environment run on the 150-step schedule": {step: f"mr-env-full-{step}.jsonl" for step in (50, 100, 150)},
    "environment stage at seed 43, the submission": {50: "mr-env-seed43-50.jsonl"},
}
# Each check beyond the fresh seeds: its rows file, then each model's replies file, all under the raw directory.
REPORTED_CHECKS = {
    "gate, seed 1": (
        "score/rows-seed1-default-200x4x16.jsonl",
        {
            "base": "replies/qwen3-4b-instruct-2507/gate-direct.jsonl",
            "stage 1": "score/replies-mark-reading-sft-seed2-checkpoint-556-seed1-default-200x4x16.jsonl",
            "final SFT": "score/replies---mnt--gate--merged--sft-replay-final-671-seed1-default-200x4x16.jsonl",
            "environment run on the 150-step schedule, step 50": (
                "score/replies---mnt--gate--merged--mr-env-full-50-seed1-default-200x4x16.jsonl"
            ),
            "submission, environment stage at seed 43, step 50": "score/replies---mnt--gate--merged--mr-env-seed43-50-seed1-default-200x4x16.jsonl",
        },
    ),
    "gate with 8 attempts, seed 1": (
        "score/rows-seed1-default-200x4x8.jsonl",
        {
            "base": "replies/qwen3-4b-instruct-2507/gate-8attempts-direct.jsonl",
            "stage 1": "score/replies-mark-reading-sft-seed2-checkpoint-556-seed1-default-200x4x8.jsonl",
            "final SFT": "score/replies---mnt--gate--merged--sft-replay-final-671-seed1-default-200x4x8.jsonl",
            "environment run on the 150-step schedule, step 50": (
                "score/replies---mnt--gate--merged--mr-env-full-50-seed1-default-200x4x8.jsonl"
            ),
            "submission, environment stage at seed 43, step 50": "score/replies---mnt--gate--merged--mr-env-seed43-50-seed1-default-200x4x8.jsonl",
        },
    ),
    "held-out names, seed 4": (
        "score/rows-seed4-heldout-200x4x16.jsonl",
        {
            "base": "replies/qwen3-4b-instruct-2507/heldout-direct.jsonl",
            "stage 1": "score/replies-mark-reading-sft-seed2-checkpoint-556-seed4-heldout-200x4x16.jsonl",
            "final SFT": "score/replies---mnt--gate--merged--sft-replay-final-671-seed4-heldout-200x4x16.jsonl",
            "environment run on the 150-step schedule, step 50": (
                "score/replies---mnt--gate--merged--mr-env-full-50-seed4-heldout-200x4x16.jsonl"
            ),
            "submission, environment stage at seed 43, step 50": "score/replies---mnt--gate--merged--mr-env-seed43-50-seed4-heldout-200x4x16.jsonl",
        },
    ),
    "held-out job (support tickets), seed 5": (
        "score/rows-seed5-tickets-200x4x16.jsonl",
        {
            "base": "score/replies-Qwen--Qwen3-4B-Instruct-2507-seed5-tickets-200x4x16.jsonl",
            "stage 1": "score/replies---mnt--gate--merged--sft-seed2-checkpoint-556-seed5-tickets-200x4x16.jsonl",
            "final SFT": "score/replies---mnt--gate--merged--sft-replay-final-671-seed5-tickets-200x4x16.jsonl",
            "environment run on the 150-step schedule, step 50": (
                "score/replies---mnt--gate--merged--mr-env-full-50-seed5-tickets-200x4x16.jsonl"
            ),
            "submission, environment stage at seed 43, step 50": "score/replies---mnt--gate--merged--mr-env-seed43-50-seed5-tickets-200x4x16.jsonl",
        },
    ),
}
# Each episode run: model label, seed, form, and its replies file under episodes/.
EPISODES = (
    ("base", 6, "list", "base/seed6-list.jsonl"),
    ("stage 1", 6, "list", "sft-stage1/seed6-list.jsonl"),
    ("environment pilot, step 40", 6, "list", "env-pilot-40/seed6-list.jsonl"),
    ("base", 6, "chat", "base/seed6-chat.jsonl"),
    ("stage 1", 6, "chat", "sft-stage1/seed6-chat.jsonl"),
    ("environment pilot, step 40", 6, "chat", "env-pilot-40/seed6-chat.jsonl"),
    ("base", 7, "chat", "base/seed7-chat.jsonl"),
    ("stage 1", 7, "chat", "sft-stage1/seed7-chat.jsonl"),
    ("environment pilot, step 40", 7, "chat", "env-pilot-40/seed7-chat.jsonl"),
    ("final SFT", 6, "list", "sft-replay-final-671/seed6-list.jsonl"),
    ("final SFT", 6, "chat", "sft-replay-final-671/seed6-chat.jsonl"),
    ("final SFT", 7, "chat", "sft-replay-final-671/seed7-chat.jsonl"),
    ("environment run on the 150-step schedule, step 50", 6, "list", "mr-env-full-50/seed6-list.jsonl"),
    ("environment run on the 150-step schedule, step 50", 6, "chat", "mr-env-full-50/seed6-chat.jsonl"),
    ("environment run on the 150-step schedule, step 50", 7, "chat", "mr-env-full-50/seed7-chat.jsonl"),
    ("environment run on the 150-step schedule, step 100", 7, "chat", "mr-env-full-100/seed7-chat.jsonl"),
    ("environment run on the 150-step schedule, step 150", 7, "chat", "mr-env-full-150/seed7-chat.jsonl"),
    ("submission, environment stage at seed 43, step 50", 6, "list", "mr-env-seed43-50/seed6-list.jsonl"),
    ("submission, environment stage at seed 43, step 50", 6, "chat", "mr-env-seed43-50/seed6-chat.jsonl"),
    ("submission, environment stage at seed 43, step 50", 7, "chat", "mr-env-seed43-50/seed7-chat.jsonl"),
)
EPISODE_RULES_PER_TIER = 200
EPISODE_ORDERS = 24
# Each training seed of the final SFT recipe and the served name its replies files carry; 42 is the run the environment stage starts from.
TRAINING_SEEDS = {
    42: "--mnt--gate--merged--sft-replay-final-671",
    101: "--mnt--gate--merged--sft-replay-tseed101-checkpoint-671",
    102: "--mnt--gate--merged--sft-replay-tseed102-checkpoint-671",
    103: "--mnt--gate--merged--sft-replay-tseed103-checkpoint-671",
}
CURVE_RATES = ("0", "0.1", "0.25", "0.5", "1")
# Each model on the curve and its replies folder under replies/curve/.
CURVE_MODELS = {
    "base": "base",
    "stage 1": "stage1",
    "final SFT": "final-sft",
    "environment run on the 150-step schedule, step 50": "env-full-50",
}
JOBS = ("default", "repairs", "freight", "claims")
JOB_EVAL_SEED = 15
# Each model of the jobs tables: the jobs its SFT rows were written in (None for no mark-reading SFT), whether those
# rows held the replay mix (the base model's own replies), the served name its score replies files carry, and its label
# under replies/region/. Item A's runs train stage 1's recipe, which has no replay rows, on their jobs' rows.
JOB_MODELS = {
    "base": (None, None, "Qwen--Qwen3-4B-Instruct-2507", "base"),
    "stage 1": (("default",), False, "--mnt--gate--merged--sft-seed2-checkpoint-556", "stage1"),
    "final SFT": (("default",), True, "--mnt--gate--merged--sft-replay-final-671", "final-sft"),
    "environment run on the 150-step schedule, step 50": (
        ("default",),
        True,
        "--mnt--gate--merged--mr-env-full-50",
        "env-full-50",
    ),
    "all four jobs": (JOBS, False, "--mnt--gate--merged--jobs-all-checkpoint-{step}", "jobs-all"),
    **{
        f"all but {left}": (
            tuple(job for job in JOBS if job != left),
            False,
            f"--mnt--gate--merged--jobs-no-{left}-checkpoint-{{step}}",
            f"jobs-no-{left}",
        )
        for left in JOBS
    },
}
# The model each item A run is compared with like for like: the same recipe, no replay rows.
JOB_BASELINE = "stage 1"
REGION_ATTEMPTS = (8, 16)
BENCHMARK_LISTS = ("models-ours.yaml", "models-direct.yaml", "models-reasoning.yaml")
BENCHMARK_SEED = 14
BENCHMARK_RULES_PER_TIER = 200
# What a benchmark reply that names no route holds, in the order the table lists them.
NO_ROUTE_KINDS = CUT_OFF, NO_BOX, TEXT_IN_BOX, OTHER_BOX = (
    "cut off at its token limit",
    "no box",
    "route inside \\text{} in the box",
    "another box: left open or not a route",
)
# Each model of the latency check: its mode and the label of its files under latency/.
LATENCY_MODELS = {
    "base, free mode": ("free", "base-free"),
    "Qwen3-4B-Thinking-2507, free mode": ("free", "thinking"),
    "final SFT, direct mode": ("direct", "final-sft"),
    "environment run on the 150-step schedule, step 50, direct mode": ("direct", "env-full-50"),
}
LATENCY_CONCURRENCY = (1, 32)
# The rehearsal of competition/reproduce.sh from a clean export of commit b52252f6: the rebuilt model's served name and
# the submission's, the stage 1 log that compared the row files, and both runs' trainer states.
REHEARSAL = "rehearsal/b52252f6"
REHEARSAL_MODELS = {
    "submission": "--mnt--gate--merged--mr-env-seed43-50",
    "rebuilt by reproduce.sh": "--mnt--gate--rehearsal--b52252f6--checkpoints--mark-reading-episode-qwen3-4b-lora--merged",
}
REHEARSAL_EPISODES = {
    "submission": "mr-env-seed43-50/seed7-chat.jsonl",
    "rebuilt by reproduce.sh": "rehearsal-b52252f6/seed7-chat.jsonl",
}
REHEARSAL_LOG = "logs/rehearsal-b52252f6-stage1.log"
REHEARSAL_STATES = {
    "final SFT": (
        "checkpoints/sft-seed2-replay-final/checkpoint-671/trainer_state.json",
        f"{REHEARSAL}/checkpoints/sft-qwen3-4b-mark-reading-replay-lora/checkpoint-671/trainer_state.json",
    ),
    "environment stage": (
        "checkpoints/mr-env-seed43/checkpoint-50/trainer_state.json",
        f"{REHEARSAL}/checkpoints/mark-reading-episode-qwen3-4b-lora/checkpoint-50/trainer_state.json",
    ),
}


def _groups(rows_path: Path, replies_path: Path, marks: str = "true") -> dict[str, GroupSummary]:
    """Each tier's summary of the replies in one marks condition, by tier."""
    rows_by_id = {row["id"]: row for row in read_rows(rows_path)}
    summaries = summarize(score_replies(rows_by_id, read_rows(replies_path)), seed=0)
    return {group.tier: group for group in summaries if group.marks == marks}


def _true_mark_scores(rows_path: Path, replies_path: Path) -> list[GroupSummary]:
    by_tier = _groups(rows_path, replies_path)
    return [by_tier[tier] for tier in TIERS]


def _interval(estimate) -> str:
    return f"{estimate.value:.3f} [{estimate.low:.3f}, {estimate.high:.3f}]"


def _tier_mean(groups: list[GroupSummary]) -> float:
    return sum(group.score.value for group in groups) / len(groups)


def _score_cells(groups: list[GroupSummary]) -> str:
    cells = [_interval(group.score) for group in groups]
    return " | ".join(cells) + f" | {_tier_mean(groups):.3f}"


def _ruled_out(rows_path: Path, replies_path: Path) -> dict[str, float]:
    """Per tier, the share of true-marks answers naming a route the marks rule out: one the perfect reader gives
    probability 0."""
    rows_by_id = {row["id"]: row for row in read_rows(rows_path)}
    replies = [reply for reply in read_rows(replies_path) if rows_by_id[reply["id"]]["marks"] == "true"]
    counts = {tier: [0, 0] for tier in TIERS}
    for reply, scored in zip(replies, score_replies(rows_by_id, replies), strict=True):
        counts[scored.tier][0] += 1
        counts[scored.tier][1] += (
            scored.answered is not None and rows_by_id[reply["id"]]["perfect"][scored.answered] == 0
        )
    return {tier: ruled_out / answers for tier, (answers, ruled_out) in counts.items()}


def fresh_tables(raw: Path) -> str:
    compact = [
        "| model | seed | lookup [95%] | threshold [95%] | exception [95%] | mean |",
        "|---|---|---|---|---|---|",
    ]
    seed_means = [
        "| model | " + " | ".join(f"seed {seed}" for seed in FRESH_SEEDS) + " | mean over the seeds |",
        "|---|" + "---|" * (len(FRESH_SEEDS) + 1),
    ]
    ruled_out = ["| model | seed | lookup | threshold | exception |", "|---|---|---|---|---|"]
    full = []
    for label, served in FRESH_MODELS.items():
        means = []
        for seed in FRESH_SEEDS:
            rows = raw / f"score/rows-seed{seed}-default-200x4x16.jsonl"
            replies = raw / f"score/replies-{served}-seed{seed}-default-200x4x16.jsonl"
            groups = _true_mark_scores(rows, replies)
            compact.append(f"| {label} | {seed} | {_score_cells(groups)} |")
            means.append(_tier_mean(groups))
            shares = _ruled_out(rows, replies)
            ruled_out.append(f"| {label} | {seed} | " + " | ".join(f"{shares[tier]:.3f}" for tier in TIERS) + " |")
            full.append(f"#### {label}, seed {seed}\n\n{report_mark_reading_eval(rows, [replies])}")
        seed_means.append(
            f"| {label} | " + " | ".join(f"{mean:.3f}" for mean in means) + f" | {statistics.fmean(means):.6f} |"
        )
    return "\n".join(
        [
            "## Fresh seeds, true marks, score by tier",
            "",
            *compact,
            "",
            "## Fresh seeds, true marks: mean score over the tiers, by seed and over the seeds",
            "",
            "The last column averages the three seeds' unrounded means, given to six decimals.",
            "",
            *seed_means,
            "",
            "## Fresh seeds, true marks: share of answers naming a route the marks rule out",
            "",
            *ruled_out,
            "",
            "## Full tables",
            "",
            *full,
        ]
    )


def dev_tables(raw: Path) -> str:
    rows = raw / "rows/dev-seed3-direct.jsonl"
    compact = [
        "| run | step | lookup [95%] | threshold [95%] | exception [95%] | mean |",
        "|---|---|---|---|---|---|",
    ]
    full = []
    for run, files in DEV_RUNS.items():
        for step, name in files.items():
            replies = raw / "replies/dev" / name
            compact.append(f"| {run} | {step} | {_score_cells(_true_mark_scores(rows, replies))} |")
            full.append(f"#### {run}, step {step}\n\n{report_mark_reading_eval(rows, [replies])}")
    return "\n".join(["## Dev, true marks, score by tier", "", *compact, "", "## Full tables", "", *full])


def reported_tables(raw: Path) -> str:
    compact = [
        "| check | model | lookup [95%] | threshold [95%] | exception [95%] | mean |",
        "|---|---|---|---|---|---|",
    ]
    full = []
    for check, (rows_name, models) in REPORTED_CHECKS.items():
        for label, name in models.items():
            rows, replies = raw / rows_name, raw / name
            compact.append(f"| {check} | {label} | {_score_cells(_true_mark_scores(rows, replies))} |")
            full.append(f"#### {check}, {label}\n\n{report_mark_reading_eval(rows, [replies])}")
    return "\n".join(
        ["## Gate, held-out names and held-out job, true marks", "", *compact, "", "## Full tables", "", *full]
    )


async def _episode_table(path: Path, *, seed: int, chat: bool) -> str:
    """The table ``eval_mark_reading.py episode`` prints, replayed from a copy of a complete replies file: every turn
    is stored, so no request is sent."""
    model = read_rows(path)[0]["model"]
    with tempfile.TemporaryDirectory() as scratch:
        copy = Path(scratch) / path.name
        shutil.copy(path, copy)
        return await run_mark_reading_episodes(
            copy,
            seed=seed,
            names="default",
            rules_per_tier=EPISODE_RULES_PER_TIER,
            orders=EPISODE_ORDERS,
            chat=chat,
            client=build_openai_client(base_url="http://127.0.0.1:9/v1", api_key_override="unused"),
            model=model,
            max_workers=1,
            request_timeout=1.0,
        )


def episode_tables(raw: Path) -> str:
    sections = []
    for label, seed, form, name in EPISODES:
        table = asyncio.run(_episode_table(raw / "episodes" / name, seed=seed, chat=form == "chat"))
        sections.append(f"#### {label}, seed {seed}, {form} form\n\n{table}")
    return "\n\n".join(["## Own-memory episodes, accuracy by block of six orders", *sections])


def training_seed_tables(raw: Path) -> str:
    compact = [
        "| training seed | eval seed | lookup [95%] | threshold [95%] | exception [95%] | mean |",
        "|---|---|---|---|---|---|",
    ]
    means: dict[int, list[float]] = {}
    for training_seed, served in TRAINING_SEEDS.items():
        for seed in (1, *FRESH_SEEDS):
            rows = raw / f"score/rows-seed{seed}-default-200x4x16.jsonl"
            groups = _true_mark_scores(rows, raw / f"score/replies-{served}-seed{seed}-default-200x4x16.jsonl")
            compact.append(f"| {training_seed} | {seed} | {_score_cells(groups)} |")
            means.setdefault(seed, []).append(_tier_mean(groups))
    spread = ["| eval seed | lowest mean | highest mean | spread |", "|---|---|---|---|"]
    spread += [f"| {seed} | {min(v):.3f} | {max(v):.3f} | {max(v) - min(v):.3f} |" for seed, v in means.items()]
    return "\n".join(
        [
            "## Final SFT recipe at four training seeds, true marks, score by tier",
            "",
            "Seed 1 is the gate; seeds 11 to 13 are fresh. Rows and every other setting are those of the final SFT run (seed 42).",
            "",
            *compact,
            "",
            "## Mean score over tiers, across the four training seeds",
            "",
            *spread,
        ]
    )


def curve_tables(raw: Path) -> str:
    compact = [
        "| model | flip rate | lookup accuracy [95%] (reader) | threshold accuracy [95%] (reader) | exception accuracy "
        "[95%] (reader) |",
        "|---|---|---|---|---|",
    ]
    full = []
    for label, folder in CURVE_MODELS.items():
        for rate in CURVE_RATES:
            rows = raw / f"rows/curve-seed11-flip{rate}.jsonl"
            replies = raw / f"replies/curve/{folder}/flip{rate}.jsonl"
            groups = _groups(rows, replies, marks="noisy")
            cells = [f"{_interval(groups[tier].accuracy)} ({groups[tier].perfect:.3f})" for tier in TIERS]
            compact.append(f"| {label} | {rate} | {' | '.join(cells)} |")
            full.append(f"#### {label}, flip rate {rate}\n\n{report_mark_reading_eval(rows, [replies])}")
    return "\n".join(
        [
            "## Wrong-feedback curve, seed 11: accuracy with each mark flipped at a rate",
            "",
            "The reader in parentheses knows the rate; at 0.5 it is at chance, so the full tables give no score there.",
            "",
            *compact,
            "",
            "## Full tables",
            "",
            *full,
        ]
    )


def _job_served(served: str, raw: Path) -> str:
    """A served name, with ``{step}`` filled from the one merged checkpoint its seed-15 replies files name."""
    if "{step}" not in served:
        return served
    prefix, suffix = served.split("{step}")
    names = sorted(path.name for path in (raw / "score").glob(f"replies-{prefix}*-seed{JOB_EVAL_SEED}-default-*"))
    if len(names) != 1:
        raise ValueError(f"expected one seed-{JOB_EVAL_SEED} replies file for {served}, found {names}")
    return names[0].removeprefix("replies-").split(f"-seed{JOB_EVAL_SEED}-")[0]


def job_tables(raw: Path) -> str:
    jobs = [*JOBS, "tickets"]
    compact = [
        "| model | trained on | replay rows in SFT | " + " | ".join(f"{job} [mean of tiers]" for job in jobs) + " |",
        "|---|---|---|" + "---|" * len(jobs),
    ]
    region = [
        "| model | "
        + " | ".join(f"{n} past orders, {marks}" for n in REGION_ATTEMPTS for marks in ("true", "flipped"))
        + " |",
        "|---|" + "---|" * 2 * len(REGION_ATTEMPTS),
    ]
    full = []
    tickets = {}
    for label, (trained, replay, served, region_label) in JOB_MODELS.items():
        served = _job_served(served, raw)
        cells = []
        for job in jobs:
            seed = 5 if job == "tickets" else JOB_EVAL_SEED
            rows = raw / f"score/rows-seed{seed}-{job}-200x4x16.jsonl"
            replies = raw / f"score/replies-{served}-seed{seed}-{job}-200x4x16.jsonl"
            groups = _true_mark_scores(rows, replies)
            mean = _tier_mean(groups)
            if job == "tickets":
                tickets[label] = mean
            cells.append(f"{mean:.3f}" if trained is None or job in trained else f"**{mean:.3f}**")
            full.append(f"#### {label}, {job}, seed {seed}\n\n{report_mark_reading_eval(rows, [replies])}")
        replay_cell = "none" if replay is None else "yes" if replay else "no"
        compact.append(
            f"| {label} | {', '.join(trained) if trained else 'none'} | {replay_cell} | {' | '.join(cells)} |"
        )
        region_cells = []
        for attempts in REGION_ATTEMPTS:
            rows = raw / f"rows/region-seed{JOB_EVAL_SEED}-direct-{attempts}.jsonl"
            replies = raw / f"replies/region/{region_label}-{attempts}.jsonl"
            region_cells += [_interval(_groups(rows, replies, marks)["lookup"].score) for marks in ("true", "flipped")]
            full.append(
                f"#### {label}, region task, {attempts} past orders\n\n{report_mark_reading_eval(rows, [replies])}"
            )
        region.append(f"| {label} | {' | '.join(region_cells)} |")
    item_a = [tickets[label] for label in JOB_MODELS if label.startswith("all ")]
    baseline_note = (
        f"The five item A runs train {JOB_BASELINE}'s recipe on their jobs' rows, with no replay rows, so "
        f"{JOB_BASELINE} is their like-for-like baseline: on tickets it scores {tickets[JOB_BASELINE]:.3f} against "
        f"their {min(item_a):.3f} to {max(item_a):.3f}. The final SFT model ({tickets['final SFT']:.3f} on tickets) "
        "trains the same recipe with the replay rows added, so it is not."
    )
    return "\n".join(
        [
            f"## Jobs, seed {JOB_EVAL_SEED} (tickets: seed 5), true marks, mean score over tiers",
            "",
            "Bold marks a job the model's SFT rows never used. Every job asks the same items of its seed.",
            "",
            *compact,
            "",
            baseline_note,
            "",
            f"## Region task, seed {JOB_EVAL_SEED}, score [95%]",
            "",
            "A test job no model trained on. On flipped rewards a score below 0 means the model followed them.",
            "",
            *region,
            "",
            "## Full tables",
            "",
            *full,
        ]
    )


# A route boxed inside \text{}, which Halo's grader does not read; the benchmark's lenient column reads it.
TEXT_IN_BOX_PATTERN = re.compile(r"\\boxed\{\\text\{([^{}]*)\}\}")
LENIENT_COLUMN = "mean score if `\\boxed{\\text{X}}` counts"


def _mean_score(rows: dict, replies: list[dict]) -> float:
    """The benchmark's mean score: each tier's score, averaged over the tiers."""
    return sum(group.score.value for group in summarize(score_replies(rows, replies))) / len(TIERS)


def _text_box_counted(reply: dict) -> dict:
    """The reply with every route boxed inside \\text{} boxed plainly, so the grader reads it."""
    return {**reply, "content": TEXT_IN_BOX_PATTERN.sub(r"\\boxed{\1}", reply["content"] or "")}


def _no_route_kind(reply: dict) -> str:
    content = reply["content"] or ""
    if reply["finish_reason"] == "length":
        return CUT_OFF
    if "\\boxed" not in content:
        return NO_BOX
    if "\\boxed{\\text{" in content:
        return TEXT_IN_BOX
    return OTHER_BOX


def benchmark_table(raw: Path) -> str:
    """The benchmark table with a last column that reads a route boxed inside \\text{} as that route, then, for each
    row out of format, its no-route replies by what they hold. Raises when the strict mean recomputed here differs
    from the table's, or when the lenient column changes one of our own models' rows."""
    lists = [Path(__file__).parents[1] / "benchmark" / name for name in BENCHMARK_LISTS]
    models = load_benchmark_models(lists)
    folder = raw / f"benchmark/seed{BENCHMARK_SEED}"
    table = asyncio.run(
        benchmark_mark_reading(models, folder, seed=BENCHMARK_SEED, rules_per_tier=BENCHMARK_RULES_PER_TIER, ask=False)
    )
    kinds = [
        "### Replies that name no route, rows out of format",
        "",
        "| model | replies | no route | " + " | ".join(NO_ROUTE_KINDS) + " |",
        "|---|---|---|" + "---|" * len(NO_ROUTE_KINDS),
    ]
    strict, lenient = {}, {}
    for model in models:
        name = f"rows-seed{BENCHMARK_SEED}-{model.mode}-{BENCHMARK_RULES_PER_TIER}x1x{DEFAULT_ATTEMPTS_PER_ITEM}.jsonl"
        rows = {row["id"]: row for row in read_rows(folder / name)}
        replies = read_rows(folder / f"replies-{model.name}.jsonl")
        strict[model.name] = _mean_score(rows, replies)
        lenient[model.name] = _mean_score(rows, [_text_box_counted(reply) for reply in replies])
        scored = score_replies(rows, replies)
        missing = [reply for reply, one in zip(replies, scored, strict=True) if one.answered is None]
        if len(missing) <= FORMAT_NO_ROUTE_LIMIT * len(replies):
            continue
        counts = [sum(_no_route_kind(reply) == kind for reply in missing) for kind in NO_ROUTE_KINDS]
        kinds.append(f"| {model.name} | {len(replies)} | {len(missing)} | {' | '.join(map(str, counts))} |")
    ours = [model.name for model in models if urlparse(model.base_url).hostname == "127.0.0.1"]
    changed = [name for name in lenient if lenient[name] != strict[name]]
    if set(changed) & set(ours):
        raise RuntimeError(f"the lenient column changes our own rows {sorted(set(changed) & set(ours))}")
    lines = table.splitlines()
    for index, line in enumerate(lines):
        cells = line.split(" | ")
        if line.startswith("| model |"):
            lines[index] = f"{line} {LENIENT_COLUMN} |"
        elif line.startswith("|---"):
            lines[index] = f"{line}---|"
        elif line.startswith("| ") and cells[0][2:] in lenient:
            if cells[6] != f"{strict[cells[0][2:]]:.3f}":
                raise RuntimeError(f"{cells[0][2:]}: the table's mean score {cells[6]} is not the one recomputed")
            lines[index] = f"{line} {lenient[cells[0][2:]]:.3f} |"
    differ = " and ".join([", ".join(changed[:-1]), changed[-1]] if len(changed) > 1 else changed or ["no row"])
    lines += [
        "",
        f"The last column reads a route boxed inside `\\text{{}}` as that route, for this table only. Halo's grader, "
        "every other number in the results pack and the in-format mark read only a plainly boxed route, as the prompt "
        f"asks for the route spelled as in the list. The two mean scores differ for {differ}; every other row, our "
        "own models' among them, is the same in both.",
    ]
    return "\n".join(lines) + "\n\n" + "\n".join(kinds)


def latency_tables(raw: Path) -> str:
    compact = [
        "| model | concurrency | answers | median s | p90 s | answers per s | tokens per answer | truncated | lookup "
        "[95%] | threshold [95%] | exception [95%] | mean |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for label, (mode, name) in LATENCY_MODELS.items():
        for concurrency in LATENCY_CONCURRENCY:
            replies_path = raw / f"latency/{name}-c{concurrency}.jsonl"
            summary = json.loads(replies_path.with_suffix(".summary.json").read_text())
            replies = read_rows(replies_path)
            seconds = sorted(reply["seconds"] for reply in replies)
            groups = _true_mark_scores(raw / f"rows/latency-seed{BENCHMARK_SEED}-{mode}.jsonl", replies_path)
            compact.append(
                f"| {label} | {concurrency} | {len(replies)} | {statistics.median(seconds):.3f} | "
                f"{seconds[int(0.9 * (len(seconds) - 1))]:.3f} | {len(replies) / summary['wall_seconds']:.2f} | "
                f"{statistics.fmean(reply['completion_tokens'] for reply in replies):.0f} | "
                f"{sum(reply['finish_reason'] == 'length' for reply in replies)} | {_score_cells(groups)} |"
            )
    return "\n".join(
        [
            f"## Latency and tokens, seed {BENCHMARK_SEED}, true marks",
            "",
            "One vLLM 0.32.0 server on one H100 per model; the first rows of each tier, 10 a tier at concurrency 1 and "
            "100 a tier at 32, after four untimed requests. A request is timed from send to the full reply.",
            "",
            *compact,
        ]
    )


def _canonical_rows(path: Path) -> list[str]:
    """Each row with its route list dropped and its keys sorted: the rows as they were before rows carried ``routes``."""
    return [json.dumps({k: v for k, v in row.items() if k != "routes"}, sort_keys=True) for row in read_rows(path)]


def _row_hash_table(raw: Path) -> list[str]:
    """The stage 1 log's comparison of each row file with the submission's, and for each that differs, whether the
    two hold the same rows once the route list is dropped."""
    lines = (raw / REHEARSAL_LOG).read_text().split("row hashes, rehearsal then submission:")[1].strip().splitlines()
    table = ["| rows file | rebuilt sha256 | submission sha256 | verdict |", "|---|---|---|---|"]
    for index, line in enumerate(lines):
        if not line.endswith((": same", ": DIFFERENT OR MISSING")):
            continue
        name = line.split(":")[0]
        rebuilt, submitted = (lines[index + offset].split()[0] for offset in (1, 2))
        if rebuilt == submitted:
            verdict = "byte-identical"
        else:
            pair = [raw / f"{REHEARSAL}/mark-reading/{name}.jsonl", raw / f"rows/{name}.jsonl"]
            same = _canonical_rows(pair[0]) == _canonical_rows(pair[1])
            verdict = "same rows once the route list is dropped" if same else "rows differ"
        table.append(f"| {name} | {rebuilt[:16]} | {submitted[:16]} | {verdict} |")
    return table


def _logged(state: dict, key: str) -> dict[int, float]:
    return {entry["step"]: float(entry[key]) for entry in state["log_history"] if key in entry}


def _training_comparison(raw: Path) -> list[str]:
    """The SFT runs' logged losses and final eval loss, and the environment stages' logged rewards, submission first."""
    sft = [json.loads((raw / path).read_text()) for path in REHEARSAL_STATES["final SFT"]]
    losses = [_logged(state, "loss") for state in sft]
    steps = sorted(set(losses[0]) & set(losses[1]))
    gaps = [abs(losses[0][step] - losses[1][step]) for step in steps]
    last = [statistics.mean(loss[step] for step in steps[-10:]) for loss in losses]
    evals = [_logged(state, "eval_loss") for state in sft]
    final_eval = [evaluated[max(evaluated)] for evaluated in evals]
    env = [_logged(json.loads((raw / path).read_text()), "reward") for path in REHEARSAL_STATES["environment stage"]]
    env_steps = sorted(set(env[0]) & set(env[1]))
    return [
        "| final SFT | logged steps | step 1 loss | mean and largest gap in logged loss | mean of last 10 logged losses "
        "| last eval loss |",
        "|---|---|---|---|---|---|",
        f"| submission's run, rebuilt | {len(steps)} | {losses[0][steps[0]]:.4f}, {losses[1][steps[0]]:.4f} | "
        f"{statistics.mean(gaps):.5f}, {max(gaps):.5f} | {last[0]:.4f}, {last[1]:.4f} | "
        f"{final_eval[0]:.4f}, {final_eval[1]:.4f} |",
        "",
        "| environment stage | steps with a logged reward | step 1 reward | mean of the logged rewards | "
        "last logged reward |",
        "|---|---|---|---|---|",
        f"| submission's run, rebuilt | {', '.join(map(str, env_steps))} | "
        f"{env[0][env_steps[0]]:.4f}, {env[1][env_steps[0]]:.4f} | "
        + ", ".join(f"{statistics.mean(r[step] for step in env_steps):.4f}" for r in env)
        + " | "
        + ", ".join(f"{r[env_steps[-1]]:.4f}" for r in env)
        + " |",
    ]


def rehearsal_tables(raw: Path) -> str:
    scores = [
        "| check | model | lookup [95%] | threshold [95%] | exception [95%] | mean |",
        "|---|---|---|---|---|---|",
    ]
    full = []
    for check, seed in (("gate, seed 1", 1), ("fresh seed 11", 11)):
        rows = raw / f"score/rows-seed{seed}-default-200x4x16.jsonl"
        for label, served in REHEARSAL_MODELS.items():
            replies = raw / f"score/replies-{served}-seed{seed}-default-200x4x16.jsonl"
            scores.append(f"| {check} | {label} | {_score_cells(_true_mark_scores(rows, replies))} |")
    for label, name in REHEARSAL_EPISODES.items():
        table = asyncio.run(_episode_table(raw / "episodes" / name, seed=7, chat=True))
        full.append(f"#### {label}, seed 7, chat form\n\n{table}")
    return "\n".join(
        [
            "## Rehearsal of reproduce.sh: row files against the submission's",
            "",
            *_row_hash_table(raw),
            "",
            "## Rehearsal: training logs against the submission's runs",
            "",
            *_training_comparison(raw),
            "",
            "## Rehearsal: gate and a fresh seed, true marks, score by tier",
            "",
            *scores,
            "",
            "## Rehearsal: own-memory episodes, seed 7, chat form",
            "",
            *full,
        ]
    )


def _same_replies(first: Path, second: Path) -> float:
    """The share of items whose reply text is the same in both replies files, which must hold the same items."""
    one = {reply["id"]: reply["content"] for reply in read_rows(first)}
    two = {reply["id"]: reply["content"] for reply in read_rows(second)}
    if one.keys() != two.keys():
        raise ValueError(f"{first.name} and {second.name} hold different items")
    return sum(one[item] == two[item] for item in one) / len(one)


def serving_image_tables(raw: Path) -> str:
    compact = [
        "| model | served as | seed | Halo image | upstream image | difference | same reply text |",
        "|---|---|---|---|---|---|---|",
    ]
    means = ["| model | Halo image | upstream image |", "|---|---|---|"]
    full = []
    for label, upstream in UPSTREAM_MODELS.items():
        halo_means, upstream_means = [], []
        for seed in FRESH_SEEDS:
            rows = raw / f"score/rows-seed{seed}-default-200x4x16.jsonl"
            halo_replies = raw / f"score/replies-{FRESH_MODELS[label]}-seed{seed}-default-200x4x16.jsonl"
            upstream_replies = raw / f"upstream/replies-{upstream}-seed{seed}-default-200x4x16.jsonl"
            served_as = ", ".join(sorted({reply["model"] for reply in read_rows(upstream_replies)}))
            halo_means.append(_tier_mean(_true_mark_scores(rows, halo_replies)))
            upstream_means.append(_tier_mean(_true_mark_scores(rows, upstream_replies)))
            compact.append(
                f"| {label} | `{served_as}` | {seed} | {halo_means[-1]:.3f} | {upstream_means[-1]:.3f} | "
                f"{upstream_means[-1] - halo_means[-1]:+.3f} | {_same_replies(halo_replies, upstream_replies):.3f} |"
            )
            full.append(
                f"#### {label}, seed {seed}, upstream image\n\n{report_mark_reading_eval(rows, [upstream_replies])}"
            )
        means.append(f"| {label} | {statistics.fmean(halo_means):.6f} | {statistics.fmean(upstream_means):.6f} |")
    return "\n".join(
        [
            "## Fresh seeds, true marks: mean score over the tiers on the Halo image and on upstream vLLM's image",
            "",
            "The difference is the upstream image's unrounded mean less the Halo image's. The last column is the share",
            "of the seed's 7,200 replies, all three marks conditions, whose text is the same on both images.",
            "",
            *compact,
            "",
            "## Fresh seeds, true marks: mean score over the tiers and over the seeds, to six decimals",
            "",
            *means,
            "",
            "## Upstream image: full tables",
            "",
            *full,
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("raw", type=Path, help="Directory holding score/, replies/dev/, rows/ and episodes/.")
    parser.add_argument("output", type=Path, help="Directory the tables are written to.")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "fresh-seeds.md").write_text(fresh_tables(args.raw) + "\n")
    (args.output / "serving-image.md").write_text(serving_image_tables(args.raw) + "\n")
    (args.output / "dev.md").write_text(dev_tables(args.raw) + "\n")
    (args.output / "reported-checks.md").write_text(reported_tables(args.raw) + "\n")
    (args.output / "episodes.md").write_text(episode_tables(args.raw) + "\n")
    (args.output / "training-seeds.md").write_text(training_seed_tables(args.raw) + "\n")
    (args.output / "curve.md").write_text(curve_tables(args.raw) + "\n")
    (args.output / "jobs.md").write_text(job_tables(args.raw) + "\n")
    (args.output / "benchmark.md").write_text(benchmark_table(args.raw) + "\n")
    (args.output / "latency.md").write_text(latency_tables(args.raw) + "\n")
    (args.output / "rehearsal.md").write_text(rehearsal_tables(args.raw) + "\n")


if __name__ == "__main__":
    main()
