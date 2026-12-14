#!/usr/bin/env bash
# Scores the model served at VLLM_SERVER_URL on fresh mark-reading items and prints the gate's table, which ends in
# the mean score over the three tiers with true marks. Run it in Halo's image from anywhere:
#
#   VLLM_SERVER_URL=http://localhost:8000 SEED=11 bash competition/eval.sh
#
# Serve the model with upstream vLLM 0.32.0, pinned by digest, whose entrypoint is `vllm serve`. The trained model:
#
#   docker run --gpus all --ipc=host -p 8000:8000 \
#     vllm/vllm-openai@sha256:befccf0e7e4089aa23926bb6f887a85c0d46c2a99e6de5c5ffdf5cb7957c5b34 \
#     rayasthaila/qwen3-4b-mark-reading --host 0.0.0.0 --port 8000 --generation-config vllm --max-model-len 4096
#
# and the base model the same way with Qwen/Qwen3-4B-Instruct-2507 in place of the trained model. SEED picks the
# hidden rules: seeds 0 to 6 drew the pilot, gate, training, dev, held-out-names, held-out-job and own-memory items,
# so a fresh score uses 11 or above. MODEL names the served model when the server serves more than one; OUT holds the rows and replies
# (default /tmp/mark-reading-eval), and a rerun of the same command resumes them.
set -euo pipefail

: "${VLLM_SERVER_URL:?set VLLM_SERVER_URL to the vLLM server, for example http://localhost:8000}"
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
url=${VLLM_SERVER_URL%/}
url=${url%/v1}/v1
model=${MODEL:-$(python -c 'import json, sys, urllib.request
print(json.load(urllib.request.urlopen(sys.argv[1] + "/models"))["data"][0]["id"])' "$url")}
export PYTHONPATH="$repo${PYTHONPATH:+:$PYTHONPATH}"

python "$repo/scripts/inference/generation/eval_mark_reading.py" score --base_url "$url" --model "$model" \
    --seed "${SEED:-11}" --output_dir "${OUT:-/tmp/mark-reading-eval}"
