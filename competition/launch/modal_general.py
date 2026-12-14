# ruff: noqa
# fmt: off
# Kept as it ran: below this header, the file is byte for byte as last saved where it ran (2026-12-06 06:15 UTC).
# It is the Modal app mark-reading-general, started by `modal run modal_general.py::<entrypoint>` through
# watched_run.sh, after_repeat.sh and wait_and_bfcl.sh. It ran IFEval and BFCL for general-checks.md, the check behind
# overlap.md, a first contamination check (contamination_check.py) and the merges of the environment runs' checkpoints.
# Earlier versions of its functions were not kept.
# It cannot run from here as it stands: it reads stage/ beside it, a copy of the checkout without its gitignored files,
# which is not in the repo, and the Modal volumes it names. Keys come from the Modal secret huggingface-secret.
"""General regression checks (scratch, not part of the repo): instruction following (IFEval through
lm-evaluation-harness) and tool use (BFCL non-live categories through bfcl-eval), on a model served by vLLM on one
H100. Each evaluator lives in its own venv, so neither touches Halo's or vLLM's packages. Results go to the Volume."""

import glob
import os
import subprocess
import time
import urllib.request
from pathlib import Path

import modal

GATE = "/mnt/gate"
HF = "/root/.cache/huggingface"
HALO_IMAGE = "public.ecr.aws/whitecircle/halo:hopper-1.3.0"
BASE = "Qwen/Qwen3-4B-Instruct-2507"
VLLM_PYTHON = "/opt/vllm/bin/python"
LMEVAL = "/opt/lmeval/bin"
BFCL = "/opt/bfcl/bin"
NO_UV_SYSTEM = "env -u UV_SYSTEM_PYTHON -u UV_BREAK_SYSTEM_PACKAGES"

app = modal.App("mark-reading-general")
volume = modal.Volume.from_name("mark-reading-gate", create_if_missing=True, version=2)
hf_cache = modal.Volume.from_name("mark-reading-hf-cache", create_if_missing=True, version=2)
hf_secret = modal.Secret.from_name("huggingface-secret")

image = (
    modal.Image.from_registry(HALO_IMAGE)
    .entrypoint([])
    .run_commands(
        f"{NO_UV_SYSTEM} uv venv /opt/vllm --python /usr/bin/python3",
        f"{NO_UV_SYSTEM} uv pip install --python {VLLM_PYTHON} vllm==0.32.0",
        f"env -u PYTHONPATH {VLLM_PYTHON} -c 'import vllm; print(\"vllm\", vllm.__version__)'",
    )
    .run_commands(
        f"{NO_UV_SYSTEM} uv venv /opt/lmeval --python /usr/bin/python3",
        f"{NO_UV_SYSTEM} uv pip install --python {LMEVAL}/python 'lm-eval[api,ifeval]==0.4.13'",
        f"{NO_UV_SYSTEM} uv venv /opt/bfcl --python /usr/bin/python3",
        f"{NO_UV_SYSTEM} uv pip install --python {BFCL}/python 'bfcl-eval==2026.3.23' soundfile",
        f"env -u PYTHONPATH {LMEVAL}/python -c 'import lm_eval; print(\"lm-eval ok\")'",
        f"env -u PYTHONPATH {BFCL}/python -c 'import bfcl_eval; print(\"bfcl ok\")'",
    )
)
STAGE = Path(__file__).parent / "stage"
halo_image = (
    modal.Image.from_registry(HALO_IMAGE)
    .entrypoint([])
    .env({"PYTHONPATH": "/repo", "TOKENIZERS_PARALLELISM": "false"})
    .add_local_dir(STAGE, "/repo")
)


def _env() -> dict:
    return {key: value for key, value in os.environ.items() if key not in ("PYTHONPATH", "LD_LIBRARY_PATH")}


def _log(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as file:
        file.write(text.rstrip() + "\n")


def _serve(model_path: str, names: list[str], log: Path) -> subprocess.Popen:
    command = [VLLM_PYTHON, "-m", "vllm.entrypoints.cli.main", "serve", model_path, "--host", "127.0.0.1",
               "--port", "8000", "--generation-config", "vllm", "--max-model-len", "16384",
               "--gpu-memory-utilization", "0.9", "--served-model-name", *names]
    _log(log, "$ " + " ".join(command))
    server = subprocess.Popen(command, stdout=open("/tmp/vllm.log", "w"), stderr=subprocess.STDOUT, env=_env())  # noqa: SIM115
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


def _run(command: list[str], log: Path, env: dict, timeout: float) -> str:
    _log(log, "$ " + " ".join(command))
    try:
        result = subprocess.run(command, text=True, capture_output=True, env=env, timeout=timeout, cwd="/tmp")
        out = f"exit {result.returncode}\n{result.stdout[-6000:]}\n{result.stderr[-4000:]}"
    except subprocess.TimeoutExpired:
        out = "timed out"
    _log(log, out)
    volume.commit()
    return out


@app.function(image=image, gpu="H100", cpu=8, memory=65536, timeout=120 * 60,
              volumes={GATE: volume, HF: hf_cache}, secrets=[hf_secret])
def general(label: str, model_path: str, checks: list[str], categories: str = "non_live") -> str:
    """Serve ``model_path`` under the base model's name too, so BFCL's Qwen handler sends to it, then run
    ``checks`` (ifeval, bfcl) into general/<check>/<label>."""
    volume.reload()
    log = Path(f"{GATE}/logs/general-{label}.log")
    server = _serve(model_path, list(dict.fromkeys([BASE, label, model_path])), log)
    hf_cache.commit()
    env = {**_env(), "HF_HOME": HF}
    outputs = []
    try:
        if "ifeval" in checks:
            out_dir = f"{GATE}/general/ifeval/{label}"
            outputs.append(_run(
                [f"{LMEVAL}/lm_eval", "--model", "local-chat-completions", "--model_args",
                 f"model={label},base_url=http://127.0.0.1:8000/v1/chat/completions,num_concurrent=64,"
                 "max_retries=3,tokenized_requests=False,tokenizer_backend=None",
                 "--tasks", "ifeval", "--apply_chat_template", "--gen_kwargs", "temperature=0,max_gen_toks=1280",
                 "--output_path", out_dir, "--log_samples"], log, env, 40 * 60))
        if "bfcl" in checks:
            root = f"{GATE}/general/bfcl/{label}"
            Path(root).mkdir(parents=True, exist_ok=True)
            bfcl_env = {**env, "BFCL_PROJECT_ROOT": root, "LOCAL_SERVER_ENDPOINT": "127.0.0.1",
                        "LOCAL_SERVER_PORT": "8000"}
            model = f"{BASE}-FC"
            local = [] if model_path == BASE else ["--local-model-path", model_path]
            outputs.append(_run([f"{BFCL}/bfcl", "generate", "--model", model, "--test-category", categories,
                                 "--skip-server-setup", *local, "--num-threads", "64"], log, bfcl_env, 40 * 60))
            outputs.append(_run([f"{BFCL}/bfcl", "evaluate", "--model", model, "--test-category", categories],
                                log, bfcl_env, 20 * 60))
    finally:
        server.terminate()
        volume.commit()
    return "\n".join(outputs)


@app.function(image=halo_image, cpu=8, memory=65536, timeout=30 * 60, volumes={GATE: volume, HF: hf_cache},
              secrets=[hf_secret])
def merge(adapter_dir: str, output_dir: str) -> str:
    """The adapter merged into the base with Halo's merge script, unless output_dir already holds a merge."""
    volume.reload()
    if Path(output_dir, "config.json").exists():
        return f"{output_dir} already merged"
    result = subprocess.run(["python", "scripts/after_training/merge_peft_adapters.py", "--adapter_dir", adapter_dir,
                             "--output_dir", output_dir], cwd="/repo", text=True, capture_output=True,
                            env={**os.environ, "HF_HOME": HF})
    volume.commit()
    return f"merge exit {result.returncode}\n{result.stdout[-2000:]}\n{result.stderr[-2000:]}"


@app.function(image=image, cpu=2, memory=4096, timeout=10 * 60)
def probe(command: str) -> str:
    result = subprocess.run(["bash", "-lc", command], text=True, capture_output=True, env=_env())
    return f"exit {result.returncode}\n{result.stdout[-8000:]}\n{result.stderr[-4000:]}"


@app.local_entrypoint()
def check_tools(command: str):
    print(probe.remote(command))


@app.function(image=halo_image, cpu=1, memory=1024, timeout=120 * 60)
def merge_then_check(label: str, path: str, checks: list[str], categories: str = "non_live") -> str:
    """A path ending in checkpoint-N under checkpoints/ is an adapter: merge it first, into merged/<label>."""
    if "/checkpoints/" in path:
        merged = f"{GATE}/merged/{label}"
        print(merge.remote(path, merged))
        path = merged
    return general.remote(label, path, checks, categories)


@app.local_entrypoint()
def run(labels: str, checks: str = "ifeval,bfcl", categories: str = "non_live"):
    """labels: comma-separated label=model_path pairs, e.g. base=Qwen/Qwen3-4B-Instruct-2507; an adapter checkpoint
    under /mnt/gate/checkpoints is merged first."""
    for pair in labels.split(","):
        label, path = pair.split("=", 1)
        call = merge_then_check.spawn(label, path, checks.split(","), categories)
        print(f"spawned {label}: {call.object_id}")


@app.function(image=image.add_local_file(Path(__file__).parent / "contamination_check.py", "/opt/scratch/contamination_check.py"),
              cpu=4, memory=16384, timeout=20 * 60, volumes={GATE: volume, HF: hf_cache}, secrets=[hf_secret])
def contamination(rows_name: str) -> str:
    result = subprocess.run([f"{LMEVAL}/python", "/opt/scratch/contamination_check.py", f"{GATE}/rows/{rows_name}.jsonl"],
                            text=True, capture_output=True, env={**_env(), "HF_HOME": HF})
    return f"exit {result.returncode}\n{result.stdout[-6000:]}\n{result.stderr[-3000:]}"


@app.local_entrypoint()
def check_contamination(rows_name: str = "replay-seed2"):
    print(contamination.remote(rows_name))


@app.local_entrypoint()
def merge_only(adapter_dir: str, output_dir: str):
    print(merge.remote(adapter_dir, output_dir))


@app.function(image=image.add_local_file(STAGE / "competition/results/overlap_check.py", "/opt/pack/overlap_check.py"),
              cpu=4, memory=16384, timeout=30 * 60, volumes={GATE: volume, HF: hf_cache})
def overlap(rows_name: str) -> str:
    """competition/results/overlap_check.py in the lm-eval venv, against the BFCL data the bfcl-eval package ships."""
    (data,) = glob.glob("/opt/bfcl/lib/python3*/site-packages/bfcl_eval/data")
    command = [f"{LMEVAL}/python", "/opt/pack/overlap_check.py", "--rows",
               f"{GATE}/rows/{rows_name}.jsonl", "--bfcl_data", data]
    result = subprocess.run(command, text=True, capture_output=True, env={**_env(), "HF_HOME": HF})
    return f"$ {' '.join(command)}\nexit {result.returncode}\n{result.stdout}\n{result.stderr[-3000:]}"


@app.local_entrypoint()
def overlap_check(rows_name: str = "replay-seed2"):
    print(overlap.remote(rows_name))


@app.function(image=halo_image, cpu=8, memory=65536, timeout=60 * 60, volumes={GATE: volume, HF: hf_cache},
              secrets=[hf_secret])
def merge_onto(adapter_dirs: list[str], output_dirs: list[str], base_path: str, base_on_volume: str) -> str:
    """Merge adapters trained on a base that the HF Jobs bucket held at ``base_path``: that path is linked to the
    Volume's copy first, so the merge script finds the base the adapter config names."""
    volume.reload()
    Path(base_path).parent.mkdir(parents=True, exist_ok=True)
    if not Path(base_path).exists():
        os.symlink(base_on_volume, base_path)
    out = []
    for adapter_dir, output_dir in zip(adapter_dirs, output_dirs, strict=True):
        if Path(output_dir, "config.json").exists():
            out.append(f"{output_dir} already merged")
            continue
        result = subprocess.run(["python", "scripts/after_training/merge_peft_adapters.py", "--adapter_dir",
                                 adapter_dir, "--output_dir", output_dir], cwd="/repo", text=True,
                                capture_output=True, env={**os.environ, "HF_HOME": HF})
        out.append(f"{output_dir}: merge exit {result.returncode}\n{result.stderr[-1500:]}")
        volume.commit()
    return "\n".join(out)


@app.local_entrypoint()
def merge_env(run: str, steps: str, base_path: str, base_on_volume: str):
    steps_list = steps.split(",")
    print(merge_onto.remote([f"{GATE}/checkpoints/{run}/checkpoint-{s}" for s in steps_list],
                            [f"{GATE}/merged/{run}-{s}" for s in steps_list], base_path, base_on_volume))
