# ruff: noqa
# fmt: off
# Kept as it ran: below this header, the file is byte for byte as last saved where it ran (2026-12-07 17:36 UTC).
# It is the Modal app mark-reading-upstream, started by `modal run modal_upstream.py::<entrypoint>`: the check of
# serving-image.md, where upstream vLLM pinned by digest served each model on one H100 and competition/eval.sh scored
# seeds 11, 12 and 13 against it.
# It cannot run from here as it stands: it reads stage/ beside it, a copy of the checkout without its gitignored files,
# which is not in the repo, and the Modal volumes it names. Keys come from the Modal secret huggingface-secret.
"""Scores served by the judges' setup (scratch, not part of the repo): upstream vLLM 0.32.0 pinned by digest serves the
model on one H100 behind a Modal tunnel, and competition/eval.sh runs in Halo's image against VLLM_SERVER_URL."""

import os
import subprocess
import time
import urllib.request
from pathlib import Path

import modal

GATE = "/mnt/gate"
STAGE = Path(__file__).parent / "stage"
VLLM_UPSTREAM = "vllm/vllm-openai@sha256:befccf0e7e4089aa23926bb6f887a85c0d46c2a99e6de5c5ffdf5cb7957c5b34"
HALO_IMAGE = "public.ecr.aws/whitecircle/halo:hopper-1.3.0"

app = modal.App("mark-reading-upstream")
volume = modal.Volume.from_name("mark-reading-gate", create_if_missing=True, version=2)
hf_secret = modal.Secret.from_name("huggingface-secret")
links = modal.Dict.from_name("mark-reading-upstream-links", create_if_missing=True)

vllm_image = modal.Image.from_registry(VLLM_UPSTREAM, add_python="3.12").entrypoint([])
halo_image = (
    modal.Image.from_registry(HALO_IMAGE)
    .entrypoint([])
    .env({"TOKENIZERS_PARALLELISM": "false"})
    .add_local_dir(STAGE, "/repo")
)


@app.function(image=vllm_image, gpu="H100", cpu=8, memory=65536, timeout=90 * 60, secrets=[hf_secret])
def serve(key: str, model: str) -> str:
    """The upstream image's own vllm with the launch line competition/eval.sh writes down, until the client is done."""
    command = ["vllm", "serve", model, "--host", "0.0.0.0", "--port", "8000", "--generation-config", "vllm",
               "--max-model-len", "4096"]
    with modal.forward(8000) as tunnel:
        server = subprocess.Popen(command, stdout=open("/tmp/vllm.log", "w"), stderr=subprocess.STDOUT)  # noqa: SIM115
        while True:
            if server.poll() is not None:
                raise RuntimeError(Path("/tmp/vllm.log").read_text()[-6000:])
            try:
                with urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=5) as response:
                    if response.status == 200:
                        break
            except OSError:
                pass
            time.sleep(5)
        version = subprocess.run(["vllm", "--version"], text=True, capture_output=True).stdout.strip()
        links[key] = {"url": tunnel.url, "done": False}
        deadline = time.time() + 80 * 60
        while not links[key]["done"] and time.time() < deadline:
            time.sleep(10)
        server.terminate()
    return f"served {model} on vllm {version}"


@app.function(image=halo_image, cpu=8, memory=16384, timeout=90 * 60, volumes={GATE: volume})
def score(key: str, seeds: list[int]) -> str:
    deadline = time.time() + 30 * 60
    while key not in links or links[key].get("url") is None:
        if time.time() > deadline:
            raise RuntimeError("the server never came up")
        time.sleep(10)
    url = links[key]["url"]
    outputs = []
    try:
        for seed in seeds:
            env = {**os.environ, "VLLM_SERVER_URL": url, "SEED": str(seed), "OUT": f"{GATE}/upstream/{key}"}
            result = subprocess.run(["bash", "/repo/competition/eval.sh"], env=env, text=True, capture_output=True)
            text = f"seed {seed} exit {result.returncode}\n{result.stdout[-6000:]}\n{result.stderr[-2000:]}"
            Path(f"{GATE}/upstream/{key}").mkdir(parents=True, exist_ok=True)
            Path(f"{GATE}/upstream/{key}/seed{seed}.txt").write_text(text)
            volume.commit()
            outputs.append(text)
    finally:
        links[key] = {**links[key], "done": True}
    return "\n".join(outputs)


@app.local_entrypoint()
def run(models: str, seeds: str = "11,12,13"):
    """models: comma-separated key=hub_id pairs."""
    seed_list = [int(seed) for seed in seeds.split(",")]
    calls = []
    for pair in models.split(","):
        key, model = pair.split("=", 1)
        links[key] = {"url": None, "done": False}
        calls.append(serve.spawn(key, model))
        calls.append(score.spawn(key, seed_list))
        print(f"spawned {key}: {[call.object_id for call in calls[-2:]]}")


@app.local_entrypoint()
def run_wait(models: str, seeds: str = "11,12,13"):
    """Like run, but waits for every call so the local process stays attached until the scores are in."""
    seed_list = [int(seed) for seed in seeds.split(",")]
    calls = []
    for pair in models.split(","):
        key, model = pair.split("=", 1)
        links[key] = {"url": None, "done": False}
        calls.append((key, "serve", serve.spawn(key, model)))
        calls.append((key, "score", score.spawn(key, seed_list)))
        print(f"spawned {key}: {[call.object_id for _, _, call in calls[-2:]]}", flush=True)
    for key, role, call in calls:
        print(f"=== {key} {role}\n{call.get()}", flush=True)
