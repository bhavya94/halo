"""Paired MMLU and GSM8K tables: each model against the base on the same questions, with general_checks.py's
bootstrap.

Reads ``<prefix>-mmlu.json`` (Halo's exam prompt), ``<prefix>-mmlu-letter.json`` (a system prompt asking for the
letter only) and ``<prefix>-gsm8k.jsonl`` under one directory. MMLU records carry no id; they are written in dataset
order, so questions pair by position, and a file whose subjects come in another order raises.

Usage: python competition/results/knowledge_checks.py <general dir> --base <prefix> <label>=<prefix> [...]
"""

import argparse
import json
import random
import sys
from pathlib import Path

from general_checks import paired_row


def load_mmlu(path: Path) -> list[tuple[str, bool]]:
    return [(record["group"], record["samples"][0]["success"]) for record in json.loads(path.read_text())]


def load_gsm8k(path: Path) -> dict[int, bool]:
    return {row["id"]: row["correct"] for row in map(json.loads, path.read_text().splitlines())}


def model_table(root: Path, label: str, prefix: str, base: str) -> str:
    lines = [
        f"### {label} against base",
        "",
        "| check | n | base | trained | trained − base [95%] |",
        "|---|---|---|---|---|",
    ]
    for name, suffix in (("MMLU, exam prompt", "mmlu.json"), ("MMLU, letter only", "mmlu-letter.json")):
        base_rows, trained_rows = load_mmlu(root / f"{base}-{suffix}"), load_mmlu(root / f"{prefix}-{suffix}")
        if [group for group, _ in base_rows] != [group for group, _ in trained_rows]:
            raise ValueError(f"{prefix}-{suffix}: subjects come in another order than the base's")
        pairs = [(float(b), float(t)) for (_, b), (_, t) in zip(base_rows, trained_rows, strict=True)]
        lines.append(paired_row(name, pairs, random.Random(f"{label}/{name}")))
    base_gsm8k, trained_gsm8k = load_gsm8k(root / f"{base}-gsm8k.jsonl"), load_gsm8k(root / f"{prefix}-gsm8k.jsonl")
    if base_gsm8k.keys() != trained_gsm8k.keys():
        raise ValueError(f"{prefix}-gsm8k.jsonl: questions differ from the base's")
    pairs = [(float(base_gsm8k[i]), float(trained_gsm8k[i])) for i in sorted(base_gsm8k)]
    lines.append(paired_row("GSM8K, last number", pairs, random.Random(f"{label}/GSM8K")))
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", type=Path, help="Directory holding the MMLU and GSM8K outputs.")
    parser.add_argument("--base", required=True, help="File prefix of the base model's outputs.")
    parser.add_argument("models", nargs="+", help="label=prefix pairs of the models to compare.")
    args = parser.parse_args()
    tables = [model_table(args.root, *model.split("=", 1), args.base) for model in args.models]
    sys.stdout.write("\n\n".join(tables) + "\n")


if __name__ == "__main__":
    main()
