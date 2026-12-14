"""Write the region task's eval rows as JSONL, true and flipped rewards, and print the perfect reader's accuracy and one
prompt. The region task is a test job, written from an outside article's description, that no training row uses."""

import argparse
from pathlib import Path

from halo.data.mark_reading.items import MODES
from halo.data.mark_reading.region_task import prepare_region_rows
from halo.log import configure_cli_logging


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output_path", type=Path, required=True, help="JSONL file to write the rows to.")
    parser.add_argument("--seed", type=int, required=True, help="Seed of the hidden rules and items.")
    parser.add_argument("--mode", choices=MODES, required=True, help="free or direct, as for prepare_mark_reading.py.")
    parser.add_argument("--rules", type=int, default=600, help="Hidden rules, one item each (default: %(default)s).")
    parser.add_argument("--attempts_per_item", type=int, required=True, help="Past orders shown per item.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    configure_cli_logging()
    args = parse_args(argv)
    print(
        prepare_region_rows(
            args.output_path,
            seed=args.seed,
            mode=args.mode,
            rules=args.rules,
            attempts_per_item=args.attempts_per_item,
        )
    )


if __name__ == "__main__":
    main()
