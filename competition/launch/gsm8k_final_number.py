# ruff: noqa
# fmt: off
# Kept as it ran: below this header, the file is byte for byte as last saved where it ran (2026-12-05 22:55 UTC).
# modal_train.py loads it into its image, and it wrote four of the five GSM8K outputs of knowledge-checks.md: the base,
# stage 1, the final SFT model and the first environment run's step 50. competition/results/gsm8k_last_number.py, which
# wrote the submission's, is this script with GSM8K's revision pinned; the four outputs hold the same 1,319 gold
# answers as the submission's, id by id.
# It runs as it stands in Halo's image, against an OpenAI-compatible server.
"""GSM8K test with a plain prompt (the question as the only user message), greedy, graded on the reply's last number.

Scratch eval for the side-effect check, not part of the repo. Each reply is graded by Halo's ``is_correct_answer`` on
the last number the reply states, so a reply that reasons first and one that gives only the number are graded alike.
Appends one JSON line per question and resumes by id.
"""

import argparse
import asyncio
import json
import re
import statistics
from pathlib import Path

from datasets import load_dataset
from openai import AsyncOpenAI

from halo.rewards.graders.matching import is_correct_answer

NUMBER = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


def final_number(text: str) -> str | None:
    numbers = NUMBER.findall(text)
    return numbers[-1].replace(",", "").rstrip(".") if numbers else None


async def ask(client: AsyncOpenAI, model: str, question: str, max_tokens: int, timeout: float) -> tuple[str, int, str]:
    response = await client.chat.completions.create(
        model=model, messages=[{"role": "user", "content": question}], temperature=0.0, max_tokens=max_tokens,
        timeout=timeout)
    choice = response.choices[0]
    return choice.message.content or "", response.usage.completion_tokens, choice.finish_reason


async def run(args: argparse.Namespace) -> None:
    rows = load_dataset("openai/gsm8k", "main", split="test")
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    done = {json.loads(line)["id"] for line in output.read_text().splitlines()} if output.exists() else set()
    todo = [index for index in range(len(rows)) if index not in done]
    print(f"{len(todo)} of {len(rows)} questions to ask {args.model}; {len(done)} already in {output}", flush=True)
    client = AsyncOpenAI(base_url=args.base_url, api_key="EMPTY")
    gate = asyncio.Semaphore(args.max_workers)
    lock = asyncio.Lock()

    async def one(index: int) -> None:
        row = rows[index]
        gold = row["answer"].rsplit("####", 1)[-1].strip().replace(",", "")
        async with gate:
            reply, tokens, finish = await ask(client, args.model, row["question"], args.max_tokens, args.request_timeout)
        number = final_number(reply)
        record = {"id": index, "gold": gold, "final_number": number,
                  "correct": bool(number is not None and is_correct_answer(number, gold)),
                  "completion_tokens": tokens, "finish_reason": finish, "reply": reply}
        async with lock:
            with output.open("a") as file:
                file.write(json.dumps(record) + "\n")

    await asyncio.gather(*(one(index) for index in todo))
    records = [json.loads(line) for line in output.read_text().splitlines()]
    tokens = sorted(record["completion_tokens"] for record in records)
    summary = {
        "model": args.model, "questions": len(records),
        "accuracy": sum(record["correct"] for record in records) / len(records),
        "no_number": sum(record["final_number"] is None for record in records),
        "truncated": sum(record["finish_reason"] == "length" for record in records),
        "tokens_median": statistics.median(tokens), "tokens_mean": statistics.fmean(tokens),
        "tokens_p90": tokens[int(0.9 * (len(tokens) - 1))], "tokens_max": tokens[-1],
    }
    print(json.dumps(summary), flush=True)
    output.with_suffix(".summary.json").write_text(json.dumps(summary, indent=1) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base_url", default="http://127.0.0.1:8000/v1")
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--max_tokens", type=int, default=4096)
    parser.add_argument("--max_workers", type=int, default=128)
    parser.add_argument("--request_timeout", type=float, default=1800)
    asyncio.run(run(parser.parse_args()))


if __name__ == "__main__":
    main()
