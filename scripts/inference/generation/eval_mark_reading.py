"""Ask a served model the mark-reading rows under one sampling setup (``run``), print the gate's table for one or
more runs' replies (``report``), do both on a seed's fresh direct-mode items (``score``), score a list of models behind
OpenAI-compatible endpoints in one table (``benchmark``), or play own-memory episodes, where the past attempts are the
model's own earlier answers (``episode``)."""

import argparse
from pathlib import Path

from halo.data.mark_reading.items import (
    DEFAULT_ATTEMPTS_PER_ITEM,
    DEFAULT_ITEMS_PER_RULE,
    DEFAULT_RULES_PER_TIER,
    MARKS,
    NAME_SETS,
)
from halo.entrypoints.mark_reading_eval import (
    Sampling,
    benchmark_mark_reading,
    load_benchmark_models,
    report_mark_reading_eval,
    run_mark_reading_episodes,
    run_mark_reading_eval,
    score_mark_reading,
)
from halo.entrypoints.resumable_generation import run_async_cli
from halo.inference.openai_client import REQUEST_TIMEOUT_SECONDS, build_openai_client
from halo.log import configure_cli_logging
from scripts.cli_arguments import add_openai_endpoint_args
from scripts.inference.inference_arguments import add_generation_args


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    run = commands.add_parser("run", help="Ask the served model every row not yet in --output_path.")
    add_openai_endpoint_args(run, model_help="Served model name.")
    run.add_argument("--rows", type=Path, required=True, help="Rows from prepare_mark_reading.py.")
    run.add_argument("--output_path", type=Path, required=True, help="JSONL of replies, appended to and resumed.")
    run.add_argument(
        "--marks",
        nargs="+",
        choices=MARKS,
        default=["true", "flipped"],
        help="Marks conditions to ask (default: %(default)s); 'none' is the control without attempts, and 'noisy' "
        "rows come from prepare_mark_reading.py --flip_rate.",
    )
    add_generation_args(run, temperature_default=0.0)
    run.add_argument("--top_p", type=float, default=None, help="Nucleus cutoff; omitted from requests when unset.")
    run.add_argument("--top_k", type=int, default=None, help="Top-k cutoff; omitted from requests when unset.")
    run.add_argument("--seed", type=int, default=None, help="Per-request sampling seed; omitted when unset.")
    run.add_argument(
        "--request_timeout",
        type=float,
        default=REQUEST_TIMEOUT_SECONDS,
        help="Per-request HTTP timeout in seconds (default: %(default)s); raise it for long reasoning under load.",
    )

    report = commands.add_parser("report", help="Print the gate's table for one or more replies files.")
    report.add_argument("--rows", type=Path, required=True, help="Rows the replies answer.")
    report.add_argument(
        "--replies", type=Path, nargs="+", required=True, help="Replies files; several are also pooled."
    )

    score = commands.add_parser(
        "score",
        help="Draw the direct-mode rows of --seed, ask the served model every marks condition greedily, and print "
        "the gate's table. Seeds 0 to 4 drew the pilot, gate, training, dev and held-out-names items.",
    )
    add_openai_endpoint_args(score, model_help="Served model name.")
    score.add_argument("--seed", type=int, required=True, help="Seed of the hidden rules and items.")
    score.add_argument(
        "--output_dir",
        type=Path,
        required=True,
        help="Directory for the rows and the replies; a rerun of the same command resumes the replies.",
    )
    score.add_argument(
        "--names",
        choices=NAME_SETS,
        default="default",
        help="Route and sender names; heldout is a set training never shows (default: %(default)s).",
    )
    score.add_argument(
        "--rules_per_tier", type=int, default=DEFAULT_RULES_PER_TIER, help="Rules per tier (default: %(default)s)."
    )
    score.add_argument(
        "--items_per_rule", type=int, default=DEFAULT_ITEMS_PER_RULE, help="Items per rule (default: %(default)s)."
    )
    score.add_argument(
        "--attempts_per_item",
        type=int,
        default=DEFAULT_ATTEMPTS_PER_ITEM,
        help="Past attempts shown per item (default: %(default)s).",
    )
    score.add_argument("--max_workers", type=int, default=128, help="Parallel requests (default: %(default)s).")
    score.add_argument(
        "--request_timeout",
        type=float,
        default=REQUEST_TIMEOUT_SECONDS,
        help="Per-request HTTP timeout in seconds (default: %(default)s).",
    )

    benchmark = commands.add_parser(
        "benchmark",
        help="Ask every model of a YAML list one true-marks item per rule of --seed, each in its own mode and sampling, "
        "and print one table of score per tier and tokens per answer.",
    )
    benchmark.add_argument(
        "--models",
        type=Path,
        nargs="+",
        required=True,
        help="YAML lists, tabled together; each entry: name, model, base_url, mode (direct or free), max_tokens, and optionally "
        "api_key_env, temperature (null keeps the served default), top_p, extra_body, max_workers, request_timeout.",
    )
    benchmark.add_argument("--output_dir", type=Path, required=True, help="Rows and replies; a rerun resumes them.")
    benchmark.add_argument("--seed", type=int, default=14, help="Seed of the rules and items (default: %(default)s).")
    benchmark.add_argument("--rules_per_tier", type=int, default=200, help="Rules per tier (default: %(default)s).")
    benchmark.add_argument(
        "--report_only", action="store_true", help="Table the replies already in --output_dir; ask nothing."
    )

    episode = commands.add_parser(
        "episode",
        help="Play one episode per hidden rule of --seed: each order is asked greedily in direct mode with the "
        "model's own earlier answers and their true marks as the past attempts. Prints accuracy per block of six "
        "orders beside the perfect reader reading the same memory.",
    )
    add_openai_endpoint_args(episode, model_help="Served model name.")
    episode.add_argument("--seed", type=int, required=True, help="Seed of the hidden rules and orders.")
    episode.add_argument(
        "--output_path", type=Path, required=True, help="JSONL of replies, appended to and resumed by turn."
    )
    episode.add_argument(
        "--names", choices=NAME_SETS, default="default", help="Names and wording (default: %(default)s)."
    )
    episode.add_argument(
        "--rules_per_tier", type=int, default=DEFAULT_RULES_PER_TIER, help="Episodes per tier (default: %(default)s)."
    )
    episode.add_argument("--orders", type=int, default=24, help="Orders per episode (default: %(default)s).")
    episode.add_argument(
        "--chat",
        action="store_true",
        help="Give the memory as earlier chat turns, each reply followed by its mark and the next order, instead of "
        "a list of past attempts in one prompt.",
    )
    episode.add_argument("--max_workers", type=int, default=128, help="Parallel requests (default: %(default)s).")
    episode.add_argument(
        "--request_timeout",
        type=float,
        default=REQUEST_TIMEOUT_SECONDS,
        help="Per-request HTTP timeout in seconds (default: %(default)s).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    if args.command == "report":
        configure_cli_logging()
        print(report_mark_reading_eval(args.rows, args.replies))
        return
    if args.command == "benchmark":
        models = load_benchmark_models(args.models)

        async def benchmark() -> None:
            print(
                await benchmark_mark_reading(
                    models,
                    args.output_dir,
                    seed=args.seed,
                    rules_per_tier=args.rules_per_tier,
                    ask=not args.report_only,
                )
            )

        run_async_cli(benchmark)
        return
    client = build_openai_client(base_url=args.base_url, api_key_override=args.api_key)
    if args.command == "score":

        async def score() -> None:
            print(
                await score_mark_reading(
                    args.output_dir,
                    seed=args.seed,
                    names=args.names,
                    rules_per_tier=args.rules_per_tier,
                    items_per_rule=args.items_per_rule,
                    attempts_per_item=args.attempts_per_item,
                    client=client,
                    model=args.model,
                    max_workers=args.max_workers,
                    request_timeout=args.request_timeout,
                )
            )

        run_async_cli(score)
        return
    if args.command == "episode":

        async def episode() -> None:
            print(
                await run_mark_reading_episodes(
                    args.output_path,
                    seed=args.seed,
                    names=args.names,
                    rules_per_tier=args.rules_per_tier,
                    orders=args.orders,
                    chat=args.chat,
                    client=client,
                    model=args.model,
                    max_workers=args.max_workers,
                    request_timeout=args.request_timeout,
                )
            )

        run_async_cli(episode)
        return
    sampling = Sampling(
        temperature=args.temperature, max_tokens=args.max_tokens, top_p=args.top_p, top_k=args.top_k, seed=args.seed
    )
    run_async_cli(
        lambda: run_mark_reading_eval(
            args.rows,
            args.output_path,
            client=client,
            model=args.model,
            sampling=sampling,
            marks=args.marks,
            max_workers=args.max_workers,
            request_timeout=args.request_timeout,
        )
    )


if __name__ == "__main__":
    main()
