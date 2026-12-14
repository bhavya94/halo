"""Write preference rows from a model's sampled answers to mark-reading training rows (``prepare_mark_reading.py
--training rl``): DPO pairs of a right and a wrong answer, or KTO rows that label every answer, judged by the hidden
rule's route. Each ``--replies`` file is one complete ``eval_mark_reading.py run`` over the rows."""

import argparse
from pathlib import Path

from halo.data.mark_reading.preferences import PREFERENCE_KINDS
from halo.entrypoints.mark_reading_eval import prepare_preference_rows
from halo.log import configure_cli_logging


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=PREFERENCE_KINDS, required=True, help="dpo pairs or kto rows.")
    parser.add_argument("--rows", type=Path, required=True, help="The training rows the replies answer.")
    parser.add_argument("--replies", type=Path, nargs="+", required=True, help="One sampled run's replies per file.")
    parser.add_argument("--output_path", type=Path, required=True, help="JSONL file to write the rows to.")
    parser.add_argument(
        "--seed", type=int, default=0, help="Seed of the draw that picks each pair's answers (default: %(default)s)."
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    configure_cli_logging()
    args = parse_args(argv)
    print(
        prepare_preference_rows(
            args.output_path, kind=args.kind, rows_path=args.rows, reply_paths=args.replies, seed=args.seed
        )
    )


if __name__ == "__main__":
    main()
