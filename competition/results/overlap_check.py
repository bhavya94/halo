"""Overlap between training rows and the check sets: does a row's user turn repeat a BFCL or IFEval prompt?

A prompt matches exactly when its words, lowercased, are the same; it overlaps when it shares any run of 13 words, the
n-gram length of the GPT-3 decontamination check. Prints a markdown table per check set and every overlapping row.

Usage: python competition/results/overlap_check.py --rows <rows.jsonl> --bfcl_data <bfcl_eval/data dir>
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from datasets import load_dataset

RUN_WORDS = 13
IFEVAL_REVISION = "966cd89545d6b6acfd7638bc708b98261ca58e84"


def words(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def runs(text: str) -> set[tuple[str, ...]]:
    tokens = words(text)
    return {tuple(tokens[i : i + RUN_WORDS]) for i in range(len(tokens) - RUN_WORDS + 1)}


def bfcl_prompts(data_dir: Path) -> list[tuple[str, str]]:
    """Every user turn of every BFCL data file, as (file:id, text). Most files hold one JSON object a line; a file
    that is one JSON document is read whole."""
    prompts = []
    for path in sorted(data_dir.glob("BFCL_*.json")):
        text = path.read_text()
        try:
            rows = [json.loads(line) for line in text.splitlines() if line.strip()]
        except json.JSONDecodeError:
            whole = json.loads(text)
            rows = whole if isinstance(whole, list) else [whole]
        for row in rows:
            if not isinstance(row, dict):
                continue
            for turn in row.get("question", []):
                for message in turn if isinstance(turn, list) else [turn]:
                    if isinstance(message, dict) and message.get("role") == "user":
                        prompts.append((f"{path.name}:{row.get('id')}", message["content"]))
    return prompts


def ifeval_prompts() -> list[tuple[str, str]]:
    prompts = load_dataset("google/IFEval", split="train", revision=IFEVAL_REVISION)["prompt"]
    return [(f"ifeval:{index}", prompt) for index, prompt in enumerate(prompts)]


def overlap_section(name: str, prompts: list[tuple[str, str]], rows: list[dict]) -> str:
    exact = {" ".join(words(text)) for _, text in prompts}
    owner = {}
    for prompt_id, text in prompts:
        for run in runs(text):
            owner.setdefault(run, prompt_id)
    exact_hits, run_hits, found = Counter(), Counter(), []
    for row in rows:
        query = row["messages"][0]["content"]
        if " ".join(words(query)) in exact:
            exact_hits[row["source"]] += 1
        common = sorted(runs(query) & owner.keys())
        if common:
            run_hits[row["source"]] += 1
            found.append((row["id"], sorted({owner[run] for run in common}), " ".join(common[0])))
    sources = sorted({row["source"] for row in rows})
    lines = [
        f"### {name}: {len(prompts)} prompts against {len(rows)} rows",
        "",
        f"| source | rows | exact match | shares a run of {RUN_WORDS} words |",
        "|---|---|---|---|",
    ]
    counts = Counter(row["source"] for row in rows)
    lines += [f"| {source} | {counts[source]} | {exact_hits[source]} | {run_hits[source]} |" for source in sources]
    lines += [""] + [f'- {row_id} shares with {", ".join(owners)}: "{run}"' for row_id, owners, run in found]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rows", type=Path, required=True, help="Replay rows from prepare_mark_reading_replay.py.")
    parser.add_argument("--bfcl_data", type=Path, required=True, help="The data directory of the bfcl_eval package.")
    args = parser.parse_args()
    rows = [json.loads(line) for line in args.rows.read_text().splitlines()]
    sections = [
        overlap_section("BFCL", bfcl_prompts(args.bfcl_data), rows),
        overlap_section("IFEval", ifeval_prompts(), rows),
    ]
    sys.stdout.write("\n\n".join(sections) + "\n")


if __name__ == "__main__":
    main()
