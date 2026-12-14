"""Write the mark-reading eval rows (true, flipped and no marks, or with ``--flip_rate`` each mark flipped at that
rate) as JSONL and print the perfect reader's accuracy per tier and one prompt per tier, or, with ``--training``,
training rows checked against eval rows for overlap."""

import argparse
from pathlib import Path

from halo.data.mark_reading.items import (
    DEFAULT_ATTEMPTS_PER_ITEM,
    DEFAULT_ITEMS_PER_RULE,
    DEFAULT_RULES_PER_TIER,
    MODES,
    NAME_SETS,
    NAMES,
    TRAINING_JOBS,
    TRAINING_KINDS,
    prepare_rows,
    prepare_training_rows,
)
from halo.log import configure_cli_logging


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output_path", type=Path, required=True, help="JSONL file to write the rows to.")
    parser.add_argument(
        "--seed", type=int, default=0, help="Seed of the hidden rules and items (default: %(default)s)."
    )
    parser.add_argument(
        "--mode",
        choices=MODES,
        required=True,
        help="free: the model may reason before its answer; direct: the prompt ends asking for the boxed route alone.",
    )
    parser.add_argument(
        "--names",
        choices=NAME_SETS,
        default="default",
        help="Names and wording of eval rows: default, repairs, freight and claims are the jobs SFT rows may be "
        "written in; heldout renames every route and sender of default; tickets is the held-out job, support tickets "
        "sent to teams (default: %(default)s).",
    )
    parser.add_argument(
        "--shots",
        type=int,
        default=0,
        help="Eval rows: worked examples of the item's tier put before the question as earlier turns, each a "
        "true-marks prompt answered with the perfect reader's pick (default: %(default)s).",
    )
    parser.add_argument(
        "--flip_rate",
        type=float,
        default=None,
        help="Eval rows: write only noisy rows, each mark inverted with this probability in a prompt worded as for "
        "true marks, scored against the reader that knows the rate.",
    )
    parser.add_argument(
        "--training",
        choices=TRAINING_KINDS,
        default=None,
        help="Write training rows instead, true marks in direct mode: sft answers with the perfect reader's pick; rl "
        "holds the prompt and the hidden rule's route, for a reward or for sampling a model's answers; episode holds "
        "each own-memory episode's opening turn and the spec the mark_reading_episode environment draws it from, "
        "--attempts_per_item orders long.",
    )
    parser.add_argument(
        "--jobs",
        nargs="+",
        choices=TRAINING_JOBS,
        default=["default"],
        help="With --training sft: the jobs the rows are written in, each item in one of them in turn by its rule's "
        "index (default: %(default)s).",
    )
    parser.add_argument(
        "--exclude",
        type=Path,
        nargs="+",
        default=[],
        help="With --training: eval rows files no training item may repeat or nearly repeat, compared by item content.",
    )
    parser.add_argument(
        "--first_rule",
        type=int,
        default=0,
        help="With --training: the first rule index drawn per tier, so a later range holds items an earlier training "
        "draw did not (default: %(default)s).",
    )
    parser.add_argument(
        "--rules_per_tier",
        type=int,
        default=DEFAULT_RULES_PER_TIER,
        help="Hidden rules drawn per tier (default: %(default)s).",
    )
    parser.add_argument(
        "--items_per_rule", type=int, default=DEFAULT_ITEMS_PER_RULE, help="Items per rule (default: %(default)s)."
    )
    parser.add_argument(
        "--attempts_per_item",
        type=int,
        default=DEFAULT_ATTEMPTS_PER_ITEM,
        help="Past attempts shown per item (default: %(default)s).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    configure_cli_logging()
    args = parse_args(argv)
    if args.training is None:
        if args.jobs != ["default"]:
            raise SystemExit("--jobs spreads --training sft rows over jobs; eval rows take one job with --names")
        print(
            prepare_rows(
                args.output_path,
                seed=args.seed,
                mode=args.mode,
                names=NAMES[args.names],
                rules_per_tier=args.rules_per_tier,
                items_per_rule=args.items_per_rule,
                attempts_per_item=args.attempts_per_item,
                shots=args.shots,
                flip_rate=args.flip_rate,
            )
        )
        return
    if args.mode != "direct" or args.names != "default" or args.shots or args.flip_rate is not None:
        raise SystemExit(
            "--training writes direct-mode rows in the default names with true marks and no worked examples: pass "
            "--mode direct --names default and no --shots or --flip_rate"
        )
    print(
        prepare_training_rows(
            args.output_path,
            kind=args.training,
            seed=args.seed,
            first_rule=args.first_rule,
            rules_per_tier=args.rules_per_tier,
            items_per_rule=args.items_per_rule,
            attempts_per_item=args.attempts_per_item,
            exclude=args.exclude,
            jobs=args.jobs,
        )
    )


if __name__ == "__main__":
    main()
