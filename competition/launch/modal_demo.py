# ruff: noqa
# fmt: off
# Kept as it ran: below this header, the file is byte for byte as last saved where it ran (2026-12-07 01:45 UTC).
# It is the Modal app mark-reading-demo, deployed by `modal deploy modal_demo.py`: the demo backend on one L4 that
# serves the base model and the submission side by side to a private Space.
# It cannot run from here as it stands: it reads stage/ beside it, a copy of the checkout without its gitignored files,
# which is not in the repo, and the Modal volumes it names. It also needs the Modal secret mark-reading-demo-key, made
# by a setup script that is not in the repo.
"""Item E endpoint (scratch, not part of the repo): the base model and the submission side by side on one Modal L4.

A person plays an own-memory episode in chat form and marks each model's answers right or wrong; each model's next
order carries that person's marks, not the hidden rule's. The Space holds all state and sends it with every request.
One container at most, scaled to zero after five idle minutes, and every request must carry the key the Space holds.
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
HF = "/root/.cache/huggingface"
HALO_IMAGE = "public.ecr.aws/whitecircle/halo:hopper-1.3.0"
VLLM_PYTHON = "/opt/vllm/bin/python"
# Served name, weights and port of each side.
MODELS = {
    "base": ("Qwen/Qwen3-4B-Instruct-2507", 8001),
    "submission": (f"{GATE}/merged/mr-env-seed43-50", 8002),
}
# A seed no training draw or reported eval uses.
DEMO_SEED = 16
DEMO_RULES_PER_TIER = 200
DEMO_ORDERS = 24

app = modal.App("mark-reading-demo")
volume = modal.Volume.from_name("mark-reading-gate", version=2)
hf_cache = modal.Volume.from_name("mark-reading-hf-cache", version=2)
image = (
    modal.Image.from_registry(HALO_IMAGE)
    .entrypoint([])
    .run_commands(
        "env -u UV_SYSTEM_PYTHON -u UV_BREAK_SYSTEM_PACKAGES uv venv /opt/vllm --python /usr/bin/python3",
        f"env -u UV_SYSTEM_PYTHON -u UV_BREAK_SYSTEM_PACKAGES uv pip install --python {VLLM_PYTHON} vllm==0.32.0",
    )
    .env({"TOKENIZERS_PARALLELISM": "false"})
    # Over the release the image copies to /workspace/halo, which its PYTHONPATH and WORKDIR put first.
    .add_local_dir(STAGE / "halo", "/workspace/halo")
)
with image.imports():
    import functools

    from fastapi import FastAPI, Header, HTTPException
    from fastapi.middleware.cors import CORSMiddleware
    from openai import OpenAI
    from pydantic import BaseModel

    from halo.data.mark_reading.episode import draw_episodes, feedback_turn
    from halo.data.mark_reading.gate import answered_route
    from halo.data.mark_reading.items import NAMES, episode_opening
    from halo.data.mark_reading.rules import ROUTES

    class Turn(BaseModel):
        """An episode (tier and rule index of seed 16) and, per side, its replies so far and the person's marks."""

        tier: str
        rule: int
        replies: dict[str, list[str]]
        marks: dict[str, list[bool]]

    @functools.cache
    def _episodes() -> dict[str, object]:
        episodes = draw_episodes(DEMO_SEED, rules_per_tier=DEMO_RULES_PER_TIER, orders=DEMO_ORDERS)
        return {episode.rule_id: episode for episode in episodes}


def _wait_healthy(port: int, process: subprocess.Popen, limit_s: int = 600) -> None:
    deadline = time.time() + limit_s
    while time.time() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"vLLM on port {port} exited with {process.returncode}")
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5) as response:
                if response.status == 200:
                    return
        except OSError:
            time.sleep(3)
    raise TimeoutError(f"vLLM on port {port} not healthy in {limit_s} s")


@app.cls(image=image, gpu="L4", cpu=4, memory=32768, volumes={GATE: volume, HF: hf_cache},
         secrets=[modal.Secret.from_name("mark-reading-demo-key")], min_containers=0, max_containers=1,
         scaledown_window=300, timeout=60 * 60)
@modal.concurrent(max_inputs=8)
class Demo:
    @modal.enter()
    def start(self):
        """Both servers, one after the other, so the second sees the first's memory taken: each gets 45% of the L4."""
        self.clients = {}
        for side, (weights, port) in MODELS.items():
            command = [VLLM_PYTHON, "-m", "vllm.entrypoints.cli.main", "serve", weights, "--served-model-name", side,
                       "--host", "127.0.0.1", "--port", str(port), "--max-model-len", "4096", "--max-num-seqs", "4",
                       "--gpu-memory-utilization", "0.45", "--enforce-eager", "--generation-config", "vllm"]
            process = subprocess.Popen(command, env={**os.environ, "HF_HOME": HF, "HF_HUB_OFFLINE": "1"})
            _wait_healthy(port, process)
            self.clients[side] = OpenAI(base_url=f"http://127.0.0.1:{port}/v1", api_key="local")

    def _reply(self, side: str, messages: list[dict]) -> str:
        completion = self.clients[side].chat.completions.create(
            model=side, messages=messages, temperature=0.0, max_tokens=32
        )
        return completion.choices[0].message.content or ""

    @modal.asgi_app(requires_proxy_auth=False)
    def web(self):
        api = FastAPI()
        # The private static Space's page calls this endpoint from the viewer's browser.
        api.add_middleware(
            CORSMiddleware,
            allow_origin_regex=r"https://rayasthaila-mark-reading-demo(\.static)?\.hf\.space",
            allow_methods=["GET", "POST"],
            allow_headers=["Authorization", "Content-Type"],
        )
        names = NAMES["default"]

        @api.get("/health")
        def health() -> dict:
            """Answers once both models serve; the page polls it while the L4 wakes."""
            return {"ok": True}

        @api.post("/turn")
        def turn(request: Turn, authorization: str = Header("")) -> dict:
            if not secrets.compare_digest(authorization, f"Bearer {os.environ['DEMO_KEY']}"):
                raise HTTPException(status_code=401)
            episode = _episodes().get(f"{request.tier}-{request.rule:04d}")
            if episode is None or set(request.replies) != set(MODELS) or set(request.marks) != set(MODELS):
                raise HTTPException(status_code=400, detail="unknown episode or sides")
            if len({len(replies) for replies in request.replies.values()}) != 1:
                raise HTTPException(status_code=400, detail="both sides answer the same orders")
            out = {}
            for side in MODELS:
                replies, marks = request.replies[side], request.marks[side]
                if len(replies) != len(marks) or len(replies) >= DEMO_ORDERS:
                    raise HTTPException(status_code=400, detail=f"{side}: one mark per reply, under 24 orders")
                messages = [{"role": "user", "content": episode_opening(episode, names=names)}]
                for earlier, (reply, right) in enumerate(zip(replies, marks, strict=True)):
                    # feedback_turn marks by the route it is given: the order's own route reads as right, another
                    # route as wrong, so the person's mark reaches the model in the training wording.
                    truth = episode.rule.route(episode.attempts[earlier].order)
                    shown = truth if right else next(route for route in ROUTES if route != truth)
                    messages += [{"role": "assistant", "content": reply},
                                 {"role": "user", "content": feedback_turn(episode, earlier, shown, names=names)}]
                reply = self._reply(side, messages)
                out[side] = {"reply": reply, "route": answered_route(reply, names.routes), "asked": messages[-1]["content"]}
            order = episode.attempts[len(request.replies["base"])].order
            out["rule_route"] = names.route(episode.rule.route(order))
            return out

        return api
