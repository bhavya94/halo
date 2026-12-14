"""Hidden rules that eval seeds share with the training draws, and a model's accuracy on the items of shared rules.

No eval item repeats a training item, but a hidden rule can: a tier allows few enough rules (228 threshold rules) that
a training draw of 16,000 rules a tier holds most of them. This counts, per eval seed and tier, the eval rules that
also occur among the SFT rows' rules (seed 2, rules 0 to 15,999) and among every training draw's rules, then splits a
model's true-marks accuracy on the fresh seeds by whether the item's rule is an SFT rule.

Usage: python competition/results/rule_overlap.py <raw dir> --model <served name in score/replies-*> [--label <text>]
"""

import argparse
import sys
from collections.abc import Hashable
from pathlib import Path

from halo.data.mark_reading.gate import score_replies
from halo.data.mark_reading.items import (
    DEFAULT_ITEMS_PER_RULE,
    DEFAULT_RULES_PER_TIER,
    SHOT_FIRST_RULE,
    SHOT_POOL_RULES,
    TRAINING_SEED,
    draw_items,
    read_rows,
)
from halo.data.mark_reading.rules import TIERS, ExceptionRule, LookupRule, Rule, ThresholdRule

EVAL_SEEDS = (0, 1, 3, 4, 5, 11, 12, 13, 15)
FRESH_SEEDS = (11, 12, 13)
SFT_RULES = (0, 16000)
# Every training draw's rule range: SFT, DPO sampling, RL, episodes, worked examples.
TRAINING_RULES = (
    SFT_RULES,
    (16000, 22000),
    (22000, 25000),
    (30000, 31000),
    (SHOT_FIRST_RULE, SHOT_FIRST_RULE + SHOT_POOL_RULES),
)


def rule_key(rule: Rule) -> Hashable:
    """A rule as a hashable value: two draws hold the same rule when their keys are equal."""
    if isinstance(rule, LookupRule):
        return ("lookup", tuple(sorted(rule.sender_routes.items())))
    if isinstance(rule, ThresholdRule):
        return ("threshold", rule.cutoff_kg, rule.heavy_route, rule.light_route)
    if isinstance(rule, ExceptionRule):
        return ("exception", rule_key(rule.lookup), rule.exception_color, rule.exception_route)
    raise TypeError(f"no key for {type(rule).__name__}")


def _rules(first: int, end: int) -> set[Hashable]:
    items = draw_items(
        TRAINING_SEED, rules_per_tier=end - first, items_per_rule=1, attempts_per_item=0, first_rule=first
    )
    return {rule_key(item.rule) for item in items}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("raw", type=Path, help="Directory holding score/ as the evals wrote it.")
    parser.add_argument("--model", required=True, help="Served name in the fresh seeds' replies file names.")
    parser.add_argument("--label", default=None, help="The model's name in the table (default: --model).")
    args = parser.parse_args()
    sft = _rules(*SFT_RULES)
    training = set().union(*(_rules(*span) for span in TRAINING_RULES))

    lines = [
        f"## Eval rules that are also training rules ({DEFAULT_RULES_PER_TIER} rules a tier per seed)",
        "",
        "| eval seed | " + " | ".join(f"{tier}: SFT rules / any training draw" for tier in TIERS) + " |",
        "|---|" + "---|" * len(TIERS),
    ]
    rules_by_seed = {}
    for seed in EVAL_SEEDS:
        items = draw_items(
            seed, rules_per_tier=DEFAULT_RULES_PER_TIER, items_per_rule=DEFAULT_ITEMS_PER_RULE, attempts_per_item=0
        )
        rules_by_seed[seed] = {item.rule_id: rule_key(item.rule) for item in items}
        cells = []
        for tier in TIERS:
            keys = [key for rule_id, key in rules_by_seed[seed].items() if rule_id.startswith(f"{tier}-")]
            cells.append(f"{sum(key in sft for key in keys)} / {sum(key in training for key in keys)}")
        lines.append(f"| {seed} | {' | '.join(cells)} |")

    label = args.label or args.model
    lines += [
        "",
        f"## {label}, true marks on seeds {', '.join(map(str, FRESH_SEEDS))}: accuracy by whether the rule is an SFT rule",
        "",
        "| tier | items of SFT rules | accuracy | other items | accuracy |",
        "|---|---|---|---|---|",
    ]
    counts = {tier: {True: [0, 0], False: [0, 0]} for tier in TIERS}
    for seed in FRESH_SEEDS:
        rows = {row["id"]: row for row in read_rows(args.raw / f"score/rows-seed{seed}-default-200x4x16.jsonl")}
        replies = [
            reply
            for reply in read_rows(args.raw / f"score/replies-{args.model}-seed{seed}-default-200x4x16.jsonl")
            if rows[reply["id"]]["marks"] == "true"
        ]
        for scored in score_replies(rows, replies):
            shared = rules_by_seed[seed][scored.rule_id] in sft
            counts[scored.tier][shared][0] += 1
            counts[scored.tier][shared][1] += scored.correct
    for tier in TIERS:
        (shared_n, shared_right), (other_n, other_right) = counts[tier][True], counts[tier][False]
        shared_accuracy = f"{shared_right / shared_n:.3f}" if shared_n else "none"
        other_accuracy = f"{other_right / other_n:.3f}" if other_n else "none"
        lines.append(f"| {tier} | {shared_n} | {shared_accuracy} | {other_n} | {other_accuracy} |")
    sys.stdout.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
