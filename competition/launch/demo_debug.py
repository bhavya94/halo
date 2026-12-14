# ruff: noqa
# fmt: off
# Kept as it ran: below this header, the file is byte for byte as last saved where it ran (2026-12-07 00:29 UTC).
# It is the Modal app demo-debug, started by `modal run demo_debug.py`: one CPU function that printed which halo
# package the demo's image imported.
# It cannot run from here as it stands: it reads stage/ beside it, a copy of the checkout without its gitignored files,
# which is not in the repo, and the Modal volumes it names.
"""Scratch: which halo the demo image imports, and from where."""
import modal
from pathlib import Path

STAGE = Path(__file__).parent / "stage"
image = (
    modal.Image.from_registry("public.ecr.aws/whitecircle/halo:hopper-1.3.0")
    .entrypoint([])
    .env({"TOKENIZERS_PARALLELISM": "false"})
    .add_local_dir(STAGE / "halo", "/workspace/halo")
)
app = modal.App("demo-debug")


@app.function(image=image, cpu=1, memory=2048, timeout=300)
def where() -> str:
    import os
    import subprocess
    import sys
    out = [os.getcwd(), os.environ.get("PYTHONPATH", ""), repr(sys.path[:8])]
    try:
        import halo
        out.append(f"halo from {halo.__file__}")
    except Exception as error:
        out.append(repr(error))
    out.append(subprocess.run(["ls", "/workspace/halo/data"], capture_output=True, text=True).stdout)
    out.append(subprocess.run(["sh", "-c", "pip show halo 2>/dev/null | head -3; ls /usr/local/lib/python3.12/dist-packages | grep -i halo"], capture_output=True, text=True).stdout)
    return "\n".join(out)


@app.local_entrypoint()
def main():
    print(where.remote())
