# ruff: noqa
# fmt: off
# Kept as it ran: below this header, the file is as last saved where it ran (2026-12-07 16:36 UTC), less the three
# functions that scored the gate's teacher through a hosted service whose replies this pack does not publish.
# It is the Modal app mark-reading-halo, started by `modal run modal_gate.py::<entrypoint>`: the CPU tests in Halo's
# image, the eval rows and the rebuilds of the results pack's tables (pack_tables, pack_cmd, pack_all,
# pack_check_revision). Earlier versions of its functions were not kept.
# It cannot run from here as it stands: it reads stage/ beside it, a copy of the checkout without its gitignored files,
# which is not in the repo, and the Modal volumes it names. Keys come from the Modal secret huggingface-secret and from
# HF_TOKEN in the environment.
"""Modal launcher for the mark-reading gate (scratch, not part of the repo).

The checkout reaches Modal only through ./stage, a copy of the files git tracks or would track (gitignored
files such as .env are never copied). Functions:
  cpu_tests  pytest in the Halo hopper image, CPU only
  prepare    write the rows to the Volume and print perfect-reader accuracy and one prompt per tier
  serve      vLLM in Halo's vLLM image on a GPU, reached through a Modal tunnel with a per-run API key
  evaluate   the eval script in the Halo image against that server
"""

import json
import os
import secrets
import shlex
import subprocess
import urllib.request
from pathlib import Path

import modal

STAGE = Path(os.environ.get("MARK_READING_STAGE", Path(__file__).parent / "stage"))
GATE = "/mnt/gate"
HALO_IMAGE = "public.ecr.aws/whitecircle/halo:hopper-1.3.0"
VLLM_IMAGE = "public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.0"

app = modal.App("mark-reading-halo")
volume = modal.Volume.from_name("mark-reading-gate", create_if_missing=True, version=2)
hf_cache = modal.Volume.from_name("mark-reading-hf-cache", create_if_missing=True, version=2)

halo_image = (
    modal.Image.from_registry(HALO_IMAGE)
    .entrypoint([])
    .env({"PYTHONPATH": "/repo", "HALO_DATA_ROOT": f"{GATE}/data", "TOKENIZERS_PARALLELISM": "false"})
    .add_local_dir(STAGE, "/repo")
)
# The stock image, for the smoke run of the shipped example from the image's own Halo at /workspace.
stock_image = modal.Image.from_registry(HALO_IMAGE).entrypoint([])


def _run(command: list[str], env: dict | None = None) -> str:
    print("$", " ".join(command), flush=True)
    result = subprocess.run(command, cwd="/repo", env={**os.environ, **(env or {})}, text=True, capture_output=True)
    print(result.stdout[-20000:], result.stderr[-20000:], sep="\n", flush=True)
    if result.returncode:
        raise RuntimeError(f"exit {result.returncode}: {' '.join(command)}")
    return result.stdout


@app.function(image=halo_image, cpu=8, memory=16384, timeout=45 * 60)
def cpu_tests(paths: list[str]) -> str:
    if Path("/repo/.env").exists():
        raise RuntimeError(".env reached the container; stop")
    result = subprocess.run(
        ["python", "-m", "pytest", "-m", "cpu", "-q", "-n", "8", "-p", "no:cacheprovider", *paths],
        cwd="/repo",
        text=True,
        capture_output=True,
    )
    return f"exit {result.returncode}\n{result.stdout[-30000:]}\n{result.stderr[-5000:]}"


@app.function(image=halo_image, cpu=8, memory=16384, timeout=45 * 60, volumes={"/root/.cache/huggingface": hf_cache})
def cpu_tests_cached(paths: list[str]) -> str:
    """cpu_tests with the shared HF cache mounted read-only in practice (nothing commits it), for tests that read a
    cached model config."""
    return cpu_tests.local(paths)


@app.local_entrypoint()
def tests_cached(paths: str):
    print(cpu_tests_cached.remote(paths.split(",")))


@app.function(image=halo_image, cpu=4, memory=8192, timeout=30 * 60, volumes={GATE: volume})
def prepare(name: str, args: list[str]) -> str:
    out = _run(["python", "scripts/before_training/prepare_mark_reading.py", "--output_path", f"{GATE}/rows/{name}.jsonl", *args])
    volume.commit()
    return out


@app.function(image=halo_image, cpu=4, memory=8192, timeout=20 * 60, volumes={GATE: volume})
def report(args: list[str]) -> str:
    volume.reload()
    return _run(["python", "scripts/inference/generation/eval_mark_reading.py", "report", *args])


@app.function(image=stock_image, gpu="H100", cpu=16, memory=65536, timeout=30 * 60,
              volumes={"/root/.cache/huggingface": hf_cache}, secrets=[modal.Secret.from_name("huggingface-secret")])
def smoke() -> str:
    command = ["python", "scripts/training/sft.py", "examples/sft/qwen3/qwen3-4b-ultrachat-lora.yaml",
               "--max_steps=5", "--eval_strategy=no", "--save_strategy=no", "--report_to=none",
               "--output_dir=/tmp/smoke-qwen3-4b-lora"]
    print("$", " ".join(command), flush=True)
    result = subprocess.run(command, cwd="/workspace", text=True, capture_output=True)
    hf_cache.commit()
    tail = f"exit {result.returncode}\n{result.stdout[-8000:]}\n{result.stderr[-8000:]}"
    print(tail, flush=True)
    return tail


@app.function(image=stock_image, cpu=8, memory=32768, timeout=60 * 60,
              volumes={"/root/.cache/huggingface": hf_cache}, secrets=[modal.Secret.from_name("huggingface-secret")])
def fetch(models: list[str], datasets: list[str]) -> str:
    """Fill the shared HF cache on CPU, retrying a dropped connection, so no GPU waits on a download."""
    script = (
        "import sys, time\n"
        "from huggingface_hub import snapshot_download\n"
        "import datasets\n"
        "kind, name = sys.argv[1], sys.argv[2]\n"
        "for attempt in range(6):\n"
        "    try:\n"
        "        if kind == 'model':\n"
        "            print(snapshot_download(name, max_workers=4))\n"
        "        else:\n"
        "            repo, split = name.split('@')\n"
        "            print(datasets.load_dataset(repo, split=split))\n"
        "        break\n"
        "    except Exception as error:\n"
        "        print(f'attempt {attempt} failed: {error!r}', flush=True)\n"
        "        time.sleep(15 * (attempt + 1))\n"
        "else:\n"
        "    raise SystemExit(f'{name}: every attempt failed')\n"
    )
    lines = []
    for kind, names in (("model", models), ("dataset", datasets)):
        for name in names:
            result = subprocess.run(["python", "-c", script, kind, name], text=True, capture_output=True)
            lines.append(f"{name}: exit {result.returncode}\n{result.stdout[-1500:]}\n{result.stderr[-1500:]}")
            hf_cache.commit()
    return "\n".join(lines)


@app.local_entrypoint()
def warm_cache(models: str, datasets: str = ""):
    print(fetch.remote([m for m in models.split(",") if m], [d for d in datasets.split(",") if d]))


@app.local_entrypoint()
def rows_all():
    for name, args in (
        ("pilot-seed0-direct", "--seed 0 --mode direct --rules_per_tier 20"),
        ("gate-seed1-direct", "--seed 1 --mode direct"),
        ("gate-seed1-free-50rules", "--seed 1 --mode free --rules_per_tier 50"),
    ):
        print(prepare.remote(name, args.split()))


@app.function(image=halo_image, cpu=4, memory=16384, timeout=20 * 60, volumes={GATE: volume})
def same_prompts(old: str, new: str) -> str:
    """Whether two rows files hold the same ids with byte-identical prompts, so replies to one report against the other."""
    def prompts(name):
        return {row["id"]: json.dumps(row["prompt"], sort_keys=True)
                for row in map(json.loads, Path(f"{GATE}/rows/{name}.jsonl").read_text().splitlines())}
    a, b = prompts(old), prompts(new)
    differ = sum(a[key] != b.get(key) for key in a)
    return f"{old} vs {new}: {len(a)} and {len(b)} rows, {differ} prompts differ, same ids: {a.keys() == b.keys()}"


@app.local_entrypoint()
def rows_training():
    for name, args in (
        ("gate-seed1-direct-r2", "--seed 1 --mode direct"),
        ("gate-seed1-direct-8attempts", "--seed 1 --mode direct --attempts_per_item 8"),
        ("dev-seed3-direct", "--seed 3 --mode direct --rules_per_tier 50"),
        ("heldout-seed4-direct", "--seed 4 --mode direct --names heldout"),
    ):
        print(prepare.remote(name, args.split())[:1500])
    print(same_prompts.remote("gate-seed1-direct", "gate-seed1-direct-r2"))
    excluded = " ".join(f"{GATE}/rows/{name}.jsonl" for name in (
        "pilot-seed0-direct", "gate-seed1-direct-r2", "gate-seed1-direct-8attempts", "dev-seed3-direct",
        "heldout-seed4-direct"))
    sft_args = f"--sft --seed 2 --mode direct --rules_per_tier 16000 --items_per_rule 1 --exclude {excluded}"
    print(prepare.with_options(timeout=90 * 60, cpu=8, memory=32768).remote("sft-seed2", sft_args.split()))


@app.local_entrypoint()
def smoke_run():
    print(smoke.remote())


@app.local_entrypoint()
def tests(paths: str):
    print(cpu_tests.remote(paths.split(",")))


@app.local_entrypoint()
def rows(name: str, args: str = ""):
    print(prepare.remote(name, args.split()))


@app.local_entrypoint()
def tables(args: str):
    print(report.remote(args.split()))


@app.local_entrypoint()
def free_rows_r2():
    """Rewrite the free-mode rows with the current generator, check the prompts match, and report base and trained."""
    print(prepare.remote("gate-seed1-free-50rules-r2", "--seed 1 --mode free --rules_per_tier 50".split())[:600])
    print(same_prompts.remote("gate-seed1-free-50rules", "gate-seed1-free-50rules-r2"))
    for model in ("qwen3-4b-instruct-2507", "mark-reading-sft-seed2-checkpoint-556"):
        print(f"== {model}")
        print(report.remote(["--rows", f"{GATE}/rows/gate-seed1-free-50rules-r2.jsonl", "--replies",
                             f"{GATE}/replies/{model}/gate-free-50rules.jsonl"]))


@app.function(image=halo_image, cpu=2, memory=4096, timeout=10 * 60)
def lint(paths: list[str]) -> str:
    check = subprocess.run(["ruff", "check", *paths], cwd="/repo", text=True, capture_output=True)
    form = subprocess.run(["ruff", "format", "--diff", *paths], cwd="/repo", text=True, capture_output=True)
    return f"ruff check exit {check.returncode}\n{check.stdout[-6000:]}\nruff format exit {form.returncode}\n{form.stdout[-8000:]}{form.stderr[-2000:]}"


@app.local_entrypoint()
def check(tests: str, lint_paths: str):
    calls = [lint.spawn(lint_paths.split(","))]
    calls += [cpu_tests_cached.spawn(group.split(",")) for group in tests.split(";")]
    for call in calls:
        print(call.get(), flush=True)


@app.function(image=halo_image, cpu=2, memory=4096, timeout=10 * 60)
def pyexec(code: str) -> str:
    result = subprocess.run(["python", "-c", code], cwd="/repo", text=True, capture_output=True)
    return f"exit {result.returncode}\n{result.stdout[-8000:]}\n{result.stderr[-4000:]}"


@app.local_entrypoint()
def py(code: str):
    print(pyexec.remote(code))


@app.function(image=halo_image, cpu=8, memory=32768, timeout=40 * 60, volumes={GATE: volume})
def pack_mark_reading_tables() -> str:
    """competition/results/mark_reading_tables.py on the Volume, writing its tables to the Volume's pack/tables."""
    volume.reload()
    out = _run(["python", "competition/results/mark_reading_tables.py", GATE, f"{GATE}/pack/tables"])
    volume.commit()
    return out


@app.local_entrypoint()
def pack_tables():
    print(pack_mark_reading_tables.remote())


@app.function(image=halo_image, cpu=4, memory=16384, timeout=30 * 60, volumes={GATE: volume})
def pack_script(command: list[str]) -> str:
    """One results-pack script on the Volume's stored outputs; returns its output."""
    volume.reload()
    result = subprocess.run(command, cwd="/repo", text=True, capture_output=True)
    return f"exit {result.returncode}\n{result.stdout[-20000:]}\n{result.stderr[-4000:]}"


@app.local_entrypoint()
def rule_overlap(model: str = "--mnt--gate--merged--sft-replay-final-671", label: str = "final SFT"):
    print(pack_script.remote(["python", "competition/results/rule_overlap.py", GATE, f"--model={model}",
                              "--label", label]))


@app.local_entrypoint()
def pack_cmd(command: str):
    """A results-pack script with the arguments in ``command``, run from the repository root on the Volume."""
    print(pack_script.remote(shlex.split(command)))


GENERAL_LABELS = [
    "sft-stage1", "sft-replay-final-671", "dpo-step250", "rl1-full-500", "rl2-t15-500", "sft-step50", "sft-step100",
    "sft-step150", "sft-step300", "sft-step450", "sft-lr2e-5-step300", "sft-lr2e-5-step450", "sft-lr2e-5-step556",
    "sft-replay-step300", "sft-replay-step450", "sft-replay-671-full", "env-pilot-40", "env-full-50", "env-full-150",
    "rl3-g16-500", "mr-env-seed43-50",
]


@app.function(image=halo_image, cpu=8, memory=32768, timeout=60 * 60, volumes={GATE: volume})
def pack_all_tables() -> str:
    """Every results-pack table built from the Volume's stored outputs, written to the Volume's pack/tables."""
    volume.reload()
    tables = Path(f"{GATE}/pack/tables")
    tables.mkdir(parents=True, exist_ok=True)
    out = [_run(["python", "competition/results/mark_reading_tables.py", GATE, str(tables)])[-3000:]]
    writes = {
        "general-checks.md": ["python", "competition/results/general_checks.py", f"{GATE}/general", *GENERAL_LABELS],
        "knowledge-checks.md": [
            "python", "competition/results/knowledge_checks.py", f"{GATE}/general", "--base", "qwen3-4b-instruct-2507",
            "stage 1=mark-reading-sft-seed2-checkpoint-556", "final SFT, replay rows, step 671=sft-replay-final-671",
            "first environment run, step 50=mr-env-full-50", "the submission, seed 43, step 50=mr-env-seed43-50"],
        "grpo-steps.md": [
            "python", "competition/results/grpo_steps.py",
            f"GRPO run 1, temperature 1.0={GATE}/checkpoints/mr-rl1-full/checkpoint-500/trainer_state.json",
            f"GRPO run 2, temperature 1.5={GATE}/checkpoints/mr-rl2-t15/checkpoint-500/trainer_state.json",
            f"GRPO run 3, 16 answers a question={GATE}/checkpoints/mr-rl3-g16/checkpoint-500/trainer_state.json",
            f"first environment run, 150-step schedule={GATE}/checkpoints/mr-env-full/checkpoint-150/trainer_state.json",
            f"the submission's run, seed 43={GATE}/checkpoints/mr-env-seed43/checkpoint-50/trainer_state.json"],
        "rule-overlap.md": ["python", "competition/results/rule_overlap.py", GATE,
                            "--model=--mnt--gate--merged--sft-replay-final-671", "--label", "final SFT"],
    }
    for name, command in writes.items():
        (tables / name).write_text(_run(command))
        out.append(f"wrote {name}")
    volume.commit()
    return "\n".join(out)


@app.local_entrypoint()
def pack_all():
    print(pack_all_tables.remote())


@app.function(image=halo_image, cpu=8, memory=32768, timeout=60 * 60,
              secrets=[modal.Secret.from_local_environ(["HF_TOKEN"])])
def pack_from_revision(revision: str) -> str:
    """Download results/raw/ of the private dataset at ``revision``, rebuild every table the pack's README lists from
    it alone, and diff each against the committed table in /repo."""
    raw_root = Path("/tmp/raw")
    _run(["hf", "download", "rayasthaila/mark-reading", "--repo-type", "dataset", "--revision", revision,
          "--include", "results/raw/*", "--local-dir", str(raw_root)])
    raw = raw_root / "results/raw"
    tables = Path("/tmp/tables")
    tables.mkdir()
    _run(["python", "competition/results/mark_reading_tables.py", str(raw), str(tables)])
    writes = {
        "general-checks.md": ["python", "competition/results/general_checks.py", f"{raw}/general", *GENERAL_LABELS],
        "knowledge-checks.md": [
            "python", "competition/results/knowledge_checks.py", f"{raw}/general", "--base", "qwen3-4b-instruct-2507",
            "stage 1=mark-reading-sft-seed2-checkpoint-556", "final SFT, replay rows, step 671=sft-replay-final-671",
            "first environment run, step 50=mr-env-full-50", "the submission, seed 43, step 50=mr-env-seed43-50"],
        "grpo-steps.md": [
            "python", "competition/results/grpo_steps.py",
            f"GRPO run 1, temperature 1.0={raw}/checkpoints/mr-rl1-full/checkpoint-500/trainer_state.json",
            f"GRPO run 2, temperature 1.5={raw}/checkpoints/mr-rl2-t15/checkpoint-500/trainer_state.json",
            f"GRPO run 3, 16 answers a question={raw}/checkpoints/mr-rl3-g16/checkpoint-500/trainer_state.json",
            f"first environment run, 150-step schedule={raw}/checkpoints/mr-env-full/checkpoint-150/trainer_state.json",
            f"the submission's run, seed 43={raw}/checkpoints/mr-env-seed43/checkpoint-50/trainer_state.json"],
        "rule-overlap.md": ["python", "competition/results/rule_overlap.py", str(raw),
                            "--model=--mnt--gate--merged--sft-replay-final-671", "--label", "final SFT"],
    }
    for name, command in writes.items():
        (tables / name).write_text(_run(command))
    lines, differing = [], {}
    for path in sorted(tables.glob("*.md")):
        committed = Path("/repo/competition/results/tables") / path.name
        same = committed.exists() and committed.read_text() == path.read_text()
        lines.append(f"{path.name}: {'same as committed' if same else 'DIFFERS'}")
        if not same:
            differing[path.name] = path.read_text()
    return {"report": "\n".join(lines), "differing": differing}


@app.local_entrypoint()
def pack_check_revision(revision: str):
    result = pack_from_revision.remote(revision)
    print(result["report"])
    out = Path(__file__).parent / f"pack-rebuilt-{revision[:8]}"
    out.mkdir(exist_ok=True)
    for name, text in result["differing"].items():
        (out / name).write_text(text)
        print(f"wrote {out / name}")
