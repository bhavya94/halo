"""The email job, a test job no row trains on: ``write`` asks a writer model behind an OpenAI-compatible endpoint one
checked email for every order the draw can make, and ``rows`` writes a seed's eval rows with each order shown as its
email. Score the rows with ``eval_mark_reading.py run`` and ``report``, like any rows file."""

import argparse
import json
from pathlib import Path
from typing import get_args

from halo.data.mark_reading.email_task import EmailStyle, prepare_email_rows
from halo.data.mark_reading.items import DEFAULT_ATTEMPTS_PER_ITEM, MODES
from halo.entrypoints.mark_reading_emails import write_order_emails
from halo.entrypoints.resumable_generation import run_async_cli
from halo.inference.openai_client import REQUEST_TIMEOUT_SECONDS, build_openai_client
from halo.log import configure_cli_logging
from scripts.cli_arguments import add_openai_endpoint_args


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    write = commands.add_parser("write", help="Ask the writer an email for every order the file lacks.")
    add_openai_endpoint_args(write, model_help="The writer model, as its endpoint names it.")
    write.add_argument("--output_path", type=Path, required=True, help="JSONL of emails, appended to and resumed.")
    write.add_argument(
        "--style",
        choices=get_args(EmailStyle),
        default="plain",
        help="plain: one short request for every order; varied: each order's own tone, length, fact order and asides "
        "(default: %(default)s).",
    )
    write.add_argument("--temperature", type=float, default=0.7, help="Sampling temperature (default: %(default)s).")
    write.add_argument("--max_tokens", type=int, default=256, help="Tokens per email (default: %(default)s).")
    write.add_argument(
        "--tries", type=int, default=4, help="Emails asked per order before it is refused (default: %(default)s)."
    )
    write.add_argument("--max_workers", type=int, default=32, help="Requests in flight (default: %(default)s).")
    write.add_argument(
        "--extra_body", type=json.loads, default=None, help="JSON object of request fields the OpenAI schema lacks."
    )
    write.add_argument(
        "--request_timeout",
        type=float,
        default=REQUEST_TIMEOUT_SECONDS,
        help="Per-request HTTP timeout in seconds (default: %(default)s).",
    )

    rows = commands.add_parser("rows", help="Write a seed's eval rows with every order shown as its email.")
    rows.add_argument("--emails", type=Path, required=True, help="JSONL that write wrote.")
    rows.add_argument("--output_path", type=Path, required=True, help="JSONL file to write the rows to.")
    rows.add_argument("--seed", type=int, required=True, help="Seed of the hidden rules and items.")
    rows.add_argument("--mode", choices=MODES, required=True, help="free or direct, as for prepare_mark_reading.py.")
    rows.add_argument("--rules_per_tier", type=int, default=200, help="Hidden rules a tier (default: %(default)s).")
    rows.add_argument("--items_per_rule", type=int, default=1, help="Items a rule (default: %(default)s).")
    rows.add_argument(
        "--attempts_per_item",
        type=int,
        default=DEFAULT_ATTEMPTS_PER_ITEM,
        help="Past attempts an item shows (default: %(default)s).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    if args.command == "rows":
        configure_cli_logging()
        print(
            prepare_email_rows(
                args.output_path,
                args.emails,
                seed=args.seed,
                mode=args.mode,
                rules_per_tier=args.rules_per_tier,
                items_per_rule=args.items_per_rule,
                attempts_per_item=args.attempts_per_item,
            )
        )
        return
    client = build_openai_client(base_url=args.base_url, api_key_override=args.api_key)

    async def write() -> None:
        print(
            await write_order_emails(
                args.output_path,
                style=args.style,
                client=client,
                model=args.model,
                temperature=args.temperature,
                max_tokens=args.max_tokens,
                tries=args.tries,
                max_workers=args.max_workers,
                extra_body=args.extra_body,
                request_timeout=args.request_timeout,
            )
        )

    run_async_cli(write)


if __name__ == "__main__":
    main()
