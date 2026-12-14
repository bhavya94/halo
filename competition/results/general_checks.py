"""Paired IFEval and BFCL tables: each model against the base on the same prompts, with a 95% paired bootstrap.

Reads the outputs as the check runs wrote them under one directory: ``ifeval/<label>/`` (lm-evaluation-harness
samples) and ``bfcl/<label>/`` (bfcl-eval result and score files). A model with every non-live BFCL category also
gets a row pooling all its tests, each counted once. Each row's resamples are seeded by the model and the row's name,
so a row's interval does not depend on which other models the command names.

Usage: python competition/results/general_checks.py <general dir> <label> [<label> ...]
"""

import argparse
import glob
import json
import random
import sys
from pathlib import Path

BFCL_CATEGORIES = (
    "simple_python",
    "simple_java",
    "simple_javascript",
    "multiple",
    "parallel",
    "parallel_multiple",
    "irrelevance",
)
RESAMPLES = 2000


def load_ifeval(root: Path, label: str) -> dict[int, tuple] | None:
    """Per prompt: prompt-level strict and loose, then the per-instruction strict and loose lists."""
    paths = glob.glob(f"{root}/ifeval/{label}/**/samples_ifeval_*.jsonl", recursive=True)
    if not paths:
        return None
    (path,) = paths
    rows = {}
    for line in Path(path).read_text().splitlines():
        row = json.loads(line)
        rows[row["doc_id"]] = (
            row["prompt_level_strict_acc"],
            row["prompt_level_loose_acc"],
            row["inst_level_strict_acc"],
            row["inst_level_loose_acc"],
        )
    return rows


def load_bfcl(root: Path, label: str) -> dict[str, dict[str, bool]]:
    """Per category run: each test id and whether it passed. A score file lists its summary, then each failure."""
    out = {}
    for category in BFCL_CATEGORIES:
        results = glob.glob(f"{root}/bfcl/{label}/result/**/BFCL_v4_{category}_result.json", recursive=True)
        if not results:
            continue
        (result,) = results
        (score,) = glob.glob(f"{root}/bfcl/{label}/score/**/BFCL_v4_{category}_score.json", recursive=True)
        ids = [json.loads(line)["id"] for line in Path(result).read_text().splitlines()]
        lines = [json.loads(line) for line in Path(score).read_text().splitlines()]
        if lines[0]["total_count"] != len(ids):
            raise ValueError(f"{label} {category}: the score file counts {lines[0]['total_count']}, not {len(ids)}")
        failed = {entry["id"] for entry in lines[1:]}
        out[category] = {test_id: test_id not in failed for test_id in ids}
    return out


def paired_row(name: str, pairs: list[tuple[float, float]], rng: random.Random) -> str:
    """A table row: n, the base and trained means, and the difference with its 2.5th and 97.5th percentiles."""
    n = len(pairs)
    base = sum(pair[0] for pair in pairs) / n
    trained = sum(pair[1] for pair in pairs) / n
    diffs = sorted(
        sum(trained - base for base, trained in (pairs[rng.randrange(n)] for _ in range(n))) / n
        for _ in range(RESAMPLES)
    )
    low, high = diffs[int(0.025 * RESAMPLES)], diffs[int(0.975 * RESAMPLES) - 1]
    return f"| {name} | {n} | {base:.3f} | {trained:.3f} | {trained - base:+.3f} [{low:+.3f}, {high:+.3f}] |"


def model_table(root: Path, label: str, base_ifeval: dict, base_bfcl: dict) -> str:
    lines = [
        f"### {label} against base",
        "",
        "| check | n | base | trained | trained − base [95%] |",
        "|---|---|---|---|---|",
    ]
    trained_ifeval = load_ifeval(root, label)
    if trained_ifeval is not None:
        ids = sorted(base_ifeval)
        if set(trained_ifeval) != set(ids):
            raise ValueError(f"{label}: IFEval prompts differ from the base's")
        for index, name in enumerate(("IFEval prompt-level strict", "IFEval prompt-level loose")):
            pairs = [(float(base_ifeval[i][index]), float(trained_ifeval[i][index])) for i in ids]
            lines.append(paired_row(name, pairs, random.Random(f"{label}/{name}")))
        for index, name in ((2, "IFEval instruction-level strict"), (3, "IFEval instruction-level loose")):
            pairs = [
                (float(b), float(t))
                for i in ids
                for b, t in zip(base_ifeval[i][index], trained_ifeval[i][index], strict=True)
            ]
            lines.append(paired_row(name, pairs, random.Random(f"{label}/{name}")))
    trained_bfcl = load_bfcl(root, label)
    pooled = []
    for category in (category for category in BFCL_CATEGORIES if category in trained_bfcl):
        ids = sorted(base_bfcl[category])
        if set(trained_bfcl[category]) != set(ids):
            raise ValueError(f"{label} {category}: BFCL tests differ from the base's")
        pairs = [(float(base_bfcl[category][i]), float(trained_bfcl[category][i])) for i in ids]
        pooled += pairs
        name = f"BFCL {category}"
        lines.append(paired_row(name, pairs, random.Random(f"{label}/{name}")))
    if set(trained_bfcl) == set(BFCL_CATEGORIES):
        name = "BFCL non-live, every test pooled"
        lines.append(paired_row(name, pooled, random.Random(f"{label}/{name}")))
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", type=Path, help="Directory holding ifeval/<label>/ and bfcl/<label>/.")
    parser.add_argument("labels", nargs="+", help="Models to compare with the one labelled base.")
    args = parser.parse_args()
    base_ifeval, base_bfcl = load_ifeval(args.root, "base"), load_bfcl(args.root, "base")
    tables = (model_table(args.root, label, base_ifeval, base_bfcl) for label in args.labels)
    sys.stdout.write("\n\n".join(tables) + "\n")


if __name__ == "__main__":
    main()
