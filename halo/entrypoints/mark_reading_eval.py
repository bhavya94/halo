"""The mark-reading eval: the requests to a served model under one sampling setup, appended to a JSONL resumable by
row id, the report of a run's replies as the gate's table, the score of a model on a seed's fresh items, the benchmark
of a list of models behind OpenAI-compatible endpoints, own-memory episodes, and the preference rows built from sampled
runs."""

import asyncio
import hashlib
import json
import logging
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Any, get_args
from urllib.parse import urlparse

import yaml
from openai import AsyncOpenAI

from halo.data.mark_reading.episode import (
    build_turn_row,
    draw_episodes,
    draw_route,
    format_episode_table,
    summarize_episodes,
)
from halo.data.mark_reading.gate import CHANCE, Estimate, GroupSummary, score_replies, summarize
from halo.data.mark_reading.items import (
    DEFAULT_ATTEMPTS_PER_ITEM,
    MARKS,
    NAMES,
    Mode,
    NameSet,
    prepare_rows,
    read_rows,
    reject_training_seed,
    write_rows,
)
from halo.data.mark_reading.preferences import PreferenceKind, build_dpo_pairs, build_kto_rows
from halo.data.mark_reading.rules import TIERS
from halo.env import env_str
from halo.inference.endpoints import resolve_local_api_key
from halo.inference.openai_client import REQUEST_TIMEOUT_SECONDS, build_openai_client, generate_openai_response

logger = logging.getLogger(__name__)

# Left in the answer only when the server splits no reasoning off: the score would then grade the thinking.
_THINK_END = "</think>"
_PROGRESS_EVERY = 250
# A benchmark row whose replies name no route more often than this did not answer in the asked format.
FORMAT_NO_ROUTE_LIMIT = 0.05


@dataclass(frozen=True)
class Sampling:
    """``temperature`` ``None`` keeps the served default; ``extra_body`` holds request fields the OpenAI schema lacks,
    such as an endpoint's reasoning switch."""

    temperature: float | None
    max_tokens: int
    top_p: float | None = None
    top_k: int | None = None
    seed: int | None = None
    extra_body: Mapping[str, Any] | None = None

    def record(self) -> dict:
        """The setup stored with each reply; ``extra_body`` only when set, so replies stored before it existed still
        match their setup on a resume."""
        record = asdict(self)
        if record["extra_body"] is None:
            del record["extra_body"]
        return record


# The direct-mode gate's setup: greedy, and a cap far above the 7 or so tokens a boxed route takes.
SCORE_SAMPLING = Sampling(temperature=0.0, max_tokens=32)


def _prompt_digest(row: dict) -> str:
    return hashlib.sha256(json.dumps(row["prompt"], sort_keys=True).encode()).hexdigest()


async def _ask(row: dict, *, client: AsyncOpenAI, model: str, sampling: Sampling, request_timeout: float):
    """The reply to ``row``'s prompt, or ``None`` when the request fails, which a rerun asks again."""
    try:
        return await generate_openai_response(
            model,
            row["prompt"],
            client=client,
            temperature=sampling.temperature,
            max_tokens=sampling.max_tokens,
            request_timeout=request_timeout,
            top_p=sampling.top_p,
            top_k=sampling.top_k,
            seed=sampling.seed,
            extra_body=sampling.extra_body,
        )
    except Exception:
        logger.warning(f"request for {row['id']} failed; a rerun asks it again", exc_info=True)
        return None


def _reply_record(row: dict, response, *, model: str, sampling: Sampling) -> dict:
    """The stored reply. Raises on an answer holding ``</think>``, which would grade the thinking."""
    if _THINK_END in (response.answer or ""):
        raise RuntimeError(
            f"the answer to {row['id']} holds {_THINK_END}: the server split no reasoning off, so the score would "
            "grade the thinking. Serve a thinking model with --reasoning-parser qwen3."
        )
    return {
        "id": row["id"],
        "model": model,
        "sampling": sampling.record(),
        "prompt_sha256": _prompt_digest(row),
        "content": response.answer,
        "reasoning": response.reasoning,
        "finish_reason": response.finish_reason,
        "prompt_tokens": response.prompt_tokens,
        "completion_tokens": response.completion_tokens,
    }


async def run_mark_reading_eval(
    rows_path: Path,
    output_path: Path,
    *,
    client: AsyncOpenAI,
    model: str,
    sampling: Sampling,
    marks: Sequence[str],
    max_workers: int,
    request_timeout: float,
) -> None:
    """Ask ``model`` every row of the ``marks`` conditions that ``output_path`` does not hold yet and append each reply
    as it arrives. Raises on an answer holding ``</think>`` and, after the rest finish, on any failed request; a rerun
    of the same command asks only the rows still missing."""
    rows = [row for row in read_rows(rows_path) if row["marks"] in marks]
    done = {reply["id"] for reply in read_rows(output_path)} if output_path.exists() else set()
    pending = [row for row in rows if row["id"] not in done]
    logger.info(
        f"{len(pending)} of {len(rows)} rows to ask {model}; {len(rows) - len(pending)} already in {output_path}"
    )
    semaphore = asyncio.Semaphore(max_workers)

    async def ask(row: dict):
        async with semaphore:
            return row, await _ask(row, client=client, model=model, sampling=sampling, request_timeout=request_timeout)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    failed = 0
    with output_path.open("a", encoding="utf-8") as out:
        for finished, future in enumerate(asyncio.as_completed([ask(row) for row in pending]), start=1):
            row, response = await future
            if response is None:
                failed += 1
                continue
            out.write(json.dumps(_reply_record(row, response, model=model, sampling=sampling)) + "\n")
            out.flush()
            if finished % _PROGRESS_EVERY == 0:
                logger.info(f"{finished} of {len(pending)} replies, {failed} failed")
    if failed:
        raise RuntimeError(f"{failed} of {len(pending)} requests failed; rerun the same command to ask them again")


def _reject_incomplete(rows_by_id: dict[str, dict], replies: Sequence[dict], path: Path) -> None:
    """A run's file must hold exactly one reply per row of the conditions it covers, under one model and sampling, each
    asked the prompt its row holds: rows files of another mode or prompt share the row ids."""
    other_prompt = sum(
        1
        for reply in replies
        if reply["id"] in rows_by_id and reply["prompt_sha256"] != _prompt_digest(rows_by_id[reply["id"]])
    )
    if other_prompt:
        raise ValueError(
            f"{path}: {other_prompt} replies were asked a different prompt than the rows file holds for their id. "
            "Report it against the rows file its run was asked from."
        )
    ids = [reply["id"] for reply in replies]
    seen = set(ids)
    unknown = sorted(seen - rows_by_id.keys())
    duplicated = len(ids) - len(seen)
    setups = {json.dumps([reply["model"], reply["sampling"]], sort_keys=True) for reply in replies}
    marks = {rows_by_id[reply_id]["marks"] for reply_id in seen if reply_id in rows_by_id}
    missing = [row_id for row_id, row in rows_by_id.items() if row["marks"] in marks and row_id not in seen]
    if unknown or duplicated or missing or len(setups) != 1:
        raise ValueError(
            f"{path} is not one complete run: {len(missing)} rows missing, {duplicated} duplicated, "
            f"{len(unknown)} unknown ids, {len(setups)} model/sampling setups. Rerun its run command to finish it."
        )


def _format(estimate: Estimate | None) -> str:
    return "" if estimate is None else f"{estimate.value:.3f} [{estimate.low:.3f}, {estimate.high:.3f}]"


def format_table(title: str, summaries: Sequence[GroupSummary]) -> str:
    lines = [
        f"### {title}",
        "",
        "| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens "
        "| follows a flipped mark [95%] | its chance |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for group in summaries:
        follow_chance = "" if group.follow_chance is None else f"{group.follow_chance:.3f} (n={group.follow_replies})"
        lines.append(
            f"| {group.tier} | {group.marks} | {group.replies} | {group.rules} | {_format(group.accuracy)} "
            f"| {group.perfect:.3f} | {_format(group.score)} | {group.no_route_rate:.3f} | {group.truncated_rate:.3f} "
            f"| {group.mean_completion_tokens:.0f} | {_format(group.follow)} | {follow_chance} |"
        )
    above = [group.tier for group in summaries if group.marks == "none" and group.accuracy.low > CHANCE]
    if any(group.marks == "none" for group in summaries):
        verdict = ", ".join(above) if above else "none"
        lines += ["", f"Control without attempts, tiers whose accuracy interval lies wholly above chance: {verdict}"]
    true_scores = [group.score.value for group in summaries if group.marks == "true"]
    if len(true_scores) == len(TIERS):
        lines += ["", f"Mean score over the {len(TIERS)} tiers with true marks: {sum(true_scores) / len(TIERS):.3f}"]
    return "\n".join(lines)


def report_mark_reading_eval(rows_path: Path, reply_paths: Sequence[Path], *, seed: int = 0) -> str:
    """One table per replies file, then one over all of them pooled (the seeds of one sampled model)."""
    rows_by_id = {row["id"]: row for row in read_rows(rows_path)}
    tables = []
    pooled = []
    for path in reply_paths:
        replies = read_rows(path)
        _reject_incomplete(rows_by_id, replies, path)
        scored = score_replies(rows_by_id, replies)
        pooled += scored
        mode = rows_by_id[replies[0]["id"]]["mode"]
        title = f"{path.name}: {replies[0]['model']}, {mode} mode, {replies[0]['sampling']}"
        tables.append(format_table(title, summarize(scored, seed=seed)))
    if len(reply_paths) > 1:
        tables.append(format_table(f"pooled over {len(reply_paths)} files", summarize(pooled, seed=seed)))
    return "\n\n".join(tables)


async def score_mark_reading(
    output_dir: Path,
    *,
    seed: int,
    names: NameSet,
    rules_per_tier: int,
    items_per_rule: int,
    attempts_per_item: int,
    client: AsyncOpenAI,
    model: str,
    max_workers: int,
    request_timeout: float,
) -> str:
    """Draw the direct-mode rows of ``seed`` into ``output_dir``, ask ``model`` every marks condition under
    :data:`SCORE_SAMPLING`, and return the gate's table. The replies file is named by the model and the draw, so a
    rerun of the same command asks only the rows still missing."""
    draw = f"seed{seed}-{names}-{rules_per_tier}x{items_per_rule}x{attempts_per_item}"
    rows_path = output_dir / f"rows-{draw}.jsonl"
    replies_path = output_dir / f"replies-{model.replace('/', '--')}-{draw}.jsonl"
    summary = prepare_rows(
        rows_path,
        seed=seed,
        mode="direct",
        names=NAMES[names],
        rules_per_tier=rules_per_tier,
        items_per_rule=items_per_rule,
        attempts_per_item=attempts_per_item,
    )
    logger.info(summary.splitlines()[0])
    await run_mark_reading_eval(
        rows_path,
        replies_path,
        client=client,
        model=model,
        sampling=SCORE_SAMPLING,
        marks=MARKS,
        max_workers=max_workers,
        request_timeout=request_timeout,
    )
    return report_mark_reading_eval(rows_path, [replies_path])


@dataclass(frozen=True)
class BenchmarkModel:
    """One entry of a benchmark list: ``model`` as its endpoint names it, the environment variable holding the key
    (``None`` for a keyless local server), and the sampling it is asked under."""

    name: str
    model: str
    base_url: str
    mode: Mode
    max_tokens: int
    api_key_env: str | None = None
    temperature: float | None = 0.0
    top_p: float | None = None
    extra_body: Mapping[str, Any] | None = None
    max_workers: int = 32
    request_timeout: float = REQUEST_TIMEOUT_SECONDS

    @property
    def sampling(self) -> Sampling:
        return Sampling(
            temperature=self.temperature, max_tokens=self.max_tokens, top_p=self.top_p, extra_body=self.extra_body
        )


def load_benchmark_models(paths: Sequence[Path]) -> list[BenchmarkModel]:
    """The entries of one or more YAML lists, in order. Raises on an unknown or missing key, an unknown mode or a name
    repeated in any of the lists."""
    allowed = {field.name for field in fields(BenchmarkModel)}
    models = []
    for path in paths:
        for position, entry in enumerate(yaml.safe_load(path.read_text(encoding="utf-8")) or []):
            unknown = sorted(set(entry) - allowed)
            if unknown:
                raise ValueError(
                    f"{path}: entry {position} has unknown keys {unknown}; the keys are {sorted(allowed)}"
                )
            try:
                model = BenchmarkModel(**entry)
            except TypeError as error:
                raise ValueError(f"{path}: entry {position} ({entry.get('name')}): {error}") from error
            if model.mode not in get_args(Mode):
                raise ValueError(f"{path}: {model.name} asks mode {model.mode!r}; the modes are {get_args(Mode)}")
            models.append(model)
    repeated = sorted({model.name for model in models if [m.name for m in models].count(model.name) > 1})
    if repeated:
        raise ValueError(
            f"names {repeated} appear more than once in {[str(path) for path in paths]}; each names its replies file"
        )
    return models


def format_benchmark_table(
    title: str, results: Sequence[tuple[BenchmarkModel, list[dict], list[GroupSummary]]]
) -> str:
    """One row per model, marked out of format when more than :data:`FORMAT_NO_ROUTE_LIMIT` of its replies name no
    route, with a note under the table when any row is."""
    lines = [
        f"### {title}",
        "",
        "| model | endpoint | mode | lookup [95%] | threshold [95%] | exception [95%] | mean score | tokens per answer "
        "| no route | truncated | in format |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    out_of_format = False
    for entry, replies, summaries in results:
        scores = {group.tier: group.score for group in summaries}
        mean = sum(score.value for score in scores.values()) / len(TIERS)
        tokens = sum(reply["completion_tokens"] for reply in replies) / len(replies)
        no_route = sum(group.no_route_rate * group.replies for group in summaries) / len(replies)
        truncated = sum(group.truncated_rate * group.replies for group in summaries) / len(replies)
        in_format = no_route <= FORMAT_NO_ROUTE_LIMIT
        out_of_format |= not in_format
        lines.append(
            f"| {entry.name} | {urlparse(entry.base_url).hostname} | {entry.mode} "
            + " ".join(f"| {_format(scores[tier])}" for tier in TIERS)
            + f" | {mean:.3f} | {tokens:.0f} | {no_route:.3f} | {truncated:.3f} | {'yes' if in_format else 'no'} |"
        )
    if out_of_format:
        lines += [
            "",
            f"A row marked no names no route in more than {FORMAT_NO_ROUTE_LIMIT:.0%} of its replies, so it did not "
            "answer in the format the prompt asks for. Each such reply counts as wrong, so its score measures the "
            "format as well as the reading, and it supports no comparison with another row.",
        ]
    return "\n".join(lines)


async def benchmark_mark_reading(
    models: Sequence[BenchmarkModel],
    output_dir: Path,
    *,
    seed: int,
    rules_per_tier: int,
    attempts_per_item: int = DEFAULT_ATTEMPTS_PER_ITEM,
    ask: bool = True,
) -> str:
    """Ask every model one true-marks item per rule of ``seed`` in its mode and return one table: the score per tier
    and the mean completion tokens per answer, as each endpoint's usage reports them (reasoning included where the
    endpoint counts it). Replies go to ``output_dir/replies-<name>.jsonl`` and resume by row id. Every key is checked
    before any request. A model whose requests fail does not stop the rest; the table then leaves it out and this
    raises after it, naming the model. ``ask`` ``False`` tables the stored replies alone."""
    if ask and (unset := [m.name for m in models if m.api_key_env is not None and not env_str(m.api_key_env)]):
        raise ValueError(f"no key for {unset}: set the variable each names as api_key_env")
    rows_paths = {}
    for mode in sorted({model.mode for model in models}):
        rows_paths[mode] = output_dir / f"rows-seed{seed}-{mode}-{rules_per_tier}x1x{attempts_per_item}.jsonl"
        if ask:
            summary = prepare_rows(
                rows_paths[mode],
                seed=seed,
                mode=mode,
                names=NAMES["default"],
                rules_per_tier=rules_per_tier,
                items_per_rule=1,
                attempts_per_item=attempts_per_item,
            )
            logger.info(summary.splitlines()[0])
    results, unfinished = [], []
    for model in models:
        replies_path = output_dir / f"replies-{model.name}.jsonl"
        if ask:
            key = env_str(model.api_key_env) if model.api_key_env is not None else resolve_local_api_key()
            try:
                await run_mark_reading_eval(
                    rows_paths[model.mode],
                    replies_path,
                    client=build_openai_client(base_url=model.base_url, api_key_override=key),
                    model=model.model,
                    sampling=model.sampling,
                    marks=("true",),
                    max_workers=model.max_workers,
                    request_timeout=model.request_timeout,
                )
            except RuntimeError:
                logger.warning(f"{model.name}: requests failed; rerun the same command to ask the rest", exc_info=True)
                unfinished.append(model.name)
                continue
        rows_by_id = {row["id"]: row for row in read_rows(rows_paths[model.mode]) if row["marks"] == "true"}
        replies = read_rows(replies_path)
        _reject_incomplete(rows_by_id, replies, replies_path)
        results.append((model, replies, summarize(score_replies(rows_by_id, replies))))
    title = f"seed {seed}, {rules_per_tier} rules a tier, one item each, true marks"
    table = format_benchmark_table(title, results)
    if unfinished:
        raise RuntimeError(f"{table}\n\nUnfinished: {unfinished}. Rerun the same command to ask their missing rows.")
    return table


async def run_mark_reading_episodes(
    output_path: Path,
    *,
    seed: int,
    names: NameSet,
    rules_per_tier: int,
    orders: int,
    chat: bool,
    client: AsyncOpenAI,
    model: str,
    max_workers: int,
    request_timeout: float,
) -> str:
    """Ask ``model`` each own-memory episode of ``seed`` turn by turn under :data:`SCORE_SAMPLING`: every turn shows
    its earlier answers with their true marks, listed in the prompt or, with ``chat``, as earlier chat turns, so turn
    ``t`` of all episodes goes out once turn ``t - 1`` is back.
    Each reply is appended to ``output_path`` as it arrives, and a rerun asks only the turns still missing. Returns
    the table per tier and block of turns; raises on :data:`TRAINING_SEED`, and after the run when a request failed."""
    reject_training_seed(seed)
    episodes = draw_episodes(seed, rules_per_tier=rules_per_tier, orders=orders)
    stored = {reply["id"]: reply for reply in read_rows(output_path)} if output_path.exists() else {}
    if stored and {json.dumps([reply["model"], reply["sampling"]]) for reply in stored.values()} != {
        json.dumps([model, SCORE_SAMPLING.record()])
    }:
        raise ValueError(f"{output_path} holds replies of another model or sampling setup; write to a new file")
    answers: dict[str, list[str | None]] = {episode.item_id: [] for episode in episodes}
    contents: dict[str, list[str]] = {episode.item_id: [] for episode in episodes}
    rows: list[dict] = []
    replies: list[dict] = []
    semaphore = asyncio.Semaphore(max_workers)
    failed = 0

    async def ask(row: dict):
        async with semaphore:
            return row, await _ask(
                row, client=client, model=model, sampling=SCORE_SAMPLING, request_timeout=request_timeout
            )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("a", encoding="utf-8") as out:
        for turn in range(orders):
            due = [episode for episode in episodes if len(answers[episode.item_id]) == turn]
            turn_rows = [
                build_turn_row(
                    episode,
                    answers[episode.item_id],
                    names=NAMES[names],
                    replies=contents[episode.item_id] if chat else None,
                )
                for episode in due
            ]
            missing = [row for row in turn_rows if row["id"] not in stored]
            for row, response in await asyncio.gather(*(ask(row) for row in missing)):
                if response is None:
                    failed += 1
                    continue
                stored[row["id"]] = _reply_record(row, response, model=model, sampling=SCORE_SAMPLING)
                out.write(json.dumps(stored[row["id"]]) + "\n")
            out.flush()
            for episode, row in zip(due, turn_rows, strict=True):
                reply = stored.get(row["id"])
                if reply is None:
                    continue
                if reply["prompt_sha256"] != _prompt_digest(row):
                    raise ValueError(f"{output_path}: the stored reply to {row['id']} was asked another prompt")
                (scored,) = score_replies({row["id"]: row}, [reply])
                answers[episode.item_id].append(draw_route(scored.answered, NAMES[names]))
                contents[episode.item_id].append(reply["content"] or "")
                rows.append(row)
                replies.append(reply)
            logger.info(f"turn {turn + 1} of {orders}: {len(due)} episodes asked, {failed} requests failed so far")
    if failed:
        raise RuntimeError(f"{failed} requests failed; rerun the same command to finish their episodes")
    scored = score_replies({row["id"]: row for row in rows}, replies)
    form = "chat turns" if chat else "listed attempts"
    title = f"own memory as {form}: {model}, seed {seed}, {names} names, {len(episodes)} episodes of {orders} orders"
    return format_episode_table(title, summarize_episodes(scored, [row["turn"] for row in rows]))


def prepare_preference_rows(
    output_path: Path, *, kind: PreferenceKind, rows_path: Path, reply_paths: Sequence[Path], seed: int
) -> str:
    """Write DPO pairs or KTO rows to ``output_path`` from ``reply_paths``, each one complete sampled run over the rows
    of ``rows_path``; return the rows written per tier and the share of sampled answers that are right."""
    rows = read_rows(rows_path)
    rows_by_id = {row["id"]: row for row in rows}
    runs = []
    for path in reply_paths:
        replies = read_rows(path)
        _reject_incomplete(rows_by_id, replies, path)
        runs.append({reply["id"]: reply for reply in replies})
    built = build_dpo_pairs(rows, runs, seed=seed) if kind == "dpo" else build_kto_rows(rows, runs)
    write_rows(output_path, built)
    lines = [f"Wrote {len(built)} {kind} rows from {len(rows)} items x {len(runs)} sampled answers to {output_path}"]
    for tier in TIERS:
        tier_rows = [row for row in built if row["tier"] == tier]
        items = sum(row["tier"] == tier for row in rows)
        if kind == "dpo":
            lines.append(f"  {tier:<10} {len(tier_rows)} pairs from {items} items")
        else:
            right = sum(row["label"] for row in tier_rows) / len(tier_rows) if tier_rows else 0.0
            lines.append(f"  {tier:<10} {len(tier_rows)} rows, {right:.3f} labelled desirable")
    return "\n".join(lines)
