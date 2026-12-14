"""Shared text between the SFT rows and the eval rows of the fresh seeds.

Every mark-reading prompt is its tier's template around the item's own lines: the numbered past attempts and the new
order. This counts the eval prompts that copy an SFT prompt and the runs of 13 words they share with the SFT prompts,
as overlap_check.py measures overlap, once over the whole prompt and once over the item's own lines alone. Each attempt
line is drawn from few values, so it also counts, for each eval prompt, the most of its attempt lines that any one SFT
prompt holds, whatever their numbers.

Usage: python competition/results/text_overlap.py <raw dir> --sft_rows <train/sft-seed2.jsonl>
"""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from overlap_check import RUN_WORDS, runs, words

FRESH_SEEDS = (11, 12, 13)
ITEM_LINE = re.compile(r"^(\d+\. |New order: )")
ATTEMPT_LINE = re.compile(r"^\d+\. (.+)$", re.MULTILINE)


def item_lines(prompt: str) -> str:
    """The prompt's numbered past attempts and its new order, without the tier's template around them."""
    return "\n".join(line for line in prompt.splitlines() if ITEM_LINE.match(line))


def attempt_lines(prompt: str) -> list[str]:
    """The prompt's past attempts, each line without its number."""
    return ATTEMPT_LINE.findall(prompt)


def _most_shared(attempts: list[str], owners: dict[str, list[int]]) -> int:
    shared = Counter(index for line in set(attempts) for index in owners.get(line, ()))
    return max(shared.values(), default=0)


def _user_turns(path: Path, field: str) -> list[str]:
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    return [next(message["content"] for message in row[field] if message["role"] == "user") for row in rows]


def _run_hashes(texts: list[str]) -> set[int]:
    return {hash(run) for text in texts for run in runs(text)}


def _share(found: int, total: int) -> str:
    return f"{found / total:.3f}" if total else "none"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("raw", type=Path, help="Directory holding score/ as the evals wrote it.")
    parser.add_argument("--sft_rows", type=Path, required=True, help="The SFT rows, train/sft-seed2.jsonl.")
    args = parser.parse_args()
    sft = _user_turns(args.sft_rows, "messages")
    sft_exact = {" ".join(words(prompt)) for prompt in sft}
    sft_whole = _run_hashes(sft)
    sft_item = _run_hashes([item_lines(prompt) for prompt in sft])
    owners = defaultdict(list)
    for index, prompt in enumerate(sft):
        for line in set(attempt_lines(prompt)):
            owners[line].append(index)

    lines = [
        f"## Text shared by the {len(sft):,} SFT rows and the eval rows of fresh seeds "
        f"{', '.join(map(str, FRESH_SEEDS[:-1]))} and {FRESH_SEEDS[-1]}",
        "",
        f"A run is {RUN_WORDS} words in a row, lowercased, as `overlap_check.py` counts them. The item's own lines are",
        "its numbered past attempts and its new order; the rest of a prompt is its tier's template. A row with no",
        f"attempts shown has fewer than {RUN_WORDS} words of its own, so it shares no run of them. The last column",
        "takes each row that shows attempts and the one SFT prompt holding the most of its attempt lines, numbers",
        "left out, then gives the mean and the largest of that count over the rows.",
        "",
        "| eval seed | rows | copy of an SFT prompt | rows sharing a run, whole prompt | runs found in SFT prompts, "
        "whole prompt | rows sharing a run, item's own lines | runs found in SFT prompts, item's own lines | "
        "attempt lines one SFT prompt shares, mean / largest |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for seed in FRESH_SEEDS:
        prompts = _user_turns(args.raw / f"score/rows-seed{seed}-default-200x4x16.jsonl", "prompt")
        copies = sum(" ".join(words(prompt)) in sft_exact for prompt in prompts)
        cells = [str(len(prompts)), str(copies)]
        for texts, known in ((prompts, sft_whole), ([item_lines(prompt) for prompt in prompts], sft_item)):
            found = [[hash(run) in known for run in runs(text)] for text in texts]
            sharing = sum(any(hits) for hits in found)
            total = sum(len(hits) for hits in found)
            cells += [str(sharing), _share(sum(sum(hits) for hits in found), total)]
        shown = [attempts for attempts in map(attempt_lines, prompts) if attempts]
        most = [_most_shared(attempts, owners) for attempts in shown]
        cells.append(f"{sum(most) / len(most):.2f} / {max(most)} of {max(map(len, shown))}")
        lines.append(f"| {seed} | {' | '.join(cells)} |")
    sys.stdout.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
