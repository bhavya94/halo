"""Latency and tokens per answer of a served model on mark-reading rows, at one concurrency.

Asks the first ``--per_tier`` true-marks rows of each tier, ``--concurrency`` requests at a time after a few untimed
warm-up requests, and times each request from send to the full reply. Writes one JSON line per answer and prints the
latency and token summary, then the gate's table for the same answers, graded by Halo's own functions.

Usage: python competition/results/latency_check.py --base_url <server> --model <model> --rows <rows.jsonl>
    --per_tier 10 --concurrency 1 --max_tokens 16384 --output <file.jsonl>
"""

import argparse
import asyncio
import json
import statistics
import sys
import time
from pathlib import Path

from openai import AsyncOpenAI

from halo.data.mark_reading.gate import score_replies, summarize
from halo.data.mark_reading.items import read_rows
from halo.data.mark_reading.rules import TIERS
from halo.entrypoints.mark_reading_eval import format_table

WARMUP_REQUESTS = 4


def pick_rows(rows: list[dict], per_tier: int) -> list[dict]:
    true_rows = [row for row in rows if row["marks"] == "true"]
    return [row for tier in TIERS for row in [r for r in true_rows if r["tier"] == tier][:per_tier]]


async def ask(client: AsyncOpenAI, args: argparse.Namespace, row: dict) -> dict:
    started = time.perf_counter()
    response = await client.chat.completions.create(
        model=args.model,
        messages=row["prompt"],
        max_tokens=args.max_tokens,
        temperature=args.temperature,
        timeout=args.request_timeout,
    )
    seconds = time.perf_counter() - started
    choice = response.choices[0]
    return {
        "id": row["id"],
        "seconds": seconds,
        "content": choice.message.content,
        "finish_reason": choice.finish_reason,
        "prompt_tokens": response.usage.prompt_tokens,
        "completion_tokens": response.usage.completion_tokens,
    }


async def run(args: argparse.Namespace) -> None:
    output = Path(args.output)
    if output.exists():
        raise SystemExit(f"{output} exists; a timing run writes a new file")
    rows = read_rows(Path(args.rows))
    asked = pick_rows(rows, args.per_tier)
    client = AsyncOpenAI(base_url=args.base_url, api_key="EMPTY")
    for row in asked[:WARMUP_REQUESTS]:
        await ask(client, args, row)
    gate = asyncio.Semaphore(args.concurrency)

    async def one(row: dict) -> dict:
        async with gate:
            return await ask(client, args, row)

    started = time.perf_counter()
    replies = await asyncio.gather(*(one(row) for row in asked))
    wall = time.perf_counter() - started
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("".join(json.dumps(reply) + "\n" for reply in replies))
    seconds = sorted(reply["seconds"] for reply in replies)
    tokens = [reply["completion_tokens"] for reply in replies]
    summary = {
        "model": args.model,
        "concurrency": args.concurrency,
        "answers": len(replies),
        "wall_seconds": wall,
        "answers_per_second": len(replies) / wall,
        "latency_median_s": statistics.median(seconds),
        "latency_p90_s": seconds[int(0.9 * (len(seconds) - 1))],
        "latency_mean_s": statistics.fmean(seconds),
        "tokens_mean": statistics.fmean(tokens),
        "tokens_median": statistics.median(tokens),
        "truncated": sum(reply["finish_reason"] == "length" for reply in replies),
    }
    output.with_suffix(".summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    rows_by_id = {row["id"]: row for row in asked}
    table = format_table(
        f"{args.model}, concurrency {args.concurrency}", summarize(score_replies(rows_by_id, replies))
    )
    sys.stdout.write(json.dumps(summary) + "\n\n" + table + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base_url", default="http://127.0.0.1:8000/v1")
    parser.add_argument("--model", required=True)
    parser.add_argument("--rows", required=True, help="Rows from prepare_mark_reading.py.")
    parser.add_argument("--per_tier", type=int, required=True, help="True-marks rows asked per tier, first ones.")
    parser.add_argument("--concurrency", type=int, required=True)
    parser.add_argument("--max_tokens", type=int, required=True)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--request_timeout", type=float, default=3600)
    parser.add_argument("--output", required=True)
    asyncio.run(run(parser.parse_args()))


if __name__ == "__main__":
    main()
