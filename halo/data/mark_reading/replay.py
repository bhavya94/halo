"""Replay rows for the mark-reading SFT: public chat and function-calling prompts answered by the base model itself,
so training keeps the base's replies outside the task, including declining a call when no tool fits."""

import json
import random
import re
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal, get_args

ReplaySource = Literal["xlam_irrelevance", "hermes", "ultrachat"]
REPLAY_SOURCES: tuple[ReplaySource, ...] = get_args(ReplaySource)
# About 15% of the mixed rows beside the 48,000 mark-reading SFT rows, most of them on calls where no tool fits.
DEFAULT_REPLAY_COUNTS: dict[ReplaySource, int] = {"xlam_irrelevance": 3000, "hermes": 1500, "ultrachat": 3900}
# The JSON Schema type of each xLAM parameter type, read from the type's first word ("List[int]" is a list).
_XLAM_TYPES = {
    "str": "string",
    "int": "integer",
    "float": "number",
    "bool": "boolean",
    "list": "array",
    "dict": "object",
}
_HERMES_TOOLS = re.compile(r"<tools>\s*(\[.*?\])\s*</tools>", re.DOTALL)
# Hermes and Qwen3 templates open a call with this tag; a reply holding it calls a tool.
TOOL_CALL_TAG = "<tool_call>"


@dataclass(frozen=True)
class SourceFile:
    repo: str
    revision: str
    filename: str
    license: str


REPLAY_FILES: dict[ReplaySource, SourceFile] = {
    "xlam_irrelevance": SourceFile(
        "MadeAgents/xlam-irrelevance-7.5k",
        "34323bf09efc7e4a394998a0fa91ff997617c369",
        "xlam-7.5k-irrelevancek.json",
        "cc-by-4.0",
    ),
    "hermes": SourceFile(
        "NousResearch/hermes-function-calling-v1",
        "dae3e1d28cfbcf4b915c04ea1e072030529b4bda",
        "func-calling-singleturn.json",
        "apache-2.0",
    ),
    "ultrachat": SourceFile(
        "HuggingFaceH4/ultrachat_200k",
        "8049631c405ae6576f93f445c6b8166f76f5505a",
        "data/train_sft-00000-of-00003-a3ecf92756993583.parquet",
        "mit",
    ),
}


def xlam_tool(tool: Mapping) -> dict:
    """An xLAM tool, whose ``parameters`` map each name to a description, a type and an optional default, as an
    OpenAI function schema; a parameter with no default and no ``optional`` in its type is required."""
    properties = {}
    required = []
    for name, spec in tool.get("parameters", {}).items():
        written = str(spec.get("type", "str"))
        first = written.split(",")[0].split("[")[0].strip().lower()
        properties[name] = {"type": _XLAM_TYPES.get(first, "string"), "description": spec.get("description", "")}
        if "default" not in spec and "optional" not in written.lower():
            required.append(name)
    return {
        "type": "function",
        "function": {
            "name": tool["name"],
            "description": tool.get("description", ""),
            "parameters": {"type": "object", "properties": properties, "required": required},
        },
    }


def hermes_prompt(row: Mapping) -> tuple[str, list[dict]] | None:
    """The user query and the OpenAI tool schemas of a Hermes function-calling row, whose system turn lists the tools
    as a JSON list between ``<tools>`` tags; ``None`` when that list is not valid JSON."""
    turns = row["conversations"]
    system = next(turn["value"] for turn in turns if turn["from"] == "system")
    match = _HERMES_TOOLS.search(system)
    try:
        tools = json.loads(match.group(1)) if match else None
    except json.JSONDecodeError:
        return None
    if tools is None:
        return None
    return next(turn["value"] for turn in turns if turn["from"] == "human"), tools


def build_replay_prompts(
    sources: Mapping[ReplaySource, Sequence[Mapping]],
    *,
    counts: Mapping[ReplaySource, int],
    seed: int,
    exclude: Collection[str] = (),
) -> list[dict]:
    """``counts[source]`` prompts drawn without replacement from each source's usable rows by a generator seeded by
    ``seed`` and the source, each with its id (the source and the row's index in it), its query and its tools
    (``None`` for chat). The ``exclude`` ids are dropped after the draw, so every other prompt is the one the draw
    takes without them. Raises when a source has fewer usable rows than asked, or on an excluded id the draw does not
    hold."""
    prompts = []
    for source in REPLAY_SOURCES:
        rows = sources[source]
        if source == "xlam_irrelevance":
            parsed = [(row["query"], [xlam_tool(tool) for tool in json.loads(row["tools"])]) for row in rows]
        elif source == "hermes":
            parsed = [hermes_prompt(row) for row in rows]
        else:
            parsed = [(row["prompt"], None) for row in rows]
        usable = [index for index, prompt in enumerate(parsed) if prompt is not None]
        if counts[source] > len(usable):
            raise ValueError(f"{source} has {len(usable)} usable rows, fewer than the {counts[source]} asked")
        rng = random.Random(f"mark-reading-replay/{seed}/{source}")
        for index in sorted(rng.sample(usable, counts[source])):
            query, tools = parsed[index]
            prompts.append({"id": f"{source}/{index}", "source": source, "query": query, "tools": tools})
    unknown = sorted(set(exclude) - {prompt["id"] for prompt in prompts})
    if unknown:
        raise ValueError(f"exclude names ids this draw does not hold: {unknown}")
    return [prompt for prompt in prompts if prompt["id"] not in exclude]


def render_replay_prompt(tokenizer, prompt: Mapping) -> str:
    """``prompt`` as its chat template renders it up to the assistant's turn, the same text training renders before the
    reply."""
    return tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt["query"]}],
        tools=prompt["tools"],
        add_generation_prompt=True,
        tokenize=False,
    )


def build_replay_row(prompt: Mapping, reply: str) -> dict:
    """The SFT row: the query and the reply as a conversation, and the tools as JSON text (``None`` for chat), which
    keeps one column type across rows whose tool schemas differ."""
    return {
        "id": prompt["id"],
        "source": prompt["source"],
        "messages": [{"role": "user", "content": prompt["query"]}, {"role": "assistant", "content": reply}],
        "tools": None if prompt["tools"] is None else json.dumps(prompt["tools"]),
    }
