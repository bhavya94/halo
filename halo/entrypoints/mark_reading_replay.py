"""The mark-reading replay rows' run: the pinned source files read, each drawn prompt rendered by the base model's
chat template and answered greedily by the served base model through the completions endpoint, the replies appended
to a JSONL resumable by id, and the SFT rows written from the replies that ended on their own and fit."""

import asyncio
import hashlib
import json
import logging
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path

import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download
from openai import AsyncOpenAI

from halo.data.mark_reading.items import write_rows
from halo.data.mark_reading.replay import (
    REPLAY_FILES,
    REPLAY_SOURCES,
    TOOL_CALL_TAG,
    ReplaySource,
    build_replay_row,
    render_replay_prompt,
)

logger = logging.getLogger(__name__)


def load_replay_sources() -> dict[ReplaySource, list[dict]]:
    """Each source's rows, read from its file at the pinned revision."""
    sources = {}
    for source in REPLAY_SOURCES:
        file = REPLAY_FILES[source]
        path = hf_hub_download(file.repo, file.filename, repo_type="dataset", revision=file.revision)
        if path.endswith(".parquet"):
            sources[source] = pq.read_table(path, columns=["prompt"]).to_pylist()
        else:
            sources[source] = json.loads(Path(path).read_text())
    return sources


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _read_replies(path: Path) -> dict[str, dict]:
    if not path.exists():
        return {}
    with path.open() as handle:
        return {record["id"]: record for record in map(json.loads, handle)}


async def run_replay_generation(
    prompts: Sequence[Mapping],
    output_path: Path,
    *,
    tokenizer,
    client: AsyncOpenAI,
    model: str,
    max_tokens: int,
    max_length: int,
    max_workers: int,
    request_timeout: float,
) -> str:
    """Asks every prompt not yet in ``<output_path stem>.replies.jsonl``, then writes the rows of the replies that
    stopped on their own and whose rendered row fits ``max_length`` tokens, and returns the summary. Raises when a
    stored reply answers a different rendered prompt, or when a prompt is still unanswered after the requests."""
    rendered = {prompt["id"]: render_replay_prompt(tokenizer, prompt) for prompt in prompts}
    replies_path = output_path.with_name(f"{output_path.stem}.replies.jsonl")
    replies = _read_replies(replies_path)
    for prompt_id, record in replies.items():
        if prompt_id in rendered and record["prompt_sha256"] != _digest(rendered[prompt_id]):
            raise ValueError(
                f"{replies_path} answers a different prompt under {prompt_id}: the draw or the template changed since "
                "it was written. Write to a new --output_path."
            )
    pending = [prompt for prompt in prompts if prompt["id"] not in replies]
    semaphore = asyncio.Semaphore(max_workers)
    replies_path.parent.mkdir(parents=True, exist_ok=True)
    with replies_path.open("a") as handle:

        async def ask(prompt: Mapping) -> None:
            text = rendered[prompt["id"]]
            try:
                async with semaphore:
                    completion = await client.completions.create(
                        model=model, prompt=text, max_tokens=max_tokens, temperature=0.0, timeout=request_timeout
                    )
            except Exception:
                logger.warning(f"request for {prompt['id']} failed; a rerun asks it again", exc_info=True)
                return
            choice = completion.choices[0]
            record = {
                "id": prompt["id"],
                "model": model,
                "prompt_sha256": _digest(text),
                "text": choice.text,
                "finish_reason": choice.finish_reason,
                "prompt_tokens": completion.usage.prompt_tokens,
                "completion_tokens": completion.usage.completion_tokens,
            }
            handle.write(json.dumps(record) + "\n")
            handle.flush()
            replies[prompt["id"]] = record

        await asyncio.gather(*(ask(prompt) for prompt in pending))
    missing = [prompt["id"] for prompt in prompts if prompt["id"] not in replies]
    if missing:
        raise RuntimeError(f"{len(missing)} prompts have no reply, {missing[0]} first: rerun the same command")

    rows = []
    counts: dict[str, Counter] = {source: Counter() for source in REPLAY_SOURCES}
    for prompt in prompts:
        reply = replies[prompt["id"]]
        count = counts[prompt["source"]]
        # The completion counts the end-of-turn token; the rendered row adds the newline after it.
        tokens = reply["prompt_tokens"] + reply["completion_tokens"] + 1
        if reply["finish_reason"] != "stop":
            count["cut"] += 1
        elif tokens > max_length:
            count["long"] += 1
        else:
            rows.append(build_replay_row(prompt, reply["text"]))
            count["kept"] += 1
            count["calls"] += TOOL_CALL_TAG in reply["text"]
            count["tokens"] += tokens
    write_rows(output_path, rows)
    lines = [
        f"Wrote {len(rows)} replay rows answered by {model} to {output_path}. Per source: rows kept, replies cut at "
        f"max_tokens, rows over max_length, kept replies calling a tool, and the kept rows' tokens:"
    ]
    for source, count in counts.items():
        fields = " ".join(
            f"{count[key]:>{width}}"
            for key, width in (("kept", 6), ("cut", 5), ("long", 5), ("calls", 6), ("tokens", 10))
        )
        lines.append(f"  {source:<17}{fields}")
    return "\n".join(lines)
