# ruff: noqa
# fmt: off
# Kept as it ran: below this header, the file is as last saved where it ran (2026-12-07 04:26 UTC), less the parts
# that called a second hosted service whose replies this pack does not publish: the email job's section, that
# service's spend guard in the hosted benchmark, and the email job's files in the uploads to the dataset repo.
# It is the Modal app mark-reading-train, started by `modal run modal_train.py::<entrypoint>`, mostly through
# watched_run.sh. It ran the SFT and DPO runs and their merges, the mark-reading evals, MMLU and GSM8K, the replay
# rows, the hosted benchmark, the rehearsal's first call and the uploads to the dataset repo. Its functions changed
# between runs, and their earlier versions were not kept.
# It cannot run from here as it stands: it reads stage/ (a copy of the checkout without its gitignored files) and
# cards/ (drafts of competition/cards/) beside it, neither of which is in the repo, and the Modal volumes it names.
# Keys come from the Modal secret huggingface-secret and from HF_TOKEN and OPENROUTER_API_KEY in the environment.
"""Modal launcher for stage 1 (scratch, not part of the repo): SFT on one H100, dev scoring of checkpoints through
vLLM's LoRA serving, the merge, and evals of a served model. Runs detached: every function writes its results to the
Volume and commits it, so a closed laptop loses nothing."""

import json
import os
import subprocess
import threading
import time
import urllib.request
from pathlib import Path

import modal

STAGE = Path(os.environ.get("MARK_READING_STAGE", Path(__file__).parent / "stage"))
GATE = "/mnt/gate"
HF = "/root/.cache/huggingface"
HALO_IMAGE = "public.ecr.aws/whitecircle/halo:hopper-1.3.0"
BASE = "Qwen/Qwen3-4B-Instruct-2507"
RECIPE = "/repo/examples/sft/qwen3/qwen3-4b-mark-reading-lora.yaml"
VLLM_PYTHON = "/opt/vllm/bin/python"
# A dev-set score at these optimizer steps, plus the run's last checkpoint.
DEV_STEPS = (150, 300, 450)
# Fresh seeds for the manifest's three repeats, asked only of a model we report.
FRESH_SEEDS = (11, 12, 13)
URL = "http://127.0.0.1:8000/v1"

app = modal.App("mark-reading-train")
volume = modal.Volume.from_name("mark-reading-gate", create_if_missing=True, version=2)
hf_cache = modal.Volume.from_name("mark-reading-hf-cache", create_if_missing=True, version=2)
hf_secret = modal.Secret.from_name("huggingface-secret")

halo_image = (
    modal.Image.from_registry(HALO_IMAGE)
    .entrypoint([])
    .env({"PYTHONPATH": "/repo", "TOKENIZERS_PARALLELISM": "false"})
    .add_local_dir(STAGE, "/repo")
)
# PyYAML is in the image, not in the local Modal client's environment.
with halo_image.imports():
    import yaml
    from huggingface_hub import CommitOperationAdd, HfApi
vllm_image = (
    modal.Image.from_registry(HALO_IMAGE)
    .entrypoint([])
    .run_commands(
        "env -u UV_SYSTEM_PYTHON -u UV_BREAK_SYSTEM_PACKAGES uv venv /opt/vllm --python /usr/bin/python3",
        f"env -u UV_SYSTEM_PYTHON -u UV_BREAK_SYSTEM_PACKAGES uv pip install --python {VLLM_PYTHON} vllm==0.32.0",
        f"env -u PYTHONPATH {VLLM_PYTHON} -c 'import vllm; print(\"vllm\", vllm.__version__)'",
        "python -c 'import torch, transformers; v = (torch.__version__, transformers.__version__); "
        "assert v == (\"2.11.0+cu130\", \"5.24.1\"), v; print(\"halo torch and transformers as locked\", v)'",
    )
    .env({"PYTHONPATH": "/repo", "TOKENIZERS_PARALLELISM": "false"})
    .add_local_dir(STAGE, "/repo")
    .add_local_file(Path(__file__).parent / "gsm8k_final_number.py", "/opt/scratch/gsm8k_final_number.py")
)


def _log(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as file:
        file.write(text + "\n")
    print(text, flush=True)


# ---------------------------------------------------------------------------------------------------- detach test
@app.function(image=halo_image, cpu=1, memory=1024, timeout=10 * 60, volumes={GATE: volume})
def detach_probe(name: str, seconds: int) -> str:
    started = time.strftime("%H:%M:%S")
    time.sleep(seconds)
    path = Path(f"{GATE}/detach/{name}.txt")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"started {started}, finished {time.strftime('%H:%M:%S')} UTC\n")
    volume.commit()
    return path.read_text()


@app.local_entrypoint()
def detach_test(name: str, seconds: int = 90, wait: bool = False):
    """wait=False spawns and returns; wait=True blocks on the call, for a test that kills this client."""
    if wait:
        print(detach_probe.remote(name, seconds))
    else:
        call = detach_probe.spawn(name, seconds)
        print(f"spawned {call.object_id}")


# ---------------------------------------------------------------------------------------------- serving and evals
def _start_vllm(model: str, serve_args: list[str], log: Path) -> subprocess.Popen:
    env = {key: value for key, value in os.environ.items() if key not in ("PYTHONPATH", "LD_LIBRARY_PATH")}
    command = [VLLM_PYTHON, "-m", "vllm.entrypoints.cli.main", "serve", model, "--host", "127.0.0.1", "--port", "8000",
               "--generation-config", "vllm", *serve_args]
    _log(log, "$ " + " ".join(command))
    server = subprocess.Popen(command, stdout=open("/tmp/vllm.log", "w"), stderr=subprocess.STDOUT, env=env)  # noqa: SIM115
    started = time.time()
    while True:
        if server.poll() is not None:
            raise RuntimeError(f"vllm exited {server.returncode}:\n{Path('/tmp/vllm.log').read_text()[-6000:]}")
        try:
            with urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=5) as response:
                if response.status == 200:
                    break
        except OSError:
            pass
        time.sleep(5)
    _log(log, f"vllm healthy after {time.time() - started:.0f} s")
    return server


def _run_commands(commands: list[list[str]], log: Path, deadline: float) -> list[str]:
    outputs = []
    for command in commands:
        _log(log, "$ " + " ".join(command))
        left = deadline - time.time()
        try:
            result = subprocess.run(command, cwd="/repo", text=True, capture_output=True, timeout=max(left, 60))
            out = f"exit {result.returncode}\n{result.stdout[-8000:]}\n{result.stderr[-3000:]}"
        except subprocess.TimeoutExpired:
            out = "stopped at the function deadline; rerun to resume"
        _log(log, out)
        outputs.append(out)
        volume.commit()
    return outputs


@app.function(image=vllm_image, gpu="H100", cpu=8, memory=65536, timeout=120 * 60,
              volumes={GATE: volume, HF: hf_cache}, secrets=[hf_secret])
def serve_and_run(model: str, serve_args: list[str], commands: list[list[str]], log_name: str, limit_min: int) -> list[str]:
    """vLLM serving ``model`` on localhost, then each command in turn; the log and outputs go to the Volume."""
    started = time.time()
    log = Path(f"{GATE}/logs/{log_name}.log")
    server = _start_vllm(model, serve_args, log)
    hf_cache.commit()
    try:
        return _run_commands(commands, log, started + limit_min * 60 - 90)
    finally:
        server.terminate()
        volume.commit()
        hf_cache.commit()


def _mark_reading(rows: str, replies: str, model: str, marks: str, extra: str = "") -> list[list[str]]:
    run = ["python", "scripts/inference/generation/eval_mark_reading.py", "run", "--base_url", "http://127.0.0.1:8000/v1",
           "--model", model, "--rows", f"{GATE}/rows/{rows}.jsonl", "--output_path", f"{GATE}/replies/{replies}.jsonl",
           "--marks", *marks.split(), "--temperature", "0", "--max_tokens", "32", "--max_workers", "128",
           "--request_timeout", "600", *extra.split()]
    report = ["python", "scripts/inference/generation/eval_mark_reading.py", "report", "--rows",
              f"{GATE}/rows/{rows}.jsonl", "--replies", f"{GATE}/replies/{replies}.jsonl"]
    return [run, report]


# The letter-only variant of the general check: the stock exam prompt lets the model discuss options first, and the
# grader reads the first letter it finds.
LETTER_PROMPT = "You are taking an exam. Reply with only the letter of the correct choice, nothing else."


def _mmlu(model: str, output: str, *extra: str) -> list[str]:
    return ["python", "scripts/environments/inference/eval_env.py", "--env_type", "exam_qa", "--dataset", "cais/mmlu", "--config", "all",
            "--split", "test", "--prompt_field", "question", "--answer_field", "answer", "--context_fields", "choices",
            "--group_by", "subject", "--base_url", "http://127.0.0.1:8000/v1", "--model", model, "--num_examples", "0",
            "--temperature", "0", "--max_tokens", "2048", "--max_workers", "128", "--output_path",
            f"{GATE}/general/{output}.json", *extra]


def _mmlu_letter(model: str, output: str) -> list[str]:
    return _mmlu(model, f"{output}-letter", "--env_kwargs", json.dumps({"system_prompt": LETTER_PROMPT}))


@app.local_entrypoint()
def base_evals():
    """The base model on the dev set, the 8-attempt set, the held-out names and MMLU, in one container."""
    name = "qwen3-4b-instruct-2507"
    commands = [
        *_mark_reading("dev-seed3-direct", f"{name}/dev-direct", BASE, "true flipped none"),
        *_mark_reading("gate-seed1-direct-8attempts", f"{name}/gate-8attempts-direct", BASE, "true flipped none"),
        *_mark_reading("heldout-seed4-direct", f"{name}/heldout-direct", BASE, "true flipped none"),
        _mmlu(BASE, f"{name}-mmlu"),
    ]
    call = serve_and_run.with_options(timeout=110 * 60).spawn(
        BASE, ["--max-model-len", "8192", "--gpu-memory-utilization", "0.9"], commands, "base-evals", 110)
    print(f"spawned base evals {call.object_id}")


# ---------------------------------------------------------------------------------------------------------- SFT
def _config(rows: str, output_dir: str, max_steps: int | None, recipe: str = RECIPE) -> Path:
    config = yaml.safe_load(Path(recipe).read_text())
    config["dataset"] = [f"{GATE}/rows/{name}.jsonl" for name in rows.split(",")]
    config["output_dir"] = output_dir
    if max_steps:
        config["max_steps"] = max_steps
    path = Path("/tmp/config.yaml")
    path.write_text(yaml.safe_dump(config, sort_keys=False))
    return path


def _complete_checkpoints(output_dir: Path) -> list[Path]:
    return sorted((path for path in output_dir.glob("checkpoint-*") if (path / "trainer_state.json").exists()),
                  key=lambda path: int(path.name.split("-")[1]))


@app.function(image=halo_image, gpu="H100", cpu=8, memory=65536, timeout=180 * 60, retries=2,
              volumes={GATE: volume, HF: hf_cache}, secrets=[hf_secret])
def train(rows: str, run_name: str, max_steps: int | None, dev_steps: list[int], script: str = "scripts/training/sft.py",
          recipe: str = RECIPE, overrides: tuple[str, ...] = ()) -> str:
    """SFT (or ``script`` with ``recipe``) from the recipe; resumes from the last complete checkpoint on the Volume. A watcher commits the Volume
    after each new checkpoint and spawns a dev scoring of the checkpoints at ``dev_steps``; the last one is scored
    after the run."""
    output_dir = Path(f"{GATE}/checkpoints/{run_name}")
    # Outside output_dir: sft.py refuses a fresh start in a non-empty output_dir.
    log = Path(f"{GATE}/logs/train-{run_name}.log")
    volume.reload()
    config = _config(rows, str(output_dir), max_steps, recipe)
    command = ["python", script, str(config), "--report_to=none", *overrides]
    _log(log, f"start {time.strftime('%Y-%m-%d %H:%M:%S')} UTC; $ " + " ".join(command))
    env = {**os.environ, "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True", "HF_HOME": HF}
    process = subprocess.Popen(command, cwd="/repo", stdout=open(log, "a"), stderr=subprocess.STDOUT, env=env)  # noqa: SIM115
    seen = {path.name for path in _complete_checkpoints(output_dir)}
    stop = threading.Event()

    def watch():
        while not stop.wait(30):
            for path in _complete_checkpoints(output_dir):
                if path.name in seen:
                    continue
                seen.add(path.name)
                volume.commit()
                step = int(path.name.split("-")[1])
                _log(log, f"checkpoint {step} committed at {time.strftime('%H:%M:%S')} UTC")
                if step in dev_steps:
                    dev_score.spawn(run_name, path.name)

    watcher = threading.Thread(target=watch, daemon=True)
    watcher.start()
    try:
        code = process.wait()
    finally:
        stop.set()
        watcher.join()
        volume.commit()
    last = _complete_checkpoints(output_dir)
    _log(log, f"sft exit {code}; complete checkpoints: {[path.name for path in last]}")
    if code == 0 and last and int(last[-1].name.split("-")[1]) not in dev_steps:
        dev_score.spawn(run_name, last[-1].name)
    volume.commit()
    return Path(log).read_text()[-6000:]


@app.function(image=vllm_image, gpu="H100", cpu=8, memory=65536, timeout=30 * 60,
              volumes={GATE: volume, HF: hf_cache}, secrets=[hf_secret])
def dev_score(run_name: str, checkpoint: str) -> str:
    """The dev set with true marks, asked of the base model with the checkpoint's adapter served by vLLM."""
    volume.reload()
    adapter = f"{GATE}/checkpoints/{run_name}/{checkpoint}"
    log = Path(f"{GATE}/logs/dev-{run_name}-{checkpoint}.log")
    started = time.time()
    server = _start_vllm(BASE, ["--max-model-len", "4096", "--gpu-memory-utilization", "0.9", "--enable-lora",
                                "--max-lora-rank", "64", "--lora-modules", f"{checkpoint}={adapter}"], log)
    try:
        commands = _mark_reading("dev-seed3-direct", f"dev/{run_name}/{checkpoint}", checkpoint, "true")
        return "\n".join(_run_commands(commands, log, started + 28 * 60))
    finally:
        server.terminate()
        volume.commit()


@app.local_entrypoint()
def sft(rows: str, run_name: str, max_steps: int = 0, dev_steps: str = ",".join(map(str, DEV_STEPS))):
    steps = [int(step) for step in dev_steps.split(",") if step]
    call = train.spawn(rows, run_name, max_steps or None, steps)
    print(f"spawned train {call.object_id}")


@app.local_entrypoint()
def score_checkpoint(run_name: str, checkpoint: str):
    call = dev_score.spawn(run_name, checkpoint)
    print(f"spawned dev score {call.object_id}")


# ------------------------------------------------------------------------------------------------ reported evals
def _score(model: str, seed: int, *extra: str) -> list[str]:
    return ["python", "scripts/inference/generation/eval_mark_reading.py", "score", "--base_url", URL, "--model", model,
            "--seed", str(seed), "--output_dir", f"{GATE}/score", *extra]


def _reported_commands(model: str, output_name: str) -> list[list[str]]:
    return [
        _score(model, 1),
        _score(model, 4, "--names", "heldout"),
        _score(model, 1, "--attempts_per_item", "8"),
        *(_score(model, seed) for seed in FRESH_SEEDS),
        _mmlu(model, output_name),
        _mmlu_letter(model, output_name),
    ]


@app.local_entrypoint()
def base_rest():
    """The base model's MMLU and its scores on the fresh seeds; its gate, dev, held-out and 8-attempt replies exist."""
    commands = [*(_score(BASE, seed) for seed in FRESH_SEEDS), _mmlu(BASE, "qwen3-4b-instruct-2507-mmlu")]
    call = serve_and_run.with_options(timeout=90 * 60).spawn(
        BASE, ["--max-model-len", "8192", "--gpu-memory-utilization", "0.9"], commands, "base-rest", 90)
    print(f"spawned base rest {call.object_id}")


@app.function(image=halo_image, cpu=8, memory=65536, timeout=40 * 60, volumes={GATE: volume, HF: hf_cache},
              secrets=[hf_secret])
def merge_and_report(run_name: str, checkpoint: str) -> str:
    """Merge the checkpoint's adapter into the base, commit it, and spawn the reported evals on the merged model."""
    volume.reload()
    adapter = f"{GATE}/checkpoints/{run_name}/{checkpoint}"
    merged = f"{GATE}/merged/{run_name}-{checkpoint}"
    log = Path(f"{GATE}/logs/merge-{run_name}-{checkpoint}.log")
    command = ["python", "scripts/after_training/merge_peft_adapters.py", "--adapter_dir", adapter, "--output_dir", merged]
    _log(log, "$ " + " ".join(command))
    result = subprocess.run(command, cwd="/repo", text=True, capture_output=True, env={**os.environ, "HF_HOME": HF})
    _log(log, f"exit {result.returncode}\n{result.stdout[-4000:]}\n{result.stderr[-4000:]}")
    volume.commit()
    if result.returncode != 0:
        return log.read_text()[-6000:]
    name = f"mark-reading-{run_name}-{checkpoint}"
    serve_and_run.with_options(timeout=100 * 60).spawn(
        merged, ["--served-model-name", name, "--max-model-len", "8192", "--gpu-memory-utilization", "0.9"],
        _reported_commands(name, f"{name}-mmlu"), f"reported-{run_name}-{checkpoint}", 100)
    _log(log, "spawned the reported evals")
    return log.read_text()[-6000:]


@app.local_entrypoint()
def report(run_name: str, checkpoint: str):
    call = merge_and_report.spawn(run_name, checkpoint)
    print(f"spawned merge and report {call.object_id}")


@app.local_entrypoint()
def base_mmlu_check():
    """Trajectories of the stock exam prompt on one subject, and the letter-only MMLU, on the base model."""
    stock = _mmlu(BASE, "qwen3-4b-instruct-2507-mmlu-moral-scenarios")
    stock[stock.index("all")] = "moral_scenarios"
    stock += ["--save_trajectories", f"{GATE}/general/qwen3-4b-instruct-2507-mmlu-moral-scenarios-trajectories.jsonl"]
    commands = [stock, _mmlu_letter(BASE, "qwen3-4b-instruct-2507-mmlu")]
    call = serve_and_run.with_options(timeout=60 * 60).spawn(
        BASE, ["--max-model-len", "8192", "--gpu-memory-utilization", "0.9"], commands, "base-mmlu-check", 60)
    print(f"spawned base mmlu check {call.object_id}")


# ------------------------------------------------------------------------------------------------- side effects
TRAINED = "mark-reading-sft-seed2-checkpoint-556"


def _gsm8k(model: str, name: str) -> list[str]:
    return ["python", "/opt/scratch/gsm8k_final_number.py", "--model", model, "--output", f"{GATE}/general/{name}-gsm8k.jsonl"]


@app.local_entrypoint()
def side_effects():
    """GSM8K with a plain prompt on base and trained, and the trained model on the 600 free-mode rows of run 2."""
    base = serve_and_run.with_options(timeout=40 * 60).spawn(
        BASE, ["--max-model-len", "8192", "--gpu-memory-utilization", "0.9"],
        [_gsm8k(BASE, "qwen3-4b-instruct-2507")], "side-base", 40)
    free = _mark_reading("gate-seed1-free-50rules", f"{TRAINED}/gate-free-50rules", TRAINED, "true",
                         "--max_tokens 16384 --request_timeout 3600")
    trained = serve_and_run.with_options(timeout=110 * 60).spawn(
        f"{GATE}/merged/sft-seed2-checkpoint-556",
        ["--served-model-name", TRAINED, "--max-model-len", "20480", "--gpu-memory-utilization", "0.9"],
        [_gsm8k(TRAINED, TRAINED), *free], "side-trained", 110)
    print(f"spawned side effects: base {base.object_id}, trained {trained.object_id}")


# ---------------------------------------------------------------------------------------------- reproduce check
@app.function(image=halo_image, cpu=8, memory=32768, timeout=30 * 60, volumes={GATE: volume})
def reproduce_rows() -> str:
    """Every line of competition/reproduce.sh before training, then the training rows' hash against stage 1's."""
    script = "sed '/scripts\\/training\\/sft.py/,$d' competition/reproduce.sh > /tmp/rows.sh && bash /tmp/rows.sh"
    result = subprocess.run(["bash", "-c", script], cwd="/repo", text=True, capture_output=True)
    digest = subprocess.run(["sha256sum", "/repo/mark-reading/sft-seed2.jsonl", f"{GATE}/rows/sft-seed2.jsonl"],
                            text=True, capture_output=True).stdout
    return f"exit {result.returncode}\n{result.stdout[-3000:]}\n{result.stderr[-2000:]}\n{digest}"


@app.local_entrypoint()
def reproduce_check():
    print(reproduce_rows.remote())


# ------------------------------------------------------------------------------------------------ private drafts
CARDS = Path(__file__).parent / "cards"
draft_image = halo_image.add_local_dir(CARDS, "/opt/cards")
EVAL_FILES = ("gate-seed1-direct", "dev-seed3-direct", "heldout-seed4-direct", "gate-seed1-direct-8attempts",
              "pilot-seed0-direct")


@app.function(image=draft_image, cpu=4, memory=16384, timeout=60 * 60, volumes={GATE: volume},
              secrets=[modal.Secret.from_local_environ(["HF_TOKEN"])])
def upload_drafts(model_repo: str, dataset_repo: str) -> str:
    """Create both repos private (refusing one that exists and is public), upload the merged model with the adapter
    in adapter/, the rows and both cards, then confirm both repos are still private."""
    api = HfApi()
    for repo, kind in ((model_repo, "model"), (dataset_repo, "dataset")):
        api.create_repo(repo, repo_type=kind, private=True, exist_ok=True)
        if not api.repo_info(repo, repo_type=kind).private:
            raise RuntimeError(f"{kind} repo {repo} exists and is public; nothing uploaded")
    adapter = f"{GATE}/checkpoints/sft-seed2/checkpoint-556"
    api.upload_folder(repo_id=model_repo, folder_path=f"{GATE}/merged/sft-seed2-checkpoint-556",
                      commit_message="Merged stage 1 model")
    api.upload_folder(repo_id=model_repo, folder_path=adapter, path_in_repo="adapter",
                      allow_patterns=["adapter_config.json", "adapter_model.safetensors", "trainer_state.json"],
                      commit_message="Stage 1 LoRA adapter, step 556")
    api.upload_file(repo_id=model_repo, path_or_fileobj="/opt/cards/model-README.md", path_in_repo="README.md",
                    commit_message="Draft model card")
    api.upload_file(repo_id=dataset_repo, repo_type="dataset", path_or_fileobj=f"{GATE}/rows/sft-seed2.jsonl",
                    path_in_repo="train/sft-seed2.jsonl", commit_message="Training rows")
    for name in EVAL_FILES:
        source = "gate-seed1-direct-r2" if name == "gate-seed1-direct" else name
        api.upload_file(repo_id=dataset_repo, repo_type="dataset", path_or_fileobj=f"{GATE}/rows/{source}.jsonl",
                        path_in_repo=f"eval/{name}.jsonl", commit_message=f"Eval rows {name}")
    api.upload_file(repo_id=dataset_repo, repo_type="dataset", path_or_fileobj="/opt/cards/dataset-README.md",
                    path_in_repo="README.md", commit_message="Draft dataset card")
    lines = []
    for repo, kind in ((model_repo, "model"), (dataset_repo, "dataset")):
        info = api.repo_info(repo, repo_type=kind, files_metadata=True)
        lines.append(f"{kind} {repo}: private={info.private}, files={sorted(f.rfilename for f in info.siblings)}")
    return "\n".join(lines)


@app.local_entrypoint()
def drafts(model_repo: str, dataset_repo: str):
    print(upload_drafts.remote(model_repo, dataset_repo))


@app.function(image=draft_image, cpu=1, memory=2048, timeout=10 * 60, secrets=[modal.Secret.from_local_environ(["HF_TOKEN"])])
def upload_card(repo: str, kind: str, card: str) -> str:
    api = HfApi()
    if not api.repo_info(repo, repo_type=kind).private:
        raise RuntimeError(f"{kind} repo {repo} is public; card not uploaded")
    api.upload_file(repo_id=repo, repo_type=kind, path_or_fileobj=f"/opt/cards/{card}", path_in_repo="README.md",
                    commit_message="Update the draft card")
    return f"{repo}: card updated, private={api.repo_info(repo, repo_type=kind).private}"


@app.local_entrypoint()
def card(repo: str, kind: str, card: str):
    print(upload_card.remote(repo, kind, card))


# --------------------------------------------------------------------------------------------- RL and DPO rows
EVAL_EXCLUDE = [f"{GATE}/rows/{name}.jsonl" for name in (
    "pilot-seed0-direct", "gate-seed1-direct-r2", "gate-seed1-direct-8attempts", "dev-seed3-direct",
    "heldout-seed4-direct")]
SAMPLE_SEEDS = range(8)


def _training_rows(name: str, first_rule: int, rules_per_tier: int) -> list[str]:
    return ["python", "scripts/before_training/prepare_mark_reading.py", "--output_path", f"{GATE}/rows/{name}.jsonl",
            "--training", "rl", "--seed", "2", "--mode", "direct", "--first_rule", str(first_rule),
            "--rules_per_tier", str(rules_per_tier), "--items_per_rule", "1", "--exclude", *EVAL_EXCLUDE]


@app.function(image=halo_image, cpu=8, memory=32768, timeout=30 * 60, volumes={GATE: volume})
def write_training_rows(commands: list[list[str]]) -> str:
    log = Path(f"{GATE}/logs/training-rows.log")
    out = "\n".join(_run_commands(commands, log, time.time() + 28 * 60))
    volume.commit()
    return out


@app.local_entrypoint()
def rows_rl_dpo():
    """The RL rows (rules 22,000 on) and the DPO sampling rows (rules 16,000 to 21,999), then 8 sampled runs of the
    base model on the sampling rows, in parallel on one H100."""
    print(write_training_rows.remote([_training_rows("rl-seed2", 22000, 3000), _training_rows("sample-seed2", 16000, 6000)]))
    runs = " ".join(
        f"python scripts/inference/generation/eval_mark_reading.py run --base_url {URL} --model {BASE} "
        f"--rows {GATE}/rows/sample-seed2.jsonl --output_path {GATE}/replies/samples/base-seed{seed}.jsonl "
        f"--marks true --temperature 1.0 --seed {seed} --max_tokens 32 --max_workers 64 --request_timeout 600 &"
        for seed in SAMPLE_SEEDS)
    call = serve_and_run.with_options(timeout=100 * 60).spawn(
        BASE, ["--max-model-len", "4096", "--gpu-memory-utilization", "0.9"], [["bash", "-c", f"{runs} wait"]],
        "dpo-samples", 100)
    print(f"spawned DPO sampling {call.object_id}")


# ------------------------------------------------------------------------------------- RL runs from the HF bucket
BUCKET = "hf://buckets/rayasthaila/halo-runs"
DPO_RECIPE = "/repo/examples/preference/qwen3/dpo-qwen3-4b-mark-reading-lora.yaml"


@app.function(image=halo_image, cpu=4, memory=8192, timeout=20 * 60, volumes={GATE: volume},
              secrets=[modal.Secret.from_local_environ(["HF_TOKEN"])])
def fetch_run(run: str) -> str:
    """A bucket run's checkpoints and completions into the Volume's checkpoints/<run>, optimizer states left out."""
    command = ["hf", "buckets", "sync", f"{BUCKET}/{run}", f"{GATE}/checkpoints/{run}", "--exclude", "*optimizer.pt"]
    result = subprocess.run(command, text=True, capture_output=True)
    volume.commit()
    listing = subprocess.run(["find", f"{GATE}/checkpoints/{run}", "-maxdepth", "2", "-name", "adapter_model.safetensors"],
                             text=True, capture_output=True).stdout
    return f"exit {result.returncode}\n{result.stdout[-3000:]}\n{result.stderr[-3000:]}\nadapters:\n{listing}"


@app.local_entrypoint()
def score_bucket_run(run: str, checkpoints: str):
    print(fetch_run.remote(run))
    calls = [dev_score.spawn(run, checkpoint) for checkpoint in checkpoints.split(",")]
    for call in calls:
        print(call.get()[-5000:])


@app.local_entrypoint()
def dpo_pairs():
    replies = [f"{GATE}/replies/samples/base-seed{seed}.jsonl" for seed in SAMPLE_SEEDS]
    command = ["python", "scripts/before_training/prepare_mark_reading_preferences.py", "--kind", "dpo", "--rows",
               f"{GATE}/rows/sample-seed2.jsonl", "--replies", *replies, "--seed", "2", "--output_path",
               f"{GATE}/rows/dpo-seed2.jsonl"]
    print(write_training_rows.remote([command]))


@app.local_entrypoint()
def dpo(run_name: str, max_steps: int = 0, dev_steps: str = "125,250,500", overrides: str = ""):
    steps = [int(step) for step in dev_steps.split(",") if step]
    call = train.spawn("dpo-seed2", run_name, max_steps or None, steps, "scripts/training/preference/dpo.py",
                       DPO_RECIPE, tuple(overrides.split()))
    print(f"spawned DPO train {call.object_id}")


# ------------------------------------------------------------------------------------- full reproduce, end to end
REPRO = "repro/checkpoints/sft-qwen3-4b-mark-reading-lora"


@app.function(image=halo_image, gpu="H100", cpu=8, memory=65536, timeout=150 * 60,
              volumes={GATE: volume, HF: hf_cache}, secrets=[hf_secret])
def reproduce_full() -> str:
    """competition/reproduce.sh from the repository's parent directory, writing under the Volume, then the training
    rows' hash against stage 1's and a dev score of the reproduced last checkpoint."""
    log = Path(f"{GATE}/logs/reproduce-full.log")
    env = {**os.environ, "OUT": f"{GATE}/checkpoints/repro", "HF_HOME": HF,
           "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}
    _log(log, f"start {time.strftime('%Y-%m-%d %H:%M:%S')} UTC")
    with open(log, "a") as out:
        code = subprocess.run(["bash", "/repo/competition/reproduce.sh"], cwd="/", env=env, stdout=out,
                              stderr=subprocess.STDOUT).returncode
    digest = subprocess.run(["sha256sum", f"{GATE}/checkpoints/repro/mark-reading/sft-seed2.jsonl",
                             f"{GATE}/rows/sft-seed2.jsonl"], text=True, capture_output=True).stdout
    _log(log, f"reproduce.sh exit {code} at {time.strftime('%H:%M:%S')} UTC\n{digest}")
    volume.commit()
    if code == 0:
        dev_score.spawn(REPRO, "checkpoint-556")
    return Path(log).read_text()[-4000:]


@app.local_entrypoint()
def reproduce_end_to_end():
    call = reproduce_full.spawn()
    print(f"spawned reproduce {call.object_id}")


# ------------------------------------------------------------------------------------------- item 10 and the env gate
def _episode(model: str, label: str, form: str) -> list[str]:
    chat = ["--chat"] if form == "chat" else []
    return ["python", "scripts/inference/generation/eval_mark_reading.py", "episode", "--base_url", URL, "--model", model,
            "--seed", "6", "--rules_per_tier", "200", "--orders", "24", *chat,
            "--output_path", f"{GATE}/episodes/{label}/seed6-{form}.jsonl"]


@app.local_entrypoint()
def checks10(models: str, parts: str = "chat,list,tickets"):
    """models: comma-separated label=served path pairs; parts: chat and list episodes, the tickets job."""
    for pair in models.split(","):
        label, model = pair.split("=", 1)
        wanted = parts.split(",")
        commands = [_episode(model, label, form) for form in ("chat", "list") if form in wanted]
        if "tickets" in wanted:
            commands.append(_score(model, 5, "--names", "tickets"))
        call = serve_and_run.with_options(timeout=110 * 60).spawn(
            model, ["--max-model-len", "8192", "--gpu-memory-utilization", "0.9"], commands, f"checks10-{label}", 105)
        print(f"spawned {label}: {call.object_id}")


REPLAY_RECIPE = "/repo/examples/sft/qwen3/qwen3-4b-mark-reading-replay-lora.yaml"


@app.local_entrypoint()
def replay_rows(name: str = "replay-seed2"):
    """The replay rows: the base model served by vLLM answers the drawn prompts through the replay script."""
    command = ["python", "scripts/before_training/prepare_mark_reading_replay.py", "--model", BASE, "--base_url", URL,
               "--output_path", f"{GATE}/rows/{name}.jsonl"]
    for out in serve_and_run.remote(BASE, ["--max-model-len", "16384", "--gpu-memory-utilization", "0.9"], [command],
                                    f"replay-{name}", 60):
        print(out)


@app.local_entrypoint()
def sft_replay(run_name: str, rows: str = "sft-seed2,replay-seed2", dev_steps: str = "150,300,450,600"):
    print(train.remote(rows, run_name, None, [int(step) for step in dev_steps.split(",")], recipe=REPLAY_RECIPE))


@app.local_entrypoint()
def sft_lr(run_name: str, learning_rate: str, rows: str = "sft-seed2", dev_steps: str = "150,300,450"):
    """The stage 1 recipe at another learning rate, nothing else changed."""
    print(train.remote(rows, run_name, None, [int(step) for step in dev_steps.split(",")],
                       overrides=(f"--learning_rate={learning_rate}",)))


@app.local_entrypoint()
def fetch(run: str):
    print(fetch_run.remote(run))


@app.local_entrypoint()
def dev_merged(label: str, path: str):
    """The dev set with true marks, asked of a merged model served by vLLM."""
    commands = _mark_reading("dev-seed3-direct", f"dev/{label}", path, "true")
    call = serve_and_run.spawn(path, ["--max-model-len", "4096", "--gpu-memory-utilization", "0.9"], commands,
                               f"dev-{label}", 30)
    print(f"spawned {label}: {call.object_id}")


@app.local_entrypoint()
def fresh(label: str, path: str, seeds: str = "11,12,13"):
    """A merged model's score on fresh seeds' direct-mode items, every marks condition, greedy."""
    commands = [_score(path, int(seed)) for seed in seeds.split(",")]
    call = serve_and_run.spawn(path, ["--max-model-len", "4096", "--gpu-memory-utilization", "0.9"], commands,
                               f"fresh-{label}", 100)
    print(f"spawned {label}: {call.object_id}")


@app.local_entrypoint()
def episode_seed(label: str, model: str, seed: int, form: str = "chat"):
    """One model's own-memory episodes on ``seed``, 200 a tier, 24 orders, in chat or list form."""
    chat = ["--chat"] if form == "chat" else []
    command = ["python", "scripts/inference/generation/eval_mark_reading.py", "episode", "--base_url", URL, "--model",
               model, "--seed", str(seed), "--rules_per_tier", "200", "--orders", "24", *chat,
               "--output_path", f"{GATE}/episodes/{label}/seed{seed}-{form}.jsonl"]
    call = serve_and_run.with_options(timeout=110 * 60).spawn(
        model, ["--max-model-len", "8192", "--gpu-memory-utilization", "0.9"], [command], f"episodes-{label}-seed{seed}",
        105)
    print(f"spawned {label}: {call.object_id}")


REPLAY_EXCLUDE = [f"xlam_irrelevance/{index}" for index in (887, 1551, 1682, 1745, 1884, 1916, 2858, 3446, 4884, 5131)]


@app.local_entrypoint()
def replay_rows_final():
    """The replay rows without the ten prompts sharing a 13-word run with BFCL items, from the stored replies."""
    rows = f"{GATE}/rows/replay-seed2.jsonl"
    commands = [["cp", "-n", rows, f"{GATE}/rows/replay-seed2-v1.jsonl"],
                ["python", "scripts/before_training/prepare_mark_reading_replay.py", "--model", BASE, "--base_url",
                 "http://127.0.0.1:9/v1", "--output_path", rows, "--exclude_ids", *REPLAY_EXCLUDE],
                ["sha256sum", rows, f"{GATE}/rows/replay-seed2-v1.jsonl"], ["wc", "-l", rows]]
    print(write_training_rows.remote(commands))


@app.function(image=draft_image, timeout=30 * 60, volumes={GATE: volume},
              secrets=[modal.Secret.from_name("huggingface-secret")])
def upload_training_rows(dataset_repo: str) -> str:
    """Upload the replay and episode rows and the dataset card to a dataset repo that must already be private, then
    confirm it still is and print the commit and each file's sha256."""
    api = HfApi()
    if not api.repo_info(dataset_repo, repo_type="dataset").private:
        raise RuntimeError(f"dataset repo {dataset_repo} is public; nothing uploaded")
    operations = [CommitOperationAdd(f"train/{name}.jsonl", f"{GATE}/rows/{name}.jsonl")
                  for name in ("replay-seed2", "episode-seed2")]
    operations.append(CommitOperationAdd("README.md", "/opt/cards/dataset-README.md"))
    commit = api.create_commit(dataset_repo, operations, repo_type="dataset",
                               commit_message="Replay and episode rows, and the card listing their sources")
    info = api.repo_info(dataset_repo, repo_type="dataset", revision=commit.oid, files_metadata=True)
    lines = [f"dataset {dataset_repo}: private={info.private}, commit={commit.oid}"]
    lines += [f"  {f.rfilename}: sha256={f.lfs.sha256 if f.lfs else 'not lfs'} size={f.size}"
              for f in info.siblings if f.rfilename.startswith("train/") or f.rfilename == "README.md"]
    return "\n".join(lines)


@app.local_entrypoint()
def upload_rows(dataset_repo: str = "rayasthaila/mark-reading"):
    print(upload_training_rows.remote(dataset_repo))


@app.function(image=halo_image, gpu="H100", cpu=8, memory=65536, timeout=150 * 60,
              volumes={GATE: volume, HF: hf_cache}, secrets=[hf_secret])
def reproduce_replay_run() -> str:
    """competition/reproduce.sh with the replay rows, writing under the Volume's repro-replay, then the rows' hashes
    against the trained ones."""
    out_dir = f"{GATE}/checkpoints/repro-replay"
    log = Path(f"{GATE}/logs/reproduce-replay.log")
    env = {**os.environ, "OUT": out_dir, "HF_HOME": HF, "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}
    _log(log, f"start {time.strftime('%Y-%m-%d %H:%M:%S')} UTC")
    with open(log, "a") as out:
        code = subprocess.run(["bash", "/repo/competition/reproduce.sh"], cwd="/", env=env, stdout=out,
                              stderr=subprocess.STDOUT).returncode
    digest = subprocess.run(["sha256sum", *(f"{out_dir}/mark-reading/{n}.jsonl" for n in ("sft-seed2", "replay-seed2")),
                             f"{GATE}/rows/sft-seed2.jsonl", f"{GATE}/rows/replay-seed2.jsonl"],
                            text=True, capture_output=True).stdout
    _log(log, f"reproduce.sh exit {code} at {time.strftime('%H:%M:%S')} UTC\n{digest}")
    volume.commit()
    return Path(log).read_text()[-4000:]


@app.local_entrypoint()
def reproduce_replay():
    print(reproduce_replay_run.remote())


@app.function(image=halo_image, cpu=4, memory=16384, timeout=60 * 60, volumes={GATE: volume},
              secrets=[modal.Secret.from_local_environ(["HF_TOKEN"])])
def model_to_bucket(name: str) -> str:
    """Copy merged/<name> from the Volume to the bucket's models/<name>, for jobs that load it from there."""
    command = ["hf", "buckets", "sync", f"{GATE}/merged/{name}", f"{BUCKET}/models/{name}"]
    done = subprocess.run(command, text=True, capture_output=True)
    listing = subprocess.run(["hf", "buckets", "ls", f"{BUCKET}/models/{name}"], text=True, capture_output=True)
    return f"exit {done.returncode}\n{done.stdout[-1500:]}{done.stderr[-1500:]}\n{listing.stdout}{listing.stderr}"


@app.local_entrypoint()
def to_bucket(name: str):
    print(model_to_bucket.remote(name))


RAW_FOLDERS = ("score", "replies/dev", "replies/qwen3-4b-instruct-2507", "episodes", "general")
RAW_FILES = ("rows/dev-seed3-direct.jsonl", "rows/gate-seed1-direct-r2.jsonl", "rows/gate-seed1-direct-8attempts.jsonl",
             "rows/heldout-seed4-direct.jsonl", "checkpoints/mr-rl1-full/checkpoint-500/trainer_state.json",
             "checkpoints/mr-rl2-t15/checkpoint-500/trainer_state.json",
             "checkpoints/mr-rl3-g16/checkpoint-500/trainer_state.json",
             "checkpoints/mr-env-full/checkpoint-150/trainer_state.json", "billing/modal.json", "billing/hf-jobs.json")
# A run stopped part way: its seed-13 replies are incomplete, so they stay out of the pack.
RAW_EXCLUDE = ("score/replies---mnt--gate--merged--mr-env-full-150-seed13-default-200x4x16.jsonl",)


@app.function(image=halo_image, cpu=4, memory=16384, timeout=90 * 60, volumes={GATE: volume},
              secrets=[modal.Secret.from_local_environ(["HF_TOKEN"])])
def upload_raw_results(dataset_repo: str, folders: list[str], files: list[str]) -> str:
    """Copy eval outputs from the Volume into results/raw/ of a dataset repo that must be private, keeping their paths,
    in one commit; then confirm the repo is still private."""
    api = HfApi()
    if not api.repo_info(dataset_repo, repo_type="dataset").private:
        raise RuntimeError(f"dataset repo {dataset_repo} is public; nothing uploaded")
    operations = [CommitOperationAdd(f"results/raw/{name}", f"{GATE}/{name}") for name in files]
    for folder in folders:
        for path in sorted(Path(GATE, folder).rglob("*")):
            if path.is_file() and str(path.relative_to(GATE)) not in RAW_EXCLUDE:
                operations.append(CommitOperationAdd(f"results/raw/{path.relative_to(GATE)}", str(path)))
    commit = api.create_commit(dataset_repo, operations, repo_type="dataset",
                               commit_message="Raw eval outputs behind the results pack")
    private = api.repo_info(dataset_repo, repo_type="dataset").private
    return f"{dataset_repo}: {len(operations)} files, commit {commit.oid}, private={private}"


@app.local_entrypoint()
def upload_raw(dataset_repo: str = "rayasthaila/mark-reading"):
    print(upload_raw_results.remote(dataset_repo, list(RAW_FOLDERS), list(RAW_FILES)))


# Dec 6: the outputs every pack script reads, adding the submission's checks, the training seeds, the curve, the jobs and
# region task, the benchmark and latency to the first revision's folders.
RAW_FOLDERS_DEC6 = (*RAW_FOLDERS, "replies/curve", "replies/region", "benchmark", "latency")
RAW_FILES_DEC6 = (
    *RAW_FILES,
    *(f"rows/curve-seed11-flip{rate}.jsonl" for rate in ("0", "0.1", "0.25", "0.5", "1")),
    "rows/latency-seed14-direct.jsonl", "rows/latency-seed14-free.jsonl",
    "rows/region-seed15-direct-8.jsonl", "rows/region-seed15-direct-16.jsonl",
    "checkpoints/mr-env-seed43/checkpoint-50/trainer_state.json",
)


@app.local_entrypoint()
def upload_raw_dec6(dataset_repo: str = "rayasthaila/mark-reading"):
    print(upload_raw_results.remote(dataset_repo, list(RAW_FOLDERS_DEC6), list(RAW_FILES_DEC6)))


# Dec 7: the reproduce.sh rehearsal, whose score replies and episodes the score/ and episodes/ folders already hold.
RAW_FOLDERS_DEC7 = RAW_FOLDERS_DEC6
RAW_FILES_DEC7 = (
    *RAW_FILES_DEC6,
    "logs/rehearsal-b52252f6-stage1.log",
    "rows/pilot-seed0-direct.jsonl", "rows/gate-seed1-direct.jsonl",
    "rehearsal/b52252f6/mark-reading/pilot-seed0-direct.jsonl", "rehearsal/b52252f6/mark-reading/gate-seed1-direct.jsonl",
    "checkpoints/sft-seed2-replay-final/checkpoint-671/trainer_state.json",
    "rehearsal/b52252f6/checkpoints/sft-qwen3-4b-mark-reading-replay-lora/checkpoint-671/trainer_state.json",
    "rehearsal/b52252f6/checkpoints/mark-reading-episode-qwen3-4b-lora/checkpoint-50/trainer_state.json",
)


@app.local_entrypoint()
def upload_raw_dec7(dataset_repo: str = "rayasthaila/mark-reading"):
    print(upload_raw_results.remote(dataset_repo, list(RAW_FOLDERS_DEC7), list(RAW_FILES_DEC7)))


def _episodes(model: str, label: str, seed: int, form: str) -> list[str]:
    return ["python", "scripts/inference/generation/eval_mark_reading.py", "episode", "--base_url", URL, "--model",
            model, "--seed", str(seed), "--rules_per_tier", "200", "--orders", "24",
            *(["--chat"] if form == "chat" else []), "--output_path", f"{GATE}/episodes/{label}/seed{seed}-{form}.jsonl"]


@app.local_entrypoint()
def reported_full(label: str, path: str):
    """Every check the Spec gives a reported model, on one server for the merged model at ``path``: gate, held-out
    names, 8 attempts, the held-out job, seeds 11 to 13 (resumed when already asked), MMLU both ways, GSM8K, and
    own-memory episodes on seeds 6 and 7. The model is served under its path, as its fresh-seed replies were."""
    commands = [
        *_reported_commands(path, f"{label}-mmlu"),
        _score(path, 5, "--names", "tickets"),
        _gsm8k(path, label),
        _episodes(path, label, 6, "list"),
        _episodes(path, label, 6, "chat"),
        _episodes(path, label, 7, "chat"),
    ]
    call = serve_and_run.with_options(timeout=170 * 60).spawn(
        path, ["--max-model-len", "8192", "--gpu-memory-utilization", "0.9"], commands, f"reported-full-{label}", 165)
    print(f"spawned reported checks for {label}: {call.object_id}")


@app.function(image=halo_image, cpu=4, memory=32768, timeout=300 * 60, volumes={GATE: volume, HF: hf_cache},
              secrets=[hf_secret])
def seed_run(seed: int) -> str:
    """The final SFT recipe at training seed ``seed``, rows unchanged: train (its last checkpoint gets a dev score),
    merge the last checkpoint, then the gate and fresh seeds 11 to 13 on the merged model, served under its path."""
    run_name = f"sft-replay-tseed{seed}"
    log = Path(f"{GATE}/logs/seed-run-{run_name}.log")
    _log(log, f"start {time.strftime('%Y-%m-%d %H:%M:%S')} UTC")
    _log(log, train.remote("sft-seed2,replay-seed2", run_name, None, [], recipe=REPLAY_RECIPE,
                           overrides=(f"--seed={seed}",))[-1500:])
    volume.reload()
    last = _complete_checkpoints(Path(f"{GATE}/checkpoints/{run_name}"))[-1]
    merged = f"{GATE}/merged/{run_name}-{last.name}"
    command = ["python", "scripts/after_training/merge_peft_adapters.py", "--adapter_dir", str(last), "--output_dir", merged]
    result = subprocess.run(command, cwd="/repo", text=True, capture_output=True, env={**os.environ, "HF_HOME": HF})
    _log(log, f"$ {' '.join(command)}\nexit {result.returncode}\n{result.stderr[-2000:]}")
    volume.commit()
    if result.returncode != 0:
        return log.read_text()[-6000:]
    commands = [_score(merged, 1), *(_score(merged, s) for s in FRESH_SEEDS)]
    for line in serve_and_run.with_options(timeout=100 * 60).remote(
            merged, ["--max-model-len", "4096", "--gpu-memory-utilization", "0.9"], commands, f"scores-{run_name}", 95):
        _log(log, line[-1500:])
    _log(log, f"done {time.strftime('%Y-%m-%d %H:%M:%S')} UTC")
    volume.commit()
    return log.read_text()[-6000:]


@app.local_entrypoint()
def training_seeds(seeds: str = "101,102,103"):
    for seed in seeds.split(","):
        call = seed_run.spawn(int(seed))
        print(f"spawned training seed {seed}: {call.object_id}")


@app.function(image=halo_image, cpu=8, memory=32768, timeout=30 * 60, volumes={GATE: volume})
def reproduce_stage2_rows_run() -> str:
    """competition/reproduce.sh with stage 1 marked done (the eval rows of the replay reproduce run copied in and a
    stand-in merged config), no ROLLOUT_SERVER_URL: it must write the episode rows, print the stage 1 line and exit 0.
    Then the episode rows' sha256 against the trained ones."""
    out = Path("/tmp/repro-stage2")
    rows = out / "mark-reading"
    rows.mkdir(parents=True)
    for name in ("pilot-seed0-direct", "gate-seed1-direct", "gate-seed1-direct-8attempts", "dev-seed3-direct",
                 "heldout-seed4-direct"):
        (rows / f"{name}.jsonl").write_bytes(Path(f"{GATE}/checkpoints/repro-replay/mark-reading/{name}.jsonl").read_bytes())
    merged = out / "checkpoints/sft-qwen3-4b-mark-reading-replay-lora/merged"
    merged.mkdir(parents=True)
    (merged / "config.json").write_text("{}")
    env = {k: v for k, v in os.environ.items() if k != "ROLLOUT_SERVER_URL"}
    result = subprocess.run(["bash", "/repo/competition/reproduce.sh"], cwd="/", env={**env, "OUT": str(out)},
                            text=True, capture_output=True)
    digest = subprocess.run(["sha256sum", str(rows / "episode-seed2.jsonl"), f"{GATE}/rows/episode-seed2.jsonl"],
                            text=True, capture_output=True).stdout
    return f"exit {result.returncode}\n{result.stdout[-3000:]}\n{result.stderr[-2000:]}\n{digest}"


@app.local_entrypoint()
def reproduce_stage2_rows():
    print(reproduce_stage2_rows_run.remote())


# ----------------------------------------------------------------------------------------- wrong-feedback curve
CURVE_SEED = 11
CURVE_RATES = ("0", "0.1", "0.25", "0.5", "1")
CURVE_MODELS = {
    "base": (BASE, ()),
    "stage1": (f"{GATE}/merged/sft-seed2-checkpoint-556", ()),
    "final-sft": (f"{GATE}/merged/sft-replay-final-671", ()),
    "env-full-50": (f"{GATE}/merged/mr-env-full-50", ()),
}


def _curve_rows(rate: str) -> str:
    return f"{GATE}/rows/curve-seed{CURVE_SEED}-flip{rate}.jsonl"


@app.function(image=halo_image, cpu=4, memory=16384, timeout=20 * 60, volumes={GATE: volume})
def curve_redraw(rates: list[str]) -> str:
    """Moves the rows and replies of ``rates`` drawn with flips seeded by the item id alone to ``curve-itemid-flips``
    folders, writes those rates' rows again, and checks that rates 0 and 1, which no flip draw changes, write the same
    bytes as before."""
    volume.reload()
    out = []
    for rate in ("0", "1"):
        fresh = f"/tmp/curve-check-flip{rate}.jsonl"
        subprocess.run(["python", "scripts/before_training/prepare_mark_reading.py", "--output_path", fresh, "--seed",
                        str(CURVE_SEED), "--mode", "direct", "--flip_rate", rate], cwd="/repo", check=True,
                       capture_output=True)
        same = Path(fresh).read_bytes() == Path(_curve_rows(rate)).read_bytes()
        out.append(f"rate {rate}: rows unchanged {same}")
        if not same:
            return "\n".join(out)
    for rate in rates:
        for label in CURVE_MODELS:
            old = Path(f"{GATE}/replies/curve/{label}/flip{rate}.jsonl")
            if old.exists():
                target = Path(f"{GATE}/replies/curve-itemid-flips/{label}/flip{rate}.jsonl")
                target.parent.mkdir(parents=True, exist_ok=True)
                old.rename(target)
                out.append(f"moved {old} -> {target}")
        rows = Path(_curve_rows(rate))
        target = Path(f"{GATE}/rows/curve-itemid-flips/{rows.name}")
        target.parent.mkdir(parents=True, exist_ok=True)
        rows.rename(target)
        result = subprocess.run(["python", "scripts/before_training/prepare_mark_reading.py", "--output_path", str(rows),
                                 "--seed", str(CURVE_SEED), "--mode", "direct", "--flip_rate", rate], cwd="/repo",
                                text=True, capture_output=True)
        out.append(f"rate {rate}: rewrote rows, exit {result.returncode}\n{result.stdout[:600]}{result.stderr[-1500:]}")
        out.append(f"rate {rate}: rows differ from the item-id draw {rows.read_bytes() != target.read_bytes()}")
    volume.commit()
    return "\n".join(out)


@app.local_entrypoint()
def curve(models: str = ",".join(CURVE_MODELS), rates: str = ",".join(CURVE_RATES), redraw: bool = False):
    """Noisy-mark rows of seed 11 at each flip rate (marks nest across rates), then each model asked every rate
    greedily in direct mode on one server, each rate's table printed against the reader that knows the rate. With
    ``redraw``, the rates' rows are first drawn again (see :func:`curve_redraw`)."""
    rate_list = rates.split(",")
    if redraw:
        report = curve_redraw.remote(rate_list)
        print(report)
        if "False" in report.split("rewrote")[0] or "exit 0" not in report:
            return
    else:
        print(write_training_rows.remote([
            ["python", "scripts/before_training/prepare_mark_reading.py", "--output_path", _curve_rows(rate), "--seed",
             str(CURVE_SEED), "--mode", "direct", "--flip_rate", rate] for rate in rate_list]))
    for label in models.split(","):
        model, _ = CURVE_MODELS[label]
        commands = []
        for rate in rate_list:
            replies = f"{GATE}/replies/curve/{label}/flip{rate}.jsonl"
            commands.append(["python", "scripts/inference/generation/eval_mark_reading.py", "run", "--base_url", URL,
                             "--model", model, "--rows", _curve_rows(rate), "--output_path", replies, "--marks", "noisy",
                             "--temperature", "0", "--max_tokens", "32", "--max_workers", "128"])
            commands.append(["python", "scripts/inference/generation/eval_mark_reading.py", "report", "--rows",
                             _curve_rows(rate), "--replies", replies])
        call = serve_and_run.spawn(model, ["--max-model-len", "4096", "--gpu-memory-utilization", "0.9"], commands,
                                   f"curve-{label}", 60)
        print(f"spawned curve {label}: {call.object_id}")


# ------------------------------------------------------------------------------------------------- item B benchmark
BENCH_DIR = f"{GATE}/benchmark/seed14"


def _openrouter_usage() -> float:
    request = urllib.request.Request("https://openrouter.ai/api/v1/key",
                                     headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"})
    return float(json.load(urllib.request.urlopen(request, timeout=30))["data"]["usage"])


@app.function(image=halo_image, cpu=2, memory=8192, timeout=6 * 3600, volumes={GATE: volume},
              secrets=[modal.Secret.from_local_environ(["OPENROUTER_API_KEY"])])
def benchmark_hosted_run(models_file: str, openrouter_stop_usd: float) -> str:
    """eval_mark_reading.py benchmark over a hosted list into BENCH_DIR, stopped once the OpenRouter key's own usage
    reaches ``openrouter_stop_usd``."""
    Path(BENCH_DIR).mkdir(parents=True, exist_ok=True)
    volume.reload()
    log_path = Path(f"{GATE}/logs/benchmark-{Path(models_file).stem}.log")
    command = ["python", "scripts/inference/generation/eval_mark_reading.py", "benchmark", "--models",
               f"/repo/{models_file}", "--output_dir", BENCH_DIR]
    _log(log_path, f"start {time.strftime('%Y-%m-%d %H:%M:%S')} UTC; openrouter usage ${_openrouter_usage():.4f}\n$ "
                   + " ".join(command))
    process = subprocess.Popen(command, cwd="/repo", stdout=open("/tmp/bench.log", "w"), stderr=subprocess.STDOUT)  # noqa: SIM115
    stopped = ""
    last_commit = time.time()
    try:
        while process.poll() is None:
            time.sleep(20)
            openrouter = _openrouter_usage()
            if openrouter >= openrouter_stop_usd:
                process.terminate()
                process.wait(60)
                stopped = f"STOPPED by the guard: openrouter ${openrouter:.4f}"
                break
            if time.time() - last_commit > 300:
                volume.commit()
                last_commit = time.time()
        openrouter = _openrouter_usage()
        tail = Path("/tmp/bench.log").read_text()[-12000:]
        _log(log_path, f"{stopped or f'benchmark exit {process.returncode}'}; openrouter usage ${openrouter:.4f}\n{tail}")
        return log_path.read_text()[-14000:]
    finally:
        if process.poll() is None:
            process.kill()
        volume.commit()


@app.local_entrypoint()
def benchmark_hosted(models_file: str, openrouter_stop_usd: float):
    call = benchmark_hosted_run.spawn(models_file, openrouter_stop_usd)
    print(f"spawned benchmark {models_file}: {call.object_id}")


@app.local_entrypoint()
def repeat_checks(label: str, path: str):
    """The checks the environment repeat's pass rule reads, on one server for the merged model at ``path`` (served
    under its path): seed-7 chat episodes, the gate, and fresh seeds 11 to 13 for the spread."""
    dev = ["python", "scripts/inference/generation/eval_mark_reading.py", "run", "--base_url", URL, "--model", path,
           "--rows", f"{GATE}/rows/dev-seed3-direct.jsonl", "--output_path", f"{GATE}/replies/dev/{label}.jsonl",
           "--marks", "true", "--temperature", "0", "--max_tokens", "32"]
    commands = [_episodes(path, label, 7, "chat"), _score(path, 1), *(_score(path, seed) for seed in FRESH_SEEDS), dev,
                ["python", "scripts/inference/generation/eval_mark_reading.py", "report", "--rows",
                 f"{GATE}/rows/dev-seed3-direct.jsonl", "--replies", f"{GATE}/replies/dev/{label}.jsonl"]]
    call = serve_and_run.with_options(timeout=120 * 60).spawn(
        path, ["--max-model-len", "8192", "--gpu-memory-utilization", "0.9"], commands, f"repeat-checks-{label}", 115)
    print(f"spawned repeat checks for {label}: {call.object_id}")


OUR_BENCH = {
    "local--Qwen--Qwen3-4B-Instruct-2507--direct": BASE,
    "local--final-sft--direct": f"{GATE}/merged/sft-replay-final-671",
    "local--first-environment-run-step-50--direct": f"{GATE}/merged/mr-env-full-50",
    "local--submission-seed-43--direct": f"{GATE}/merged/mr-env-seed43-50",
}


@app.local_entrypoint()
def benchmark_ours(names: str = ",".join(OUR_BENCH)):
    """Each of our models served alone under the name competition/benchmark/models-ours.yaml gives it, then the
    benchmark over that one entry into BENCH_DIR."""
    for name in names.split(","):
        listing = f"/tmp/{name}.yaml"
        pick = ("import sys, yaml; entries = yaml.safe_load(open('competition/benchmark/models-ours.yaml')); "
                f"yaml.safe_dump([e for e in entries if e['name'] == '{name}'], open('{listing}', 'w'))")
        entry_model = "Qwen/Qwen3-4B-Instruct-2507" if "Qwen3-4B" in name else name.split("--")[1]
        commands = [["python", "-c", pick],
                    ["mkdir", "-p", BENCH_DIR],
                    ["python", "scripts/inference/generation/eval_mark_reading.py", "benchmark", "--models", listing,
                     "--output_dir", BENCH_DIR]]
        call = serve_and_run.spawn(OUR_BENCH[name], ["--served-model-name", entry_model, "--max-model-len", "4096",
                                                     "--gpu-memory-utilization", "0.9"], commands, f"bench-{name}", 30)
        print(f"spawned {name}: {call.object_id}")


# ------------------------------------------------------------------------------------------------ item F latency
LATENCY_MODELS = {
    # label: (model path, served name, mode, max_tokens, extra vllm args)
    "base-free": (BASE, BASE, "free", 16384, []),
    "thinking": ("Qwen/Qwen3-4B-Thinking-2507", "Qwen/Qwen3-4B-Thinking-2507", "free", 16384,
                 ["--reasoning-parser", "qwen3"]),
    "final-sft": (f"{GATE}/merged/sft-replay-final-671", "final-sft", "direct", 32, []),
    "env-full-50": (f"{GATE}/merged/mr-env-full-50", "environment-step-50", "direct", 32, []),
}


def _latency_rows(mode: str) -> str:
    return f"{GATE}/rows/latency-seed14-{mode}.jsonl"


@app.local_entrypoint()
def latency(labels: str = ",".join(LATENCY_MODELS)):
    """Seed 14's rows in both modes, then per model one server (vLLM 0.32.0, one H100, the same flags but the
    reasoning parser) and latency_check.py at concurrency 1 on 10 rows a tier and at 32 on 100 rows a tier."""
    print(write_training_rows.remote([
        ["python", "scripts/before_training/prepare_mark_reading.py", "--output_path", _latency_rows(mode), "--seed",
         "14", "--mode", mode, "--rules_per_tier", "200", "--items_per_rule", "1"] for mode in ("direct", "free")]))
    for label in labels.split(","):
        path, served, mode, max_tokens, extra = LATENCY_MODELS[label]
        commands = [
            ["python", "competition/results/latency_check.py", "--model", served, "--rows", _latency_rows(mode),
             "--per_tier", str(per_tier), "--concurrency", str(concurrency), "--max_tokens", str(max_tokens),
             "--output", f"{GATE}/latency/{label}-c{concurrency}.jsonl"]
            for per_tier, concurrency in ((10, 1), (100, 32))
        ]
        call = serve_and_run.with_options(timeout=150 * 60).spawn(
            path, ["--served-model-name", served, "--max-model-len", "20480", "--gpu-memory-utilization", "0.9",
                   *extra], commands, f"latency-{label}", 145)
        print(f"spawned latency {label}: {call.object_id}")


# ------------------------------------------------------------------------------------------------ item A jobs
TRAINING_JOBS = ("default", "repairs", "freight", "claims")
# Each run is stage 1's recipe and items (seed 2, rules 0 to 15,999), written in these jobs.
JOB_RUNS = {
    "jobs-all": TRAINING_JOBS,
    **{f"jobs-no-{left}": tuple(job for job in TRAINING_JOBS if job != left) for left in TRAINING_JOBS},
}
JOB_EVAL_SEED = 15
REGION_ATTEMPTS = (8, 16)
JOBS_EXCLUDE = [*EVAL_EXCLUDE, f"{GATE}/rows/jobs-seed{JOB_EVAL_SEED}-default.jsonl"]


def _region_rows(attempts: int) -> str:
    return f"{GATE}/rows/region-seed{JOB_EVAL_SEED}-direct-{attempts}.jsonl"


def _job_commands(model: str, label: str) -> list[list[str]]:
    """Seed 15's items in each training job, the held-out job (seed 5), and the region rows with 8 and 16 past
    orders, all greedy with 32 tokens as the score command asks."""
    commands = [_score(model, JOB_EVAL_SEED, "--names", job) for job in TRAINING_JOBS]
    commands.append(_score(model, 5, "--names", "tickets"))
    for attempts in REGION_ATTEMPTS:
        replies = f"{GATE}/replies/region/{label}-{attempts}.jsonl"
        commands += [
            ["python", "scripts/inference/generation/eval_mark_reading.py", "run", "--base_url", URL, "--model", model,
             "--rows", _region_rows(attempts), "--output_path", replies, "--max_tokens", "32", "--max_workers", "128"],
            ["python", "scripts/inference/generation/eval_mark_reading.py", "report", "--rows", _region_rows(attempts),
             "--replies", replies],
        ]
    return commands


@app.local_entrypoint()
def jobs_rows(runs: str = ",".join(JOB_RUNS)):
    """Seed 15's items in the default names (for the overlap check) and the region rows first, then each run's
    training rows in parallel."""
    first = [["python", "scripts/before_training/prepare_mark_reading.py", "--output_path", JOBS_EXCLUDE[-1], "--seed",
              str(JOB_EVAL_SEED), "--mode", "direct"]]
    first += [["python", "scripts/before_training/prepare_region_task.py", "--output_path", _region_rows(attempts),
               "--seed", str(JOB_EVAL_SEED), "--mode", "direct", "--attempts_per_item", str(attempts)]
              for attempts in REGION_ATTEMPTS]
    print(write_training_rows.remote(first))
    calls = [write_training_rows.spawn([[
        "python", "scripts/before_training/prepare_mark_reading.py", "--output_path", f"{GATE}/rows/sft-seed2-{run}.jsonl",
        "--training", "sft", "--seed", "2", "--mode", "direct", "--rules_per_tier", "16000", "--items_per_rule", "1",
        "--jobs", *JOB_RUNS[run], "--exclude", *JOBS_EXCLUDE]]) for run in runs.split(",")]
    for call in calls:
        print(call.get()[-3000:])


@app.function(image=halo_image, cpu=2, memory=16384, timeout=300 * 60, volumes={GATE: volume, HF: hf_cache},
              secrets=[hf_secret])
def jobs_run(run_name: str) -> str:
    """Stage 1's recipe on the run's rows, the last checkpoint merged, then the job checks on the merged model."""
    log = Path(f"{GATE}/logs/jobs-run-{run_name}.log")
    _log(log, f"start {time.strftime('%Y-%m-%d %H:%M:%S')} UTC")
    _log(log, train.remote(f"sft-seed2-{run_name}", run_name, None, [])[-1500:])
    volume.reload()
    last = _complete_checkpoints(Path(f"{GATE}/checkpoints/{run_name}"))[-1]
    merged = f"{GATE}/merged/{run_name}-{last.name}"
    if not Path(merged, "config.json").exists():
        command = ["python", "scripts/after_training/merge_peft_adapters.py", "--adapter_dir", str(last), "--output_dir",
                   merged]
        result = subprocess.run(command, cwd="/repo", text=True, capture_output=True, env={**os.environ, "HF_HOME": HF})
        _log(log, f"$ {' '.join(command)}\nexit {result.returncode}\n{result.stderr[-2000:]}")
        volume.commit()
        if result.returncode != 0:
            return log.read_text()[-6000:]
    for line in serve_and_run.with_options(timeout=60 * 60).remote(
            merged, ["--max-model-len", "4096", "--gpu-memory-utilization", "0.9"], _job_commands(merged, run_name),
            f"jobs-checks-{run_name}", 55):
        _log(log, line[-1500:])
    _log(log, f"done {time.strftime('%Y-%m-%d %H:%M:%S')} UTC")
    volume.commit()
    return log.read_text()[-6000:]


@app.local_entrypoint()
def jobs_train(runs: str = ",".join(JOB_RUNS)):
    for run in runs.split(","):
        print(f"spawned {run}: {jobs_run.spawn(run).object_id}")


JOB_BASELINES = {
    "base": BASE,
    "stage1": f"{GATE}/merged/sft-seed2-checkpoint-556",
    "final-sft": f"{GATE}/merged/sft-replay-final-671",
    "env-full-50": f"{GATE}/merged/mr-env-full-50",
}


@app.local_entrypoint()
def jobs_baselines(labels: str = ",".join(JOB_BASELINES)):
    for label in labels.split(","):
        call = serve_and_run.with_options(timeout=60 * 60).spawn(
            JOB_BASELINES[label], ["--max-model-len", "4096", "--gpu-memory-utilization", "0.9"],
            _job_commands(JOB_BASELINES[label], label), f"jobs-checks-{label}", 55)
        print(f"spawned job checks for {label}: {call.object_id}")



@app.local_entrypoint()
def reported_rest(label: str, path: str):
    """The reported checks a model lacks after ``repeat_checks``: the gate with 8 attempts, held-out names, the
    held-out job, own-memory episodes on seed 6 in both forms, MMLU both ways and GSM8K, on one server."""
    commands = [
        _score(path, 1, "--attempts_per_item", "8"),
        _score(path, 4, "--names", "heldout"),
        _score(path, 5, "--names", "tickets"),
        _episodes(path, label, 6, "list"),
        _episodes(path, label, 6, "chat"),
        ["python", "competition/results/gsm8k_last_number.py", "--base_url", URL, "--model", path, "--output",
         f"{GATE}/general/{label}-gsm8k.jsonl"],
        _mmlu_letter(path, f"{label}-mmlu"),
        _mmlu(path, f"{label}-mmlu"),
    ]
    call = serve_and_run.with_options(timeout=150 * 60).spawn(
        path, ["--max-model-len", "8192", "--gpu-memory-utilization", "0.9"], commands, f"reported-rest-{label}", 145)
    print(f"spawned the remaining reported checks for {label}: {call.object_id}")


# ------------------------------------------------------------------------------- rehearsal of the judges' retrain
# Every row file competition/reproduce.sh writes, and the file the submission's runs read.
REHEARSAL_ROWS = ("pilot-seed0-direct", "gate-seed1-direct", "gate-seed1-direct-8attempts", "dev-seed3-direct",
                  "heldout-seed4-direct", "sft-seed2", "replay-seed2", "episode-eval-seed6-items",
                  "episode-eval-seed7-items", "episode-seed2")


@app.function(image=halo_image, cpu=4, memory=16384, timeout=60 * 60, volumes={GATE: volume},
              secrets=[modal.Secret.from_local_environ(["HF_TOKEN"])])
def rehearsal_to_bucket(tag: str) -> str:
    """Stage 1's rows and merged model, from the Volume to the bucket's rehearsal-<tag>/, where stage 2 runs."""
    out = f"{GATE}/rehearsal/{tag}"
    log = Path(f"{GATE}/logs/rehearsal-{tag}-bucket.log")
    for part in ("mark-reading", "checkpoints/sft-qwen3-4b-mark-reading-replay-lora/merged"):
        done = subprocess.run(["hf", "buckets", "sync", f"{out}/{part}", f"{BUCKET}/rehearsal-{tag}/{part}"],
                              text=True, capture_output=True)
        _log(log, f"sync {part}: exit {done.returncode}\n{done.stdout[-1000:]}{done.stderr[-1000:]}")
    listing = subprocess.run(["hf", "buckets", "ls", "-R", f"{BUCKET}/rehearsal-{tag}"], text=True,
                             capture_output=True)
    _log(log, listing.stdout + listing.stderr)
    volume.commit()
    return Path(log).read_text()[-4000:]


@app.function(image=halo_image, gpu="H100", cpu=8, memory=65536, timeout=110 * 60, volumes={GATE: volume},
              secrets=[modal.Secret.from_local_environ(["HF_TOKEN"])])
def rehearse_stage1(tag: str) -> str:
    """competition/reproduce.sh stage 1 as committed, into an empty folder with an empty HF cache, then each row file's
    sha256 beside the file the submission's runs read; then stage 1's outputs go to the bucket."""
    volume.reload()
    out = Path(f"{GATE}/rehearsal/{tag}")
    if out.exists():
        raise FileExistsError(f"{out} exists; a rehearsal starts from an empty folder")
    out.mkdir(parents=True)
    log = Path(f"{GATE}/logs/rehearsal-{tag}-stage1.log")
    env = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}
    env.update(OUT=str(out), HF_HOME="/tmp/hf-home")
    _log(log, f"start {time.strftime('%Y-%m-%d %H:%M:%S')} UTC; OUT={out}; $ bash /repo/competition/reproduce.sh")
    stop = threading.Event()

    def commit_every_5_min():
        while not stop.wait(300):
            volume.commit()

    watcher = threading.Thread(target=commit_every_5_min, daemon=True)
    watcher.start()
    with open(log, "a") as stream:
        code = subprocess.run(["bash", "/repo/competition/reproduce.sh"], cwd="/", env=env, stdout=stream,
                              stderr=subprocess.STDOUT).returncode
    stop.set()
    watcher.join()
    lines = [f"reproduce.sh exit {code} at {time.strftime('%H:%M:%S')} UTC", "row hashes, rehearsal then submission:"]
    for name in REHEARSAL_ROWS:
        pair = [out / "mark-reading" / f"{name}.jsonl", Path(f"{GATE}/rows/{name}.jsonl")]
        digests = subprocess.run(["sha256sum", *map(str, pair)], text=True, capture_output=True)
        hashes = [line.split()[0] for line in digests.stdout.splitlines()]
        verdict = "same" if len(hashes) == 2 and hashes[0] == hashes[1] else "DIFFERENT OR MISSING"
        lines.append(f"{name}: {verdict}\n{digests.stdout}{digests.stderr}")
    _log(log, "\n".join(lines))
    volume.commit()
    if code == 0:
        rehearsal_to_bucket.spawn(tag)
    return Path(log).read_text()[-5000:]


@app.local_entrypoint()
def rehearse(tag: str):
    print(f"spawned rehearsal stage 1 {rehearse_stage1.spawn(tag).object_id}")


@app.function(image=halo_image, cpu=4, memory=16384, timeout=40 * 60, volumes={GATE: volume},
              secrets=[modal.Secret.from_local_environ(["HF_TOKEN"])])
def rehearsal_fetch(tag: str) -> str:
    """Stage 2's merged model and trainer state from the bucket to the Volume's rehearsal/<tag>/."""
    log = Path(f"{GATE}/logs/rehearsal-{tag}-fetch.log")
    for part in ("checkpoints/mark-reading-episode-qwen3-4b-lora/merged",
                 "checkpoints/mark-reading-episode-qwen3-4b-lora/checkpoint-50/trainer_state.json"):
        source, target = f"{BUCKET}/rehearsal-{tag}/{part}", f"{GATE}/rehearsal/{tag}/{part}"
        command = (["hf", "buckets", "sync", source, target] if part.endswith("merged")
                   else ["hf", "buckets", "cp", source, target])
        Path(target).parent.mkdir(parents=True, exist_ok=True)
        done = subprocess.run(command, text=True, capture_output=True)
        _log(log, f"{part}: exit {done.returncode}\n{done.stdout[-800:]}{done.stderr[-800:]}")
    volume.commit()
    return log.read_text()[-3000:]


@app.local_entrypoint()
def rehearsal_checks(tag: str):
    """The rebuilt model's gate (seed 1), fresh seed 11 and seed-7 chat episodes, served under its path as the
    submission's were."""
    print(rehearsal_fetch.remote(tag))
    path = f"{GATE}/rehearsal/{tag}/checkpoints/mark-reading-episode-qwen3-4b-lora/merged"
    commands = [_episodes(path, f"rehearsal-{tag}", 7, "chat"), _score(path, 1), _score(path, 11)]
    call = serve_and_run.with_options(timeout=60 * 60).spawn(
        path, ["--max-model-len", "8192", "--gpu-memory-utilization", "0.9"], commands, f"rehearsal-checks-{tag}", 55)
    print(f"spawned rehearsal checks for {tag}: {call.object_id}")
