#!/usr/bin/env python
"""The mark-reading replay rows: xLAM tools become OpenAI schemas with the right required set, a Hermes row gives its
query and the JSON tool list in its system turn, the draw is seeded, takes only usable rows and refuses to take more
than there are, and the run renders each prompt with the chat template, answers it greedily through the completions
endpoint, resumes by id, refuses replies to a different prompt and keeps only replies that ended and fit."""

import asyncio
import json
import types
from typing import get_args

import pytest

from halo.data.mark_reading.items import read_rows
from halo.data.mark_reading.replay import (
    DEFAULT_REPLAY_COUNTS,
    REPLAY_FILES,
    ReplaySource,
    build_replay_prompts,
    hermes_prompt,
    xlam_tool,
)
from halo.entrypoints.mark_reading_replay import run_replay_generation

_TOOL = {"type": "function", "function": {"name": "lookup", "description": "", "parameters": {"type": "object"}}}


def _hermes_row(tools_text: str, query: str = "Check the camera.") -> dict:
    system = (
        f"You are provided with function signatures within <tools> </tools> XML tags.\n<tools>\n{tools_text}\n</tools>"
    )
    return {
        "conversations": [
            {"from": "system", "value": system},
            {"from": "human", "value": query},
            {"from": "gpt", "value": "<tool_call>"},
        ]
    }


def _sources(hermes_rows=None) -> dict:
    xlam = [
        {"query": f"question {index}", "tools": json.dumps([{"name": "f", "parameters": {}}])} for index in range(9)
    ]
    hermes = hermes_rows or [_hermes_row(json.dumps([_TOOL]), f"call {index}") for index in range(6)]
    return {"xlam_irrelevance": xlam, "hermes": hermes, "ultrachat": [{"prompt": f"chat {i}"} for i in range(8)]}


def test_the_hand_kept_maps_cover_every_source_exactly():
    assert set(REPLAY_FILES) == set(get_args(ReplaySource))
    assert set(DEFAULT_REPLAY_COUNTS) == set(get_args(ReplaySource))


def test_an_xlam_tool_becomes_an_openai_schema_with_its_required_parameters():
    tool = {
        "name": "fetch",
        "description": "Fetches a game.",
        "parameters": {
            "gameid": {"description": "Game id.", "type": "str"},
            "limit": {"description": "Rows.", "type": "int, optional"},
            "season": {"description": "Year.", "type": "int", "default": 2023},
            "scores": {"description": "Scores.", "type": "List[float]"},
            "options": {"description": "Options.", "type": "Dict"},
        },
    }
    schema = xlam_tool(tool)
    assert schema["function"]["name"] == "fetch" and schema["function"]["description"] == "Fetches a game."
    properties = schema["function"]["parameters"]["properties"]
    assert {name: spec["type"] for name, spec in properties.items()} == {
        "gameid": "string",
        "limit": "integer",
        "season": "integer",
        "scores": "array",
        "options": "object",
    }
    assert schema["function"]["parameters"]["required"] == ["gameid", "scores", "options"]


def test_a_hermes_row_gives_its_query_and_the_json_tool_list_and_none_when_it_does_not_parse():
    assert hermes_prompt(_hermes_row(json.dumps([_TOOL]))) == ("Check the camera.", [_TOOL])
    assert hermes_prompt(_hermes_row('[{"type": "object"}}]')) is None


def test_the_draw_is_seeded_takes_only_usable_rows_and_refuses_more_than_there_are():
    hermes = [_hermes_row(json.dumps([_TOOL]), f"call {index}") for index in range(5)] + [_hermes_row("[{bad")]
    counts = {"xlam_irrelevance": 4, "hermes": 5, "ultrachat": 3}
    prompts = build_replay_prompts(_sources(hermes), counts=counts, seed=2)
    assert prompts == build_replay_prompts(_sources(hermes), counts=counts, seed=2)
    assert prompts != build_replay_prompts(_sources(hermes), counts=counts, seed=3)
    assert [prompt["source"] for prompt in prompts] == ["xlam_irrelevance"] * 4 + ["hermes"] * 5 + ["ultrachat"] * 3
    assert "hermes/5" not in {prompt["id"] for prompt in prompts}
    first_xlam = next(prompt for prompt in prompts if prompt["source"] == "xlam_irrelevance")
    assert first_xlam["query"] == f"question {first_xlam['id'].split('/')[1]}"
    assert first_xlam["tools"][0]["function"]["name"] == "f"
    assert all(prompt["tools"] is None for prompt in prompts if prompt["source"] == "ultrachat")
    with pytest.raises(ValueError, match="hermes has 5 usable rows, fewer than the 6 asked"):
        build_replay_prompts(_sources(hermes), counts={**counts, "hermes": 6}, seed=2)


def test_an_excluded_id_leaves_every_other_prompt_as_drawn_and_an_unknown_one_raises():
    counts = {"xlam_irrelevance": 4, "hermes": 3, "ultrachat": 3}
    drawn = build_replay_prompts(_sources(), counts=counts, seed=2)
    left_out = drawn[1]["id"]
    assert build_replay_prompts(_sources(), counts=counts, seed=2, exclude=[left_out]) == drawn[:1] + drawn[2:]
    with pytest.raises(ValueError, match="does not hold"):
        build_replay_prompts(_sources(), counts=counts, seed=2, exclude=["xlam_irrelevance/99999"])


class _Tokenizer:
    def apply_chat_template(self, messages, *, tools, add_generation_prompt, tokenize):
        assert add_generation_prompt and not tokenize
        listed = "" if tools is None else f"[tools {json.dumps(tools)}]"
        return f"{listed}<user>{messages[0]['content']}<assistant>"


class _CompletionsClient:
    """Answers each rendered prompt with ``replies[prompt]`` as (text, finish reason, completion tokens), records the
    requests and fails the listed prompts."""

    def __init__(self, replies, failing=()):
        self.requests: list[dict] = []
        self._replies = replies
        self._failing = set(failing)
        self.completions = types.SimpleNamespace(create=self._create)

    async def _create(self, **kwargs):
        self.requests.append(kwargs)
        if kwargs["prompt"] in self._failing:
            raise RuntimeError("endpoint down")
        text, finish_reason, completion_tokens = self._replies[kwargs["prompt"]]
        choice = types.SimpleNamespace(text=text, finish_reason=finish_reason)
        usage = types.SimpleNamespace(prompt_tokens=10, completion_tokens=completion_tokens)
        return types.SimpleNamespace(choices=[choice], usage=usage)


def _run(prompts, output, client, max_length=40):
    return asyncio.run(
        run_replay_generation(
            prompts,
            output,
            tokenizer=_Tokenizer(),
            client=client,
            model="base",
            max_tokens=64,
            max_length=max_length,
            max_workers=2,
            request_timeout=60.0,
        )
    )


def test_the_run_answers_greedily_resumes_by_id_and_keeps_replies_that_ended_and_fit(tmp_path):
    prompts = build_replay_prompts(_sources(), counts={"xlam_irrelevance": 2, "hermes": 1, "ultrachat": 2}, seed=2)
    rendered = [
        _Tokenizer().apply_chat_template(
            [{"content": p["query"]}], tools=p["tools"], add_generation_prompt=True, tokenize=False
        )
        for p in prompts
    ]
    replies = {
        rendered[0]: ("I cannot help with that using these tools.", "stop", 9),
        rendered[1]: ('<tool_call>\n{"name": "f", "arguments": {}}\n</tool_call>', "stop", 12),
        rendered[2]: ('<tool_call>\n{"name": "lookup"}\n</tool_call>', "stop", 30),
        rendered[3]: ("A long answer", "length", 64),
        rendered[4]: ("Hello there.", "stop", 5),
    }
    output = tmp_path / "replay.jsonl"
    with pytest.raises(RuntimeError, match="1 prompts have no reply"):
        _run(prompts, output, _CompletionsClient(replies, failing={rendered[4]}))
    assert not output.exists()
    client = _CompletionsClient(replies)
    summary = _run(prompts, output, client)
    assert [request["prompt"] for request in client.requests] == [rendered[4]]
    assert client.requests[0]["temperature"] == 0.0 and client.requests[0]["model"] == "base"
    rows = read_rows(output)
    assert [row["id"] for row in rows] == [prompts[0]["id"], prompts[1]["id"], prompts[4]["id"]]
    assert rows[0]["messages"] == [
        {"role": "user", "content": prompts[0]["query"]},
        {"role": "assistant", "content": "I cannot help with that using these tools."},
    ]
    assert json.loads(rows[1]["tools"]) == prompts[1]["tools"] and rows[2]["tools"] is None
    assert "Wrote 3 replay rows" in summary
    # Rows kept, cut, over max_length, calling a tool, and tokens (10 prompt + reply + 1 newline each).
    assert "  xlam_irrelevance      2     0     0      1         43\n" in summary
    assert "  hermes                0     0     1      0          0\n" in summary
    assert summary.endswith("  ultrachat             1     1     0      0         16")


def test_the_run_refuses_stored_replies_to_a_different_prompt(tmp_path):
    prompts = build_replay_prompts(_sources(), counts={"xlam_irrelevance": 1, "hermes": 0, "ultrachat": 0}, seed=2)
    output = tmp_path / "replay.jsonl"
    record = {
        "id": prompts[0]["id"],
        "prompt_sha256": "0" * 64,
        "text": "x",
        "finish_reason": "stop",
        "prompt_tokens": 1,
        "completion_tokens": 1,
    }
    (tmp_path / "replay.replies.jsonl").write_text(json.dumps(record) + "\n")
    with pytest.raises(ValueError, match="answers a different prompt"):
        _run(prompts, output, _CompletionsClient({}))


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
