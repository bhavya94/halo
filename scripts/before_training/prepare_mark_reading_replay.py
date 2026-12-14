"""Write the mark-reading replay rows: public chat and function-calling prompts drawn from pinned dataset revisions
(xLAM irrelevance, Hermes function calling, UltraChat), each answered greedily by the served base model, for mixing
into the mark-reading SFT rows (agent-docs/data/mark-reading-gate.md)."""

import argparse
from pathlib import Path

from transformers import AutoTokenizer

from halo.data.mark_reading.replay import DEFAULT_REPLAY_COUNTS, REPLAY_SOURCES, build_replay_prompts
from halo.entrypoints.mark_reading_replay import load_replay_sources, run_replay_generation
from halo.entrypoints.resumable_generation import run_async_cli
from halo.inference.openai_client import REQUEST_TIMEOUT_SECONDS, build_openai_client
from scripts.cli_arguments import add_openai_endpoint_args


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    add_openai_endpoint_args(parser, model_help="Served base model; its tokenizer renders the prompts.")
    parser.add_argument(
        "--output_path",
        type=Path,
        required=True,
        help="JSONL of SFT rows; the replies go beside it in <stem>.replies.jsonl, which a rerun resumes.",
    )
    parser.add_argument("--seed", type=int, default=2, help="Seed of the prompt draw (default: %(default)s).")
    for source, count in DEFAULT_REPLAY_COUNTS.items():
        parser.add_argument(
            f"--{source}", type=int, default=count, help=f"Prompts drawn from {source} (default: %(default)s)."
        )
    parser.add_argument(
        "--exclude_ids",
        nargs="*",
        default=[],
        help="Prompt ids (such as xlam_irrelevance/887) dropped after the draw, which leaves every other prompt as drawn.",
    )
    parser.add_argument(
        "--max_tokens", type=int, default=2048, help="Reply cap; a reply cut there is left out (default: %(default)s)."
    )
    parser.add_argument(
        "--max_length",
        type=int,
        default=4096,
        help="Longest rendered row kept, in tokens; the SFT recipe's max_length (default: %(default)s).",
    )
    parser.add_argument("--max_workers", type=int, default=128, help="Parallel requests (default: %(default)s).")
    parser.add_argument(
        "--request_timeout",
        type=float,
        default=REQUEST_TIMEOUT_SECONDS,
        help="Per-request HTTP timeout in seconds (default: %(default)s).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    prompts = build_replay_prompts(
        load_replay_sources(),
        counts={source: getattr(args, source) for source in REPLAY_SOURCES},
        seed=args.seed,
        exclude=args.exclude_ids,
    )
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    client = build_openai_client(base_url=args.base_url, api_key_override=args.api_key)

    async def generate() -> None:
        print(
            await run_replay_generation(
                prompts,
                args.output_path,
                tokenizer=tokenizer,
                client=client,
                model=args.model,
                max_tokens=args.max_tokens,
                max_length=args.max_length,
                max_workers=args.max_workers,
                request_timeout=args.request_timeout,
            )
        )

    run_async_cli(generate)


if __name__ == "__main__":
    main()
