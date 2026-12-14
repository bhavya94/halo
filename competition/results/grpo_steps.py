"""GRPO step statistics from each run's ``trainer_state.json``: mean reward, the share of steps with no gradient, the
mean share of groups whose answers all earned one reward, and entropy, over fixed windows of steps.

A step has no gradient when every group's answers earned the same reward, so every advantage is zero; the trainer
logs it with ``grad_norm`` 0. The online trainer logs the share of such groups as ``frac_reward_zero_std``, the
environment trainer as ``sampling/degenerate_group_frac``.

Usage: python competition/results/grpo_steps.py --window 50 <label>=<trainer_state.json> [...]
"""

import argparse
import json
import sys
from pathlib import Path

UNIFORM_GROUP_KEYS = ("frac_reward_zero_std", "sampling/degenerate_group_frac")


def logged_steps(path: Path) -> list[dict]:
    """The per-step entries of the log history, the ones that carry a loss, in step order."""
    history = json.loads(path.read_text())["log_history"]
    return sorted((entry for entry in history if "loss" in entry), key=lambda entry: entry["step"])


def uniform_groups(step: dict) -> float:
    """The share of the step's groups whose answers all earned one reward, under either trainer's key."""
    for key in UNIFORM_GROUP_KEYS:
        if key in step:
            return float(step[key])
    raise KeyError(f"step {step['step']} logs none of {UNIFORM_GROUP_KEYS}")


def window_row(label: str, steps: list[dict]) -> str:
    n = len(steps)
    reward = sum(float(step["reward"]) for step in steps) / n
    no_gradient = sum(float(step["grad_norm"]) == 0.0 for step in steps)
    uniform = sum(uniform_groups(step) for step in steps) / n
    entropy = sum(float(step["entropy"]) for step in steps) / n
    return (
        f"| {label} | {steps[0]['step']}–{steps[-1]['step']} | {reward:.3f} | {no_gradient}/{n} ({no_gradient / n:.2f}) "
        f"| {uniform:.3f} | {entropy:.3f} |"
    )


def run_table(label: str, path: Path, *, window: int, split: int) -> str:
    steps = logged_steps(path)
    lines = [
        f"### {label}: {len(steps)} logged steps",
        "",
        "| run | steps | mean reward | steps with no gradient | groups with one reward | entropy |",
        "|---|---|---|---|---|---|",
    ]
    halves = ([step for step in steps if step["step"] <= split], [step for step in steps if step["step"] > split])
    lines += [window_row(label, half) for half in halves if half and len(half) < len(steps)]
    lines.append(window_row(label, steps))
    lines += [window_row(label, steps[start : start + window]) for start in range(0, len(steps), window)]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("runs", nargs="+", help="label=path pairs, each path a trainer_state.json.")
    parser.add_argument("--window", type=int, default=50, help="Steps per window (default: %(default)s).")
    parser.add_argument(
        "--split", type=int, default=150, help="Last step of the first of two halves (default: %(default)s)."
    )
    args = parser.parse_args()
    tables = []
    for run in args.runs:
        label, path = run.split("=", 1)
        tables.append(run_table(label, Path(path), window=args.window, split=args.split))
    sys.stdout.write("\n\n".join(tables) + "\n")


if __name__ == "__main__":
    main()
