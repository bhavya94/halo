# ruff: noqa
# fmt: off
# Kept as it ran: below this header, the file is byte for byte as last saved where it ran (2026-12-06 02:05 UTC).
# modal_general.py loads it into its image and ran it in check_contamination, a first check of the replay rows against
# the BFCL and IFEval prompts. No table comes from it: overlap.md comes from competition/results/overlap_check.py.
# It cannot run from here as it stands: it reads BFCL's data from /opt/bfcl/, where modal_general.py's image installs
# bfcl-eval.
"""Scratch check, run in the lm-eval venv: do the replay prompts repeat a BFCL or IFEval prompt? Exact match after
lowercasing and collapsing whitespace, and any shared run of 13 words (the GPT-3 decontamination n-gram)."""
import glob
import json
import re
import sys
from collections import Counter

from datasets import load_dataset

N = 13


def words(text):
    return re.findall(r"\w+", text.lower())


def grams(text):
    w = words(text)
    return {tuple(w[i:i + N]) for i in range(len(w) - N + 1)}


def bfcl_prompts():
    prompts = []
    for path in sorted(glob.glob("/opt/bfcl/lib/python3*/site-packages/bfcl_eval/data/BFCL_*.json")):
        text = open(path).read()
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
                        prompts.append((f"{path.rsplit('/', 1)[1]}:{row.get('id')}", message["content"]))
    return prompts


rows = [json.loads(line) for line in open(sys.argv[1])]
evals = {"bfcl": bfcl_prompts(),
         "ifeval": [(f"ifeval:{i}", p) for i, p in enumerate(load_dataset("google/IFEval", split="train")["prompt"])]}
print({name: len(prompts) for name, prompts in evals.items()}, "eval prompts;", len(rows), "replay rows")
for name, prompts in evals.items():
    exact = {" ".join(words(p)) for _, p in prompts}
    owner = {}
    for name_id, p in prompts:
        for g in grams(p):
            owner.setdefault(g, name_id)
    shared = set(owner)
    hits, gram_hits, examples = Counter(), Counter(), []
    for row in rows:
        query = row["messages"][0]["content"]
        if " ".join(words(query)) in exact:
            hits[row["source"]] += 1
        if grams(query) & shared:
            gram_hits[row["source"]] += 1
            common = sorted(grams(query) & shared, key=str)
            examples.append((row["id"], sorted({owner[g] for g in common}), " ".join(common[0])))
    print(f"{name}: exact {dict(hits)}, sharing a {N}-word run {dict(gram_hits)}, examples {examples}")
