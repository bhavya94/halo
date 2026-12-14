#!/usr/bin/env python
"""The mark-reading eval run: it sends exactly the configured sampling, stores the answer apart from the reasoning
with the finish reason and token counts, resumes by row id, refuses an answer still holding ``</think>``, and the
report refuses a run that is not complete. The score asks a seed's fresh direct-mode rows greedily, the benchmark asks
each listed model the seed's true-marks rows in its own mode and sampling, an own-memory episode shows each turn the
model's own earlier answers and resumes by turn, and preference rows come only from complete sampled runs."""

import asyncio
import json
import types

import pytest

from halo.data.mark_reading.episode import build_turn_row, draw_episodes
from halo.data.mark_reading.items import (
    DIRECT_LINE,
    ITEM_MARKS,
    NAMES,
    TRAINING_SEED,
    build_rows,
    draw_items,
    read_rows,
    write_rows,
)
from halo.entrypoints import mark_reading_eval
from halo.entrypoints.mark_reading_eval import (
    FORMAT_NO_ROUTE_LIMIT,
    BenchmarkModel,
    Sampling,
    benchmark_mark_reading,
    load_benchmark_models,
    prepare_preference_rows,
    report_mark_reading_eval,
    run_mark_reading_episodes,
    run_mark_reading_eval,
    score_mark_reading,
)
from tests.common.fake_chat_client import FakeChatClient

_SAMPLING = Sampling(temperature=0.6, max_tokens=64, top_p=0.95, top_k=20, seed=2)
_ITEMS = draw_items(1, rules_per_tier=1, items_per_rule=2, attempts_per_item=3)


def _completion(content: str | None, reasoning: str | None = "thinking", finish_reason: str = "stop"):
    message = types.SimpleNamespace(content=content, tool_calls=None, reasoning=reasoning, reasoning_content=None)
    choice = types.SimpleNamespace(message=message, finish_reason=finish_reason, stop_reason=None)
    usage = types.SimpleNamespace(prompt_tokens=11, completion_tokens=7, total_tokens=18)
    return types.SimpleNamespace(choices=[choice], usage=usage)


class _AnsweringClient(FakeChatClient):
    """Answers each prompt's row with ``reply(content)``, records every request, and fails the listed prompts."""

    def __init__(self, reply=lambda content: _completion("\\boxed{Plum}"), failing=()):
        super().__init__()
        self.requests: list[dict] = []
        self._reply = reply
        self._failing = set(failing)

    async def _create(self, **kwargs):
        self.requests.append(kwargs)
        content = kwargs["messages"][0]["content"]
        if content in self._failing:
            raise RuntimeError("endpoint down")
        return self._reply(content)


@pytest.fixture
def rows_path(tmp_path):
    path = tmp_path / "rows.jsonl"
    write_rows(path, build_rows(_ITEMS, mode="free"))
    return path


def _run(rows_path, output_path, client, marks=("true", "flipped")):
    asyncio.run(
        run_mark_reading_eval(
            rows_path,
            output_path,
            client=client,
            model="served",
            sampling=_SAMPLING,
            marks=marks,
            max_workers=4,
            request_timeout=900.0,
        )
    )


def test_a_run_sends_the_configured_sampling_and_stores_each_part_of_the_reply(rows_path, tmp_path):
    client = _AnsweringClient()
    output = tmp_path / "replies.jsonl"
    _run(rows_path, output, client)
    rows = read_rows(rows_path)
    asked = [row for row in rows if row["marks"] in ("true", "flipped")]
    assert len(client.requests) == len(asked) == 12
    for request in client.requests:
        assert request["model"] == "served"
        assert (request["temperature"], request["top_p"], request["seed"]) == (0.6, 0.95, 2)
        assert (request["extra_body"], request["max_tokens"], request["timeout"]) == ({"top_k": 20}, 64, 900.0)
    replies = read_rows(output)
    assert sorted(reply["id"] for reply in replies) == sorted(row["id"] for row in asked)
    reply = replies[0]
    assert (reply["content"], reply["reasoning"], reply["finish_reason"]) == ("\\boxed{Plum}", "thinking", "stop")
    assert (reply["prompt_tokens"], reply["completion_tokens"]) == (11, 7)
    assert reply["sampling"] == {"temperature": 0.6, "max_tokens": 64, "top_p": 0.95, "top_k": 20, "seed": 2}


def test_a_rerun_asks_only_the_rows_still_missing(rows_path, tmp_path):
    output = tmp_path / "replies.jsonl"
    first_prompt = read_rows(rows_path)[0]["prompt"][0]["content"]
    failing = _AnsweringClient(failing={first_prompt})
    with pytest.raises(RuntimeError, match="1 of 12 requests failed"):
        _run(rows_path, output, failing)
    assert len(read_rows(output)) == 11
    retry = _AnsweringClient()
    _run(rows_path, output, retry)
    assert [request["messages"][0]["content"] for request in retry.requests] == [first_prompt]
    again = _AnsweringClient()
    _run(rows_path, output, again)
    assert again.requests == []
    assert len(read_rows(output)) == 12


def test_an_answer_holding_the_end_of_thinking_is_refused(rows_path, tmp_path):
    client = _AnsweringClient(reply=lambda content: _completion("plan</think>\\boxed{Plum}", reasoning=None))
    with pytest.raises(RuntimeError, match="--reasoning-parser"):
        _run(rows_path, tmp_path / "replies.jsonl", client)


def test_the_report_refuses_an_incomplete_run_and_tables_a_complete_one(rows_path, tmp_path):
    output = tmp_path / "replies.jsonl"
    _run(rows_path, output, _AnsweringClient(), marks=("true", "flipped", "none"))
    table = report_mark_reading_eval(rows_path, [output])
    assert "| lookup | true |" in table and "| exception | none |" in table
    assert "Control without attempts" in table

    lines = output.read_text().splitlines()
    partial = tmp_path / "partial.jsonl"
    partial.write_text("\n".join(lines[:-1]) + "\n")
    with pytest.raises(ValueError, match="1 rows missing"):
        report_mark_reading_eval(rows_path, [partial])
    doubled = tmp_path / "doubled.jsonl"
    doubled.write_text("\n".join([*lines, lines[0]]) + "\n")
    with pytest.raises(ValueError, match="1 duplicated"):
        report_mark_reading_eval(rows_path, [doubled])


def test_the_report_refuses_replies_asked_another_prompt(rows_path, tmp_path):
    """Rows files of the two modes share their row ids, so only the prompt tells a direct run from a free one."""
    output = tmp_path / "replies.jsonl"
    _run(rows_path, output, _AnsweringClient())
    assert "free mode" in report_mark_reading_eval(rows_path, [output])
    direct_rows = tmp_path / "direct.jsonl"
    write_rows(direct_rows, build_rows(_ITEMS, mode="direct"))
    with pytest.raises(ValueError, match="12 replies were asked a different prompt"):
        report_mark_reading_eval(direct_rows, [output])


def test_the_report_pools_several_runs(rows_path, tmp_path):
    outputs = []
    for seed in (0, 1):
        output = tmp_path / f"seed{seed}.jsonl"
        _run(rows_path, output, _AnsweringClient())
        replies = read_rows(output)
        output.write_text(
            "".join(json.dumps({**reply, "sampling": {**reply["sampling"], "seed": seed}}) + "\n" for reply in replies)
        )
        outputs.append(output)
    table = report_mark_reading_eval(rows_path, outputs)
    assert table.count("### ") == 3
    assert "pooled over 2 files" in table


def test_preference_rows_come_only_from_complete_sampled_runs(tmp_path):
    rows = [row for row in build_rows(_ITEMS, mode="direct") if row["marks"] == "true"]
    rows_path = tmp_path / "rl.jsonl"
    write_rows(rows_path, rows)
    answers = {row["prompt"][0]["content"]: row["answer"] for row in rows}
    right_run, wrong_run = tmp_path / "right.jsonl", tmp_path / "wrong.jsonl"
    _run(rows_path, right_run, _AnsweringClient(lambda c: _completion(f"\\boxed{{{answers[c]}}}")), marks=("true",))
    other = {content: "Fig" if answer == "Plum" else "Plum" for content, answer in answers.items()}
    _run(rows_path, wrong_run, _AnsweringClient(lambda c: _completion(f"\\boxed{{{other[c]}}}")), marks=("true",))
    output = tmp_path / "pairs.jsonl"
    summary = prepare_preference_rows(
        output, kind="dpo", rows_path=rows_path, reply_paths=[right_run, wrong_run], seed=0
    )
    pairs = read_rows(output)
    assert len(pairs) == len(rows) and f"Wrote {len(rows)} dpo rows" in summary
    assert all(pair["chosen"][0]["content"] == f"\\boxed{{{pair['answer']}}}" for pair in pairs)
    assert all(pair["rejected"][0]["content"] != pair["chosen"][0]["content"] for pair in pairs)
    partial = tmp_path / "partial.jsonl"
    partial.write_text("\n".join(wrong_run.read_text().splitlines()[:-1]) + "\n")
    with pytest.raises(ValueError, match="1 rows missing"):
        prepare_preference_rows(output, kind="dpo", rows_path=rows_path, reply_paths=[right_run, partial], seed=0)


def _score(output_dir, client, *, seed, names="default"):
    return asyncio.run(
        score_mark_reading(
            output_dir,
            seed=seed,
            names=names,
            rules_per_tier=1,
            items_per_rule=2,
            attempts_per_item=3,
            client=client,
            model="org/served",
            max_workers=4,
            request_timeout=60.0,
        )
    )


def test_a_score_asks_the_seeds_direct_rows_in_every_marks_condition_greedily_and_resumes(tmp_path):
    client = _AnsweringClient()
    table = _score(tmp_path, client, seed=5)
    items = draw_items(5, rules_per_tier=1, items_per_rule=2, attempts_per_item=3)
    expected = sorted(row["prompt"][0]["content"] for row in build_rows(items, mode="direct"))
    assert sorted(request["messages"][0]["content"] for request in client.requests) == expected
    assert len(expected) == 3 * 2 * len(ITEM_MARKS)
    assert all(prompt.endswith(DIRECT_LINE) for prompt in expected)
    assert {(request["temperature"], request["max_tokens"]) for request in client.requests} == {(0.0, 32)}
    for marks in ITEM_MARKS:
        assert f"| lookup | {marks} | 2 | 1 |" in table
    assert "Control without attempts" in table
    true_scores = [float(line.split("|")[7].split()[0]) for line in table.splitlines() if "| true |" in line]
    assert len(true_scores) == 3
    *_, headline = table.splitlines()
    assert headline.startswith("Mean score over the 3 tiers with true marks: ")
    # The table rounds each tier's score, so the mean of those agrees with the headline to rounding.
    assert abs(float(headline.rsplit(" ", 1)[1]) - sum(true_scores) / 3) <= 0.0015

    rerun = _AnsweringClient()
    assert _score(tmp_path, rerun, seed=5) == table
    assert rerun.requests == []

    other_seed = _AnsweringClient()
    _score(tmp_path, other_seed, seed=6)
    asked = {request["messages"][0]["content"] for request in other_seed.requests}
    assert asked and not asked & set(expected)


def test_a_heldout_score_asks_in_the_heldout_names(tmp_path):
    client = _AnsweringClient(reply=lambda content: _completion("\\boxed{Aspen}"))
    table = _score(tmp_path, client, seed=5, names="heldout")
    prompts = [request["messages"][0]["content"] for request in client.requests]
    assert all("four routes: Aspen, Birch, Cedar, Larch." in prompt for prompt in prompts)
    assert not any(route in prompt for prompt in prompts for route in NAMES["default"].routes)
    assert "| lookup | true | 2 | 1 |" in table


_DIRECT = BenchmarkModel(
    name="direct-off",
    model="org/hybrid",
    base_url="https://direct.example/v1",
    mode="direct",
    max_tokens=32,
    api_key_env="BENCH_KEY_DIRECT",
    extra_body={"reasoning": {"enabled": False}},
)
_FREE = BenchmarkModel(
    name="free-thinking",
    model="org/thinker",
    base_url="https://free.example/v1",
    mode="free",
    max_tokens=4096,
    api_key_env="BENCH_KEY_FREE",
    temperature=None,
)


def _usage_completion(completion_tokens: int):
    def reply(content):
        completion = _completion("\\boxed{Plum}")
        completion.usage.completion_tokens = completion_tokens
        return completion

    return reply


def _benchmark(tmp_path, monkeypatch, clients, models=(_DIRECT, _FREE), ask=True, seed=9):
    keys = {}

    def build(*, base_url, api_key_override):
        keys[base_url] = api_key_override
        return clients[base_url]

    monkeypatch.setattr(mark_reading_eval, "build_openai_client", build)
    table = asyncio.run(benchmark_mark_reading(models, tmp_path, seed=seed, rules_per_tier=2, ask=ask))
    return table, keys


def test_a_benchmark_asks_each_model_its_modes_true_rows_under_its_own_sampling(tmp_path, monkeypatch):
    monkeypatch.setenv("BENCH_KEY_DIRECT", "key-d")
    monkeypatch.setenv("BENCH_KEY_FREE", "key-f")
    direct = _AnsweringClient(reply=_usage_completion(7))
    free = _AnsweringClient(reply=_usage_completion(40))
    clients = {_DIRECT.base_url: direct, _FREE.base_url: free}
    table, keys = _benchmark(tmp_path, monkeypatch, clients)
    assert keys == {_DIRECT.base_url: "key-d", _FREE.base_url: "key-f"}
    items = draw_items(9, rules_per_tier=2, items_per_rule=1, attempts_per_item=16)
    for client, mode in ((direct, "direct"), (free, "free")):
        expected = sorted(
            row["prompt"][0]["content"] for row in build_rows(items, mode=mode) if row["marks"] == "true"
        )
        assert sorted(request["messages"][0]["content"] for request in client.requests) == expected
        assert len(expected) == 6
    assert all(request["messages"][0]["content"].endswith(DIRECT_LINE) for request in direct.requests)
    assert not any(request["messages"][0]["content"].endswith(DIRECT_LINE) for request in free.requests)
    assert {(r["model"], r["temperature"], r["max_tokens"]) for r in direct.requests} == {("org/hybrid", 0.0, 32)}
    assert {json.dumps(r["extra_body"]) for r in direct.requests} == {'{"reasoning": {"enabled": false}}'}
    assert all("temperature" not in r and "extra_body" not in r for r in free.requests)
    assert read_rows(tmp_path / "replies-direct-off.jsonl")[0]["sampling"]["extra_body"] == _DIRECT.extra_body
    assert "extra_body" not in read_rows(tmp_path / "replies-free-thinking.jsonl")[0]["sampling"]
    lines = {line.split(" | ")[0]: line.split(" | ") for line in table.splitlines() if line.startswith("| ")}
    assert lines["| direct-off"][1:3] == ["direct.example", "direct"]
    assert (lines["| direct-off"][7], lines["| free-thinking"][7]) == ("7", "40")

    rerun = {_DIRECT.base_url: _AnsweringClient(), _FREE.base_url: _AnsweringClient()}
    assert _benchmark(tmp_path, monkeypatch, rerun)[0] == table
    assert all(client.requests == [] for client in rerun.values())
    monkeypatch.delenv("BENCH_KEY_FREE")
    assert _benchmark(tmp_path, monkeypatch, {}, ask=False)[0] == table


def test_a_benchmark_marks_a_model_whose_replies_name_no_route_too_often_out_of_format(tmp_path, monkeypatch):
    monkeypatch.setenv("BENCH_KEY_DIRECT", "key-d")
    rows = build_rows(draw_items(9, rules_per_tier=2, items_per_rule=1, attempts_per_item=16), mode="direct")
    bare = next(row for row in rows if row["marks"] == "true")["prompt"][0]["content"]
    (tmp_path / "boxed").mkdir()
    (tmp_path / "one-bare").mkdir()
    boxed = {_DIRECT.base_url: _AnsweringClient()}
    table, _ = _benchmark(tmp_path / "boxed", monkeypatch, boxed, models=(_DIRECT,))
    assert table.splitlines()[2].endswith("| in format |")
    assert table.splitlines()[-1].endswith("| 0.000 | 0.000 | yes |")
    assert "did not answer in the format" not in table
    # One bare route among six replies is a no-route rate of 1/6, above the limit.
    one_bare = {
        _DIRECT.base_url: _AnsweringClient(
            reply=lambda content: _completion("Plum" if content == bare else "\\boxed{Plum}")
        )
    }
    table, _ = _benchmark(tmp_path / "one-bare", monkeypatch, one_bare, models=(_DIRECT,))
    row = next(line for line in table.splitlines() if line.startswith("| direct-off |"))
    assert row.endswith("| 0.167 | 0.000 | no |")
    assert f"no route in more than {FORMAT_NO_ROUTE_LIMIT:.0%} of its replies" in table
    assert "did not answer in the format" in table


def test_a_benchmark_checks_every_key_before_any_request(tmp_path, monkeypatch):
    monkeypatch.setenv("BENCH_KEY_DIRECT", "key-d")
    monkeypatch.delenv("BENCH_KEY_FREE", raising=False)
    clients = {_DIRECT.base_url: _AnsweringClient(), _FREE.base_url: _AnsweringClient()}
    with pytest.raises(ValueError, match=r"no key for \['free-thinking'\]"):
        _benchmark(tmp_path, monkeypatch, clients)
    assert all(client.requests == [] for client in clients.values())


def test_a_benchmark_finishes_the_other_models_when_one_fails_then_names_it(tmp_path, monkeypatch):
    monkeypatch.setenv("BENCH_KEY_DIRECT", "key-d")
    monkeypatch.setenv("BENCH_KEY_FREE", "key-f")
    rows = build_rows(draw_items(9, rules_per_tier=2, items_per_rule=1, attempts_per_item=16), mode="direct")
    first_true = next(row for row in rows if row["marks"] == "true")
    failing = _AnsweringClient(failing={first_true["prompt"][0]["content"]})
    free = _AnsweringClient()
    with pytest.raises(RuntimeError, match=r"Unfinished: \['direct-off'\]") as raised:
        _benchmark(tmp_path, monkeypatch, {_DIRECT.base_url: failing, _FREE.base_url: free})
    assert len(free.requests) == 6
    assert "| free-thinking |" in str(raised.value) and "| direct-off |" not in str(raised.value)


def test_a_benchmark_list_refuses_unknown_keys_modes_and_repeated_names(tmp_path):
    entry = "{name: a, model: m, base_url: 'http://x/v1', mode: direct, max_tokens: 32"
    cases = {
        entry + ", effort: high}": "unknown keys \\['effort'\\]",
        "{name: a, model: m, base_url: 'http://x/v1', mode: direct}": "max_tokens",
        entry.replace("direct", "fast") + "}": "mode 'fast'",
        f"{entry}}}\n- {entry}}}": "names \\['a'\\] appear more than once",
    }
    for text, message in cases.items():
        path = tmp_path / "models.yaml"
        path.write_text(f"- {text}\n")
        with pytest.raises(ValueError, match=message):
            load_benchmark_models([path])
    path.write_text(f"- {entry}, temperature: null, extra_body: {{reasoning: {{enabled: false}}}}}}\n")
    (model,) = load_benchmark_models([path])
    assert (model.temperature, model.extra_body, model.api_key_env) == (None, {"reasoning": {"enabled": False}}, None)
    # Lists are read in order, and a name may not repeat across them either.
    other = tmp_path / "other.yaml"
    other.write_text(f"- {entry.replace('name: a', 'name: b')}}}\n")
    assert [m.name for m in load_benchmark_models([path, other])] == ["a", "b"]
    with pytest.raises(ValueError, match="names \\['a'\\] appear more than once"):
        load_benchmark_models([path, path])


def test_score_benchmark_and_episodes_refuse_the_training_seed(tmp_path, monkeypatch):
    monkeypatch.setenv("BENCH_KEY_DIRECT", "key-d")
    client = _AnsweringClient()
    with pytest.raises(ValueError, match="draws the training items"):
        _score(tmp_path, client, seed=TRAINING_SEED)
    with pytest.raises(ValueError, match="draws the training items"):
        _benchmark(tmp_path, monkeypatch, {_DIRECT.base_url: client}, models=(_DIRECT,), seed=TRAINING_SEED)
    with pytest.raises(ValueError, match="draws the training items"):
        asyncio.run(
            run_mark_reading_episodes(
                tmp_path / "episodes.jsonl",
                seed=TRAINING_SEED,
                names="default",
                rules_per_tier=1,
                orders=12,
                chat=False,
                client=client,
                model="org/served",
                max_workers=4,
                request_timeout=60.0,
            )
        )
    assert not client.requests


def _episodes(output_path, client, model="org/served", chat=False):
    return asyncio.run(
        run_mark_reading_episodes(
            output_path,
            seed=4,
            names="default",
            rules_per_tier=1,
            orders=12,
            chat=chat,
            client=client,
            model=model,
            max_workers=4,
            request_timeout=60.0,
        )
    )


def test_an_episode_shows_each_turn_the_models_own_earlier_answers_and_resumes(tmp_path):
    output = tmp_path / "episodes.jsonl"
    client = _AnsweringClient()
    table = _episodes(output, client)
    expected = {
        build_turn_row(episode, ["Plum"] * turn, names=NAMES["default"])["prompt"][0]["content"]
        for episode in draw_episodes(4, rules_per_tier=1, orders=12)
        for turn in range(12)
    }
    asked = [request["messages"][0]["content"] for request in client.requests]
    assert len(asked) == len(expected) == 3 * 12 and set(asked) == expected
    assert {(request["temperature"], request["max_tokens"]) for request in client.requests} == {(0.0, 32)}
    assert "| lookup | 1-6 | 1 |" in table and "| exception | 7-12 | 1 |" in table

    lines = output.read_text().splitlines()
    output.write_text("\n".join(lines[:-3]) + "\n")
    rerun = _AnsweringClient()
    assert _episodes(output, rerun) == table
    assert len(rerun.requests) == 3
    with pytest.raises(ValueError, match="another model"):
        _episodes(output, _AnsweringClient(), model="org/other")


def test_a_chat_episode_gives_each_reply_back_with_its_mark_and_the_next_order(tmp_path):
    client = _AnsweringClient()
    table = _episodes(tmp_path / "chat.jsonl", client, chat=True)
    assert "own memory as chat turns" in table and "| lookup | 7-12 | 1 |" in table
    assert len(client.requests) == 3 * 12
    names = NAMES["default"]
    for episode in draw_episodes(4, rules_per_tier=1, orders=12):
        opening = build_turn_row(episode, [], names=names)["prompt"][0]["content"]
        assert "Past attempts:\nnone" in opening
        (last,) = [
            request["messages"]
            for request in client.requests
            if request["messages"][0]["content"] == opening and len(request["messages"]) == 1 + 2 * 11
        ]
        assert [message["role"] for message in last] == ["user"] + ["assistant", "user"] * 11
        assert {message["content"] for message in last[1::2]} == {"\\boxed{Plum}"}
        for turn, feedback in enumerate(last[2::2]):
            mark = "right" if episode.rule.route(episode.attempts[turn].order) == "Plum" else "wrong"
            next_order = names.wording.describe(names.order(episode.attempts[turn + 1].order))
            assert feedback["content"].startswith(f"Mark: {mark}.\n\nNew order: {next_order}.\n")
            assert feedback["content"].endswith(DIRECT_LINE)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
