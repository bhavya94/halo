# ruff: noqa
# fmt: off
# Kept as it ran: below this header, the file is byte for byte as last saved where it ran (2026-12-07 17:34 UTC).
# It is the Modal app mark-reading-upload, started by `modal run modal_upload.py`: it uploaded the submission's merged
# weights from the Modal volume mark-reading-gate to the model repo rayasthaila/qwen3-4b-mark-reading and checked every
# uploaded file against the volume's copy. It needs that volume, and keys come from the Modal secret
# huggingface-secret.
"""Upload the submission's merged weights from the gate volume to a new private model repo (scratch, not in the repo),
then check every uploaded file against the volume copy: sha256 for the LFS files, the git blob id for the rest."""

import hashlib
from pathlib import Path

import modal

GATE = "/mnt/gate"
SOURCE = f"{GATE}/merged/mr-env-seed43-50"
REPO = "rayasthaila/qwen3-4b-mark-reading"
FILES = [
    "config.json",
    "generation_config.json",
    "model-00001-of-00002.safetensors",
    "model-00002-of-00002.safetensors",
    "model.safetensors.index.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "chat_template.jinja",
]

app = modal.App("mark-reading-upload")
volume = modal.Volume.from_name("mark-reading-gate", version=2)
hf_secret = modal.Secret.from_name("huggingface-secret")
image = modal.Image.debian_slim(python_version="3.12").pip_install("huggingface_hub==0.36.0")

with image.imports():
    from huggingface_hub import HfApi


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 24), b""):
            digest.update(block)
    return digest.hexdigest()


def _git_blob(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


@app.function(image=image, cpu=4, memory=8192, timeout=40 * 60, volumes={GATE: volume}, secrets=[hf_secret])
def upload() -> str:
    source = Path(SOURCE)
    missing = [name for name in FILES if not (source / name).is_file()]
    if missing:
        raise RuntimeError(f"missing on the volume: {missing}")
    api = HfApi()
    api.create_repo(REPO, repo_type="model", private=True, exist_ok=False)
    commit = api.upload_folder(
        folder_path=str(source),
        repo_id=REPO,
        repo_type="model",
        allow_patterns=FILES,
        commit_message="Add the merged weights of the submission: environment stage, seed 43, step 50",
    )
    info = api.model_info(REPO, files_metadata=True)
    remote = {sibling.rfilename: sibling for sibling in info.siblings}
    lines = [f"repo {REPO} private={info.private} commit {commit.oid}", f"remote files: {sorted(remote)}"]
    for name in FILES:
        local = source / name
        sibling = remote.get(name)
        if sibling is None:
            lines.append(f"MISSING {name}")
            continue
        if sibling.lfs is not None:
            want, got = _sha256(local), sibling.lfs.sha256
        else:
            want, got = _git_blob(local), sibling.blob_id
        verdict = "same" if want == got else "DIFFERS"
        lines.append(f"{verdict} {name} size {local.stat().st_size} local {want} remote {got}")
    extra = sorted(set(remote) - set(FILES) - {".gitattributes"})
    lines.append(f"files beyond the list: {extra}")
    return "\n".join(lines)


@app.local_entrypoint()
def main():
    print(upload.remote())
