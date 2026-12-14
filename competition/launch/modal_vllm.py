# ruff: noqa
# fmt: off
# Kept as it ran: below this header, the file is as last saved where it ran (2026-12-05 16:05 UTC), less two blank
# lines at its end.
# It is the Modal app mark-reading-vllm, started by `modal run modal_vllm.py::local_gate`: the first mark-reading evals
# of Dec 5, each serving a model with vLLM in Halo's vLLM image on one H100 and running eval_mark_reading.py against
# it. check_vllm_image probed that image.
# It cannot run from here as it stands: it reads stage/ beside it, a copy of the checkout without its gitignored files,
# which is not in the repo, and the Modal volumes it names. Keys come from the Modal secret huggingface-secret.
"""Modal launcher for the mark-reading gate (scratch, not part of the repo).

The checkout reaches Modal only through ./stage, a copy of the files git tracks or would track (gitignored
files such as .env are never copied). Functions:
  cpu_tests  pytest in the Halo hopper image, CPU only
  prepare    write the rows to the Volume and print perfect-reader accuracy and one prompt per tier
  serve      vLLM in Halo's vLLM image on a GPU, reached through a Modal tunnel with a per-run API key
  evaluate   the eval script in the Halo image against that server
"""

import os
import secrets
import subprocess
import time
import urllib.request
from pathlib import Path

import modal

STAGE = Path(os.environ.get("MARK_READING_STAGE", Path(__file__).parent / "stage"))
GATE = "/mnt/gate"
HALO_IMAGE = "public.ecr.aws/whitecircle/halo:hopper-1.3.0"
VLLM_IMAGE = "public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.0"

app = modal.App("mark-reading-vllm")
volume = modal.Volume.from_name("mark-reading-gate", create_if_missing=True, version=2)
hf_cache = modal.Volume.from_name("mark-reading-hf-cache", create_if_missing=True, version=2)

# Halo's own image, where Modal's client starts and the eval runs on the judges' interpreter, plus vLLM at the
# version of Halo's vLLM image in its own virtualenv, so vLLM's torch never mixes with Halo's.
VLLM_VERSION = "0.32.0"
VLLM_PYTHON = "/opt/vllm/bin/python"
IMAGE_PYTHON = "python"
vllm_repo_image = (
    modal.Image.from_registry(HALO_IMAGE)
    .entrypoint([])
    # The image sets UV_SYSTEM_PYTHON=1, which would send the install into Halo's interpreter; the two checks fail the
    # build unless vLLM sits in the virtualenv and Halo's transformers is untouched.
    .run_commands(
        "env -u UV_SYSTEM_PYTHON -u UV_BREAK_SYSTEM_PACKAGES uv venv /opt/vllm --python /usr/bin/python3",
        f"env -u UV_SYSTEM_PYTHON -u UV_BREAK_SYSTEM_PACKAGES uv pip install --python {VLLM_PYTHON} vllm=={VLLM_VERSION}",
        f"env -u PYTHONPATH {VLLM_PYTHON} -c 'import vllm; print(\"vllm\", vllm.__version__)'",
        "python -c 'import torch, transformers; v = (torch.__version__, transformers.__version__); "
        "assert v == (\"2.11.0+cu130\", \"5.24.1\"), v; print(\"halo torch and transformers as locked\", v)'",
    )
    .env({"PYTHONPATH": "/repo", "TOKENIZERS_PARALLELISM": "false"})
    .add_local_dir(STAGE, "/repo")
)


def _vllm_env() -> dict:
    """The server's environment: no Halo PYTHONPATH, and no image LD_LIBRARY_PATH ahead of vLLM's own CUDA wheels."""
    env = {key: value for key, value in os.environ.items() if key not in ("PYTHONPATH", "LD_LIBRARY_PATH")}
    return env


@app.function(image=vllm_repo_image, cpu=2, memory=8192, timeout=15 * 60)
def probe() -> str:
    """CPU only: vLLM imports from its virtualenv, and the eval script imports on Halo's interpreter."""
    vllm = subprocess.run([VLLM_PYTHON, "-c", "import vllm, torch; print('vllm', vllm.__version__, 'torch', torch.__version__)"],
                          env=_vllm_env(), text=True, capture_output=True)
    halo = subprocess.run([IMAGE_PYTHON, "-c", "import scripts.inference.generation.eval_mark_reading; print('eval script imports ok')"],
                          cwd="/repo", text=True, capture_output=True)
    return (f"vllm exit {vllm.returncode}: {vllm.stdout}{vllm.stderr[-3000:]}\n"
            f"halo exit {halo.returncode}: {halo.stdout}{halo.stderr[-3000:]}")


@app.function(image=vllm_repo_image, gpu="H100", cpu=4, memory=32768, timeout=30 * 60,
              volumes={GATE: volume, "/root/.cache/huggingface": hf_cache},
              secrets=[modal.Secret.from_name("huggingface-secret")])
def serve_and_eval(model: str, serve_args: list[str], eval_args: list[str], limit_min: int = 30) -> str:
    """vLLM and the eval script in one container: the eval reaches the server on localhost, so nothing is public.
    The function timeout caps the whole run, model load included."""
    log = open("/tmp/vllm.log", "w")  # noqa: SIM115
    command = [VLLM_PYTHON, "-m", "vllm.entrypoints.cli.main", "serve", model, "--host", "127.0.0.1", "--port", "8000", "--generation-config", "vllm",
               *serve_args]
    print("$", " ".join(command), flush=True)
    server = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, env=_vllm_env())
    started = time.time()
    try:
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
        print(f"vllm healthy after {time.time() - started:.0f} s", flush=True)
        hf_cache.commit()
        command = [IMAGE_PYTHON, "scripts/inference/generation/eval_mark_reading.py", "run",
                   "--base_url", "http://127.0.0.1:8000/v1", "--model", model, *eval_args]
        print("$", " ".join(command), flush=True)
        # Stop the eval 90 s before the function limit, so the replies written so far reach the volume commit.
        deadline = limit_min * 60 - (time.time() - started) - 90
        try:
            result = subprocess.run(command, cwd="/repo", text=True, capture_output=True, timeout=deadline)
        except subprocess.TimeoutExpired as expired:
            stdout = (expired.stdout or b"").decode() if isinstance(expired.stdout, bytes) else (expired.stdout or "")
            stderr = (expired.stderr or b"").decode() if isinstance(expired.stderr, bytes) else (expired.stderr or "")
            out = f"eval stopped at its {deadline:.0f} s deadline; rerun to resume\n{stdout[-3000:]}\n{stderr[-3000:]}"
            print(out, flush=True)
            return out
        out = f"eval exit {result.returncode} after {time.time() - started:.0f} s\n{result.stdout[-6000:]}\n{result.stderr[-6000:]}"
        print(out, flush=True)
        if result.returncode:
            print(Path("/tmp/vllm.log").read_text()[-4000:], flush=True)
        return out
    finally:
        server.terminate()
        volume.commit()


@app.local_entrypoint()
def local_gate(model: str, eval_args: str, serve_args: str = "", limit_min: int = 30):
    """``limit_min`` sets the function timeout and the eval's deadline together."""
    print(serve_and_eval.with_options(timeout=limit_min * 60).remote(model, serve_args.split(), eval_args.split(), limit_min))


@app.local_entrypoint()
def check_vllm_image():
    print(probe.remote())
