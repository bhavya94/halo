"""Spend by platform: what ran where and what it cost.

Reads Modal's ``modal billing report --show-resources --json`` (one row per app, resource and day) and the HF Jobs
usage the Hub serves at ``/api/settings/billing/usage/jobs`` (one row per job with its billed minutes and cost),
trimmed to the fields below, and the totals read by hand on the usage dashboards of the platforms with no such export.
Prints a markdown table per source: Modal by app and resource, HF Jobs by run, a run's vLLM server job and trainer
job taken together, and the dashboard readings.

Usage: python competition/results/platform_spend.py --modal <modal.json> --hf_jobs <hf-jobs.json> --readings <json>
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

JOB_ROLES = ("-vllm", "-trainer")


def modal_table(rows: list[dict]) -> str:
    cost = defaultdict(float)
    for row in rows:
        cost[(row["description"], row["resource"])] += float(row["cost"])
    apps = sorted({app for app, _ in cost}, key=lambda app: -sum(c for (a, _), c in cost.items() if a == app))
    resources = sorted({resource for _, resource in cost})
    days = sorted({row["interval_start"][:10] for row in rows})
    lines = [
        f"### Modal, {days[0]} to {days[-1]}: ${sum(cost.values()):.2f} metered",
        "",
        "| app | " + " | ".join(resources) + " | total |",
        "|---|" + "---|" * (len(resources) + 1),
    ]
    for app in apps:
        costs = [cost.get((app, resource), 0.0) for resource in resources]
        lines.append(f"| {app} | " + " | ".join(f"{c:.2f}" for c in costs) + f" | {sum(costs):.2f} |")
    return "\n".join(lines)


def run_name(job: str) -> str:
    for role in JOB_ROLES:
        if job.endswith(role):
            return job[: -len(role)]
    return job


def hf_jobs_table(jobs: list[dict]) -> str:
    minutes, cost, flavors, count = defaultdict(int), defaultdict(float), defaultdict(set), defaultdict(int)
    for job in jobs:
        run = run_name(job["name"])
        minutes[run] += job["minutes"]
        cost[run] += job["cost_usd"]
        flavors[run].add(job["flavor"])
        count[run] += 1
    starts = sorted(job["started_at"] for job in jobs)
    lines = [
        f"### HF Jobs, {starts[0][:10]} to {starts[-1][:10]}: ${sum(cost.values()):.2f} billed, "
        f"{sum(minutes.values())} minutes",
        "",
        "| run | jobs | flavor | billed minutes | cost |",
        "|---|---|---|---|---|",
    ]
    first_start = {}
    for job in sorted(jobs, key=lambda job: job["started_at"]):
        first_start.setdefault(run_name(job["name"]), job["started_at"])
    for run in sorted(cost, key=first_start.get):
        lines.append(
            f"| {run} | {count[run]} | {', '.join(sorted(flavors[run]))} | {minutes[run]} | ${cost[run]:.2f} |"
        )
    return "\n".join(lines)


def _spend(entry: dict) -> list[str]:
    cells = [f"${entry['usd']:.2f}", f"{entry['requests']:,}" if "requests" in entry else ""]
    tokens = f"{entry['tokens_million']:.2f} million" if "tokens_million" in entry else ""
    if "output_tokens_million" in entry:
        tokens += f", {entry['output_tokens_million']:.2f} million of them output"
    return [*cells, tokens]


def readings_table(readings: dict) -> str:
    names = [platform["platform"] for platform in readings["platforms"]]
    where = "its usage dashboard" if len(names) == 1 else "their usage dashboards"
    lines = [
        f"### {' and '.join(names)}, read on {where} on {readings['read_on']}",
        "",
        f"These totals were {readings['how']}.",
        "",
        "| platform | period | spend | requests | tokens |",
        "|---|---|---|---|---|",
    ]
    notes = []
    for platform in readings["platforms"]:
        lines.append(f"| {platform['platform']} | {platform['period']} | " + " | ".join(_spend(platform)) + " |")
        lines.extend(
            f"| of it, {part['what']} | | " + " | ".join(_spend(part)) + " |" for part in platform.get("parts", [])
        )
        if small := platform.get("under_one_cent"):
            names = ", ".join(small[:-1]) + f" and {small[-1]}" if len(small) > 1 else small[0]
            notes.append(f"{platform['platform']} also shows {names} at less than one cent each.")
    return "\n".join([*lines, *(["", *notes] if notes else [])])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--modal", type=Path, required=True, help="Modal's billing report as JSON.")
    parser.add_argument("--hf_jobs", type=Path, required=True, help="HF Jobs usage, one record per job.")
    parser.add_argument("--readings", type=Path, required=True, help="Totals read on the usage dashboards.")
    args = parser.parse_args()
    tables = [
        modal_table(json.loads(args.modal.read_text())),
        hf_jobs_table(json.loads(args.hf_jobs.read_text())),
        readings_table(json.loads(args.readings.read_text())),
    ]
    sys.stdout.write("\n\n".join(tables) + "\n")


if __name__ == "__main__":
    main()
